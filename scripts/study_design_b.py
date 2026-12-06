#!/usr/bin/env python3
"""Design B of docs/study_protocol.md: WindFM with a forecast input, fine-tuned.

Fixed in this file before any configuration was validated:

  model    the published WindFM (models/windfm) and its tokenizer
           (models/windfm-tokenizer, frozen) with the forecast input of
           src/study/windfm_b.py: a zero-initialised Linear(7 -> 256) whose
           output is added to input position p and carries the forecast of
           hour p + 1, at the 168 positions that predict a forecast hour and
           nowhere before (guard 3)
  window   408 consecutive hours (the window index holds only complete
           windows): the 240 h of SCADA before the origin and the 168
           forecast hours, in WindFM's six channels (wind speed, direction,
           power, density, temperature, pressure); every channel scaled by
           the mean and standard deviation of the 240 history hours only, as
           WindFMPredictor scales its context, and clipped to +/- 5
  forecast seven values per forecast hour, from the window's weather
           (src/study/features.py): the forecast through the fitted curve,
           scaled as the window's power channel and as a share of rated
           power; the hub-height wind, scaled as the window's wind-speed
           channel; sine and cosine of the direction; the shear exponent;
           the air density, scaled as the window's density channel. Scaled
           values are clipped to +/- 5, missing ones set to 0.
  training next-token cross-entropy of the coarse and fine tokens of the 168
           forecast hours (the history tokens are inputs only), the fine head
           conditioned on a coarse token sampled from the model
           (src/study/windfm_b.py); tokenizer frozen, every other weight
           trained; AdamW with weight decay 0.01 (the WindFM paper's), 64
           windows per step, the learning rate warmed up linearly over 200
           steps and then decayed to 0 on a cosine, gradient norm clipped at
           1, the published dropout; the 65,036 training windows (2017-2022,
           analysis weather), tokenised once, in a new random order each
           epoch; seed 0. No early stopping: 2023 is not read in training.
  output   50 samples per window (temperature 1, top-p 1, torch seed 0, 32
           windows per batch) from the cached sampler of
           src/study/windfm_b.py, decoded as WindFM decodes them; their power
           channel, unscaled, reduced to the 19 quantiles, clipped to
           [0, rated]
  configs  CONFIGS (peak learning rate and epochs), chosen by the
           farm-averaged 24 h MAE on the 2023 validation windows (analysis
           weather, so optimistic)

After the choice (--validate):
  published_windfm     the untouched model (forecast input at zero, no clip:
                       the published procedure) on the validation windows,
                       B's reference point
  B_shuffled_forecast  the chosen model with every validation window's
                       weather swapped for that of another window of the
                       same farm (a permutation, seed 0), its own history
                       kept: if the score hardly moves, B ignores the forecast
--app: B_app, the app-eligible variant (protocol, Changes, 4): the chosen
configuration without turbine identity (B never reads one) and without SCADA
as an input. Its 240 h of history are the weather of those hours in WindFM's
channels, power being the hub-height wind through the library curve, as in
the app (predictor.prepare_model_inputs): the analysis in training and
validation, in 2024 each hour from the newest 12 UTC run initialised at or
before it and at least 7 h before the origin. The fitted curve is replaced by
the library curve. One model per farm, trained on the other two farms'
training windows; measured power stays the target. In 2024 it predicts the
test and dense windows from APP_FIRST_ORIGIN on (the held runs start on
14 March 2024), not the 2025 windows.

--check_sampler compares the cached sampler with the published one (see
check_sampler) and measures its speed: outputs/study/design_b_sampler.json.
--freeze writes outputs/study/frozen/B.json; --predict <split> predicts the
scored windows of a split with the frozen models (B_app: see above).

Writes models to models/study/B/ (git-ignored), predictions to the store and
outputs/study/design_b.json. One MPS process at a time.

Usage (from the repository root):
    python scripts/study_design_b.py --check_sampler
    python scripts/study_design_b.py --train
    python scripts/study_design_b.py --validate
    python scripts/study_design_b.py --app
    python scripts/study_design_b.py --freeze
    python scripts/study_design_b.py --predict test
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for p in (PROJECT_ROOT / "scripts", PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import study_design_a as design_a  # noqa: E402
import study_published_windfm as published  # noqa: E402
import study_score as sc  # noqa: E402
from model.windfm import auto_regressive_inference  # noqa: E402
from src.data import study  # noqa: E402
from src.study import baselines, features, predictions  # noqa: E402
from src.study import windfm_b as wb  # noqa: E402

SEED = 0
N_SAMPLES = 50
SAMPLE_BATCH = 32  # windows per sampling batch
C, H = study.LOOKBACK_HOURS, study.HORIZON_HOURS
L = C + H
FORECAST = ["curve", "curve_rated", "wind_speed", "dir_sin", "dir_cos", "shear", "density"]
MASK = np.zeros(L, dtype=np.float32)
MASK[C - 1:L - 1] = 1.0  # position p carries the forecast of hour p + 1, a forecast hour
TRAIN = {"batch_windows": 64, "warmup_steps": 200, "weight_decay": 0.01, "grad_clip_norm": 1.0}
CONFIGS = {  # all start from the published weights; one epoch is 1,017 steps of 64 windows
    "B1": {"learning_rate": 1e-4, "epochs": 1},
    "B2": {"learning_rate": 1e-4, "epochs": 4},
    "B3": {"learning_rate": 3e-4, "epochs": 4},
}
APP_FIRST_ORIGIN = pd.Timestamp("2024-03-24 12:00", tz="UTC")
APP_SPLITS = ("test", "test_dense")
TEST_METHODS = {"B": "full", "B_app": "app"}
PUBLISHED_MODEL = PROJECT_ROOT / "models" / "windfm"
PUBLISHED_TOKENIZER = PROJECT_ROOT / "models" / "windfm-tokenizer"
MODEL_DIR = PROJECT_ROOT / "models" / "study" / "B"
REPORT = study.OUTPUT_DIR / "design_b.json"
SAMPLER_REPORT = study.OUTPUT_DIR / "design_b_sampler.json"
CH = {c: i for i, c in enumerate(wb.FEATURES)}


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------

def stamps(origins: pd.Series) -> np.ndarray:
    """WindFM's time stamps (minute, hour, weekday, day, month) of each
    window's 408 hours, (n, 408, 5) float32."""
    hours = features.hour_numbers(origins)[:, None] + np.arange(-C, H)[None, :]
    uniq, inverse = np.unique(hours, return_inverse=True)
    t = pd.DatetimeIndex(pd.to_datetime(uniq * 3600, unit="s"))
    table = np.column_stack([t.minute, t.hour, t.day_of_week, t.day, t.month]).astype(np.float32)
    return table[inverse.reshape(hours.shape)]


