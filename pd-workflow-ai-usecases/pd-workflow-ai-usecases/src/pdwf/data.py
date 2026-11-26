"""Load and validate the workflow and use-case data."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

VALUE_COLS = ["time_saving", "frequency", "quality_impact"]
FEASIBILITY_COLS = ["data_availability", "tool_maturity", "integration_ease"]
RISK_COLS = ["error_consequence", "confidentiality", "verification_difficulty"]
SCORE_COLS = VALUE_COLS + FEASIBILITY_COLS + RISK_COLS

STEP_REQUIRED = ["step_id", "stage", "step", "main_roles", "key_tasks",
                 "information_sources", "inputs_from", "outputs_to", "pain_points"]
UC_REQUIRED = ["uc_id", "step_id", "use_case", "description", *SCORE_COLS, "rationale"]


class DataError(ValueError):
    """Raised when an input file breaks the expected format."""


def split_ids(value) -> list[str]:
    """Turn a cell such as 'S1; S3' into ['S1', 'S3']."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    return [part.strip() for part in str(value).split(";") if part.strip()]


def load_steps(path: str | Path) -> pd.DataFrame:
    steps = pd.read_csv(path, dtype=str)
    missing = [c for c in STEP_REQUIRED if c not in steps.columns]
    if missing:
        raise DataError(f"workflow steps file is missing columns: {missing}")
    if steps["step_id"].duplicated().any():
        raise DataError("duplicate step_id values in workflow steps")
    known = set(steps["step_id"])
    for _, row in steps.iterrows():
        for col in ("inputs_from", "outputs_to"):
            unknown = [s for s in split_ids(row[col]) if s not in known]
            if unknown:
                raise DataError(f"{row['step_id']}.{col} refers to unknown steps {unknown}")
    return steps


def load_use_cases(path: str | Path, steps: pd.DataFrame) -> pd.DataFrame:
    ucs = pd.read_csv(path)
    missing = [c for c in UC_REQUIRED if c not in ucs.columns]
    if missing:
        raise DataError(f"use-case file is missing columns: {missing}")
    if ucs["uc_id"].duplicated().any():
        raise DataError("duplicate uc_id values in use cases")
    unknown = sorted(set(ucs["step_id"]) - set(steps["step_id"]))
    if unknown:
        raise DataError(f"use cases refer to unknown steps {unknown}")
    for col in SCORE_COLS:
        if not pd.api.types.is_numeric_dtype(ucs[col]):
            raise DataError(f"column {col} must be numeric")
        bad = ucs.loc[~ucs[col].between(1, 5), "uc_id"].tolist()
        if bad:
            raise DataError(f"column {col} must be between 1 and 5 (check {bad})")
    return ucs


def load_config(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        config = json.load(fh)
    weights = config["weights"]
    if set(weights) != {"value", "feasibility", "low_risk"}:
        raise DataError("weights must define value, feasibility and low_risk")
    if any(w < 0 for w in weights.values()):
        raise DataError("weights must not be negative")
    if abs(sum(weights.values()) - 1.0) > 1e-9:
        raise DataError("weights must sum to 1")
    return config
