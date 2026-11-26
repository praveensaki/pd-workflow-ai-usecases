# Product Development Workflow Mapping and AI Use-Case Analysis

Where in a mechanical product development workflow can AI-enabled tools actually help, and which
use cases should be evaluated first?

This project maps the development workflow for a **wheel loader attachment**, from requirements to
engineering change, identifies 14 candidate AI use cases from the pain points in each step, scores
them for value, feasibility and risk, and selects a shortlist for hands-on tool evaluation. A
sensitivity check shows how much the shortlist depends on the chosen weights.

![Workflow map](outputs/workflow_map.png)

## Result

| Rank | Use case | Workflow step | Priority |
|---|---|---|---|
| 1 | Design review summary and action list | Design review | 72 |
| 2 | Requirement extraction from specifications | Requirements | 71 |
| 3 | Requirement quality check | Requirements | 66 |
| 4 | Standards question answering | Requirements | 60 |

All four stay on the shortlist in every weight variant tested. Engineering change impact assessment
has the highest expected value of all use cases but also high risk and low feasibility, so it is
listed as a candidate for later evaluation with extra safeguards rather than a first pilot.

Full results: [outputs/report.md](outputs/report.md)

![Value vs feasibility](outputs/use_case_matrix.png)

## Repository structure

```
data/
  workflow_steps.csv   8 workflow steps: roles, tasks, information sources, hand-overs, pain points
  use_cases.csv        14 AI use cases with 1-5 sub-scores and a written rationale
  weights.json         scoring weights, shortlist size, risk threshold, sensitivity settings
src/pdwf/
  data.py              loading and validation of the input files
  scoring.py           dimension scores, priority, ranking, shortlist, sensitivity check
  diagrams.py          workflow map (PNG and Mermaid) and charts
  report.py            Markdown report
scripts/run_analysis.py  runs everything and writes outputs/
tests/                   pytest tests
docs/method.md           method, scoring model, limitations and references
outputs/                 generated results (report, CSVs, figures)
```

## How to run

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/run_analysis.py     # writes everything in outputs/
python -m pytest                   # runs the tests
```

To try other assumptions, edit the scores in `data/use_cases.csv` or the weights in
`data/weights.json` and run the script again. The input files are validated: scores must be
1-5, step references must exist and weights must sum to 1.

## Method in short

1. **Workflow model** built from public sources on product development (phase model, stage-gate,
   AIAG & VDA Design FMEA, engineering change management).
2. **Use cases** derived from the pain points recorded for each step.
3. **Scoring**: value (time saving, frequency, quality impact), feasibility (data availability,
   tool maturity, integration ease) and risk (error consequence, confidentiality, difficulty of
   verifying the output), each 1-5.
4. **Priority** = 0.40 x value + 0.35 x feasibility + 0.25 x (6 - risk), on a 0-100 scale.
5. **Shortlist** of the top four use cases with risk at or below 3.5.
6. **Sensitivity check** over all weight sets within +/-0.10 of the defaults.

See [docs/method.md](docs/method.md) for details.

## Limitations

The workflow is a generic model based on public descriptions, not a company's internal process,
and the scores are the author's judgements with a written rationale for each. They are meant to be
reviewed with practising engineers. The next step is to evaluate the shortlisted use cases with real
AI tools, scoring output quality, usability, workflow fit and the effort needed to verify the output.

## License

MIT
