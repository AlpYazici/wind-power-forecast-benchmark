#!/usr/bin/env python3
"""
Trace the numbers that README.md and docs/evaluation.md quote for the new
farms (Kelmarsh, Penmanshiel, La Haute Borne) and for the pooled evaluation
to the stored result files under outputs/evaluation/, and those of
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
appear in its file. The script prints what it cannot trace and exits with
status 1.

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

import evaluate_nwp as en  # noqa: E402
import evaluation_tables as et  # noqa: E402
import fit_power_curve as fpc  # noqa: E402
import pooled_evaluation as pe  # noqa: E402
import study_tables as stt  # noqa: E402
from src.data import hot_loader  # noqa: E402
from src.data.turbine_db import get_turbine  # noqa: E402
from src.pipeline.synthetic_power import generate_synthetic_power  # noqa: E402

FILES = ["README.md", "docs/evaluation.md", "docs/study.md"]
START, END = "<!-- check_doc_numbers: start -->", "<!-- check_doc_numbers: end -->"
NUMBER = re.compile(r"(?<![\w.\-])[+−]?\d+(?:[.,]\d+)*%?")
NOT_CHECKED = re.compile(r"`[^`\n]*`|\]\([^)\s]*\)")
HORIZONS = ["24", "48", "72", "168"]
NEW_FARMS = {"kelmarsh": "Kelmarsh", "penmanshiel": "Penmanshiel"}
FARMS = {"hill_of_towie": "Hill of Towie", **NEW_FARMS}


@cache
def j(path: str) -> dict:
    """A stored result file, by its path under outputs/evaluation/ (read once)."""
    return json.loads((PROJECT_ROOT / "outputs" / "evaluation" / path).read_text())


def measured(farm: str, seed: int = 0) -> dict:
    """evaluate.py results by horizon."""
    return j(pe.FILES[seed][farm]["measured"].removeprefix("outputs/evaluation/"))["results"][farm]


def app(farm: str, seed: int = 0) -> dict:
    """The farm's evaluate_app.py result file for sampling seed *seed*."""
    return j(pe.FILES[seed][farm]["app"].removeprefix("outputs/evaluation/"))


def nwp(farm: str, seed: int = 0) -> dict:
    """The farm's evaluate_nwp.py result file for sampling seed *seed*."""
    return j(pe.FILES[seed][farm]["nwp"].removeprefix("outputs/evaluation/"))


def pooled() -> dict:
    """The pooled_evaluation.py result file."""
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

