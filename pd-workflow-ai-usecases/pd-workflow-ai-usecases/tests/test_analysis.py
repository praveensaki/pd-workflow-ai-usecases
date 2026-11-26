import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pdwf.data import DataError, load_config, load_steps, load_use_cases, split_ids  # noqa: E402
from pdwf.scoring import add_dimension_scores, priority, rank, shortlist, weight_variants  # noqa: E402

DATA = ROOT / "data"


@pytest.fixture
def steps():
    return load_steps(DATA / "workflow_steps.csv")


@pytest.fixture
def ucs(steps):
    return load_use_cases(DATA / "use_cases.csv", steps)


@pytest.fixture
def config():
    return load_config(DATA / "weights.json")


def test_split_ids():
    assert split_ids("S1; S3 ;") == ["S1", "S3"]
    assert split_ids(float("nan")) == []


def test_every_step_has_a_use_case(steps, ucs):
    assert set(steps["step_id"]) == set(ucs["step_id"])


def test_out_of_range_score_is_rejected(tmp_path, steps):
    bad = pd.read_csv(DATA / "use_cases.csv")
    bad.loc[0, "time_saving"] = 7
    path = tmp_path / "bad.csv"
    bad.to_csv(path, index=False)
    with pytest.raises(DataError):
        load_use_cases(path, steps)


def test_unknown_step_reference_is_rejected(tmp_path):
    bad = pd.read_csv(DATA / "workflow_steps.csv", dtype=str)
    bad.loc[0, "outputs_to"] = "S99"
    path = tmp_path / "bad.csv"
    bad.to_csv(path, index=False)
    with pytest.raises(DataError):
        load_steps(path)


def test_priority_bounds():
    best = pd.DataFrame({"value": [5.0], "feasibility": [5.0], "risk": [1.0]})
    worst = pd.DataFrame({"value": [1.0], "feasibility": [1.0], "risk": [5.0]})
    w = {"value": 0.4, "feasibility": 0.35, "low_risk": 0.25}
    assert priority(best, w).iloc[0] == pytest.approx(100)
    assert priority(worst, w).iloc[0] == pytest.approx(0)


def test_lower_risk_gives_higher_priority():
    df = pd.DataFrame({"value": [3.0, 3.0], "feasibility": [3.0, 3.0], "risk": [2.0, 4.0]})
    p = priority(df, {"value": 0.4, "feasibility": 0.35, "low_risk": 0.25})
    assert p.iloc[0] > p.iloc[1]


def test_rank_is_sorted(ucs, config):
    ranked = rank(ucs, config["weights"])
    assert ranked["priority"].is_monotonic_decreasing
    assert list(ranked["rank"]) == list(range(1, len(ranked) + 1))


def test_shortlist_respects_risk_and_size(ucs, config):
    ranked = rank(ucs, config["weights"])
    sl = config["shortlist"]
    short = shortlist(ranked, sl["size"], sl["max_risk"])
    assert len(short) == sl["size"]
    assert (short["risk"] <= sl["max_risk"]).all()


def test_dimension_scores_are_means(ucs):
    scored = add_dimension_scores(ucs)
    row = scored.iloc[0]
    assert row["value"] == pytest.approx((row["time_saving"] + row["frequency"] + row["quality_impact"]) / 3)


def test_weight_variants_sum_to_one(config):
    variants = weight_variants(config["weights"], 0.05, 0.1)
    assert config["weights"] in variants
    assert all(abs(sum(v.values()) - 1) < 1e-9 for v in variants)
    assert all(min(v.values()) >= 0 for v in variants)
