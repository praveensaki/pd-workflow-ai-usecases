"""Run the full analysis: validate data, score, shortlist, draw diagrams, write the report.

Usage (from the repository root):
    python scripts/run_analysis.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pdwf import diagrams  # noqa: E402
from pdwf.data import load_config, load_steps, load_use_cases  # noqa: E402
from pdwf.report import build_report  # noqa: E402
from pdwf.scoring import rank, sensitivity, shortlist  # noqa: E402


def main() -> None:
    data, out = ROOT / "data", ROOT / "outputs"
    out.mkdir(exist_ok=True)

    steps = load_steps(data / "workflow_steps.csv")
    ucs = load_use_cases(data / "use_cases.csv", steps)
    config = load_config(data / "weights.json")

    ranked = rank(ucs, config["weights"])
    short = shortlist(ranked, config["shortlist"]["size"], config["shortlist"]["max_risk"])
    sens = sensitivity(ucs, config)
    short_ids = set(short["uc_id"])

    cols = ["rank", "uc_id", "step_id", "use_case", "value", "feasibility", "risk", "priority"]
    ranked[cols].round(2).to_csv(out / "ranked_use_cases.csv", index=False)
    short[cols].round(2).to_csv(out / "shortlist.csv", index=False)

    block = diagrams.mermaid(steps, ucs)
    diagrams.workflow_png(steps, ucs, out / "workflow_map.png")
    diagrams.matrix_png(ranked, short_ids, out / "use_case_matrix.png")
    diagrams.ranking_png(ranked, short_ids, out / "ranking.png")

    report = build_report(steps, ranked, short, sens, config, block)
    (out / "report.md").write_text(report, encoding="utf-8")

    print("Shortlist:")
    for r in short.itertuples():
        print(f"  {r.uc_id}  {r.use_case}  (priority {r.priority:.0f})")
    print(f"Outputs written to {out}")


if __name__ == "__main__":
    main()
