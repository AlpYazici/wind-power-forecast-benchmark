#!/usr/bin/env python3
"""
Trace the numbers that README.md and docs/benchmark.md quote for the new
farms (Kelmarsh, Penmanshiel, La Haute Borne) and for the pooled evaluation
to the stored result files under outputs/benchmark/, and those of
docs/study.md to the forecasting study's files under outputs/study/.

The checked parts of the files lie between the lines
<!-- check_doc_numbers: start --> and <!-- check_doc_numbers: end -->.
Every number in them must be
  - in a table line that is rebuilt here from the stored JSON (table_lines),
  - in a passage of claims(), rendered here from the stored JSON, or
  - a setting or fixed fact matched by SETTINGS (years, horizons, block
    lengths, sample counts, calibration references of a band), which are
    inputs of the evaluation, not results.
Numbers in inline code and link targets are not checked. Every claim must
appear in its file.

docs/supplementary.md is checked differently: its results section, written
by scripts/supplementary_tables.py between its own markers, must equal the
tables that script renders from the post hoc server's records
(outputs/study/supplementary/server/). Its hand-written parts are not
checked.

The script prints what it cannot trace and exits with status 1.

Limits: the passages in claims() repeat the docs' wording, so rewording a
checked sentence means updating its passage here. Only numbers are traced;
words such as "beats", "ties" or "every horizon" are not checked, and
SETTINGS accepts protocol values by pattern, not from a stored file.

Usage (from the repository root):
    python scripts/check_doc_numbers.py
"""

import json
import re
import sys
from functools import cache
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import benchmark_issued_forecast as en  # noqa: E402
import benchmark_tables as et  # noqa: E402
import fit_power_curve as fpc  # noqa: E402
import benchmark_pooled as pe  # noqa: E402
import study_tables as stt  # noqa: E402
from src.data import hot_loader  # noqa: E402
from src.data.turbine_db import get_turbine  # noqa: E402
from src.data.power_curve import generate_synthetic_power  # noqa: E402

FILES = ["README.md", "docs/benchmark.md", "docs/study.md"]
SUPPLEMENTARY = "docs/supplementary.md"  # checked by supplementary_problems(), not by claims
START, END = "<!-- check_doc_numbers: start -->", "<!-- check_doc_numbers: end -->"
NUMBER = re.compile(r"(?<![\w.\-])[+−]?\d+(?:[.,]\d+)*%?")
NOT_CHECKED = re.compile(r"`[^`\n]*`|\]\([^)\s]*\)")
HORIZONS = ["24", "48", "72", "168"]
NEW_FARMS = {"kelmarsh": "Kelmarsh", "penmanshiel": "Penmanshiel"}
FARMS = {"hill_of_towie": "Hill of Towie", **NEW_FARMS}


@cache
def j(path: str) -> dict:
    """A stored result file, by its path under outputs/benchmark/ (read once)."""
    return json.loads((PROJECT_ROOT / "outputs" / "benchmark" / path).read_text())


@cache
def _paper_numbers():
    """paper/make_numbers.py and its special keys: the paper's numbers, computed from the same records."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_numbers", PROJECT_ROOT / "paper" / "make_numbers.py")
    mn = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mn)
    return mn, {**mn.special(), **mn.posthoc(), **mn.posthoc_checks(), **mn.supplementary(),
                **mn.supplementary2()}


def P(key: str) -> str:
    """The paper's number for *key* (paper/make_numbers.py), written as the docs write numbers:
    "+0.49" for "$+0.49$", "−0.07" for "$-0.07$", "9.08%" for "9.08\\%"."""
    mn, specials = _paper_numbers()
    return re.sub(r"-(?=\d)", "−", mn.resolve(key, specials).replace("$", "").replace("\\%", "%"))


def measured(farm: str, seed: int = 0) -> dict:
    """benchmark_measured_history.py results by horizon."""
    return j(pe.FILES[seed][farm]["measured"].removeprefix("outputs/benchmark/"))["results"][farm]


def app(farm: str, seed: int = 0) -> dict:
    """The farm's benchmark_weather_history.py result file for sampling seed *seed*."""
    return j(pe.FILES[seed][farm]["app"].removeprefix("outputs/benchmark/"))


def nwp(farm: str, seed: int = 0) -> dict:
    """The farm's benchmark_issued_forecast.py result file for sampling seed *seed*."""
    return j(pe.FILES[seed][farm]["nwp"].removeprefix("outputs/benchmark/"))


def pooled() -> dict:
    """The benchmark_pooled.py result file."""
    return j("pooled/results_pooled.json")


# Formatting as in the docs (typographic minus for negative numbers)
def s(x: float, digits: int = 3) -> str:
    """Signed: +0.123 / −0.123."""
    return et.signed(x, digits)


def f(x: float, digits: int = 3) -> str:
    """Unsigned unless negative: 0.123 / −0.123."""
    return f"{x:.{digits}f}".replace("-", "−")


def cell(skill: dict) -> str:
    """A skill table cell: "+0.123 [+0.050, +0.190]"."""
    return et.skill_cell(skill)


def ci(skill: dict, digits: int = 3) -> str:
    """The 95% interval of a skill entry: "[+0.050, +0.190]"."""
    lo, hi = skill["ci95"]
    return f"[{s(lo, digits)}, {s(hi, digits)}]"


def km_between(a, b) -> float:
    """Great-circle distance in km between two (lat, lon) points in degrees."""
    (lat1, lon1), (lat2, lon2) = np.radians(a), np.radians(b)
    h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return float(2 * 6371.0 * np.arcsin(np.sqrt(h)))


def span(values, fmt) -> str:
    """'a–b' of the smallest and largest value, both formatted with *fmt*."""
    return f"{fmt(min(values))}–{fmt(max(values))}"


# ---------------------------------------------------------------------------
# Table lines rebuilt from the stored JSON
# ---------------------------------------------------------------------------

APP_METHODS = {  # key in benchmark_weather_history.py results -> row name in docs/benchmark.md
    "windfm_measured": "WindFM, measured history",
    "windfm_app_clip": "**WindFM, weather history (clipped)**",
    "windfm_app_n30": "WindFM, weather history (cut-in/cut-out), first 30 samples (optimistic)",
    "persistence": "persistence",
    "climatology": "climatology (2023 mean)",
    "climatology_median": "climatology (2023 median)",
    "blend": "blend",
    "archive_wind_curve": "archive wind → library curve (analysed weather, not a forecast)",
}
APP_REFERENCES = {"windfm_measured": "WindFM, measured history", "persistence": "persistence",
                  "climatology": "climatology", "climatology_median": "climatology (median)", "blend": "blend"}
ROBUSTNESS_REFERENCES = {"persistence": "persistence", "climatology": "climatology",
                         "climatology_median": "climatology (median)", "blend": "blend",
                         "climatological distribution": "climatological distribution"}


def app_lines(farm: str) -> list[str]:
    """Tables of 'Weather history on all windows'."""
    res, name, out = app(farm)["results"], NEW_FARMS[farm], []
    for metric in ("mae", "rmse"):
        for m, label in APP_METHODS.items():
            cells = [f"{f(res[h]['methods'][m][metric])} ({res[h]['methods'][m][metric + '_pct_rated']:.1f}%)"
                     for h in HORIZONS]
            if label.startswith("**"):
                cells = [f"**{c}**" for c in cells]
            out.append(f"| {name} | {label} | " + " | ".join(cells) + " |")
    for m in ("windfm_measured", "windfm_app_clip", "windfm_app_n30"):
        cells = [f"{et.pct(r['coverage_90'])} / {et.pct(r['coverage_50'])} ({r['pi_width_90']:.2f} MW)"
                 for r in (res[h]["methods"][m] for h in HORIZONS)]
        out.append(f"| {name} | {APP_METHODS[m].strip('*')} | " + " | ".join(cells) + " |")
    for ref, by_metric in res["24"]["skill"]["windfm_app_clip"].items():
        for metric in by_metric:
            label = "climatological distribution" if (ref, metric) == ("climatology", "crps") else APP_REFERENCES[ref]
            cells = [f"{cell(x)} {x['verdict']}"
                     for x in (res[h]["skill"]["windfm_app_clip"][ref][metric] for h in HORIZONS)]
            out.append(f"| {name} | {APP_METHODS['windfm_app_clip'].strip('*')} vs {label} | {metric.upper()} | "
                       + " | ".join(cells) + " |")
    return out


def robustness_lines(farm: str) -> list[str]:
    """Rows of the seed and block-length table of the new farms."""
    out = []
    for ref, label in ROBUSTNESS_REFERENCES.items():
        for h, by_metric in j(f"{farm}_2024/skill_robustness.json")["skill"][f"windfm_measured vs {ref}"].items():
            for metric, e in by_metric.items():
                seeds = " | ".join(f"{s(x['skill'])} {x['verdict_14d']}" for x in e["per_seed"])
                p = e["pooled_over_seeds"]
                blocks = " | ".join(f"{ci(p[d])} {p[d]['verdict']}" for d in ("14d", "28d", "42d"))
                out.append(f"| {NEW_FARMS[farm]} | {label} | {metric.upper()} | {h} h | {seeds} "
                           f"| {s(p['skill'])} | {blocks} |")
    return out


def wind_lines(farm: str) -> list[str]:
    """Rows of 'Forecast and archive wind against the nacelle wind'."""
    out = []
    for day, w in nwp(farm)["wind_vs_nacelle"].items():
        m = w["mean_ms"]
        diffs = " | ".join(f"{w[k]['mean_abs_diff_ms']:.2f} / {w[k]['correlation']:.2f}"
                           for k in ("forecast_vs_nacelle", "archive_vs_nacelle"))
        out.append(f"| {NEW_FARMS[farm]} | {day} | {m['nacelle']:.2f} | {m['forecast']:.2f} | {m['archive']:.2f} "
                   f"| {diffs} |")
    return out


CURVE_SPEEDS = [4.0, 6.0, 8.0, 10.0, 12.0, 14.0]


def curve_lines() -> list[str]:
    """Rows of the power-curve table: the library curve and the curve fitted on the reference year."""
    out = ["| Wind speed | " + " | ".join(f"{v:g} m/s" for v in CURVE_SPEEDS) + " |"]
    for farm, kind in (("kelmarsh", "published"), ("penmanshiel", "generic")):
        d = nwp(farm)
        model = d["turbine_model"].split()[-1]
        library = generate_synthetic_power(np.array(CURVE_SPEEDS), d["turbine_model"])
        curve = fpc.interp_curve(*fpc.app_curve(d["power_curves"]["empirical"]["bins"]),
                                 d["power_curves"]["library"]["cut_out_ms"])
        empirical = curve(np.array(CURVE_SPEEDS)) / 1000.0
        year = d["power_curves"]["empirical"]["period"][0][:4]
        for label, values in ((f"{model}, library ({kind})", library),
                              (f"{model}, {NEW_FARMS[farm]} {year} SCADA", empirical)):
            out.append(f"| {label} | " + " | ".join(f"{v:.3f}" for v in values) + " |")
    return out


def readme_farm_lines() -> list[str]:
    """Rows of README.md's table of the three farms."""
    out = []
    for farm, name in FARMS.items():
        r = measured(farm)
        n, year = r["24"]["n_windows"], pooled()["farms"][farm]["test_year"]
        cells = [" / ".join(f"{f(r[h]['mae'])} ({r[h]['mae_pct_rated']:.1f}%)" for h in ("24", "168"))]
        for ref in ("persistence", "climatology", "blend"):
            cells.append(" / ".join(f"{s(r[h]['skill'][ref]['mae']['skill'])} {r[h]['skill'][ref]['mae']['verdict']}"
                                    for h in ("24", "168")))
        cells.append(span([r[h]["coverage_90"] for h in HORIZONS], lambda x: et.pct(x)[:-1]) + "%")
        out.append(f"| {name} {year} ({n}) | " + " | ".join(cells) + " |")
    return out


def readme_forecast_lines() -> list[str]:
    """Rows of README.md's table against the issued forecast."""
    out = []
    for farm, name in NEW_FARMS.items():
        res = nwp(farm)["results"]
        cells = [" / ".join(f"{f(res[h]['methods'][m]['mae'])} ({res[h]['methods'][m]['mae_pct_rated']:.1f}%)"
                            for h in ("24", "168")) for m in ("nwp_library", "nwp_empirical", "windfm")]
        cells.append(" / ".join(f"{s(x['skill'])} {x['verdict']}"
                                for x in (res[h]["skill"]["windfm"]["nwp_library"]["mae"] for h in ("24", "168"))))
        out.append(f"| {name} ({res['24']['n_windows']}) | " + " | ".join(cells) + " |")
    return out


def table_lines() -> set[str]:
    """Every table row, rebuilt from the stored results, that holds a number."""
    lines = []
    for farm in FARMS:
        r = measured(farm)
        lines += "\n".join(et.tables(r, j(pe.FILES[0][farm]["measured"].removeprefix("outputs/benchmark/"))
                                     ["protocol"][farm]["rated_mw"])).splitlines()
    for farm in NEW_FARMS:
        lines += "\n".join(en.markdown_tables(nwp(farm)["results"])).splitlines()
        lines += app_lines(farm) + robustness_lines(farm) + wind_lines(farm)
    lines += "\n".join([*pe.markdown_tables(pooled()), pe.readme_table(pooled())]).splitlines()
    lines += curve_lines() + readme_farm_lines() + readme_forecast_lines()
    lines += "\n".join(stt.tables()).splitlines()
    return {line for line in lines if line.startswith("|") and NUMBER.search(line)}


# ---------------------------------------------------------------------------
# Settings and fixed facts (inputs, not results)
# ---------------------------------------------------------------------------

SETTINGS = [
    r"\b(?:19|20)\d\d\b",                                        # years
    r"\b(?:24|48|72|168)(?=(?:,? (?:to|and|or)\b| ?/| ?h\b|–|,))",  # forecast horizons
    r"\bup to 7 days\b|\blead days up to 7\b|\b7-day\b",
    r"\b(?:14|28|42)-(?:day\b|,| and)|\b(?:14|28|42) days\b",   # bootstrap block lengths
    r"\b2,000 (?:bootstrap )?resamples\b",
    r"\b(?:30|50)[- ]samples?\b|\b30 sampled\b",                 # samples drawn per window
    r"\b20 samples\b|\btemperature 0\.[69]\b|\btop-p 0\.9\b",        # the WindFM paper's point-forecast settings
    r"\btemperature 1\b|\btop-p 1\b|\bseeds 0 and 1\b|\b[Ss]eeds? [01]\b|\bseed-1\b",
    r"\b95% (?:CI|block-bootstrap|interval|intervals)\b|\b95%(?=,)",
    r"\b5–95%|\b25–75%|\b5th–95th|\b25th–75th|\b5th to 95th\b|\b90% band\b",  # band names
    r"\b(?:about )?84%|\b(?:about )?86\.5%|\babout 48%|\b48\.0%|\b4[78]% with (?:30|50)\b|0\.9 × 29/31|0\.9 × 49/51",
    r"\b1 − (?:error|mean error)\b|\b1/N²",                      # skill and CRPS formulas
    r"\(h / 80\)\^α|\bln 8\b|\b1/7\b",                           # hub-height formula
    r"\b(?:10|80) m\b(?!/)|\b9 km\b|\b(?:00|06|12|18) UTC\b|\bHTTP 429\b",
    r"\bday [137]\b|\bhours 1–24\b|\bhours 1\.\.h\b|\b240 h\b|\b720 h\b|\b168 hours\b",
    r"\b10⁻[⁰¹²³⁴⁵⁶⁷⁸⁹]+",
    r"\b(?:near|touches|above|below|to) 0\b",                    # skill or power of zero
]