def _hub(windows: pd.DataFrame) -> np.ndarray:
    return np.array([study.FARMS[f]["hub_heights_m"][t] for f, t in zip(windows["farm"], windows["turbine"])])


def _init_time(hour: int) -> pd.Timestamp:
    return features.EPOCH + int(hour) * features.H


def app_weather(windows: pd.DataFrame, offsets: np.ndarray) -> np.ndarray:
    """The app's WindFM input from the weather of the hours origin + offsets,
    (n, len(offsets), 6): the weather channels at the turbine's hub height
    and power = that wind through the library curve. Analysis for training
    and validation windows; for 2024 and 2025 each hour from the newest
    12 UTC run initialised at or before it and at least 7 h before the origin."""
    out = np.full((len(windows), len(offsets), len(wb.FEATURES)), np.nan)
    origins = features.hour_numbers(windows["origin"])
    hours = origins[:, None] + offsets[None, :]
    keys = [k for k in wb.FEATURES if k != "power"]
    analysis = windows["split"].map(features.uses_analysis).to_numpy(dtype=bool)
    groups = pd.DataFrame({"farm": windows["farm"].to_numpy(), "hub": _hub(windows), "analysis": analysis})
    for (farm, hub, is_analysis), g in groups.groupby(["farm", "hub", "analysis"]):
        rows = g.index.to_numpy()
        if is_analysis:
            table = features.analysis_table(farm, hub)
            pos = hours[rows] - features.hour_numbers([table.index[0]])[0]
            if (pos < 0).any() or (pos >= len(table)).any():
                raise ValueError("an analysis window reaches outside the analysis")
            values = table[keys].to_numpy(dtype=np.float64)[pos]
        else:
            latest = (origins[rows] - features.PUBLICATION_DELAY_HOURS - 12) // 24 * 24 + 12
            init = np.minimum((hours[rows] - 12) // 24 * 24 + 12, latest[:, None])
            values = np.full((len(rows), len(offsets), len(keys)), np.nan)
            for i in np.unique(init):
                run = features.derived(study.read_run(farm, _init_time(i)), hub)
                if features.hour_numbers([run.index[0]])[0] != i:
                    raise ValueError(f"{farm} run {_init_time(i)} does not start at its initialisation")
                sel = init == i
                lead = hours[rows][sel] - i
                if (lead >= len(run)).any():
                    raise ValueError(f"{farm} run {_init_time(i)} does not cover the hours asked")
                values[sel] = run[keys].to_numpy(dtype=np.float64)[lead]
        for j, k in enumerate(keys):
            out[rows, :, CH[k]] = values[..., j]
    for farm in windows["farm"].unique():
        rows = (windows["farm"] == farm).to_numpy()
        out[rows, :, CH["power"]] = features.library_curve(farm)(out[rows, :, CH["wind_speed"]])
    if not np.isfinite(out).all():
        raise ValueError("missing weather in a window's history")
    return out


def history(windows: pd.DataFrame, variant: str) -> np.ndarray:
    """The 240 h before each origin in WindFM's six channels, (n, 240, 6):
    measured SCADA, or (app variant) the weather of those hours."""
    if variant == "app":
        return app_weather(windows, np.arange(-C, 0))
    s = features.window_scada(windows, "history", wb.FEATURES)
    return np.stack([s[c] for c in wb.FEATURES], axis=2)


def target_series(windows: pd.DataFrame, variant: str) -> np.ndarray:
    """The 168 forecast hours in WindFM's six channels, (n, 168, 6), the
    training targets: SCADA, or (app variant) the analysis weather with the
    measured power."""
    if (windows["split"] != "train").any():
        raise ValueError("target hours are read for training windows only")
    if variant == "app":
        out = app_weather(windows, np.arange(H))
        out[:, :, CH["power"]] = features.window_scada(windows, "target")["power"]
        return out
    s = features.window_scada(windows, "target", wb.FEATURES)
    return np.stack([s[c] for c in wb.FEATURES], axis=2)


def scaling(hist: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mean and standard deviation (n, 6) of each window's history, float32 as in WindFMPredictor."""
    x = hist.astype(np.float32)
    return x.mean(axis=1), x.std(axis=1)


def normalise(series: np.ndarray, mean: np.ndarray, std: np.ndarray) -> np.ndarray:
    return (series.astype(np.float32) - mean[:, None]) / (std[:, None] + wb.EPS)


def forecast(windows: pd.DataFrame, variant: str, mean: np.ndarray, std: np.ndarray,
             shuffle_seed: int | None = None) -> np.ndarray:
    """The forecast input (n, 408, 7) float32: position p holds FORECAST of
    hour p + 1 for the 168 forecast hours, zero elsewhere. With shuffle_seed,
    each window gets the weather of another window of its farm."""
    w = {k: v[:, features.PRE_HOURS:] for k, v in features.window_weather(windows).items()}
    if shuffle_seed is not None:
        rng = np.random.default_rng(shuffle_seed)
        order = np.arange(len(windows))
        for farm in windows["farm"].unique():
            rows = np.flatnonzero((windows["farm"] == farm).to_numpy())
            order[rows] = rng.permutation(rows)
        w = {k: v[order] for k, v in w.items()}
    curve_fn = features.library_curve if variant == "app" else features.fitted_curve
    curve = np.empty_like(w["wind_speed"])
    for farm in windows["farm"].unique():
        rows = (windows["farm"] == farm).to_numpy()
        curve[rows] = curve_fn(farm)(w["wind_speed"][rows])
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None]

    def scaled(v, channel):
        return np.clip((v - mean[:, None, CH[channel]]) / (std[:, None, CH[channel]] + wb.EPS), -wb.CLIP, wb.CLIP)

    cols = {"curve": scaled(curve, "power"), "curve_rated": curve / rated, "wind_speed": scaled(w["wind_speed"], "wind_speed"),
            "dir_sin": np.sin(np.radians(w["wind_direction"])), "dir_cos": np.cos(np.radians(w["wind_direction"])),
            "shear": w["shear"], "density": scaled(w["density"], "density")}
    f = np.stack([cols[c] for c in FORECAST], axis=2)
    f[~np.isfinite(f)] = 0.0
    out = np.zeros((len(windows), L, len(FORECAST)), dtype=np.float32)
    out[:, C - 1:L - 1] = f
    return out


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

def load_tokenizer(device: str):
    return wb.WindFMTokenizer.from_pretrained(str(PUBLISHED_TOKENIZER)).to(device).eval()


def load_model(device: str, path: Path | None = None) -> wb.ForecastWindFM:
    """The published model with the forecast input at zero, or the weights in *path*."""
    model = wb.ForecastWindFM(wb.WindFM.from_pretrained(str(PUBLISHED_MODEL)), len(FORECAST))
    if path is not None:
        model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return model.to(device).eval()


def save(model: wb.ForecastWindFM, name: str) -> Path:
    path = MODEL_DIR / f"{name}.pt"
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({k: v.detach().cpu() for k, v in model.state_dict().items()}, path)
    return path


def sample_quantiles(model, tokenizer, hist: np.ndarray, cov: np.ndarray, origins: pd.Series, device: str,
                     batch: int = SAMPLE_BATCH, seed: int = SEED) -> np.ndarray:
    """Quantiles (n, 168, 19) in MW of the power channel of N_SAMPLES samples
    per window, unclipped. Seeds torch with *seed* first."""
    mean, std = scaling(hist)
    x, st = normalise(hist, mean, std), stamps(origins)
    torch.manual_seed(seed)
    out = np.empty((len(hist), H, len(predictions.QUANTILES)))
    for i in range(0, len(hist), batch):
        sl = slice(i, i + batch)
        n = len(x[sl])
        z = wb.sample(model, tokenizer, *(torch.from_numpy(a).to(device) for a in (x[sl], st[sl], cov[sl])),
                      torch.from_numpy(MASK).to(device).expand(n, L), N_SAMPLES)
        power = z[..., wb.POWER].cpu().numpy() * (std[sl, None, None, wb.POWER] + wb.EPS) + mean[sl, None, None, wb.POWER]
        out[sl] = np.quantile(power, predictions.QUANTILES, axis=1).transpose(1, 2, 0)
    return out


def predict(model, tokenizer, windows: pd.DataFrame, variant: str, device: str, clip: bool = True,
            shuffle_seed: int | None = None) -> tuple[np.ndarray, dict]:
    """Quantiles (n, 168, 19) in MW of *windows*, and run facts."""
    started = time.time()
    hist = history(windows, variant)
    mean, std = scaling(hist)
    values = sample_quantiles(model, tokenizer, hist, forecast(windows, variant, mean, std, shuffle_seed),
                              windows["origin"], device)
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None, None]
    facts = {"n_windows": len(windows), "seconds": round(time.time() - started),
             "quantiles_below_0": float((values < 0).mean()), "quantiles_above_rated": float((values > rated).mean())}
    return (np.clip(values, 0.0, rated) if clip else values), facts


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------

