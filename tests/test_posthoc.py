"""src/study/posthoc.py on synthetic records and per-window sums."""

import json

import numpy as np
import pytest

from src.study import posthoc

sc = posthoc.sc
FARMS = ["hill_of_towie", "kelmarsh"]


def record(**changes):
    out = {"command": "python x.py", "git_commit": "a" * 40, "git_dirty": False, "inputs_md5": {"f": "1"},
           "value": 1.5, "nested": {"seconds": 12, "kept": [1, 2]}}
    return {**out, **changes}


def test_write_keeps_a_record_that_differs_only_in_the_run(tmp_path):
    path = tmp_path / "r.json"
    assert posthoc.write(path, record())
    text = path.read_text()
    assert not posthoc.write(path, record(command="python other.py", git_commit="b" * 40, git_dirty=True,
                                          nested={"seconds": 99, "kept": [1, 2]}))
    assert path.read_text() == text


def test_write_replaces_a_record_whose_content_changed(tmp_path):
    path = tmp_path / "r.json"
    posthoc.write(path, record())
    assert posthoc.write(path, record(value=2.5))
    assert json.loads(path.read_text())["value"] == 2.5
    assert posthoc.write(path, record(inputs_md5={"f": "2"}))  # another input is another record


def test_sums_divide_by_rated_power():
    target = np.array([[1.0, 2.0, 3.0]])
    median = np.array([[2.0, 2.0, 1.0]])
    s = posthoc.sums(median, target, 2.0, slice(0, 2))
    assert s["abs"][0] == pytest.approx(0.5) and s["sq"][0] == pytest.approx(0.25)
    assert posthoc.sums(median, target, 1.0)["abs"][0] == pytest.approx(3.0)


def synthetic(seed=1, n=56, shift=0.3):
    rng = np.random.default_rng(seed)
    sums, block = {}, {}
    for f in FARMS:
        y = rng.uniform(2, 6, n)
        sums[f] = {"x": {"abs": y - shift + rng.normal(0, 0.5, n)}, "y": {"abs": y}}
        block[f] = np.arange(n) // 4
    return sums, block


def test_skill_with_the_study_seed_is_the_scorers():
    sums, block = synthetic()
    mine = posthoc.skill(sums, block, FARMS, "x", "y", "abs", 24, False)
    theirs = sc.skill(sums, block, FARMS, "x", "y", "abs", 24, False)
    assert mine == theirs
    other = posthoc.skill(sums, block, FARMS, "x", "y", "abs", 24, False, seed=7)
    assert other["farm_average"]["skill"] == mine["farm_average"]["skill"]
    assert other["farm_average"]["ci95"] != mine["farm_average"]["ci95"]
    assert sc.SEED == 0 and sc.pe.ev.N_BOOTSTRAP == posthoc.RESAMPLES  # restored after the call


def test_skill_with_more_resamples_uses_them():
    sums, block = synthetic()
    seen = []
    real = sc.pe.resampled_sums

    def spy(*args, **kwargs):
        out = real(*args, **kwargs)
        seen.append(out.shape[0])
        return out

    with pytest.MonkeyPatch.context() as m:
        m.setattr(sc.pe, "resampled_sums", spy)
        posthoc.skill(sums, block, FARMS, "x", "y", "abs", 24, False, resamples=5000)
    assert seen and set(seen) == {5000}


def test_difference_is_the_farm_average_of_mae_differences():
    sums, block = synthetic()
    flat = {f: {m: sums[f][m]["abs"] for m in ("x", "y")} for f in FARMS}
    d = posthoc.difference(flat, block, FARMS, "x", "y", 24)
    expected = 100 * np.mean([(flat[f]["x"].sum() - flat[f]["y"].sum()) / (24 * len(block[f])) for f in FARMS])
    assert d["difference"] == pytest.approx(expected)
    assert d["ci95"][0] < d["difference"] < d["ci95"][1]
    assert d["interval"] == "below 0"
    same = posthoc.difference({f: {"x": flat[f]["y"], "y": flat[f]["y"]} for f in FARMS}, block, FARMS, "x", "y", 24)
    assert same["difference"] == 0 and same["ci95"] == [0.0, 0.0] and same["interval"] == "contains 0"


def test_difference_draws_the_blocks_skill_draws():
    """The interval of the difference comes from the same resampled blocks as the skill's."""
    sums, block = synthetic(shift=0.0)
    flat = {f: {m: sums[f][m]["abs"] for m in ("x", "y")} for f in FARMS}
    calls = []
    real = sc.pe.resampled_sums

    def spy(cols, blocks, strata, seed):
        calls.append((sorted(blocks), strata, seed))
        return real(cols, blocks, strata, seed)

    with pytest.MonkeyPatch.context() as m:
        m.setattr(sc.pe, "resampled_sums", spy)
        posthoc.difference(flat, block, FARMS, "x", "y", 24)
        posthoc.skill(sums, block, FARMS, "x", "y", "abs", 24, False)
    assert calls[0] == calls[-1]