# ---------------------------------------------------------------------------
# Quoted passages, rendered from the stored JSON
# ---------------------------------------------------------------------------

def claims() -> list[tuple[str, str]]:
    """(file, passage) pairs; each passage must appear in the file as written."""
    D, R = "docs/benchmark.md", "README.md"
    H, K, P = measured("hill_of_towie"), measured("kelmarsh"), measured("penmanshiel")
    M = {"hill_of_towie": H, "kelmarsh": K, "penmanshiel": P}
    KN, PN = nwp("kelmarsh")["results"], nwp("penmanshiel")["results"]
    KA, PA = app("kelmarsh")["results"], app("penmanshiel")["results"]
    KR, PR = j("kelmarsh_2024/skill_robustness.json"), j("penmanshiel_2024/skill_robustness.json")
    HR = j("seed_check/skill_robustness.json")
    KAR = j("kelmarsh_2024/weather_history/skill_robustness.json")
    PAR = j("penmanshiel_2024/weather_history/skill_robustness.json")
    POOL = pooled()
    PO = POOL["seeds"]["0"]
    cov = j("farm_data/coverage.json")["farms"]
    probe = j("farm_data/open_meteo_forecast_archive.json")
    words = ["no", "one", "two", "three", "four", "five", "six"]
    out = []

    def add(file, *passages):
        out.extend((file, p) for p in passages)

    def one_value(values):
        """The value that all *values* share."""
        (value,) = set(values)
        return value

    # Readers of the stored results
    def sk(r, h, ref, metric="mae"):
        return r[h]["skill"][ref][metric]

    def nsk(n, h, ref="nwp_library", metric="mae", model="windfm"):
        return n[h]["skill"][model][ref][metric]

    def app_vs_measured(r, h):
        return r[h]["skill"]["windfm_app_clip"]["windfm_measured"]["mae"]

    def mae(n, h, m):
        return n[h]["methods"][m]["mae"]

    def mae_pct(n, h, m):
        return f"{n[h]['methods'][m]['mae_pct_rated']:.1f}%"

    def robust(r, ref, h, metric="mae"):
        return r["skill"][f"windfm_measured vs {ref}"][h][metric]

    def ps(table, ref, metric, h, w):
        return PO[table]["skill"][ref][metric][h][w]

    def farms_of(ref, metric, h, verdict):
        return PO["all_windows"]["skill"][ref][metric][h]["farms"][verdict]

    def protocol(farm):
        return j(pe.FILES[0][farm]["measured"].removeprefix("outputs/benchmark/"))["protocol"][farm]

    def minutes(seed, farm, kind="measured"):
        return j(pe.FILES[seed][farm][kind].removeprefix("outputs/benchmark/"))["wall_time_seconds"] / 60

    def seed_moves(r, metric="mae", prefix="windfm_measured"):
        return max(e["seed_max"] - e["seed_min"] for label, by_h in r["skill"].items() if label.startswith(prefix)
                   for by_m in by_h.values() for m, e in by_m.items() if m == metric)

    def flips(r):
        return sum(len({x["verdict_14d"] for x in e["per_seed"]}) > 1 for label, by_h in r["skill"].items()
                   if label.startswith("windfm_measured") for by_m in by_h.values() for e in by_m.values())

    def mae_moves(r, label):
        return max(abs(v["mae_per_seed"][1] - v["mae_per_seed"][0]) for v in r["errors_mw"][label].values())

    def mean_power_change(farm):
        mean = {y: np.mean([t["mean_power_mw"] for t in cov[farm][y]["turbines"].values()])
                for y in ("reference", "test")}
        return f"{100 * (mean['test'] / mean['reference'] - 1):+.0f}%".replace("-", "−")

    def env(farm, package):
        prov = j(f"{'baselines_hot2020' if farm == 'hill_of_towie' else farm + '_2024'}/provenance.json")
        return re.search(rf"{package} (\S+)", prov["environment"]).group(1)

    def sample_mean_rmse(r):
        """WindFM's RMSE with the sample mean as point forecast, then the blend's, by horizon."""
        return [f(r[h][k] if k == "rmse_sample_mean" else r[h]["baselines"]["blend"]["rmse"])
                for k in ("rmse_sample_mean", "blend") for h in HORIZONS]

    def cov90(r, key=None):
        return [(r[h] if key is None else r[h]["methods"][key])["coverage_90"] for h in HORIZONS]

    # Formats
    def pct_range(values, digits=0):
        return span(values, lambda x: f"{100 * x:.{digits}f}") + "%"

    def neg_pcts(values):
        return f"{-100 * max(values):.0f}% to {-100 * min(values):.0f}%"

    def day_month(iso):
        d = np.datetime64(iso[:10]).astype(object)
        return f"{d.day} {d.strftime('%B')}"

    def jma_lead_days(site):
        days = {int(k.rsplit("day", 1)[1]) for x in probe["spot_checks"]
                if x["site"] == site and x["model"] == "jma_gsm" and x["endpoint"] == "previous_runs"
                for k, v in x["non_null"].items() if k.startswith("wind_speed_10m_previous") and v}
        return f"{min(days)}–{max(days)}"

    def days(ref, w, metric="mae", verdict="beats"):
        """Horizons in days at which WindFM's pooled *metric* skill against *ref* has *verdict*."""
        return [int(h) // 24 for h in HORIZONS if ps("all_windows", ref, metric, h, w)["verdict"] == verdict]

    n = {x: M[x]["24"]["n_windows"] for x in M}
    nf = {"kelmarsh": KN["24"]["n_windows"], "penmanshiel": PN["24"]["n_windows"]}
    rated = {x: protocol(x)["rated_mw"] for x in FARMS}
    blocks = {x: protocol(x)["bootstrap"]["n_blocks"] for x in FARMS}
    forecast = {x: nwp(x)["forecast"] for x in NEW_FARMS}
    lead = forecast["kelmarsh"]["lead_hours_at_first_forecast_hour"]
    leads = [w["lead_hours"] for x in NEW_FARMS for w in forecast[x]["windows"]]
    assert {lo for lo, _ in leads} == {lead["min"]} == {lead["max"]}
    last_lead = max(hi for _, hi in leads)
    rule = forecast["kelmarsh"]["rule"]
    delay = int(re.search(r"at least (\d+) h", rule).group(1))
    step = int(re.search(r"every (\d+) h", rule).group(1))
    origin_hour, run_hour, days_before = one_value(
        (np.datetime64(w["origin"][:19]).astype(object).hour, np.datetime64(w["run"][:19]).astype(object).hour,
         int((np.datetime64(w["origin"][:10]) - np.datetime64(w["run"][:10])).astype(int)))
        for x in NEW_FARMS for w in forecast[x]["windows"])
    assert days_before == 1
    without = {x: forecast[x]["windows_without_forecast"] for x in NEW_FARMS}
    first_run = min(x["run"] for x in probe["single_runs_availability"]
                    if x["model"] == "ecmwf_ifs" and "error" not in x)
    old_runs = {}  # ECMWF IFS runs of 2017 and 2020 by site; every one must be unavailable
    for x in j("farm_data/open_meteo_single_runs_2017_2020.json")["single_runs_availability"]:
        assert x["model"] == "ecmwf_ifs" and "error" in x
        old_runs.setdefault(x["site"], []).append(x)
    crps_verdicts = [nsk(x, h, c, "crps")["verdict"] for x in (KN, PN) for c in pe.NWP for h in HORIZONS]
    hot_vs_persistence = robust(HR, "persistence", "24")["pooled_over_seeds"]
    kelmarsh_blend = robust(KR, "blend", "24")["pooled_over_seeds"]
    pooled_24 = ps("all_windows", "persistence", "mae", "24", "farm_average")
    hot_share = f"{100 * n['hill_of_towie'] / PO['n_windows']['total']:.0f}%"

    # docs/benchmark.md, summary at the top
    add(D,
        f"(Kelmarsh {n['kelmarsh']} windows, Penmanshiel {n['penmanshiel']} windows, 2024)",
        f"({pct_range(cov90(K) + cov90(P))}\ncoverage)",
        f"(Kelmarsh {nf['kelmarsh']} and Penmanshiel {nf['penmanshiel']} windows",
        f"day-ahead MAE of {mae_pct(KN, '24', 'nwp_library')} to {mae_pct(PN, '24', 'nwp_library')} of the rating, "
        f"against {mae_pct(KN, '24', 'windfm')} and {mae_pct(PN, '24', 'windfm')} for WindFM",
        f"(24 h MAE skill {s(nsk(KN, '24')['skill'], 2)} and {s(nsk(PN, '24')['skill'], 2)})",
        f"On CRPS it ties in {crps_verdicts.count('tie')} of the {len(crps_verdicts)} comparisons",
        f"and loses in {crps_verdicts.count('loses')}.",
        f"({PO['n_windows']['total']} windows, {hot_share} of them Hill of Towie's)",
        "(24 h skill {}, 95% CI {} to {})".format(s(pooled_24["skill"]), *(s(x) for x in pooled_24["ci95"])),
        f"by about {100 * hot_vs_persistence['skill']:.0f}% relative to persistence (95% CI "
        f"{span(hot_vs_persistence['14d']['ci95'], lambda x: f'{100 * x:.0f}')}% over two",
        )

    # Two more farms: result
    add(D,
        f"Kelmarsh (England, {K['24']['n_turbines']} Senvion MM92)",
        f"is {cell(sk(H, '24', 'persistence'))} at Hill of Towie,\n{cell(sk(K, '24', 'persistence'))} at Kelmarsh "
        f"and {cell(sk(P, '24', 'persistence'))} at",
        f"persistence only at 72 h ({cell(sk(P, '72', 'persistence'))})",
        "(both seeds pooled: {} {})".format(
            s(robust(PR, "persistence", "72")["pooled_over_seeds"]["skill"]),
            ci(robust(PR, "persistence", "72")["pooled_over_seeds"]["14d"])),
        f"at 72 h the lower\n  bound is {s(sk(K, '72', 'climatology')['ci95'][0])}",
        f"every MAE comparison is a tie ({cell(sk(P, '24', 'climatology'))} at 24 h",
        f"({cell(sk(K, '24', 'blend'))}; both seeds pooled {s(kelmarsh_blend['skill'])} {ci(kelmarsh_blend['14d'])})",
        "point estimates ({} to {})".format(
            *(s(fn(sk(P, h, "blend")["skill"] for h in HORIZONS)) for fn in (max, min))),
        "by {} ({} at Hill of Towie)".format(neg_pcts([sk(P, h, "blend", "rmse")["skill"] for h in HORIZONS]),
                                             neg_pcts([sk(H, h, "blend", "rmse")["skill"] for h in HORIZONS])),
        f"**loses at 168 h** ({cell(sk(P, '168', 'climatology', 'crps'))})",
        f"holds {pct_range(cov90(K), 1)} of the measured hours at Kelmarsh and {pct_range(cov90(P), 1)} at",
        f"Towie: {pct_range(cov90(H), 1)})",
        "The 25–75% band holds {} and {},".format(
            *(pct_range([r[h]["coverage_50"] for h in HORIZONS], 1) for r in (K, P))),
        f"WindFM's 24 h MAE is {K['24']['mae_pct_rated']:.1f}% of the rating at Kelmarsh and\n"
        f"{P['24']['mae_pct_rated']:.1f}% at Penmanshiel ({H['24']['mae_pct_rated']:.1f}% at Hill of Towie)",
        "(persistence: {:.1f}%, {:.1f}% and {:.1f}%)".format(
            *(r["24"]["baselines"]["persistence"]["mae_pct_rated"] for r in (K, P, H))),
        f"MAE skills by up to {seed_moves(KR):.3f} at\n  Kelmarsh and {seed_moves(PR):.3f} at Penmanshiel "
        f"({seed_moves(HR):.3f} at Hill of Towie)",
        f"It turned {words[flips(KR) + flips(PR)]}",
        "(skill {}, 95% CI {} to {})".format(*(s(x, 2) for x in (sk(K, "24", "persistence")["skill"],
                                                                *sk(K, "24", "persistence")["ci95"]))),
        "Penmanshiel ({}, CI {} to {})".format(*(s(x, 2) for x in (sk(P, "24", "persistence")["skill"],
                                                                  *sk(P, "24", "persistence")["ci95"]))),
        f"Towie ({100 * sk(H, '24', 'persistence')['skill']:.0f}% lower)",
        )

    # What differs from the Hill of Towie run
    per_turbine = {x: [t["windows"] for t in cov[x]["test_windows"]["per_turbine"].values()] for x in FARMS}
    offsets = [list(protocol(x)["turbine_offsets_hours"].values())[1] for x in FARMS]
    add(D,
        f"| Turbines | {H['24']['n_turbines']} Siemens SWT-2.3-VS-82, {rated['hill_of_towie']:g} MW "
        f"| {K['24']['n_turbines']} Senvion MM92, {rated['kelmarsh']:g} MW | {P['24']['n_turbines']} Senvion MM82",
        f"data), {rated['penmanshiel']:g} MW |",
        "| Windows (grid origins) | " + " | ".join(f"{n[x]} ({protocol(x)['n_grid_origins']})" for x in FARMS) + " |",
        "| Windows per turbine | " + " | ".join(span(per_turbine[x], str) for x in FARMS) + " |",
        "| Origins of neighbouring turbines | about {} h apart | {} h apart | {} h apart |".format(*offsets),
        "| 14-day blocks with a window | " + " | ".join(str(blocks[x]) for x in FARMS) + " |",
        "| Mean power, test year vs reference year | " + " | ".join(mean_power_change(x) for x in FARMS) + " |",
        "| Run time, seed 0 | " + " | ".join(f"{minutes(0, x):.1f} min" for x in FARMS) + " |",
        f"| Pressure | standard atmosphere at {hot_loader.AVG_ELEVATION:g} m |",
        f"| Environment, seed 0 | torch {env('hill_of_towie', 'torch')}, pandas {env('hill_of_towie', 'pandas')} "
        f"| torch {env('kelmarsh', 'torch')}, pandas {env('kelmarsh', 'pandas')} |",
        )
    widths = {x: np.array([sk(M[x], h, ref, m)["ci95"][1] - sk(M[x], h, ref, m)["ci95"][0]
                           for h in HORIZONS for ref, by_m in M[x][h]["skill"].items() for m in by_m]) for x in M}
    add(D, "is {:.1f} at Kelmarsh and {:.1f} at\nPenmanshiel".format(
        *(np.median(widths[x] / widths["hill_of_towie"]) for x in NEW_FARMS)))

    # Per-farm headings, seeds, La Haute Borne, caveats
    lhb = cov["la_haute_borne"]
    lhb_test = lhb["test"]["turbines"].values()
    blend_lower = [robust(KR, "blend", "24")["pooled_over_seeds"][d]["ci95"][0] for d in ("14d", "28d", "42d")]
    add(D,
        f"### Kelmarsh 2024 ({n['kelmarsh']} windows, {K['24']['n_turbines']} turbines)",
        f"### Penmanshiel 2024 ({n['penmanshiel']} windows, turbines T11–T15)",
        f"(largest difference {max(r['check_max_abs_diff_vs_stored_14d'] for r in (KR, PR)):g})",
        f"MAE skills moved by up to {seed_moves(KR):.3f} at Kelmarsh\n  and {seed_moves(PR):.3f} at "
        f"Penmanshiel, against {seed_moves(HR):.3f}",
        "WindFM's MAE moved by up to {:.3f} MW\n  and {:.3f} MW".format(
            *(mae_moves(r, "windfm_measured") for r in (KR, PR))),
        f"seed 1 gives\n  {s(robust(PR, 'persistence', '72')['per_seed'][1]['skill'])}, a tie",
        f"alone\n  ({s(robust(KR, 'blend', '24')['per_seed'][1]['skill'])})",
        f"lower bounds ({s(min(blend_lower))} to {s(max(blend_lower))})",
        "Those intervals rest on {}\n  blocks (Kelmarsh: {})".format(
            *(robust(r, "persistence", "24")["pooled_over_seeds"]["42d"]["n_blocks"] for r in (PR, KR))),
        "The four\nruns took {:.1f}, {:.1f}, {:.1f} and {:.1f} min".format(
            *(minutes(seed, x) for seed in (0, 1) for x in NEW_FARMS)),
        "so {} of the hours of 2017".format(pct_range([1 - t["share_present"] for t in lhb_test])),
        "The longest run of consecutive hours is\n  {} h".format(span([t["longest_run_hours"] for t in lhb_test], str)),
        f"none of the {lhb['test_windows']['n_grid_origins']} grid\n  origins",
        f"**Small samples.** {n['kelmarsh']} and {n['penmanshiel']} windows in "
        f"{blocks['kelmarsh']} and {blocks['penmanshiel']} blocks",
        f"Hill of Towie's {n['hill_of_towie']} windows",
        "against climatology is {} with an interval from {} to {}".format(
            s(sk(P, "24", "climatology")["skill"]), *(s(x) for x in sk(P, "24", "climatology")["ci95"])),
        "RMSE would be {}, {}, {} and {} MW at Kelmarsh (blend: {}, {}, {}, {})".format(*sample_mean_rmse(K)),
        "and {}, {}, {} and {} MW at Penmanshiel\n  (blend: {}, {}, {}, {})".format(*sample_mean_rmse(P)),
        )

    # Issued forecast: result
    narrower = [PA[h]["methods"]["windfm_measured"]["pi_width_90"] - PA[h]["methods"]["windfm_app_clip"]["pi_width_90"]
                for h in HORIZONS]
    near_zero = [nwp(x, seed)["results"]["168"]["skill"][c]["blend"]["rmse"]["ci95"][0] for seed in (0, 1)
                 for x, c in (("kelmarsh", "nwp_library"), ("kelmarsh", "nwp_empirical"),
                              ("penmanshiel", "nwp_library"))]
    add(D,
        f"({nf['kelmarsh']} of {n['kelmarsh']} at Kelmarsh, {nf['penmanshiel']} of {n['penmanshiel']} at",
        f"had a day-ahead MAE of {f(mae(KN, '24', 'nwp_library'))} MW ({mae_pct(KN, '24', 'nwp_library')} of "
        f"the rating) at Kelmarsh and\n  {f(mae(PN, '24', 'nwp_library'))} MW "
        f"({mae_pct(PN, '24', 'nwp_library')}) at Penmanshiel",
        f"history had {f(mae(KN, '24', 'windfm'))} MW ({mae_pct(KN, '24', 'windfm')}) and "
        f"{f(mae(PN, '24', 'windfm'))} MW ({mae_pct(PN, '24', 'windfm')})",
        f"against the forecast is {cell(nsk(KN, '24'))} and {cell(nsk(PN, '24'))} at 24 h, and "
        f"{s(nsk(KN, '168')['skill'])} and {s(nsk(PN, '168')['skill'])} at 168 h",
        "MAE skill is {} to {} against persistence and {} to {}\n  against the blend".format(
            *(s(fn(nsk(x, h, ref, "mae", "nwp_library")["skill"] for x in (KN, PN) for h in HORIZONS), 2)
              for ref in ("persistence", "blend") for fn in (min, max))),
        f"lower bound lies within {max(abs(x) for x in near_zero):.3f} of\n  0",
        f"the same error ({f(mae(KN, '24', 'nwp_library'))} and {f(mae(KN, '24', 'nwp_empirical'))} MW at 24 h)",
        "only a generic curve: {:.2f} MW at 8 m/s, where Penmanshiel's 2023 SCADA\n  gives {:.2f} MW".format(
            *(float(line.split(" | ")[CURVE_SPEEDS.index(8.0) + 1]) for line in curve_lines()[3:5])),
        "lowers the forecast's MAE by {:.0f}% at 24 h\n  ({} to {} MW) and by {:.0f}% at 168 h".format(
            100 * (1 - mae(PN, "24", "nwp_empirical") / mae(PN, "24", "nwp_library")),
            f(mae(PN, "24", "nwp_library")), f(mae(PN, "24", "nwp_empirical")),
            100 * (1 - mae(PN, "168", "nwp_empirical") / mae(PN, "168", "nwp_library"))),
        f"its MAE is {neg_pcts([app_vs_measured(KA, h)['skill'] for h in HORIZONS])} higher",
        f"(24 h MAE skill {s(app_vs_measured(KA, '24')['skill'])}\n  {ci(app_vs_measured(KA, '24'))})",
        f"band holds {pct_range(cov90(KA, 'windfm_app_clip'))} of the\n  measured hours, like WindFM on measured "
        f"history ({pct_range(cov90(K))})",
        f"it holds {pct_range(cov90(PA, 'windfm_app_clip'))} (measured history: {pct_range(cov90(P))}), and "
        f"{pct_range(cov90(PA, 'windfm_app_n30'))} with the\n  cut-in/cut-out step and its first 30",
        f"it is {min(narrower):.1f} to {max(narrower):.1f} MW narrower",
        f"(Kelmarsh: {f(mae(KN, '24', 'archive_library'))}\n  against {f(mae(KN, '24', 'nwp_library'))} MW at 24 h)",
        "(Kelmarsh, day 1: archive {archive:.2f} m/s, forecast {forecast:.2f} m/s, nacelle\n  "
        "{nacelle:.2f} m/s)".format(**nwp("kelmarsh")["wind_vs_nacelle"]["1"]["mean_ms"]),
        f"forecast initialised {lead['min']} h before each window",
        f"day-ahead MAE of {mae_pct(KN, '24', 'nwp_library')} to {mae_pct(PN, '24', 'nwp_library')} of the\nrating, "
        f"against {mae_pct(KN, '24', 'windfm')} and {mae_pct(PN, '24', 'windfm')} for WindFM",
        f"on the same\n{nf['kelmarsh']} and {nf['penmanshiel']} windows",
        )

    # Issued forecast: setup
    cells = {x: forecast[x]["grid_cells_lat_lon_elevation"][0] for x in NEW_FARMS}
    hubs = nwp("kelmarsh")["hub_heights_m"]
    by_height = {h: [t for t, v in hubs.items() if v == h] for h in sorted(set(hubs.values()), reverse=True)}
    mm92, mm82 = (get_turbine(nwp(x)["turbine_model"]) for x in NEW_FARMS)
    curves = {x: nwp(x)["power_curves"]["empirical"] for x in NEW_FARMS}

    def turbine_list(ids):
        """KWF1, 2, 4 and 5."""
        rest = [t.removeprefix("KWF") for t in ids[1:]]
        return ", ".join([ids[0], *rest[:-1]]) + (f" and {rest[-1]}" if rest else "")

    add(D,
        f"with a pause of {en.REQUEST_PAUSE_SECONDS:g} s before",
        "{:.3f} N, {:.3f} W,\n{:.0f} m at Kelmarsh; {:.3f} N, {:.3f} W, {:.0f} m at Penmanshiel".format(
            *(v for x in NEW_FARMS for v in (cells[x][0], -cells[x][1], cells[x][2]))),
        f"initialised at least {delay} h before the origin",
        f"stepping back {step} h at a time.\nThe {delay} h are an assumed publication delay.",
        f"Every window starts at {origin_hour:02d} UTC\nand uses the {run_hour:02d} UTC run of the day before",
        f"Any delay from {delay} to {lead['min']} h gives",
        f"lead time is {lead['min']} h at the first forecast hour and {last_lead} h at the last\n"
        f"({lead['min']}–{lead['min'] + 23} h for the 24 h horizon)",
        f"left out, not filled: {len(without['kelmarsh'])} at Kelmarsh\nand {len(without['penmanshiel'])} at "
        f"Penmanshiel, all with origins on or before "
        f"{day_month(max(w['origin'] for x in NEW_FARMS for w in without[x]))} 2024, before\n"
        f"the first archived run ({day_month(first_run)}, 00 UTC)",
        "{} m for {}, {} m for {},\nand {:g} m at Penmanshiel".format(
            *(v for h, ids in by_height.items() for v in (f"{h:g}", turbine_list(ids))),
            one_value(nwp("penmanshiel")["hub_heights_m"].values())),
        f"(cut-in {mm82.cut_in_speed_ms:g} m/s, rated at\n  {mm82.rated_speed_ms:g} m/s, "
        f"cut-out {mm82.cut_out_speed_ms:g} m/s",
        f"nacelle wind of at least\n  {fpc.MIN_WS:g} m/s, {fpc.BIN_WIDTH:g} m/s bins with at least "
        f"{fpc.MIN_RECORDS} hours",
        f"held to cut-out ({nwp('kelmarsh')['power_curves']['library']['cut_out_ms']:g} m/s)",
        f"ends at {curves['kelmarsh']['period'][1][:10]} {curves['kelmarsh']['period'][1][11:16]}",
        "{:,} hours at Kelmarsh (bins up to\n  {:g} m/s) and {:,} at Penmanshiel (up to {:g} m/s)".format(
            *(v for x in NEW_FARMS
              for v in (curves[x]["n_hours_at_least_min_ws"], max(b["bin_centre"] for b in curves[x]["bins"])))),
        f"{mm92.hub_height_m:g} m for all six Kelmarsh turbines, {mm82.hub_height_m:g} m at\nPenmanshiel",
        "The four runs took {:.1f} to\n{:.1f} min".format(
            *(fn(minutes(seed, x, "app") for x in NEW_FARMS for seed in (0, 1)) for fn in (min, max))),
        f"### Kelmarsh: {nf['kelmarsh']} windows with an issued forecast",
        f"### Penmanshiel: {nf['penmanshiel']} windows with an issued forecast",
        f"(and as a share of the {rated['kelmarsh']:g} MW rating), then RMSE",
        f"Seed 0, {n['kelmarsh']} windows at Kelmarsh and {n['penmanshiel']} at Penmanshiel. MAE in MW (and as a\n"
        f"share of the {rated['kelmarsh']:g} MW rating)",
        )

    # Weather history on all windows, seeds, Hill of Towie and La Haute Borne, caveats
    def crps_list(r, key):
        return " / ".join(f(r[h]["methods"][key]["crps"]) for h in HORIZONS)

    seed_skill_moves = [abs(nsk(nwp(x)["results"], h, ref, met, m)["skill"]
                            - nsk(nwp(x, 1)["results"], h, ref, met, m)["skill"])
                        for x in NEW_FARMS for h in HORIZONS for m in ("windfm", "windfm_app_clip")
                        for ref in pe.NWP for met in ("mae", "rmse", "crps")]
    add(D,
        f"Kelmarsh, measured history {crps_list(KA, 'windfm_measured')}, weather history "
        f"{crps_list(KA, 'windfm_app_clip')}, "
        f"climatological\ndistribution {crps_list(KA, 'climatology')}; Penmanshiel, measured history "
        f"{crps_list(PA, 'windfm_measured')}, weather history {crps_list(PA, 'windfm_app_clip')},\n"
        f"climatological distribution "
        f"{crps_list(PA, 'climatology')}",
        f"moved its MAE by at most {max(mae_moves(r, 'app_clip') for r in (KAR, PAR)):.3f} MW",
        f"(upper bound {s(KAR['skill']['app_clip vs persistence']['72']['rmse']['per_seed'][1]['ci95_14d'][1])})",
        f"an upper bound of {s(PAR['skill']['app_clip vs blend']['72']['mae']['pooled_over_seeds']['14d']['ci95'][1])}",
        f"the skills moved by at most\n  {max(seed_skill_moves):.3f}",
        f"at 48 h at Kelmarsh, {cell(nsk(KN, '48', metric='crps'))} (tie) with seed 0\n  and "
        f"{cell(nsk(nwp('kelmarsh', 1)['results'], '48', metric='crps'))} (loss) with seed 1",
        "the ECMWF IFS runs of {} and {} 2020 at Hill of".format(
            ", ".join(day_month(x["run"]) for x in old_runs["hill_of_towie"][:-1]),
            day_month(old_runs["hill_of_towie"][-1]["run"])),
        f"in 2024 the first run it has is that of {day_month(first_run)}.",
        "the ECMWF IFS run of {}\n  2017 is not archived".format(
            one_value(day_month(x["run"]) for x in old_runs["la_haute_borne"])),
        f"wind at lead\n  days {jma_lead_days('hill_of_towie')} (Previous Runs API)",
        f"wind at lead days {jma_lead_days('la_haute_borne')}.",
        f"{nf['kelmarsh']} and {nf['penmanshiel']} windows, from\n  mid-March 2024 on. The intervals are wide "
        f"({s(nsk(KN, '24')['ci95'][0])} to\n  {s(nsk(KN, '24')['ci95'][1])} for",
        f"**Leads start at {lead['min']} h.** With the {delay} h delay",
        f"covers leads {lead['min']}–{lead['min'] + 23} h, not 0–23 h",
        f"and {mm92.hub_height_m:g} m for all Kelmarsh turbines, including the\n  two at {min(hubs.values()):g} m",
        "lies {:.1f} km from that centroid at\n  Kelmarsh and {:.1f} km at Penmanshiel".format(
            *(km_between(nwp(x)["site_lat_lon"], cells[x][:2]) for x in NEW_FARMS)),
        )

    # All farms pooled
    err = PO["all_windows"]["errors_pct_rated"]["mae"]
    nwp_err = PO["issued_forecast"]["errors_pct_rated"]["mae"]
    rmse_blend = {w: [ps("all_windows", "blend", "rmse", h, w)["skill"] for h in HORIZONS]
                  for w in ("by_window", "farm_average")}
    n_seed_changes = len(POOL["seed_check"]["changed"])
    joint_change = one_value(json.dumps(x["second"]) for x in POOL["joint_blocks_check"]["changed"])
    add(D,
        f"(skill {cell(ps('all_windows', 'persistence', 'mae', '24', 'by_window'))} at 24 h, "
        f"{cell(ps('all_windows', 'persistence', 'mae', '168', 'by_window'))} at 168 h)",
        f"but {hot_share} of those windows",
        f"({cell(ps('all_windows', 'persistence', 'mae', '24', 'farm_average'))} and "
        f"{cell(ps('all_windows', 'persistence', 'mae', '48', 'farm_average'))})",
        f"({cell(ps('all_windows', 'persistence', 'mae', '72', 'farm_average'))} and "
        f"{cell(ps('all_windows', 'persistence', 'mae', '168', 'farm_average'))})",
        f"beats persistence at {farms_of('persistence', 'mae', '24', 'beats')} of the "
        f"{len(FARMS) + len(pe.NOT_SCORED)} farms (Hill of\n  Towie) and ties at "
        f"{farms_of('persistence', 'mae', '24', 'ties')}.",
        f"as it does at {farms_of('climatology', 'mae', '24', 'beats')} of the {len(FARMS)} scored farms",
        f"narrow win ({cell(ps('all_windows', 'climatology', 'mae', '168', 'by_window'))}), with equal farm weights "
        f"a tie ({cell(ps('all_windows', 'climatology', 'mae', '168', 'farm_average'))})",
        f"both weightings ({s(ps('all_windows', 'climatology', 'rmse', '168', 'by_window')['skill'])} and "
        f"{s(ps('all_windows', 'climatology', 'rmse', '168', 'farm_average')['skill'])})",
        f"({cell(ps('all_windows', 'blend', 'mae', '24', 'by_window'))} at 24 h pooled by window)",
        f"its RMSE is {neg_pcts(rmse_blend['by_window'])} higher\n  pooled by window and "
        f"{neg_pcts(rmse_blend['farm_average'])} higher with equal farm weights",
        f"loses at all {farms_of('blend', 'rmse', '168', 'loses')} scored farms",
        f"at 168 h it ties ({s(ps('all_windows', 'climatology', 'crps', '168', 'by_window')['skill'])} and "
        f"{s(ps('all_windows', 'climatology', 'crps', '168', 'farm_average')['skill'])})",
        f"(Kelmarsh and Penmanshiel, the {PO['n_windows_with_issued_forecast']['total']} windows",
        f"day-ahead MAE is\n  {nwp_err['24']['windfm']['by_window']:.1f}% of the rating against "
        f"{nwp_err['24']['nwp_library']['by_window']:.1f}% for the forecast",
        f"curve and {nwp_err['24']['nwp_empirical']['by_window']:.1f}% through the curve",
        f"(MAE skill\n  {cell(ps('issued_forecast', 'nwp_library', 'mae', '24', 'by_window'))})",
        f"WindFM's pooled MAE is {err['24']['windfm']['by_window']:.1f}% of the rating at 24 h and\n  "
        f"{err['168']['windfm']['by_window']:.1f}% at 168 h by window, and {err['24']['windfm']['farm_average']:.1f}% "
        f"and {err['168']['windfm']['farm_average']:.1f}% with equal farm weights",
        f"(24 h: {err['24']['windfm_app_clip']['by_window']:.1f}% by\n  window and "
        f"{err['24']['windfm_app_clip']['farm_average']:.1f}% with equal farm weights)",
        "(skill {}, 95% CI {} to {})".format(*(s(x, 2) for x in (pooled_24["skill"], *pooled_24["ci95"]))),
        f"({rated['hill_of_towie']:g} MW at Hill of Towie, {rated['kelmarsh']:g} MW at\n  the other two)",
        f"so Hill of Towie's {n['hill_of_towie']} of {PO['n_windows']['total']} windows dominate",
        f"so Penmanshiel's {n['penmanshiel']} windows weigh\n  as much as Hill of Towie's {n['hill_of_towie']}",
        "each farm ({}, {} and {} blocks)".format(*(POOL["farms"][x]["n_blocks"] for x in FARMS)),
        f"Pooled over the {nf['kelmarsh']} and {nf['penmanshiel']} windows of Kelmarsh and",
        f"three farms, {words[n_seed_changes]}\n  verdicts change",
        "window becomes a tie ({} {})".format(s(json.loads(joint_change)["skill"]), ci(json.loads(joint_change))),
        f"Kelmarsh's and Penmanshiel's {n['kelmarsh']} and {n['penmanshiel']}\n  windows weigh as much as Hill of "
        f"Towie's {n['hill_of_towie']}",
        )

    # README.md
    assert all(app_vs_measured(KA, h)["verdict"] == "loses" for h in HORIZONS)
    add(R,
        f"Hill of\nTowie (Scotland, {H['24']['n_turbines']} turbines, 2020), Kelmarsh (England, "
        f"{K['24']['n_turbines']} turbines, 2024) and\nPenmanshiel (Scotland, {P['24']['n_turbines']} turbines, 2024)",
        "only {}\nand {} days ahead".format(*days("persistence", "farm_average")),
        "WindFM beat climatology on MAE up to {} days ahead".format(
            max(set(days("climatology", "by_window")) & set(days("climatology", "farm_average")))),
        "but lost to it on RMSE {} days ahead".format(one_value(
            set(days("climatology", "by_window", "rmse", "loses"))
            & set(days("climatology", "farm_average", "rmse", "loses")))),
        "at Kelmarsh at every horizon and at Penmanshiel {} days ahead".format(one_value(
            int(h) // 24 for h in HORIZONS if app_vs_measured(PA, h)["verdict"] == "loses")),
        f"on Kelmarsh ({K['24']['n_turbines']} Senvion MM92, {rated['kelmarsh']:g} MW)",
        f"With {n['kelmarsh']} and {n['penmanshiel']} windows the intervals",
        f"runs from {day_month(first_run)} on, so Kelmarsh ({nf['kelmarsh']} windows) and\n"
        f"Penmanshiel ({nf['penmanshiel']})",
        f"the run initialised {lead['min']} h before each window's origin (leads {lead['min']}–{last_lead} h)",
        f"(share of the {rated['kelmarsh']:g} MW rating) on",
        f"it ties in {crps_verdicts.count('tie')} of {len(crps_verdicts)} comparisons and loses in "
        f"{crps_verdicts.count('loses')}.",
        "lowered the forecast's day-ahead MAE by {:.0f}%.".format(
            100 * (1 - mae(PN, "24", "nwp_empirical") / mae(PN, "24", "nwp_library"))),
        f"of the three farms ({PO['n_windows']['total']} windows)",
        f"where Hill of Towie's\n{n['hill_of_towie']} windows dominate",
        "(24 h: {}, 95% CI\n  {} to {})".format(s(pooled_24["skill"]), *(s(x) for x in pooled_24["ci95"])),
        f"day-ahead MAE is {err['24']['windfm']['by_window']:.1f}% of the rating by\n  window and "
        f"{err['24']['windfm']['farm_average']:.1f}% as a farm average, against "
        f"{err['24']['persistence']['by_window']:.1f}% and {err['24']['persistence']['farm_average']:.1f}% for\n  "
        f"persistence and {err['24']['blend']['by_window']:.1f}% and {err['24']['blend']['farm_average']:.1f}% "
        "for the blend",
        )
    return out + study_claims()


def study_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of docs/study.md, rendered from outputs/study/."""
    S = "docs/study.md"
    scores, a = stt.load("scores_validation.json"), stt.load("design_a.json")
    e, sk = scores["errors_pct_rated"], scores["skill"]
    chosen = a["choice"]["chosen"]
    cal = scores["calibration"][chosen]["farm_average"]["1"]
    width = a["band_width_5_95_pct_rated_by_lead_day"][chosen]
    hot = a["curtailment_hill_of_towie_2023"]
    others = [hot[chosen][q] for q in ("Q2", "Q3", "Q4")]
    clip = a["validation"][chosen]
    weather = stt.load("weather.json")["farms"]
    hub = [v["wind_speed_hub"] for f in weather.values()
           for split, v in f["issued_minus_analysis"].items() if split in ("test", "confirmation")]

    def err(m, h="24", metric="mae"):
        return f"{e[metric][h][m]['farm_average']:.1f}%"

    def skill(pair, h="24", farm="farm_average", metric="mae"):
        return sk[pair][metric][h][farm]

    def with_ci(c):
        return f"{et.signed(c['skill'])} ({et.signed(c['ci95'][0])} to {et.signed(c['ci95'][1])})"

    def tie(c):
        return f"{et.signed(c['skill'])}, {et.signed(c['ci95'][0])} to {et.signed(c['ci95'][1])}"

    vs_curve, vs_history = f"{chosen} vs nwp_fitted", f"{chosen} vs A_no_history"
    return [(S, p) for p in (
        f"{err(chosen)} of rated power (farm average), against {err('nwp_fitted')} for the curve: a skill\n  of "
        f"{et.signed(skill(vs_curve)['skill'])} (95% interval {et.signed(skill(vs_curve)['ci95'][0])} to "
        f"{et.signed(skill(vs_curve)['ci95'][1])})",
        f"its probabilistic score was {err(chosen, metric='prob')}\n  against {err('nwp_fitted', metric='prob')}",
        f"is a tie ({tie(skill(vs_curve, '168', 'hill_of_towie', 'rmse'))})",
        f"A's MAE was {err(chosen)} at 24 h and {err(chosen, '168')} at\n  168 h, the fitted curve's "
        f"{one(err('nwp_fitted', h) for h in ('24', '168'))} at both",
        f"Without it, A's day-ahead MAE was\n  {err('A_no_history')}. A with history beats A without by "
        f"{with_ci(skill(vs_history))} at 24 h\n  and ties at 168 h ({tie(skill(vs_history, '168'))})",
        f"had a day-ahead MAE of\n  {err('A_app')} against {err('nwp_library')} for the library power "
        f"curve: a skill of\n  {with_ci(skill('A_app vs nwp_library'))} in the farm average",
        f"it ties ({tie(skill('A_app vs nwp_library', farm='hill_of_towie'))})",
        f"Kelmarsh ({et.signed(skill('A_app vs nwp_library', farm='kelmarsh')['skill'])}) and Penmanshiel "
        f"({et.signed(skill('A_app vs nwp_library', farm='penmanshiel')['skill'])})",
        f"{100 * cal[18]:.1f}% of the measured hours lay at or below A's 95% quantile and {100 * cal[14]:.1f}% at "
        f"or below its 75% quantile",
        f"{100 * cal[4]:.1f}% lay at or below its 25% quantile and {100 * cal[9]:.1f}% at or below its median",
        f"{width['7']:.1f}% against {width['1']:.1f}% of rated power",
        f"A's day-ahead MAE there was\n  {hot[chosen]['Q1']['mae']:.1f}% and its median was "
        f"{-hot[chosen]['Q1']['mean_error']:.1f} percentage points too high on average; in the\n  other quarters "
        f"{min(q['mae'] for q in others):.1f}% to {max(q['mae'] for q in others):.1f}%, within "
        f"{max(abs(q['mean_error']) for q in others):.1f} points",
        f"({hot['nwp_fitted']['Q1']['mae']:.1f}% and {-hot['nwp_fitted']['Q1']['mean_error']:.1f} points too high "
        f"in that quarter)",
        f"A without history was {-hot['A_no_history']['Q1']['mean_error']:.1f} points too high",
        f"trained on {a['train_rows']:,} (window, hour) rows",
        f"{chosen} was chosen: its farm-averaged\nday-ahead MAE was "
        + ", against ".join(f"{a['choice']['mae_24h_farm_average_pct_rated'][c]:.2f}%" + ("" if c == chosen else
                                                                                         f" for {c}")
                            for c in [chosen, *(c for c in a["configs"] if c != chosen)][:2])
        + f" and {a['choice']['mae_24h_farm_average_pct_rated'][list(a['configs'])[-1]]:.2f}% for "
          f"{list(a['configs'])[-1]}",
        f"changed {100 * (clip['quantiles_below_0'] + clip['quantiles_above_rated']):.1f}% of the chosen "
        f"configuration's",
        f"differs from the analysis by {span([h['1']['mean_abs_diff'] for h in hub], lambda x: f'{x:.1f}')} m/s on "
        f"day 1 and {span([h['7']['mean_abs_diff'] for h in hub], lambda x: f'{x:.1f}')} m/s on day 7",
        f"falls to\n{span([h['7']['correlation'] for h in hub], lambda x: f'{x:.2f}')}",
        f"configuration {chosen}",
    )] + design_b_claims()


def design_b_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of docs/study.md about design B, rendered from outputs/study/."""
    S = "docs/study.md"
    scores, d, sampler = stt.load("scores_validation.json"), stt.load("design_b.json"), stt.load("design_b_sampler.json")
    frozen = stt.load("frozen/B.json")
    e, sk = scores["errors_pct_rated"], scores["skill"]
    a, b = stt.chosen(), stt.chosen_b()
    cal = scores["calibration"][b]["farm_average"]
    width = d["validate"]["band_width_5_95_pct_rated_by_lead_day"][b]
    hot = d["validate"]["curtailment_hill_of_towie_2023"]
    hot_a = stt.load("design_a.json")["curtailment_hill_of_towie_2023"][a]
    mae = d["validate"]["choice"]["mae_24h_farm_average_pct_rated"]
    exact, dist = sampler["same_stream"], sampler["distribution"]
    first = frozen["app_first_origin"]

    def err(m, h="24", metric="mae"):
        return f"{e[metric][h][m]['farm_average']:.1f}%"

    def skill(pair, h="24", farm="farm_average", metric="mae"):
        return sk[pair][metric][h][farm]

    def tie(c):
        return f"{et.signed(c['skill'])}, {et.signed(c['ci95'][0])} to {et.signed(c['ci95'][1])}"

    curve, vs_a, pub = f"{b} vs nwp_fitted", f"{b} vs {a}", f"{b} vs published_windfm"
    others = sorted((c for c in mae if c != b), key=mae.get)
    return [(S, p) for p in (
        f"B's day-ahead MAE was {err(b)} of rated power\n  (farm average), against {err('nwp_fitted')} for the "
        f"fitted power curve and\n  {err(a)} for A: a tie with the curve ({tie(skill(curve))}) and a "
        f"loss\n  to A ({tie(skill(vs_a))})",
        f"At Kelmarsh it lost to the curve\n  ({et.signed(skill(curve, farm='kelmarsh')['skill'])})",
        f"Its probabilistic score, {err(b, metric='prob')}, beat the curve's\n  {err('nwp_fitted', metric='prob')} "
        f"but not A's {err(a, metric='prob')}",
        f"from {err(b)} at 24 h to {err(b, '168')} at\n  168 h",
        f"At 168 h B loses to the curve\n  ({tie(skill(curve, '168'))})",
        f"The untouched published WindFM had a\n  day-ahead MAE of {err('published_windfm')} on these windows; B beats "
        f"it by\n  {et.signed(skill(pub)['skill'])} ({et.signed(skill(pub)['ci95'][0])} to "
        f"{et.signed(skill(pub)['ci95'][1])})",
        f"B's day-ahead MAE rose to {err('B_shuffled_forecast')}, worse than\n  climatology's {err('climatology')}",
        f"On day 1, {100 * cal['1'][18]:.1f}% of the measured\n  hours lay at or below B's 95% quantile and "
        f"{100 * cal['1'][14]:.1f}% at or below its 75%\n  quantile; on day 7, {100 * cal['7'][18]:.1f}% and "
        f"{100 * cal['7'][14]:.1f}%",
        f"Its 5–95% band widened from {width['1']:.1f}% to\n  {width['7']:.1f}% of rated power",
        f"B's day-ahead MAE there\n  was {hot[b]['Q1']['mae']:.1f}%, above A's {hot_a['Q1']['mae']:.1f}%, but its "
        f"median was on average\n  {hot[b]['Q1']['mean_error']:.1f} points too low",
        f"In the third and fourth quarters its median was {hot[b]['Q3']['mean_error']:.1f} and\n  "
        f"{hot[b]['Q4']['mean_error']:.1f} points too low",
        f"had a\n  day-ahead MAE of {err('B_app')} against {err('nwp_library')} for the library power "
        f"curve: it loses ({tie(skill('B_app vs nwp_library'))})",
        f"Its probabilistic score,\n  {err('B_app', metric='prob')}, beats the library curve's "
        f"{err('nwp_library', metric='prob')}",
        f"It loses to A's variant\n  for an unseen farm ({tie(skill('B_app vs A_app'))})",
        f"{b} was chosen: its farm-averaged day-ahead MAE was\n{mae[b]:.2f}%, against {mae[others[0]]:.2f}% for "
        f"{others[0]} and {mae[others[1]]:.2f}% for {others[1]}",
        f"It took {sampler['seconds_per_window_by_windows_per_batch']['32']:.2f} s per window on MPS, against\n"
        f"{sampler['published_sampler_seconds_per_window']:.0f} s for the published code",
        f"reproduced the stored published-WindFM quantiles of\n{exact['windows_with_max_abs_diff_below_1e-4_mw']} of "
        f"{exact['n_windows']} test windows",
        f"mean rank {dist['mean_rank']:.1f}, against\n{dist['expected_mean_rank']:.1f} expected",
        f"samples {frozen['sampling']['windows_per_batch']} windows at once",
        f"from {pd_day_month(first)} on",
    )] + design_c_claims()


def design_c_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of docs/study.md about design C, rendered from outputs/study/."""
    S = "docs/study.md"
    scores, d = stt.load("scores_validation.json"), stt.load("design_c.json")
    e, sk = scores["errors_pct_rated"], scores["skill"]
    a, b, c = stt.chosen(), stt.chosen_b(), stt.chosen_c()
    cal = scores["calibration"][c]["farm_average"]["1"]
    width = d["validate"]["band_width_5_95_pct_rated_by_lead_day"][c]
    width_a = stt.load("design_a.json")["band_width_5_95_pct_rated_by_lead_day"][a]
    hot = d["validate"]["curtailment_hill_of_towie_2023"]
    mae = d["validate"]["choice"]["mae_24h_farm_average_pct_rated"]
    others = sorted((x for x in mae if x != c), key=mae.get)
    epochs = d["train"]["train"]["epochs"]

    def err(m, h="24", metric="mae"):
        return f"{e[metric][h][m]['farm_average']:.1f}%"

    def skill(pair, h="24", farm="farm_average", metric="mae"):
        return sk[pair][metric][h][farm]

    def tie(x):
        return f"{et.signed(x['skill'])}, {et.signed(x['ci95'][0])} to {et.signed(x['ci95'][1])}"

    def sign(pair, farm):
        return et.signed(skill(pair, farm=farm)["skill"])

    curve, vs_a, b_c = f"{c} vs nwp_fitted", f"{c} vs {a}", f"{b} vs {c}"
    hist = skill(f"{c} vs C_shuffled_history")
    return [(S, p) for p in (
        f"C's day-ahead MAE was {err(c)} of rated\n  power (farm average), against {err('nwp_fitted')} for the fitted "
        f"power curve and {err(a)} for A: it beats the curve ({tie(skill(curve))}) and\n  loses to A "
        f"({tie(skill(vs_a))})",
        f"By farm it loses to A at Penmanshiel\n  ({sign(vs_a, 'penmanshiel')}) and ties at Hill of Towie "
        f"({sign(vs_a, 'hill_of_towie')}) and Kelmarsh ({sign(vs_a, 'kelmarsh')})",
        f"Its\n  probabilistic score, {err(c, metric='prob')}, beats the curve's {err('nwp_fitted', metric='prob')} and "
        f"loses to A's {err(a, metric='prob')}\n  ({tie(skill(vs_a, metric='prob'))})",
        f"B's day-ahead MAE skill against C is {et.signed(skill(b_c)['skill'])} ({et.signed(skill(b_c)['ci95'][0])} "
        f"to\n  {et.signed(skill(b_c)['ci95'][1])})",
        f"a transformer of {d['train']['fits'][c]['parameters']:,} parameters",
        f"{err(c)} at 24 h and {err(c, '168')} at\n  168 h, flat like A's",
        f"C's day-ahead MAE rose to {err('C_shuffled_forecast')}; given the\n  history of another window, to "
        f"{err('C_shuffled_history')}, a skill of {et.signed(hist['skill'])} ({et.signed(hist['ci95'][0])} to "
        f"{et.signed(hist['ci95'][1])})",
        f"trained for its fixed {epochs}\n  epochs",
        f"On day 1, {100 * cal[18]:.1f}% of the measured hours lay at or\n  below C's 95% quantile and "
        f"{100 * cal[14]:.1f}% at or below its 75% quantile",
        f"Its 5–95%\n  band was {width['1']:.1f}% of rated power wide on day 1 and {width['7']:.1f}% on day 7, against\n"
        f"  A's {width_a['1']:.1f}%",
        f"C's\n  day-ahead MAE there was {hot[c]['Q1']['mae']:.1f}%, close to A's {hot[a]['Q1']['mae']:.1f}%, and its "
        f"median was on\n  average {-hot[c]['Q1']['mean_error']:.1f} points too high, against A's "
        f"{-hot[a]['Q1']['mean_error']:.1f}. Given the history of another\n  window it was "
        f"{-hot['C_shuffled_history']['Q1']['mean_error']:.1f} points too high",
        f"had a day-ahead MAE of\n  {err('C_app')} against {err('nwp_library')} for the library power "
        f"curve: a tie\n  ({tie(skill('C_app vs nwp_library'))})",
        f"It beats the library curve at Kelmarsh\n  ({sign('C_app vs nwp_library', 'kelmarsh')}) and Penmanshiel "
        f"({sign('C_app vs nwp_library', 'penmanshiel')}) and loses at Hill of Towie "
        f"({sign('C_app vs nwp_library', 'hill_of_towie')})",
        f"Its probabilistic\n  score, {err('C_app', metric='prob')}, beats the library curve's "
        f"{err('nwp_library', metric='prob')}",
        f"It loses to A's\n  variant for an unseen farm ({tie(skill('C_app vs A_app'))}) and ties with B's (B's\n  "
        f"against "
        f"C's: {tie(skill('B_app vs C_app'))})",
        f"from a random start for {epochs}\nepochs",
        f"{c} was chosen: its\nfarm-averaged day-ahead MAE was {mae[c]:.3f}%, against {mae[others[0]]:.3f}% for "
        f"{others[0]} and {mae[others[1]]:.3f}%\nfor {others[1]}",
        f"the mean pinball loss over the {len(cal)} levels",
    )] + test_claims()


VERB = {"beats": "beats", "loses": "loses to", "tie": "ties with"}


def test_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of docs/study.md's and the README's 2024 and 2025 results, rendered
    from the files of the one scoring run (outputs/study/scores_<run>.json). Verdict words are
    rendered from the stored verdicts, so a sentence no longer matches if its verdict changes."""
    S, R = "docs/study.md", "README.md"
    t, conf, dense, cdense = (stt.run(n) for n in ("test", "confirmation", "test_dense", "confirmation_dense"))
    app, app_dense, trec = stt.run("app_test"), stt.run("app_test_dense"), stt.run("test_recalibrated")
    val = stt.load("scores_validation.json")["errors_pct_rated"]
    crit = t["success_criterion"]

    def err(r, m, h="24", metric="mae", farm="farm_average"):
        return f"{r['errors_pct_rated'][metric][h][m][farm]:.1f}%"

    def verr(m, h="24"):
        return f"{val['mae'][h][stt.GAP[m]]['farm_average']:.1f}%"

    def sk(r, pair, h="24", metric="mae", farm="farm_average"):
        return r["skill"][pair][metric][h][farm]

    def ci(c, key="ci95"):
        return f"{et.signed(c['skill'])} ({et.signed(c[key][0])} to {et.signed(c[key][1])})"

    def tie(c):
        return f"{et.signed(c['skill'])}, {et.signed(c['ci95'][0])} to {et.signed(c['ci95'][1])}"

    def verb(r, pair, h="24", metric="mae", farm="farm_average"):
        return VERB[sk(r, pair, h, metric, farm)["verdict"]]

    def every(r, pair, verdict, metrics=("mae",), farm="farm_average"):
        """'at every horizon' if *pair* has *verdict* at every horizon on *metrics*, else a phrase
        that will not match the page."""
        ok = all(sk(r, pair, h, m, farm)["verdict"] == verdict for h in HORIZONS for m in metrics)
        return "at every horizon" if ok else "NOT at every horizon"

    def where(r, pair, verdict, metric="mae"):
        """The horizons at which *pair* has *verdict*: '24, 48 and 72 h'."""
        hs = [h for h in HORIZONS if sk(r, pair, h, metric)["verdict"] == verdict]
        return (", ".join(hs[:-1]) + " and " + hs[-1] if len(hs) > 1 else "".join(hs)) + " h"

    def day(r, m, d, key="mae", farm="farm_average"):
        return f"{r['by_lead_day'][m][farm][str(d)][key]:.1f}"

    def lead(r, m, d, key="mae", farm="farm_average"):
        return r["by_lead_day"][m][farm][str(d)][key]

    def below_a(r, m):
        """The lead days on which *m*'s farm-averaged MAE was below A's."""
        return [d for d in range(1, 8) if lead(r, m, d) < lead(r, "A", d)]

    def run_of(ds):
        """'5 to 7' for consecutive lead days, else a phrase that will not match the page."""
        return f"{ds[0]} to {ds[-1]}" if ds and ds == list(range(ds[0], ds[-1] + 1)) else "NOT consecutive days"

    def pcts(r, m, ds, key="mae", farm="farm_average"):
        """'17.2%, 18.7% and 20.6%': *m*'s value on the lead days *ds*."""
        v = [f"{day(r, m, d, key, farm)}%" for d in ds]
        return ", ".join(v[:-1]) + " and " + v[-1]

    def cal(m, d, level):
        return f"{100 * t['calibration'][m]['farm_average'][str(d)][stt.LEVELS[level]]:.1f}%"

    def fit_mean(name, m, key, d):
        by_farm = stt.run(name)["recalibration"][m]["by_farm_and_lead_day"]
        values = [by_farm[f][str(d)][key] for f in by_farm if by_farm[f][str(d)][key] is not None]
        return sum(values) / len(values)

    def width(r, pair, farm="farm_average"):
        c = sk(r, pair, farm=farm)["ci95"]
        return c[1] - c[0]

    def n(r):
        return sum(r["n_windows"].values())

    pairs = []  # raw and recalibrated farm-averaged errors of every recalibrated method of every raw run
    for name in stt.RAW_RUNS:
        raw, fixed = stt.run(name), stt.run(f"{name}_recalibrated")
        pairs += [(raw["errors_pct_rated"][k][h][m]["farm_average"], fixed["errors_pct_rated"][k][h][m]["farm_average"])
                  for m in fixed["recalibrated"] for k in ("mae", "prob") for h in HORIZONS]
    lower = [a - b for a, b in pairs if b < a]
    b1, c1 = (crit[x]["conditions"]["1_mae_24h_ci975_above_0"] for x in ("B", "C"))
    below = {x: "entirely below 0" if c["ci975"][1] < 0 else "NOT below 0" for x, c in (("B", b1), ("C", c1))}
    cr = conf["confirmation_rule"]
    me = {m: [t["by_lead_day"][m]["farm_average"][str(d)]["mean_error"] for d in range(1, 8)]
          for m in ("A", "B", "C", "published_windfm")}
    by_farm = {f: [t["by_lead_day"][m][f][str(d)]["mean_error"] for m in ("A", "C", "nwp_fitted")
                   for d in range(1, 8)] for f in ("hill_of_towie", "kelmarsh")}
    signs = {f: "too high" if max(v) < 0 else "too low" if min(v) > 0 else "MIXED" for f, v in by_farm.items()}
    curve_days, b_days = below_a(t, "nwp_fitted"), below_a(t, "B")
    dense_curve_days = below_a(dense, "nwp_fitted")
    lo = min((x, m, d) for m in ("A", "C") for d, x in enumerate(me[m][:6], 1))  # A's and C's days 1 to 6
    hi = max(x for m in ("A", "C") for x in me[m][:6])
    kept = ("it did not widen while its error more than doubled" if all(
        lead(r, "A", 7, "band_5_95") <= lead(r, "A", 1, "band_5_95") and lead(r, "A", 7) > 2 * lead(r, "A", 1)
        for r in (t, dense)) else "NOT kept")
    drop = {f: lead(t, "A", 1, "band_5_95", f) - lead(t, "A", 7, "band_5_95", f) for f in t["farms"]}
    most = max(drop, key=drop.get)  # the farm where A's band narrowed most from day 1 to day 7
    wind7 = stt.load("weather.json")["farms"][most]["issued_minus_analysis"]["test"]["wind_speed_hub"]["7"]["mean_diff"]
    checked = stt.load("scorer_check.json")["farms"]
    stored = {f: nwp(f)["results"]["24"]["methods"]["windfm"]["mae_pct_rated"] for f in NEW_FARMS}
    same = all(f"{stored[f]:.4f}" == f"{t['errors_pct_rated']['mae']['24']['published_windfm'][f]:.4f}"
               for f in NEW_FARMS)
    primary = (f"the {n(t)} windows of 2024 that have an issued run ({t['n_windows']['hill_of_towie']} at Hill of "
               f"Towie, {t['n_windows']['kelmarsh']} at Kelmarsh, {t['n_windows']['penmanshiel']} at Penmanshiel)")
    headline = (f"The fine-tuned WindFM's 24 h MAE skill against gradient boosting is {et.signed(b1['skill'])} "
                f"(97.5% interval {et.signed(b1['ci975'][0])} to {et.signed(b1['ci975'][1])}) and the small "
                f"transformer's {et.signed(c1['skill'])} ({et.signed(c1['ci975'][0])} to "
                f"{et.signed(c1['ci975'][1])})")
    a_curve = sk(t, "A vs nwp_fitted")
    conf_24 = conf["errors_pct_rated"]["mae"]["24"]
    a_first = min(conf_24, key=lambda m: conf_24[m]["farm_average"]) == "A"
    dense_first = all(min(e, key=lambda m: e[m]["farm_average"]) == "A"
                      for e in (r["errors_pct_rated"]["mae"]["24"] for r in (dense, cdense)))
    return [(S, p) for p in (
        primary,
        f"the confirmation set is Hill of Towie's {n(conf)} windows of 2025",
        f"had the lowest day-ahead MAE in the farm average, {err(t, 'A')}, against "
        f"{err(t, 'C')} for the small transformer, {err(t, 'B')} for the fine-tuned WindFM and "
        f"{err(t, 'nwp_fitted')} for the fitted power curve",
        f"Its 24 h MAE skill against A is {et.signed(b1['skill'])}, with a 97.5% interval of "
        f"{et.signed(b1['ci975'][0])} to {et.signed(b1['ci975'][1])}, {below['B']}",
        f"Its 24 h MAE skill against A is {et.signed(c1['skill'])}, with a 97.5% interval of "
        f"{et.signed(c1['ci975'][0])} to {et.signed(c1['ci975'][1])}, {below['C']}",
        f"A beats the fitted curve on the 24 h MAE by {ci(a_curve)}",
        f"The method the protocol's question picks is {t['question_rule']['chosen']}",
        f"A beats the fitted power curve {every(t, 'A vs nwp_fitted', 'beats', ('mae', 'prob'))}, on "
        f"the MAE ({et.signed(a_curve['skill'])} at 24 h, {et.signed(sk(t, 'A vs nwp_fitted', '168')['skill'])} at "
        f"168 h; 95% intervals {et.signed(a_curve['ci95'][0])} to {et.signed(a_curve['ci95'][1])} and "
        f"{et.signed(sk(t, 'A vs nwp_fitted', '168')['ci95'][0])} to "
        f"{et.signed(sk(t, 'A vs nwp_fitted', '168')['ci95'][1])}) and on the probabilistic score",
        f"It {verb(t, 'A vs nwp_library')} the library curve too, {ci(sk(t, 'A vs nwp_library'))} at 24 h",
        f"Per farm it {verb(t, 'A vs nwp_fitted', farm='penmanshiel', h='168')} the fitted curve at Penmanshiel at "
        f"168 h",
        f"A {verb(t, 'A vs A_no_history')} A without history {every(t, 'A vs A_no_history', 'beats')}, by a small "
        f"margin: {ci(sk(t, 'A vs A_no_history'))} at 24 h",
        f"On the MAE, B {verb(t, 'B vs nwp_fitted')} the curve at 24 h ({et.signed(sk(t, 'B vs nwp_fitted')['skill'])}) "
        f"and so does C ({et.signed(sk(t, 'C vs nwp_fitted')['skill'])}); B "
        f"{verb(t, 'B vs nwp_fitted', '72')} it at 72 h",
        f"B {verb(t, 'B vs C')} C at 24 h ({tie(sk(t, 'B vs C'))}) and loses to it at {where(t, 'B vs C', 'loses')}",
        f"published WindFM ties with persistence on the MAE at {where(t, 'published_windfm vs persistence', 'tie')} "
        f"and beats it at {where(t, 'published_windfm vs persistence', 'beats')} "
        f"({et.signed(sk(t, 'published_windfm vs persistence', '168')['skill'])})",
        f"It loses to both curves on the MAE {every(t, 'published_windfm vs nwp_fitted', 'loses')} "
        f"({et.signed(sk(t, 'published_windfm vs nwp_fitted')['skill'])} against the fitted curve, "
        f"{et.signed(sk(t, 'published_windfm vs nwp_library')['skill'])} against the library curve at 24 h)",
        f"On the probabilistic score it beats persistence "
        f"{every(t, 'published_windfm vs persistence', 'beats', ('prob',))} and "
        f"{verb(t, 'published_windfm vs nwp_library', metric='prob')} the library curve at 24 h",
        f"beats its own published version by {ci(sk(t, 'B vs published_windfm'))} at 24 h",
        f"It {VERB[cr['verdict']]} it: {et.signed(cr['skill'])} ({et.signed(cr['ci95'][0])} to "
        f"{et.signed(cr['ci95'][1])}). The 2024 result {'held' if cr['held'] else 'did not hold'}",
        f"B and C lose to A {every(conf, 'B vs A', 'loses', ('mae', 'prob'))} on both scores, as in 2024 (B "
        f"{et.signed(sk(conf, 'B vs A')['skill'])}, C {et.signed(sk(conf, 'C vs A')['skill'])} at 24 h)"
        + ("" if every(conf, "C vs A", "loses", ("mae", "prob")) == "at every horizon" else " NOT C"),
        f"In 2025 the two curves tie {every(conf, 'nwp_fitted vs nwp_library', 'tie')}, C loses to the library curve "
        f"on the MAE {every(conf, 'C vs nwp_library', 'loses')} and B {verb(conf, 'B vs C')} C at 24 h",
        f"one window a day per turbine at 00 UTC: {n(dense):,} windows in 2024 ("
        + ", ".join(f"{dense['n_windows'][f]:,}" for f in dense["farms"]) + f") and {n(cdense):,} at Hill of Towie "
                                                                             f"in 2025",
        f"B loses to A by {ci(sk(dense, 'B vs A'))} and C by {ci(sk(dense, 'C vs A'))} at 24 h in 2024",
        f"C {verb(dense, 'C vs nwp_fitted')} the fitted curve at 24 h ({tie(sk(dense, 'C vs nwp_fitted'))}) and B "
        f"{verb(dense, 'B vs nwp_fitted')} it ({tie(sk(dense, 'B vs nwp_fitted'))}); B loses to C at "
        f"{where(dense, 'B vs C', 'loses')}",
        f"In 2025 C {verb(cdense, 'C vs nwp_fitted')} the fitted curve at 24 h and the fitted curve loses to the "
        f"library curve at {where(cdense, 'nwp_fitted vs nwp_library', 'loses')}",
        f"In {len(pairs) - len(lower)} of the {len(pairs)} pairs of raw and recalibrated farm-averaged errors",
        f"the gain was at most {max(lower):.1f} points",
        f"A's day-ahead MAE on the primary windows rose from {err(t, 'A')} to {err(trec, 'A')}, B's from "
        f"{err(t, 'B')} to {err(trec, 'B')}, C's from {err(t, 'C')} to {err(trec, 'C')}, and the fitted curve's "
        f"from {err(t, 'nwp_fitted')} to {err(trec, 'nwp_fitted')}",
        f"the slope b of A falls from {fit_mean('test_recalibrated', 'A', 'b', 1):.2f} on day 1 to "
        f"{fit_mean('test_recalibrated', 'A', 'b', 7):.2f} on day 7",
        f"its band factor s reaches the top of its range, {fit_mean('test_recalibrated', 'A', 's', 6):.1f}, by day 6",
        f"from 24 March 2024 12:00 UTC on: {n(app)} windows ("
        + ", ".join(str(app["n_windows"][f]) for f in app["farms"]) + f"), and {n(app_dense):,} daily windows",
        f"A's variant beats the library curve on the 24 h MAE by {ci(sk(app, 'A_app vs nwp_library'))}; C's "
        f"{verb(app, 'C_app vs nwp_library')} it ({tie(sk(app, 'C_app vs nwp_library'))}) and B's "
        f"{verb(app, 'B_app vs nwp_library')} it ({tie(sk(app, 'B_app vs nwp_library'))})",
        f"A's variant {verb(app, 'A_app vs nwp_library', farm='hill_of_towie')} the library curve at 24 h at Hill of "
        f"Towie",
        f"{verb(app, 'A_app vs nwp_library', farm='kelmarsh')} it at Kelmarsh "
        f"({et.signed(sk(app, 'A_app vs nwp_library', farm='kelmarsh')['skill'])}) and Penmanshiel "
        f"({et.signed(sk(app, 'A_app vs nwp_library', farm='penmanshiel')['skill'])})",
        f"On the daily windows A's variant beats the library curve {every(app_dense, 'A_app vs nwp_library', 'beats')} "
        f"({et.signed(sk(app_dense, 'A_app vs nwp_library')['skill'])} at 24 h), C's ties with it "
        f"{every(app_dense, 'C_app vs nwp_library', 'tie')}, and B's loses to it at "
        f"{where(app_dense, 'B_app vs nwp_library', 'loses')}",
        f"A's day-ahead MAE there was {err(t, 'A', farm='hill_of_towie')} against {err(t, 'A', farm='kelmarsh')} at "
        f"Kelmarsh and {err(t, 'A', farm='penmanshiel')} at Penmanshiel",
        f"B ({err(t, 'B', farm='hill_of_towie')}) and C ({err(t, 'C', farm='hill_of_towie')}) were close to "
        f"either power curve (fitted {err(t, 'nwp_fitted', farm='hill_of_towie')}, library "
        f"{err(t, 'nwp_library', farm='hill_of_towie')})",
        f"On day 1 A's MAE was {day(t, 'A', 1)}% against the fitted curve's {day(t, 'nwp_fitted', 1)}%; on day 4 they "
        f"were level ({day(t, 'A', 4)}% and {day(t, 'nwp_fitted', 4)}%), and on days {run_of(curve_days)} the curve's "
        f"was lower ({pcts(t, 'nwp_fitted', curve_days)} against {pcts(t, 'A', curve_days)})",
        f"B's MAE was also below A's on days {run_of(b_days)} ({pcts(t, 'B', b_days)})",
        f"On the daily windows the curve's MAE was also lower than A's on days {run_of(dense_curve_days)} "
        f"({pcts(dense, 'nwp_fitted', dense_curve_days)} against {pcts(dense, 'A', dense_curve_days)})",
        f"and B's was {pcts(dense, 'B', b_days)} on days {run_of(b_days)} against A's {pcts(dense, 'A', b_days)}",
        f"On days 1 to 6 the mean errors of A and C lay between {et.signed(lo[0], 2)} points ({lo[1]} on day {lo[2]}, "
        f"a median {'too high' if lo[0] < 0 else 'NOT too high'}) and {et.signed(hi, 2)}; B's median was too low by "
        f"up to {max(me['B'][:6]):.1f} points on those days and by {me['B'][6]:.1f} on day 7, published WindFM's by up "
        f"to {max(me['published_windfm']):.1f}",
        f"at Hill of Towie the medians of A, C and the fitted curve were {signs['hill_of_towie']} on every lead day, "
        f"by {min(map(abs, by_farm['hill_of_towie'])):.1f} to {max(map(abs, by_farm['hill_of_towie'])):.1f} points; "
        f"at Kelmarsh {signs['kelmarsh']}, by {min(map(abs, by_farm['kelmarsh'])):.1f} to "
        f"{max(map(abs, by_farm['kelmarsh'])):.1f}",
        f"B's probabilistic score was slightly below A's on days 6 and 7 ({day(t, 'B', 6, 'prob')}% and "
        f"{day(t, 'B', 7, 'prob')}% against {day(t, 'A', 6, 'prob')}% and {day(t, 'A', 7, 'prob')}%)",
        f"A's 5–95% band was {day(t, 'A', 1, 'band_5_95')}% of rated power wide on day 1 and "
        f"{day(t, 'A', 7, 'band_5_95')}% on day 7, and on the daily windows {day(dense, 'A', 1, 'band_5_95')}% and "
        f"{day(dense, 'A', 7, 'band_5_95')}%: {kept}",
        f"A's band narrowed most at {FARMS[most]}, from {day(t, 'A', 1, 'band_5_95', most)}% on day 1 to "
        f"{day(t, 'A', 7, 'band_5_95', most)}% on day 7; on day 7 the issued forecast's hub-height wind there "
        f"averaged {abs(wind7):.2f} m/s {'below' if wind7 < 0 else 'above'} the analysis",
        f"B's and C's were narrower, {day(t, 'B', 1, 'band_5_95')}% and {day(t, 'C', 1, 'band_5_95')}% on day 1",
        f"published WindFM's widened from {day(t, 'published_windfm', 1, 'band_5_95')}% to "
        f"{day(t, 'published_windfm', 7, 'band_5_95')}%",
        f"On day 1, {cal('A', 1, '95%')} of measured hours lay at or below A's 95% quantile, but "
        f"{cal('A', 1, '5%')} at or below its 5% quantile; on day 7 only {cal('A', 7, '95%')} lay at or below its "
        f"95% quantile",
        f"B and C were too narrow from day 1: {cal('B', 1, '5%')} and {cal('C', 1, '5%')} of hours at or below their "
        f"5% quantiles, {cal('B', 1, '95%')} and {cal('C', 1, '95%')} at or below their 95% quantiles",
        f"Published WindFM, with the widest band of the four, had {cal('published_windfm', 1, '5%')} and "
        f"{cal('published_windfm', 1, '95%')} on day 1 and {cal('published_windfm', 7, '5%')} and "
        f"{cal('published_windfm', 7, '95%')} on day 7",
        f"C, whose day-ahead MAE rose from {verr('C')} to {err(t, 'C')}: A's went from {verr('A')} to {err(t, 'A')}, "
        f"B's from {verr('B')} to {err(t, 'B')} and the fitted curve's from {verr('nwp_fitted')} to "
        f"{err(t, 'nwp_fitted')}",
        "A from {} to {}, B from {} to {}, C from {} to {} and the fitted curve from {} to {}".format(
            *(x for m in ("A", "B", "C", "nwp_fitted") for x in (verr(m, "168"), err(t, m, "168")))),
        f"The library curve's day-ahead MAE fell from {verr('nwp_library')} to {err(t, 'nwp_library')}",
        f"the farm-average interval of B against A was {width(t, 'B vs A'):.3f} wide and that of C against A "
        f"{width(t, 'C vs A'):.3f}",
        f"a true skill of about half that width, {width(t, 'B vs A') / 2:.2f} for B and {width(t, 'C vs A') / 2:.2f} "
        f"for C",
        f"at Penmanshiel the interval of B against A was {width(t, 'B vs A', 'penmanshiel'):.3f} wide",
        f"On the daily windows the widths were {width(dense, 'B vs A'):.3f} and {width(dense, 'C vs A'):.3f}",
        "in " + ", ".join(str(t["n_blocks"][f]) for f in t["farms"][:-1]) + f" and {t['n_blocks'][t['farms'][-1]]} "
                                                                             f"blocks of 14 days",
        f"A's MAE rose from {day(t, 'A', 1)}% of rated power on day 1 to {day(t, 'A', 7)}% on day 7",
        f"{cal('A', 7, '95%')} of measured hours at or below its 95% quantile on day 7",
        f"B against A at Penmanshiel, {et.signed(sk(t, 'B vs A', farm='penmanshiel')['skill'])} with an interval of "
        f"{et.signed(sk(t, 'B vs A', farm='penmanshiel')['ci95'][0])} to "
        f"{et.signed(sk(t, 'B vs A', farm='penmanshiel')['ci95'][1])}, is a "
        f"{sk(t, 'B vs A', farm='penmanshiel')['verdict']}",
        "published WindFM's day-ahead MAE of " + " and ".join(
            f"{t['errors_pct_rated']['mae']['24']['published_windfm'][f]:.1f}% at {name}" for f, name in
            NEW_FARMS.items()) + (" equals" if same else " DIFFERS FROM"),
    )] + [(R, p) for p in (
        f"on the primary test set, {n(t)} forecasts made in 2024",
        f"gradient boosting had a mean absolute error of {err(t, 'A')} of the turbine's rated power over the "
        f"first 24 h",
        f"against {err(t, 'C')} for a small transformer, {err(t, 'B')} for the fine-tuned WindFM and "
        f"{err(t, 'nwp_fitted')} for the weather forecast put through a fitted power curve",
        f"Gradient boosting {'also came first' if a_first else 'did NOT come first'} on the second-year test set "
        f"(Hill of Towie in 2025) {'and on the daily test sets' if dense_first else 'NOT on the daily test sets'}",
        f"the {n(t)} primary test windows of 2024",
        f"had been scored before on the {sum(c['n_windows'] for c in checked.values())} "
        + " and ".join(FARMS[f] for f in checked) + " windows of 2024",
        headline,
        f"Gradient boosting beats the fitted power curve by {et.signed(a_curve['skill'])} (95% interval "
        f"{et.signed(a_curve['ci95'][0])} to {et.signed(a_curve['ci95'][1])})",
        f"the result {'held' if cr['held'] else 'did not hold'} at Hill of Towie in 2025 ({et.signed(cr['skill'])}, "
        f"{et.signed(cr['ci95'][0])} to {et.signed(cr['ci95'][1])})",
        f"only gradient boosting's variant beats the library power curve on a farm it was not trained on "
        f"({tie(sk(app, 'A_app vs nwp_library'))})",
    )] + [(S, headline)] + supplementary_claims()


def supplementary_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of docs/study.md's and the README's summary of the post hoc models of
    docs/supplementary.md, rendered from the server's score files
    (outputs/study/supplementary/server/scores_<split>.json). A passage no longer matches the page if
    the fact it states changes."""
    S, R = "docs/study.md", "README.md"
    runs = [stt.load(f"supplementary/server/scores_{s}.json")
            for s in ("test", "confirmation", "test_dense", "confirmation_dense")]
    t, c = runs[0], runs[1]
    seeds = (0, 1, 2)

    def mae24(r, group):
        return r["seeds"]["groups"][group]["mae_24"]

    def at(r, group, k):
        return mae24(r, group)[f"seed{k}"]

    cross = [t["seeds"]["gaps"][f"{x} vs {y}"]["mae_24"] for x in ("A", "A_nt") for y in ("B", "C")]
    below = "below" if all(not g["overlap"] and g["lower"] in ("A", "A_nt") for g in cross) else "NOT below"
    verdicts = [v for r in runs for per in r["seed_verdicts"].values() for v in per.values()]
    none = "NOT no" if any(v["n_pairings_met"] for v in verdicts) else "no"
    first = all(r["ranking"][f"seed {k}"]["lowest_first"][:2] == [f"S_srv_A2_seed{k}", f"S_srv_A2_no_turbine_seed{k}"]
                for r in runs for k in seeds)
    nt = sorted({f"{at(t, 'A_nt', k):.1f}%" for k in seeds})
    nt = nt[0] if len(nt) == 1 else f"{nt[0]} to {nt[-1]}"
    shares = [(at(r, "A_nt", k) - at(r, "A", k)) / (at(r, d, k) - at(r, "A", k))
              for r in (t, c) for d in "BC" for k in seeds]
    bt, bc = mae24(t, "B"), mae24(c, "B")
    frozen_b = (f"original fine-tuned WindFM's day-ahead MAE, {bt['frozen']:.1f}%, was "
                f"{'below' if bt['frozen'] < bt['min'] else 'NOT below'} that of each retrained one "
                f"({bt['min']:.1f}% to {bt['max']:.1f}%)")
    pairings = (f"{one(len(v['pairings']) for v in verdicts)} pairings per transformer, and again with each one "
                f"without the turbine; {none} pairing met the success criterion")
    return [(S, p) for p in (
        f"the day-ahead MAE of a method's three seeds spread by {mae24(t, 'A')['spread']:.2f} points for "
        f"gradient boosting, {mae24(t, 'B')['spread']:.2f} for the fine-tuned WindFM and "
        f"{mae24(t, 'C')['spread']:.2f} for the small transformer, while the seed ranges of gradient boosting, "
        f"with and without the turbine, lay {min(g['gap_between_ranges'] for g in cross):.2f} to "
        f"{max(g['gap_between_ranges'] for g in cross):.2f} points {below} those of both transformers",
        pairings,
        f"Without the turbine's identity gradient boosting's day-ahead MAE was {nt} on the primary windows, "
        f"{'still below' if first else 'NOT below'} both transformers' in every seed; it lost "
        f"{100 * min(shares):.0f}% to {100 * max(shares):.0f}% of its day-ahead lead over the two transformers on "
        f"the primary and 2025 windows",
        f"{frozen_b}, {'though not' if bc['frozen'] >= bc['min'] else 'and also'} in 2025",
    )] + [(R, p) for p in (
        pairings,
        f"Gradient boosting without the turbine's identity\n  (day-ahead MAE {nt}) "
        f"{'still came' if first else 'NOT'} before both transformers in every seed",
        f"without it gradient boosting lost {100 * min(shares):.0f}% to {100 * max(shares):.0f}% of its day-ahead "
        f"lead over them",
        f"{frozen_b} on the primary windows",
    )] + rerun_claims() + posthoc_claims() + round2_claims()


def round2_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of the README's and docs/study.md's summary of the second round of post hoc
    models (docs/supplementary.md, Round 2), with the numbers the paper gives for them
    (paper/make_numbers.py, supplementary2(), from outputs/study/supplementary/server2/; that function
    refuses records that contradict these sentences)."""
    S, R = "docs/study.md", "README.md"
    sampling = (f"WindFM's MAE fell by more than {P('r2.T.maxgain')} at any horizon ({P('r2.T.maxgain.stored')} "
                f"against the forecasts the study scored)")
    issued = (f"a higher MAE than when trained on the analysis on days 1 to 4 and a lower one on days 5 to 7 "
              f"(day 7: {P('r2.F.A.d7')} against {P('r2.F.Aan.d7')})")
    share = (f"{P('r2.F.A.le95')} of its day-7 hours lay at or below its 95% quantile, against "
             f"{P('r2.F.Aan.le95')}")
    cut = (f"{P('r2.gapcut.t')} of {P('r2.gap.t.fixed')} points", f"{P('r2.gapcut.td')} of {P('r2.gap.td.fixed')}")
    return [(R, p) for p in (
        f"the small transformer's day-ahead MAE on the primary set was {P('r2.t.C.mae')} over three seeds, and its "
        f"gap to gradient boosting shrank by a quarter to a third ({cut[0]}; {cut[1]} on the daily 2024 set), less "
        f"than that estimate; also given the turbine ({P('r2.t.Ct.mae')}), it met the success criterion in no "
        f"pairing of seeds on any test set",
        f"{sampling}; on the validation windows the mean of the samples lowered their RMSE by {P('r2.T.rmse.mean')}",
        f"of the {P('r2.F.n')} daily windows of 2024",
        f"{issued}, and {share}",
    )] + [(S, p) for p in (
        f"lowered neither model's MAE by more than {P('r2.T.maxgain.both')}",
        f"its gap grew from validation to the primary test set by {P('r2.grow.random')} points instead of "
        f"{P('r2.grow.fixed')}, {P('r2.growshare')} less",
        f"commit `{P('r2.commit')}`, with {P('r2.cpu_jobs')} CPU processes at a time",
        f"(correlation {P('r2.sh.C.own')} on the primary and second-year test sets), not those of the start hour's "
        f"owner ({P('r2.sh.C.owner')}, against {P('r2.sh.Cfix.owner')} with fixed hours)",
        f"MAE on the primary windows was {P('r2.t.C.mae')} ({P('r2.t.Cfix.mae')} with fixed hours). Its gap to "
        f"gradient boosting shrank by {cut[0]} ({P('r2.gapshare.t')}) on the primary set and {cut[1]} "
        f"({P('r2.gapshare.td')}) on the daily 2024 set, and its growth from validation by {P('r2.growshare')}",
        f"(about half of the gap and {P('sh.share.growth.primary')} to {P('sh.share.growth.zero')} of its growth)",
        f"Given the turbine as well, its day-ahead MAE was {P('r2.t.Ct.mae')}, its 24 h MAE skill {P('r2.t.CtA')} "
        f"against gradient boosting ({P('r2.t.CtA.ties')} of {P('r2.pairs')} pairings a tie at 97.5% on the primary "
        f"set) and {P('r2.t.CtAnt')} against gradient boosting without the turbine",
        f"the small transformer met it in {P('r2.v.met.Cfix')} of {P('r2.pairs')} pairings with fixed hours, "
        f"{P('r2.v.met.C')} of {P('r2.pairs')} with random hours and {P('r2.v.met.Ct')} of {P('r2.pairs')} with the "
        f"turbine vector",
        f"boosting and of the fine-tuned WindFM by at most {P('r2.same.AB')}",
        f"{sampling}; on the validation windows the paper's MAE setting raised the fine-tuned WindFM's MAE by up to "
        f"{P('r2.T.B.maeloss')}",
        f"lowered both models' RMSE on validation by {P('r2.T.rmse.mean')}",
        f"day-ahead MAE on the primary windows was {P('r2.T.pub.t')} in every setting",
        f"{P('r2.F.n')} daily windows of 2024",
        f"{issued}; {share}, and over 168 h its MAE tied ({P('r2.F.A.168')}; {P('r2.F.A.168:ci')})",
        f"(day-ahead MAE {P('r2.F.B.mae24')} against {P('r2.F.Ban.mae24')})",
        f"(skills {P('r2.F.Amix')})",
    )]


def rerun_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of the README's "Did my rerun match?", rendered from the post hoc
    records that compare the frozen models with models trained again with seed 0: on the laptop
    (outputs/study/supplementary/) and on the server (its server/ folder)."""
    R = "README.md"
    sets = [stt.load(f"supplementary/server/scores_{s}.json")
            for s in ("test", "confirmation", "test_dense", "confirmation_dense")]
    seed0 = {"A": "S_srv_A2_seed0", "B": "S_srv_B2_seed0", "C": "S_srv_C1_seed0"}
    server = stt.load("supplementary/server/seed0_check.json")["training_path"]["designs"]
    laptop = stt.load("supplementary/seed0_check.json")["training_path"]
    lap_a = laptop["designs"]["A"]
    stored = "data/study/processed/predictions/{}/test.parquet"
    nt = [stt.load(f"supplementary/{f}.json")["outputs_md5"]
          for f in ("model_S_A2_no_turbine", "server/model_S_srv_A2_no_turbine_seed0")]

    def moved(x, metrics=None, horizons=None):
        """The largest change, in points of rated power, of a farm-averaged error of design *x*
        from its frozen model to the server's seed 0, over every set of windows it predicts."""
        return max(abs(e[k][h][seed0[x]]["farm_average"] - e[k][h][x]["farm_average"])
                   for e in (r["errors_pct_rated"] for r in sets) if seed0[x] in e["mae"]["24"]
                   for k in (metrics or e) for h in (horizons or e[k]))

    def mw(x):
        return f"{server[x]['test_predictions']['max_abs_diff_mw']:.2f} MW ({x})"

    exact = all(v == 0 for r in sets for v in r["frozen_as_scored"]["max_abs_diff_pct_rated"].values())
    changed = any(v["any_change"] for r in sets for per in r["seed_verdicts"].values() for v in per.values())
    same_ac = all(laptop["inputs_md5"][stored.format(f"S_{c}_seed0")] == laptop["inputs_md5"][stored.format(x)]
                  for x, c in (("A", "A2"), ("C", "C1")))
    same_trees = (lap_a["weights"]["trees_with_identical_nodes"] == lap_a["weights"]["trees"]
                  and not lap_a["file_bytes_identical"])
    return [(R, p) for p in (
        f"the frozen designs' stored predictions gave the study's errors {'exactly' if exact else 'NOT exactly'}",
        f"A and C retrained with seed 0 gave prediction files with the same MD5 as the frozen A and C"
        + ("" if same_ac else " NOT"),
        "gave the same model file and the same prediction files on both"
        + ("" if sorted(nt[0].values()) == sorted(nt[1].values()) else " NOT"),
        f"all {lap_a['weights']['trees']:,} trees identical to the frozen model and a different MD5"
        + ("" if same_trees else " NOT"),
        f"moved by up to {moved('A', ['mae'], ['24']):.2f} percentage points of rated power for gradient boosting "
        f"(A), {moved('C', ['mae'], ['24']):.2f} for the small transformer (C) and "
        f"{moved('B', ['mae'], ['24']):.2f} for the fine-tuned WindFM (B)",
        f"moved by up to {moved('A'):.2f}, {moved('C'):.2f} and {moved('B'):.2f} points",
        f"moved by up to {mw('A')}, {mw('C')} and {mw('B')}.",
        f"{'No' if not changed else 'NOT no'} verdict of the success criterion changed",
        f"by up to {laptop['designs']['B']['test_predictions']['max_abs_diff_mw']:.2f} MW in single forecast values",
    )]



def ci_of(key: str) -> tuple[float, float]:
    """The two ends of an interval the paper writes for *key* (P(key) is "lo to hi")."""
    lo, hi = P(key).replace("−", "-").split(" to ")
    return float(lo), float(hi)


def posthoc_claims() -> list[tuple[str, str]]:
    """(file, passage) pairs of the checks added after scoring, in the README and docs/study.md, with
    the numbers the paper gives for them (paper/make_numbers.py, from outputs/study/posthoc/ and the
    score files). A verdict word turns into NOT... if the interval it rests on no longer supports it."""
    R = "README.md"

    def zero_in(key):
        lo, hi = ci_of(key)
        return lo <= 0 <= hi

    late = (f"Over forecast days 5 to 7 together, gradient boosting's MAE was higher than the fitted power "
            f"curve's by {P('ld.t.Afit.567')} points on the primary test set (95% interval "
            f"{P('ld.t.Afit.567:ci')}){'' if not zero_in('ld.t.Afit.567:ci') else ' NOT'}, "
            f"{'but not' if zero_in('ld.c.Afit.567:ci') else 'NOT but not'} at Hill of Towie in 2025 "
            f"({P('ld.c.Afit.567')}; {P('ld.c.Afit.567:ci')})")
    S = "docs/study.md"
    seeds = stt.load("posthoc/interval_seeds.json")
    (a72,) = [v for v in seeds["verdicts"] if v["pair"] == "A vs A_no_history" and v["horizon_h"] == 72
              and v["run"] == "scores_test.json" and v["score"] == "mae" and v["farm"] == "farm_average"]
    big = seeds["procedure"]["large_run"]["resamples"]
    val = {k: float(P(k).rstrip("%")) for k in ("c.mae24.fit.hot", "c.mae24.B.hot", "c.mae24.C.hot",
                                                 "cd.mae24.C.hot", "cd.mae24.fit.hot", "cd.mae24.B.hot")}
    places = (val["c.mae24.fit.hot"] < val["c.mae24.B.hot"] < val["c.mae24.C.hot"]
              and val["cd.mae24.C.hot"] < val["cd.mae24.fit.hot"] < val["cd.mae24.B.hot"])
    study = [(S, p) for p in (
        f"the second-year test set the fitted power curve ({P('c.mae24.fit.hot')}) "
        f"{'came before' if places else 'did NOT come before'} the fine-tuned WindFM ({P('c.mae24.B.hot')}) and "
        f"the small transformer ({P('c.mae24.C.hot')}), but on the daily 2025 set the small transformer "
        f"({P('cd.mae24.C.hot')}) was ahead of the curve ({P('cd.mae24.fit.hot')}) and the fine-tuned WindFM "
        f"({P('cd.mae24.B.hot')})",
        f"over days 5 to 7 together the curve's MAE was "
        f"{'lower' if ci_of('ld.t.Afit.567:ci')[0] > 0 else 'NOT lower'} in 2024, "
        f"{'though not' if zero_in('ld.c.Afit.567:ci') else 'NOT though not'} at Hill of Towie in 2025",
        f"all {P('ws.ovl.kp')} primary windows of Kelmarsh and Penmanshiel are also daily windows, with the same "
        f"weather run, and at Hill of Towie {P('ws.ovl.hot.t')} of the {P('n.t.hot')} are",
        f"168 h MAE rose by {P('ws.rise.fit.t.168')} points, {P('ws.share.t.168')} of gradient boosting's rise of "
        f"{P('ws.rise.A.t.168')} points",
        f"{P('sh.share.growth.primary')} to {P('sh.share.growth.zero')} of it, if the effect measured on 2023 "
        f"carries over",
        f"only {P('oh.same')} of the {P('oh.turbines')} test turbines keep their training hour",
        f"(standard deviations {P('sh.v.sd.C')} and {P('sh.v.sd.A')} points) and correlated with them at "
        f"{P('sh.v.corr.CA')}",
        f"correlated {P('sh.t.C.owner')} with the validation correction of the turbine that had that start hour in "
        f"training and only {P('sh.t.C.own')} with its own (gradient boosting: {P('sh.t.A.owner')} and "
        f"{P('sh.t.A.own')})",
        f"day-ahead MAE rose from {P('sh.mae.stored.C')} to {P('sh.mae.zero.C')} with every forecast starting at "
        f"00 UTC, as on the daily test sets, and to {P('sh.mae.primary.C')} with each turbine's primary-test hour, "
        f"while gradient boosting's stayed between {P('sh.mae.A.min')} and {P('sh.mae.A.max')}",
        f"it adds {P('sh.effect.zero')} to {P('sh.effect.primary')} points to the small transformer's day-ahead gap "
        f"to gradient boosting: about half of that gap on the test sets ({P('sh.share.gap.zero')} of "
        f"{P('sh.gap.td')} points on the daily 2024 set, {P('sh.share.gap.primary')} of {P('sh.gap.t')} on the "
        f"primary set), and {P('sh.share.growth.primary')} to {P('sh.share.growth.zero')} of its growth from "
        f"validation, where the gap was {P('sh.gap.v')} points",
        f"skills against it were {P('sh.Cnt.td')} on the daily 2024 set",
        f"At 72 h the interval's lower end is {P('t.mae72.A-Anh.avg:lo')}, so that verdict depends on the random "
        f"draw of the resampling: with {a72['other_seeds']['n']} other bootstrap seeds it held in only "
        f"{P('is.Anh72.same')}, and with {big:,} resamples it is a {a72['resamples_200000']['verdict']}",
        f"forecast days 5 to 7 together, gradient boosting's MAE was higher than the fitted power curve's by "
        f"{P('ld.t.Afit.567')} points on the primary test set (95% interval {P('ld.t.Afit.567:ci')}) and by "
        f"{P('ld.td.Afit.567')} ({P('ld.td.Afit.567:ci')}) on the daily 2024 set, "
        f"{'but not' if zero_in('ld.c.Afit.567:ci') and zero_in('ld.cd.Afit.567:ci') else 'NOT but not'} at Hill "
        f"of Towie in 2025 ({P('ld.c.Afit.567')}; {P('ld.c.Afit.567:ci')}) or on the daily 2025 set "
        f"({P('ld.cd.Afit.567')}; {P('ld.cd.Afit.567:ci')})",
        f"the fine-tuned WindFM's was {P('ld.t.AB.567')} points ({P('ld.t.AB.567:ci')}) on the primary test set, "
        f"and its interval {'contained' if all(zero_in(f'ld.{r}.AB.567:ci') for r in ('t', 'td', 'c', 'cd')) else 'did NOT contain'} "
        f"zero on every set",
        f"{P('t.rmse24.A-fit.avg')} at 24 h (95% interval {P('t.rmse24.A-fit.avg:ci')}) on the primary test set, an "
        f"error {P('t.rmse24.A-fit.avg:pct')} lower; over 168 h it "
        f"{'lost' if ci_of('t.rmse168.A-fit.avg:ci')[1] < 0 else 'did NOT lose'} to the curve "
        f"({P('t.rmse168.A-fit.avg')}; {P('t.rmse168.A-fit.avg:ci')}; daily 2024 set {P('td.rmse168.A-fit.avg')}), "
        f"and at Hill of Towie in 2025 it {'tied' if zero_in('c.rmse24.A-fit.hot:ci') else 'did NOT tie'} with it "
        f"at 24 h ({P('c.rmse24.A-fit.hot')}; {P('c.rmse24.A-fit.hot:ci')})",
        f"({P('fl.td.used')} of {P('fl.td.all')} in 2024, {P('fl.cd.used')} of {P('fl.cd.all')} in 2025)",
        f"farm's day-ahead MAE was {P('fl.td.farm.mae24.A')} for gradient boosting, {P('fl.td.farm.mae24.C')} "
        f"for the small transformer and {P('fl.td.farm.mae24.B')} for the fine-tuned WindFM",
        f"fell from {P('fl.td.turb.Afit.24')} for single turbines on the same windows to "
        f"{P('fl.td.farm.Afit.24')} for the farm, and over 168 h it "
        f"{'tied' if zero_in('fl.td.farm.Afit.168:ci') else 'did NOT tie'} with the curve "
        f"({P('fl.td.farm.Afit.168')}; {P('fl.td.farm.Afit.168:ci')})",
        f"within {P('is.nearvalue')} of zero were recomputed with {a72['other_seeds']['n']} "
        f"other bootstrap seeds: gradient boosting's win over gradient boosting without history at 72 h held in "
        f"only {P('is.Anh72.same')}, and with {big:,} resamples it is a {a72['resamples_200000']['verdict']}; the "
        f"small transformer's intervals against gradient boosting on the primary and the daily 2024 windows did not "
        f"overlap in {P('is.ovl.no')}",
        f"rose by {P('ws.rise.fit.t.168')} points, {P('ws.share.t.168')} of gradient boosting's rise "
        f"({P('ws.rise.A.t.168')} points); on the same primary windows the curve's 168 h MAE was "
        f"{P('ws.curve.t.analysis.168')} fed with the analysis of the forecast hours and "
        f"{P('ws.curve.t.issued.168')} fed with the issued forecast",
        f"On {P('tok.n')} validation windows, turning the measured series into WindFM's tokens and back, with no "
        f"forecasting at all, left an MAE of {P('tok.mae24.avg')} and an RMSE of {P('tok.rmse24.avg')}",
    )]
    return study + [(R, p) for p in (
        f"day-ahead MAE rose from {P('sh.mae.stored.C')} to {P('sh.mae.zero.C')}, while gradient boosting's "
        f"stayed between {P('sh.mae.A.min')} and {P('sh.mae.A.max')}",
        f"gradient boosting ({P('sh.share.gap.zero')} of {P('sh.gap.td')} points on the daily 2024 set, "
        f"{P('sh.share.gap.primary')} of {P('sh.gap.t')} on the primary set)",
        late,
        f"{'cannot' if zero_in('ld.t.AB.567:ci') else 'NOT cannot'} be told apart ({P('ld.t.AB.567')}; "
        f"{P('ld.t.AB.567:ci')})",
        f"gradient boosting {'lost' if ci_of('t.rmse168.A-fit.avg:ci')[1] < 0 else 'did NOT lose'} to the fitted "
        f"power curve over 168 h ({P('t.rmse168.A-fit.avg')}; {P('t.rmse168.A-fit.avg:ci')})",
        f"farm's day-ahead MAE was {P('fl.td.farm.mae24.A')} for gradient boosting, {P('fl.td.farm.mae24.C')} "
        f"for the small\n  transformer and {P('fl.td.farm.mae24.B')} for the fine-tuned WindFM",
    )]

def pd_day_month(stamp: str) -> str:
    """'24 March 2024 12:00 UTC' of a timestamp string."""
    from datetime import datetime
    t = datetime.fromisoformat(stamp)
    return f"{t.day} {t:%B %Y %H:%M} UTC"


def one(values):
    """The value that all *values* share."""
    (value,) = set(values)
    return value


# ---------------------------------------------------------------------------
# Check
# ---------------------------------------------------------------------------

def regions(text: str) -> list[tuple[int, int]]:
    """(start, end) character offsets of the text between each START and END marker."""
    out, pos = [], 0
    while (i := text.find(START, pos)) >= 0:
        k = text.index(END, i)
        out.append((i + len(START), k))
        pos = k
    return out


def flexible(passage: str) -> re.Pattern:
    """The passage with any run of whitespace matching any run (line breaks and indents included)."""
    return re.compile(r"\s+".join(re.escape(w) for w in passage.split()))


def check(root: Path = PROJECT_ROOT) -> list[str]:
    """Problems found; an empty list means every number is traced."""
    problems = []
    lines = table_lines()
    by_file = {}
    for file, passage in claims():
        by_file.setdefault(file, []).append(passage)
    settings = [re.compile(re.sub(r" (?![?*+])", r"\\s+", p)) for p in SETTINGS]  # spaces match line breaks
    for file in FILES:
        text = (root / file).read_text()
        covered = np.zeros(len(text), dtype=bool)
        for pattern in [*settings, NOT_CHECKED]:
            for m in pattern.finditer(text):
                covered[m.start():m.end()] = True
        for passage in by_file.get(file, []):
            found = list(flexible(passage).finditer(text))
            if not found:
                problems.append(f"{file}: claim not found: {passage}")
            for m in found:
                covered[m.start():m.end()] = True
        offset = 0
        for line in text.splitlines(keepends=True):
            if line.strip() in lines:
                covered[offset:offset + len(line)] = True
            offset += len(line)
        for a, b in regions(text):
            for m in NUMBER.finditer(text, a, b):
                if not covered[m.start():m.end()].all():
                    line_no = text.count("\n", 0, m.start()) + 1
                    line = text.splitlines()[line_no - 1].strip()
                    problems.append(f"{file}:{line_no}: {m.group()} not traced: {line[:110]}")
    return problems + supplementary_problems(root)


def supplementary_problems(root: Path = PROJECT_ROOT) -> list[str]:
    """docs/supplementary.md's results section against the tables that
    scripts/supplementary_tables.py renders from the server's records; an
    empty list means they are equal."""
    import supplementary_tables as spt  # noqa: E402 (imports torch, so only here)
    text = (root / SUPPLEMENTARY).read_text()
    if spt.BEGIN not in text or spt.END not in text:
        return [f"{SUPPLEMENTARY}: the markers of the results section are missing"]
    section = text.split(spt.BEGIN, 1)[1].split(spt.END, 1)[0]
    rendered = "\n\n" + spt.Tables(spt.sp.SETS["server"]).tables() + "\n"
    if section == rendered:
        return []
    got, want = section.splitlines(), rendered.splitlines()
    i = next((k for k, (g, w) in enumerate(zip(got, want)) if g != w), min(len(got), len(want)))
    line_no = text[:text.index(spt.BEGIN)].count("\n") + 1 + i
    line = got[i].strip() if i < len(got) else "(the section ends here)"
    return [f"{SUPPLEMENTARY}:{line_no}: differs from the tables rendered from the server's records: {line[:110]}"]


def main() -> None:
    problems = check()
    print("\n".join(problems) if problems else "Every number in the checked parts is traced to a stored result.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