APP_METHODS = {  # key in evaluate_app.py results -> row name in docs/evaluation.md
    "windfm_measured": "WindFM, measured history",
    "windfm_app_clip": "**App, no forecast-hour weather**",
    "windfm_app_n30": "App as coded, first 30 samples (optimistic)",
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
    """Tables of 'The app pipeline on all windows'."""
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
            out.append(f"| {name} | App vs {label} | {metric.upper()} | " + " | ".join(cells) + " |")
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
    """Rows of the power-curve table: the app's library curve and the curve fitted on the reference year."""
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
        lines += "\n".join(et.tables(r, j(pe.FILES[0][farm]["measured"].removeprefix("outputs/evaluation/"))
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
    D, R = "docs/evaluation.md", "README.md"
    H, K, P = measured("hill_of_towie"), measured("kelmarsh"), measured("penmanshiel")
    M = {"hill_of_towie": H, "kelmarsh": K, "penmanshiel": P}
    KN, PN = nwp("kelmarsh")["results"], nwp("penmanshiel")["results"]
    KA, PA = app("kelmarsh")["results"], app("penmanshiel")["results"]
    KR, PR = j("kelmarsh_2024/skill_robustness.json"), j("penmanshiel_2024/skill_robustness.json")
    HR = j("seed_check/skill_robustness.json")
    KAR = j("kelmarsh_2024/app_pipeline/skill_robustness.json")
    PAR = j("penmanshiel_2024/app_pipeline/skill_robustness.json")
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
        return j(pe.FILES[0][farm]["measured"].removeprefix("outputs/evaluation/"))["protocol"][farm]

    def minutes(seed, farm, kind="measured"):
        return j(pe.FILES[seed][farm][kind].removeprefix("outputs/evaluation/"))["wall_time_seconds"] / 60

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

    # docs/evaluation.md, summary at the top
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
        f"{pct_range(cov90(PA, 'windfm_app_n30'))} with the app's 30",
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

    # The app pipeline on all windows, seeds, Hill of Towie and La Haute Borne, caveats
    def crps_list(r, key):
        return " / ".join(f(r[h]["methods"][key]["crps"]) for h in HORIZONS)

    seed_skill_moves = [abs(nsk(nwp(x)["results"], h, ref, met, m)["skill"]
                            - nsk(nwp(x, 1)["results"], h, ref, met, m)["skill"])
                        for x in NEW_FARMS for h in HORIZONS for m in ("windfm", "windfm_app_clip")
                        for ref in pe.NWP for met in ("mae", "rmse", "crps")]
    add(D,
        f"Kelmarsh, measured history {crps_list(KA, 'windfm_measured')}, app {crps_list(KA, 'windfm_app_clip')}, "
        f"climatological\ndistribution {crps_list(KA, 'climatology')}; Penmanshiel, measured history "
        f"{crps_list(PA, 'windfm_measured')}, app {crps_list(PA, 'windfm_app_clip')},\nclimatological distribution "
        f"{crps_list(PA, 'climatology')}",
        f"moved the app's MAE by at most {max(mae_moves(r, 'app_clip') for r in (KAR, PAR)):.3f} MW",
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
        "it beat climatology on MAE up to {} days ahead".format(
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
        f"had a day-ahead MAE of\n  {err('A_app')} against {err('nwp_library')} for the weather through the "
        f"library curve: a skill of\n  {with_ci(skill('A_app vs nwp_library'))} in the farm average",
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
        f"weather through the fitted curve and\n  {err(a)} for A: a tie with the curve ({tie(skill(curve))}) and a "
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
        f"had a\n  day-ahead MAE of {err('B_app')} against {err('nwp_library')} for the weather through the "
        f"library\n  curve: it loses ({tie(skill('B_app vs nwp_library'))})",
        f"Its probabilistic score,\n  {err('B_app', metric='prob')}, beats the library curve's "
        f"{err('nwp_library', metric='prob')}",
        f"It loses to A's app-eligible\n  variant ({tie(skill('B_app vs A_app'))})",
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
        f"C's day-ahead MAE was {err(c)} of rated\n  power (farm average), against {err('nwp_fitted')} for the weather "
        f"through the fitted\n  curve and {err(a)} for A: it beats the curve ({tie(skill(curve))}) and\n  loses to A "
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
        f"had a day-ahead MAE of\n  {err('C_app')} against {err('nwp_library')} for the weather through the library "
        f"curve: a tie\n  ({tie(skill('C_app vs nwp_library'))})",
        f"It beats the library curve at Kelmarsh\n  ({sign('C_app vs nwp_library', 'kelmarsh')}) and Penmanshiel "
        f"({sign('C_app vs nwp_library', 'penmanshiel')}) and loses at Hill of Towie "
        f"({sign('C_app vs nwp_library', 'hill_of_towie')})",
        f"Its probabilistic\n  score, {err('C_app', metric='prob')}, beats the library curve's "
        f"{err('nwp_library', metric='prob')}",
        f"It loses to A's\n  app-eligible variant ({tie(skill('C_app vs A_app'))}) and ties with B's (B's\n  against "
        f"C's: {tie(skill('B_app vs C_app'))})",
        f"from a random start for {epochs}\nepochs",
        f"{c} was chosen: its\nfarm-averaged day-ahead MAE was {mae[c]:.3f}%, against {mae[others[0]]:.3f}% for "
        f"{others[0]} and {mae[others[1]]:.3f}%\nfor {others[1]}",
        f"the mean pinball loss over the {len(cal)} levels",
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
    return problems


def main() -> None:
    problems = check()
    print("\n".join(problems) if problems else "Every number in the checked parts is traced to a stored result.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