def training_data(windows: pd.DataFrame, variant: str, device: str) -> dict:
    """Tokens, time stamps and forecast input of every training window (CPU tensors)."""
    started = time.time()
    hist = history(windows, variant)
    mean, std = scaling(hist)
    x = normalise(np.concatenate([hist, target_series(windows, variant)], axis=1), mean, std)
    cov = forecast(windows, variant, mean, std)
    tokenizer = load_tokenizer(device)
    s1, s2 = [], []
    for i in range(0, len(x), 1024):
        a, b = wb.tokens(tokenizer, torch.from_numpy(x[i:i + 1024]).to(device))
        s1.append(a.cpu())
        s2.append(b.cpu())
    print(f"  tokenised {len(x)} windows ({time.time() - started:.0f} s)", flush=True)
    return {"s1": torch.cat(s1), "s2": torch.cat(s2), "stamp": torch.from_numpy(stamps(windows["origin"])),
            "cov": torch.from_numpy(cov)}


def fine_tune(data: dict, config: dict, device: str) -> tuple[wb.ForecastWindFM, dict]:
    """The published model with the forecast input, fine-tuned on *data*."""
    started = time.time()
    torch.manual_seed(SEED)
    model = load_model(device).train()
    opt = torch.optim.AdamW(model.parameters(), lr=config["learning_rate"], weight_decay=TRAIN["weight_decay"])
    n, size = len(data["s1"]), TRAIN["batch_windows"]
    per_epoch = math.ceil(n / size)
    total, warmup = per_epoch * config["epochs"], TRAIN["warmup_steps"]

    def factor(step: int) -> float:
        if step < warmup:
            return (step + 1) / warmup
        return 0.5 * (1 + math.cos(math.pi * (step - warmup) / max(1, total - warmup)))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, factor)
    order = torch.Generator().manual_seed(SEED)
    mask = torch.from_numpy(MASK).to(device)
    losses = []
    for epoch in range(config["epochs"]):
        perm = torch.randperm(n, generator=order)
        for b in range(per_epoch):
            idx = perm[b * size:(b + 1) * size]
            s1, s2, stamp, cov = (data[k][idx].to(device) for k in ("s1", "s2", "stamp", "cov"))
            loss, ce1, ce2 = model.loss(s1, s2, stamp, cov, mask.expand(len(idx), L), first_target=C)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), TRAIN["grad_clip_norm"])
            opt.step()
            sched.step()
            losses.append((loss.item(), ce1.item(), ce2.item()))
            step = epoch * per_epoch + b + 1
            if step % 200 == 0 or step == total:
                recent = np.mean(losses[-200:], axis=0)
                print(f"  step {step}/{total}: loss {recent[0]:.3f} (coarse {recent[1]:.3f}, fine {recent[2]:.3f}), "
                      f"{time.time() - started:.0f} s", flush=True)
    model.eval()
    arr = np.array(losses)
    return model, {"train_windows": n, "steps": total, "seconds": round(time.time() - started),
                   "loss_first_200_steps": arr[:200].mean(axis=0).round(4).tolist(),
                   "loss_last_200_steps": arr[-200:].mean(axis=0).round(4).tolist(),
                   "loss_by_epoch": [arr[e * per_epoch:(e + 1) * per_epoch].mean(axis=0).round(4).tolist()
                                     for e in range(config["epochs"])],
                   "loss_columns": ["(coarse + fine) / 2", "coarse", "fine"]}


