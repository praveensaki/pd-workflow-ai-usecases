"""Score, rank and shortlist AI use cases, and test how stable the ranking is."""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

from .data import FEASIBILITY_COLS, RISK_COLS, VALUE_COLS


def add_dimension_scores(ucs: pd.DataFrame) -> pd.DataFrame:
    """Average the 1-5 sub-scores into value, feasibility and risk."""
    out = ucs.copy()
    out["value"] = out[VALUE_COLS].mean(axis=1)
    out["feasibility"] = out[FEASIBILITY_COLS].mean(axis=1)
    out["risk"] = out[RISK_COLS].mean(axis=1)
    return out


def priority(df: pd.DataFrame, weights: dict) -> pd.Series:
    """Weighted priority on a 0-100 scale.

    Risk is inverted (6 - risk) so that a lower risk gives a higher priority.
    With weights summing to 1, the weighted sum lies between 1 and 5, which is
    rescaled to 0-100.
    """
    raw = (weights["value"] * df["value"]
           + weights["feasibility"] * df["feasibility"]
           + weights["low_risk"] * (6 - df["risk"]))
    return (raw - 1) / 4 * 100


def rank(ucs: pd.DataFrame, weights: dict) -> pd.DataFrame:
    scored = add_dimension_scores(ucs)
    scored["priority"] = priority(scored, weights)
    scored = scored.sort_values(["priority", "value"], ascending=False).reset_index(drop=True)
    scored["rank"] = np.arange(1, len(scored) + 1)
    return scored


def shortlist(ranked: pd.DataFrame, size: int, max_risk: float) -> pd.DataFrame:
    """Highest-priority use cases whose risk is at or below max_risk."""
    eligible = ranked[ranked["risk"] <= max_risk]
    return eligible.head(size).copy()


def weight_variants(base: dict, step: float, max_change: float) -> list[dict]:
    """All weight sets within +/- max_change of the base that still sum to 1."""
    deltas = np.round(np.arange(-max_change, max_change + 1e-9, step), 10)
    variants = []
    for dv, df_ in itertools.product(deltas, repeat=2):
        w = {
            "value": base["value"] + dv,
            "feasibility": base["feasibility"] + df_,
        }
        w["low_risk"] = 1 - w["value"] - w["feasibility"]
        if abs(w["low_risk"] - base["low_risk"]) > max_change + 1e-9:
            continue
        if min(w.values()) < 0:
            continue
        variants.append({k: round(v, 10) for k, v in w.items()})
    return variants


def sensitivity(ucs: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Share of weight variants in which each use case makes the shortlist."""
    sl = config["shortlist"]
    sens = config["sensitivity"]
    variants = weight_variants(config["weights"], sens["step"], sens["max_change"])
    counts = pd.Series(0, index=ucs["uc_id"], dtype=int)
    for w in variants:
        picked = shortlist(rank(ucs, w), sl["size"], sl["max_risk"])["uc_id"]
        counts[picked] += 1
    result = (counts / len(variants)).rename("shortlist_share").reset_index()
    result.columns = ["uc_id", "shortlist_share"]
    result.attrs["n_variants"] = len(variants)
    return result
