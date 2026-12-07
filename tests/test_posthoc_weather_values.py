"""scripts/posthoc_weather_values.py on synthetic Open-Meteo answers."""

import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("posthoc_weather_values", ROOT / "scripts" / "posthoc_weather_values.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

ANSWER = {"latitude": 52.4, "longitude": -0.94, "generationtime_ms": 1.25, "utc_offset_seconds": 0,
          "hourly_units": {"time": "iso8601", "wind_speed_100m": "km/h"},
          "hourly": {"time": ["2024-01-01T00:00", "2024-01-01T01:00"], "wind_speed_100m": [12.5, None],
                     "temperature_2m": [3.1, 2.9]}}


def test_values_checksum_ignores_the_generation_time_and_the_order_of_keys():
    again = copy.deepcopy(ANSWER)
    again["generationtime_ms"] = 87.0
    again["hourly"] = dict(reversed(list(again["hourly"].items())))
    assert m.values_md5(again) == m.values_md5(ANSWER)
    # the file itself is not the same
    assert json.dumps(again) != json.dumps(ANSWER)


def test_values_checksum_changes_with_a_value_or_the_time_axis():
    changed = copy.deepcopy(ANSWER)
    changed["hourly"]["temperature_2m"][1] = 2.8
    assert m.values_md5(changed) != m.values_md5(ANSWER)
    shifted = copy.deepcopy(ANSWER)
    shifted["hourly"]["time"][0] = "2023-12-31T23:00"
    assert m.values_md5(shifted) != m.values_md5(ANSWER)


def test_an_error_answer_has_no_values_checksum(tmp_path):
    path = tmp_path / "e.json"
    path.write_text(json.dumps({"error": True, "reason": "No data is available for this run"}))
    assert m.values_md5(json.loads(path.read_text())) is None
    assert m.describe(path) == {"error": True, "reason": "No data is available for this run"}


def test_describe_and_compare(tmp_path):
    cache, fresh = tmp_path / "cache", tmp_path / "fresh"
    cache.mkdir()
    fresh.mkdir()
    names = {"a.json": ANSWER, "b.json": ANSWER, "c.json": ANSWER}
    for name, answer in names.items():
        (cache / name).write_text(json.dumps(answer))
    record = {"files": {f"data/open_meteo/raw/{n}": m.describe(cache / n) for n in names}}
    assert record["files"]["data/open_meteo/raw/a.json"]["hours"] == 2
    assert record["files"]["data/open_meteo/raw/a.json"]["last"] == "2024-01-01T01:00"
    same = dict(ANSWER, generationtime_ms=99.0)
    other = copy.deepcopy(ANSWER)
    other["hourly"]["wind_speed_100m"][1] = 13.0
    (fresh / "a.json").write_text(json.dumps(same))
    (fresh / "b.json").write_text(json.dumps(other))
    assert m.compare(record, fresh) == {"data/open_meteo/raw/a.json": "same", "data/open_meteo/raw/b.json": "different",
                                        "data/open_meteo/raw/c.json": "missing"}