# ---------------------------------------------------------------------------
# Modes
# ---------------------------------------------------------------------------

def read_report() -> dict:
    return json.loads(REPORT.read_text()) if REPORT.exists() else {}


def write_report(part: str, body: dict, inputs: list[Path], outputs: list[Path], started: float) -> None:
    report = read_report()
    report[part] = {**study.provenance("scripts/study_design_b.py", inputs, outputs), "torch": torch.__version__,
                    "wall_time_seconds": round(time.time() - started), **body}
    study.write_json(REPORT, report)
    print(f"saved {REPORT.relative_to(PROJECT_ROOT)} ({part})")


def training_inputs() -> list[Path]:
    return [study.WINDOWS_PATH, *(study.hourly_path(f) for f in study.FARMS),
            *(study.analysis_path(f, y) for f in study.FARMS for y in study.FARMS[f]["years"]
              if y < study.ANALYSIS_INPUT_END.year),
            *sorted(PUBLISHED_MODEL.glob("*")), *sorted(PUBLISHED_TOKENIZER.glob("*"))]


def md5s(paths: list[Path]) -> dict:
    return {str(p.relative_to(PROJECT_ROOT)): study.md5(p) for p in paths}


def store(name: str, values: np.ndarray, windows: pd.DataFrame, paths: list[Path] | None, extra: dict,
          split: str = "validation") -> None:
    meta = {"design": None if paths is None else "B", **({} if paths is None else {"model_files_md5": md5s(paths)}),
            "n_samples": N_SAMPLES, "temperature": 1.0, "top_p": 1.0, "seed": SEED,
            "sampler": f"src/study/windfm_b.py, {SAMPLE_BATCH} windows per batch", **extra}
    predictions.write(name, split, windows[predictions.KEYS], values, meta)


