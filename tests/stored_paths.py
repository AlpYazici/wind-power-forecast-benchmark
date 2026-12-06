"""The benchmark's result files were written before their folders were renamed
(docs/study_protocol.md, Changes, 6 December 2026: the files renamed after
scoring). The paths they record are the old ones; current() maps them to the
current tree so that a recomputed file can be compared with a stored one."""

import json

OLD_TO_NEW = [
    ("outputs/evaluation/", "outputs/benchmark/"),
    ("app_pipeline_hot2020/", "weather_history_hot2020/"),
    ("/app_pipeline/", "/weather_history/"),
    ("seed_check/app_seed1/", "seed_check/weather_history_seed1/"),
    ("results_app_pipeline.json", "results_weather_history.json"),
]


def current(stored):
    """*stored* (parsed JSON) with every old path replaced by the current one."""
    text = json.dumps(stored)
    for old, new in OLD_TO_NEW:
        text = text.replace(old, new)
    return json.loads(text)