def train_mode(device: str) -> None:
    started = time.time()
    index = study.read_windows()
    train = index[index["split"] == "train"].sort_values(predictions.KEYS).reset_index(drop=True)
    data = training_data(train, "full", device)
    fits, paths = {}, []
    for name, config in CONFIGS.items():
        print(f"{name}: fine-tuning {config}", flush=True)
        model, fits[name] = fine_tune(data, config, device)
        paths.append(save(model, name))
    write_report("train", {"configs": CONFIGS, "train": TRAIN, "forecast_inputs": FORECAST, "seed": SEED,
                           "fits": fits}, training_inputs(), paths, started)


def validate_mode(device: str) -> None:
    started = time.time()
    if set(read_report().get("train", {}).get("configs", {})) != set(CONFIGS):
        raise ValueError("train the configurations first (--train)")
    valid = predictions.scored_windows("validation")
    tokenizer = load_tokenizer(device)
    runs, values, paths = {}, {}, {}
    for name in CONFIGS:
        paths[name] = [MODEL_DIR / f"{name}.pt"]
        print(f"{name}: validation", flush=True)
        values[name], runs[name] = predict(load_model(device, paths[name][0]), tokenizer, valid, "full", device)
        store(name, values[name], valid, paths[name], {"config": name, "variant": "full"})
    print("published_windfm: validation", flush=True)
    values["published_windfm"], runs["published_windfm"] = predict(load_model(device), tokenizer, valid, "full",
                                                                   device, clip=False)
    store("published_windfm", values["published_windfm"], valid, None,
          {"note": "the untouched model: forecast input at zero, quantiles not clipped (the published procedure)"})

    scores = sc.score("validation", [*CONFIGS, "published_windfm"], [])["errors_pct_rated"]["mae"]["24"]
    chosen = min(CONFIGS, key=lambda c: scores[c]["farm_average"])
    choice = {"by": "farm-averaged MAE over hours 1-24 on the 2023 validation windows",
              "mae_24h_farm_average_pct_rated": {c: scores[c]["farm_average"] for c in CONFIGS},
              "published_windfm_mae_24h_farm_average_pct_rated": scores["published_windfm"]["farm_average"],
              "chosen": chosen}
    print(f"chosen: {chosen}", flush=True)

    print("B_shuffled_forecast: validation", flush=True)
    values["B_shuffled_forecast"], runs["B_shuffled_forecast"] = predict(
        load_model(device, paths[chosen][0]), tokenizer, valid, "full", device, shuffle_seed=SEED)
    store("B_shuffled_forecast", values["B_shuffled_forecast"], valid, paths[chosen],
          {"config": chosen, "variant": "full", "note": "each window's weather swapped within its farm (seed 0)"})
    published_clipped = np.clip(values["published_windfm"], 0.0,
                                valid["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None, None])
    base = baselines.forecasts(valid, ["persistence", "nwp_fitted"])
    body = {"choice": choice, "runs": runs,
            "published_windfm_clipped_mae_pct_rated": mae_by_farm(valid, published_clipped),
            "band_width_5_95_pct_rated_by_lead_day": {m: design_a.band_width_by_lead_day(v, valid)
                                                      for m, v in values.items()},
            "curtailment_hill_of_towie_2023": design_a.curtailment_check(
                valid, {chosen: values[chosen], "published_windfm": values["published_windfm"], **base})}
    out = [predictions.path(m, "validation") for m in values]
    write_report("validate", body, [study.WINDOWS_PATH, *(p for ps in paths.values() for p in ps)], out, started)


def mae_by_farm(windows: pd.DataFrame, values: np.ndarray) -> dict:
    """MAE of the median over hours 1-24 and 1-168, % of rated, per farm and farm-averaged."""
    y = features.window_scada(windows, "target")["power"]
    out = {}
    for h in (24, 168):
        per = {f: float(100 * np.abs(y[r, :h] - values[r, :h, 9]).mean() / study.FARMS[f]["rated_mw"])
               for f in study.FARMS if (r := (windows["farm"] == f).to_numpy()).any()}
        out[str(h)] = {**per, "farm_average": float(np.mean(list(per.values())))}
    return out


def app_mode(device: str) -> None:
    started = time.time()
    chosen = read_report()["validate"]["choice"]["chosen"]
    index = study.read_windows()
    train = index[index["split"] == "train"].sort_values(predictions.KEYS).reset_index(drop=True)
    valid = predictions.scored_windows("validation", index)
    tokenizer = load_tokenizer(device)
    values = np.empty((len(valid), H, len(predictions.QUANTILES)))
    fits, runs, paths = {}, {}, []
    for farm in study.FARMS:
        print(f"B_app without {farm}: fine-tuning", flush=True)
        model, fits[farm] = fine_tune(training_data(train[train["farm"] != farm].reset_index(drop=True), "app",
                                                    device), CONFIGS[chosen], device)
        paths.append(save(model, f"B_app_without_{farm}"))
        rows = (valid["farm"] == farm).to_numpy()
        values[rows], runs[farm] = predict(model, tokenizer, valid[rows].reset_index(drop=True), "app", device)
    store("B_app", values, valid, paths, {"config": chosen, "variant": "app",
                                          "rule": "each farm predicted by the model trained without it"})
    write_report("app", {"config": chosen, "fits": fits, "runs": runs,
                         "band_width_5_95_pct_rated_by_lead_day": design_a.band_width_by_lead_day(values, valid)},
                 training_inputs(), [*paths, predictions.path("B_app", "validation")], started)


def frozen_files(report: dict) -> dict[str, list[Path]]:
    return {"B": [MODEL_DIR / f"{report['validate']['choice']['chosen']}.pt"],
            "B_app": [MODEL_DIR / f"B_app_without_{f}.pt" for f in study.FARMS]}


def freeze() -> None:
    report = read_report()
    for part in ("train", "validate", "app"):
        if report[part]["git_dirty"]:
            raise ValueError(f"--{part} ran from a tree with uncommitted changes")
    files = frozen_files(report)
    md5 = md5s([p for ps in files.values() for p in ps])
    trained = {**report["train"]["outputs_md5"], **report["app"]["outputs_md5"]}
    for key, value in md5.items():
        if trained.get(key) != value:
            raise ValueError(f"{key} is not the model of {REPORT.name}")
    chosen = report["validate"]["choice"]["chosen"]
    frozen = {
        "design": "B",
        "rule": ("docs/study_protocol.md, Scoring once: from the commit of this file on, Design B does not change; "
                 "2024 and 2025 predictions of B are accepted only from these model files"),
        "chosen_configuration": chosen,
        "hyperparameters": {**report["train"]["configs"][chosen], **report["train"]["train"]},
        "forecast_inputs": report["train"]["forecast_inputs"],
        "selection": report["validate"]["choice"],
        "methods": {m: {"variant": TEST_METHODS[m], "model_files": [str(p.relative_to(PROJECT_ROOT)) for p in ps]}
                    for m, ps in files.items()},
        "sampling": {"n_samples": N_SAMPLES, "temperature": 1.0, "top_p": 1.0, "seed": SEED,
                     "windows_per_batch": SAMPLE_BATCH, "sampler": "src/study/windfm_b.py"},
        "app_first_origin": str(APP_FIRST_ORIGIN),
        "training_commands": {p: report[p]["command"] for p in ("train", "validate", "app")},
        "trained_at_commits": {p: report[p]["git_commit"] for p in ("train", "validate", "app")},
        "predict_command": "python scripts/study_design_b.py --predict <split>",
        "model_files_md5": md5,
        "training_inputs_md5": report["train"]["inputs_md5"],
    }
    out = predictions.FROZEN_DIR / "B.json"
    study.write_json(out, frozen)
    print(f"saved {out.relative_to(PROJECT_ROOT)}; commit it to freeze Design B")


def predict_split(split: str, device: str) -> None:
    """B on the scored windows of *split*; B_app, each farm by the model
    trained without it, on those from APP_FIRST_ORIGIN on of APP_SPLITS.
    Records the run (windows, seconds, checksums) in the report."""
    report, started_all = read_report(), time.time()
    windows = predictions.scored_windows(split)
    tokenizer = load_tokenizer(device)
    runs, inputs, outputs = {}, [study.WINDOWS_PATH], []
    for method, files in frozen_files(report).items():
        if method == "B_app" and split not in APP_SPLITS:
            continue
        w = windows[windows["origin"] >= APP_FIRST_ORIGIN].reset_index(drop=True) if method == "B_app" else windows
        values = np.empty((len(w), H, len(predictions.QUANTILES)))
        started = time.time()
        for farm, path in (zip(study.FARMS, files) if method == "B_app" else [(None, files[0])]):
            rows = np.ones(len(w), dtype=bool) if farm is None else (w["farm"] == farm).to_numpy()
            if rows.any():
                values[rows] = predict(load_model(device, path), tokenizer, w[rows].reset_index(drop=True),
                                       TEST_METHODS[method], device)[0]
        store(method, values, w, files, {"config": report["validate"]["choice"]["chosen"],
                                         "variant": TEST_METHODS[method],
                                         "seconds": round(time.time() - started)}, split)
        print(f"{method}: {len(w)} {split} windows ({time.time() - started:.0f} s)", flush=True)
        runs[method] = {"n_windows": len(w), "seconds": round(time.time() - started)}
        inputs += files
        outputs.append(predictions.path(method, split))
    write_report(f"predict_{split}", {"runs": runs}, inputs, outputs, started_all)


# ---------------------------------------------------------------------------
# Sampler check
# ---------------------------------------------------------------------------

CHECK_WINDOWS_PER_FARM = 15
CHECK_SETS = 19
CHECK_STEPS = [0, 1, 2, 10, 50, 100, 167]
SPEED_BATCHES = [1, 8, 16, 32, 64]


def published_order(index: pd.DataFrame, farm: str) -> pd.DataFrame:
    """The first CHECK_WINDOWS_PER_FARM test windows of *farm* in the published run's order."""
    w = index[(index["farm"] == farm) & (index["split"] == "test")].sort_values(["turbine", "origin"])
    return w.head(CHECK_WINDOWS_PER_FARM).reset_index(drop=True)


def published_history(windows: pd.DataFrame, farm: str) -> np.ndarray:
    """(n, 240, 6) of the table the published run read (scripts/study_published_windfm.py)."""
    hourly = {t: g.set_index("time").sort_index() for t, g in pd.read_parquet(published.table_path(farm)).groupby("TurbID")}
    out = []
    for turbine, origin in zip(windows["turbine"], windows["origin"]):
        rows = hourly[turbine].loc[origin - C * features.H:origin - features.H, wb.FEATURES]
        if len(rows) != C:
            raise ValueError(f"{farm} {turbine} {origin}: history is not complete")
        out.append(rows.to_numpy(dtype=np.float32))
    return np.stack(out)


def stored_published(windows: pd.DataFrame) -> np.ndarray:
    w, values, _ = predictions.read("published_windfm", "test")
    pos = pd.MultiIndex.from_frame(w[predictions.KEYS]).get_indexer(pd.MultiIndex.from_frame(windows[predictions.KEYS]))
    if (pos < 0).any():
        raise ValueError("a check window has no stored published forecast")
    return values[pos]


def check_sampler(device: str) -> None:
    """(a) cached against uncached logits with the real weights; (b) the cached
    sampler against the stored published-WindFM quantiles: one window per
    batch with the published run's seed and order, which consumes the random
    stream as the published sampler did and should draw the same samples, and
    batched with other seeds, where the stored quantiles should look like one
    more draw (their distance to the mean of the batched sets ranked among
    the sets' own distances); (c) seconds per window. Compares forecasts with
    forecasts only: no measured power after an origin is read."""
    started = time.time()
    index = study.read_windows()
    tokenizer, model = load_tokenizer(device), load_model(device)
    windows, hists = [], []
    for farm in ("kelmarsh", "penmanshiel", "hill_of_towie"):
        w = published_order(index, farm)
        windows.append(w)
        hists.append(published_history(w, farm))
    windows, hist = pd.concat(windows, ignore_index=True), np.concatenate(hists)
    stored = stored_published(windows)
    zero = np.zeros((len(windows), L, len(FORECAST)), dtype=np.float32)
    rated = windows["farm"].map(lambda f: study.FARMS[f]["rated_mw"]).to_numpy()[:, None, None]

    # (a) logits along one sampled path of the first window
    mean, std = scaling(hist[:1])
    x = torch.from_numpy(normalise(hist[:1], mean, std)).to(device)
    st = torch.from_numpy(stamps(windows["origin"][:1])).to(device)
    cov, mask = torch.from_numpy(zero[:1]).to(device), torch.from_numpy(MASK[None]).to(device)
    s1, s2 = wb.tokens(tokenizer, x)
    torch.manual_seed(SEED)
    with torch.no_grad():
        dec = wb.CachedDecoder(model, s1, s2, st, cov, mask)
        seq1, seq2, logits = s1, s2, {}
        for step in range(H):
            c_logits = dec.coarse_logits()
            t1 = torch.multinomial(torch.softmax(c_logits, -1), 1)[:, 0]
            f_logits = dec.fine_logits(t1)
            t2 = torch.multinomial(torch.softmax(f_logits, -1), 1)[:, 0]
            if step in CHECK_STEPS:
                ref_c, context = model.base.decode_s1(seq1, seq2, st[:, :C + step])
                ref_f = model.base.decode_s2(context, t1[:, None])
                logits[str(step)] = {"coarse_max_abs_diff": float((c_logits - ref_c[:, -1]).abs().max()),
                                     "fine_max_abs_diff": float((f_logits - ref_f[:, -1]).abs().max()),
                                     "coarse_max_abs": float(ref_c[:, -1].abs().max()),
                                     "fine_max_abs": float(ref_f[:, -1].abs().max())}
            seq1, seq2 = torch.cat([seq1, t1[:, None]], 1), torch.cat([seq2, t2[:, None]], 1)
            if step < H - 1:
                dec.append(t1, t2)

    # (b1) one window per batch, the published seed and order, per farm
    same = np.empty_like(stored)
    for farm in windows["farm"].unique():
        rows = (windows["farm"] == farm).to_numpy()
        same[rows] = sample_quantiles(model, tokenizer, hist[rows], zero[rows], windows["origin"][rows], device, batch=1)
    diff = np.abs(same - stored)
    exact = {"what": ("one window per batch, torch seeded with 0 at the start of each farm, windows in the "
                      "published run's order: the cached sampler draws from the random stream as "
                      "auto_regressive_inference does"),
             "n_windows": len(windows),
             "max_abs_diff_mw": float(diff.max()),
             "windows_with_max_abs_diff_below_1e-4_mw": int((diff.max(axis=(1, 2)) < 1e-4).sum()),
             "median_of_window_max_abs_diff_mw": float(np.median(diff.max(axis=(1, 2)))),
             "max_abs_diff_of_medians_pct_rated": float(100 * (diff[:, :, 9] / rated[:, :, 0]).max())}

    # (b2) batched, other seeds: is the stored set one more draw of the same distribution?
    sets = [sample_quantiles(model, tokenizer, hist, zero, windows["origin"], device, seed=k)
            for k in range(1, CHECK_SETS + 1)]
    allsets = np.stack([stored, *sets])  # (K + 1, n, 168, 19)
    total = allsets.sum(axis=0)
    dist = np.abs(allsets - (total - allsets) / CHECK_SETS).mean(axis=(2, 3))  # (K + 1, n)
    rank = (dist < dist[0]).sum(axis=0) + 1  # 1 = closest to the others' mean
    pair = np.abs(np.stack(sets)[:, :, :, 9] - stored[None, :, :, 9]) / rated[None, :, :, 0]
    among = np.abs(np.stack(sets)[1:, :, :, 9] - np.stack(sets)[:-1, :, :, 9]) / rated[None, :, :, 0]
    n_sets = CHECK_SETS + 1
    distribution = {
        "what": (f"{CHECK_SETS} sets of {N_SAMPLES} samples per window from the batched sampler ({SAMPLE_BATCH} "
                 "windows per batch, seeds 1..19); for each of the 20 sets (stored + 19) the mean absolute "
                 "difference of its 19 quantiles from the mean of the other 19 sets; the rank of the stored "
                 "set's difference among the 20 (1 = closest) is uniform on 1..20 if the stored samples come "
                 "from the same distribution"),
        "n_windows": len(windows), "mean_rank": float(rank.mean()), "expected_mean_rank": (n_sets + 1) / 2,
        "standard_error_of_mean_rank": float(math.sqrt((n_sets ** 2 - 1) / 12 / len(windows))),
        "ranks": rank.tolist(), "windows_where_stored_is_farthest": int((rank == n_sets).sum()),
        "mean_abs_diff_of_medians_pct_rated": {"stored_vs_batched": float(100 * pair.mean()),
                                               "batched_vs_batched": float(100 * among.mean())}}

    # (c) speed
    speed_windows = index[(index["farm"] == "hill_of_towie") & (index["split"] == "test")].sort_values(
        ["turbine", "origin"]).head(max(SPEED_BATCHES)).reset_index(drop=True)
    speed_hist = published_history(speed_windows, "hill_of_towie")
    speed_zero = np.zeros((len(speed_windows), L, len(FORECAST)), dtype=np.float32)
    sample_quantiles(model, tokenizer, speed_hist[:2], speed_zero[:2], speed_windows["origin"][:2], device, batch=2)
    speed = {}
    for b in SPEED_BATCHES:
        t0 = time.time()
        sample_quantiles(model, tokenizer, speed_hist, speed_zero, speed_windows["origin"], device, batch=b)
        speed[str(b)] = round((time.time() - t0) / len(speed_windows), 3)
    mean, std = scaling(speed_hist[:2])
    x = torch.from_numpy(np.clip(normalise(speed_hist[:2], mean, std), -wb.CLIP, wb.CLIP))
    st = torch.from_numpy(stamps(speed_windows["origin"][:2]))
    t0 = time.time()
    for i in range(2):
        auto_regressive_inference(tokenizer, model.base, x[i:i + 1].to(device), st[i:i + 1, :C].to(device),
                                  st[i:i + 1, C:].to(device), 512, H, clip=wb.CLIP, T=1.0, top_k=0, top_p=1.0,
                                  sample_count=N_SAMPLES)
    published_seconds = round((time.time() - t0) / 2, 2)
    body = {"device": device, "torch": torch.__version__, "logits_cached_vs_published": logits,
            "same_stream": exact, "distribution": distribution,
            "seconds_per_window_by_windows_per_batch": speed, "published_sampler_seconds_per_window": published_seconds,
            "windows": windows[predictions.KEYS].astype(str).to_dict("list"),
            "wall_time_seconds": round(time.time() - started)}
    study.write_json(SAMPLER_REPORT, {**study.provenance(
        "scripts/study_design_b.py", [study.WINDOWS_PATH, *(published.table_path(f) for f in study.FARMS),
                                      predictions.path("published_windfm", "test"), *sorted(PUBLISHED_MODEL.glob("*")),
                                      *sorted(PUBLISHED_TOKENIZER.glob("*"))], []), **body})
    print(f"saved {SAMPLER_REPORT.relative_to(PROJECT_ROOT)}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--device", default="mps")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check_sampler", action="store_true")
    mode.add_argument("--train", action="store_true")
    mode.add_argument("--validate", action="store_true")
    mode.add_argument("--app", action="store_true")
    mode.add_argument("--freeze", action="store_true")
    mode.add_argument("--predict", choices=list(study.ISSUED_SPLITS))
    args = p.parse_args()
    if args.check_sampler:
        check_sampler(args.device)
    elif args.train:
        train_mode(args.device)
    elif args.validate:
        validate_mode(args.device)
    elif args.app:
        app_mode(args.device)
    elif args.freeze:
        freeze()
    else:
        predict_split(args.predict, args.device)


if __name__ == "__main__":
    main()
