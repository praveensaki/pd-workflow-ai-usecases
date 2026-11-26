# Method

This document explains how the workflow was modelled and how the AI use cases were scored.

## 1. Choosing the example product

The example is an **attachment for a wheel loader**, such as a bucket or a quick coupler. It is a
realistic mechanical product with structural, safety and interface requirements, but it is small
enough to model the whole development workflow in one repository.

## 2. Modelling the workflow

The workflow combines three widely used, publicly documented views of product development:

- the phase structure of a generic product development process (planning, concept development,
  detailed design, testing and refinement, production ramp-up), as described by Ulrich and Eppinger;
- **stage-gate** decision points between phases (Cooper), represented here by the design review;
- **Design FMEA** following the AIAG & VDA FMEA Handbook (2019), and **engineering change
  management** (ECR/ECO) as described in the engineering change literature.

For each of the eight steps, `data/workflow_steps.csv` records:

| Column | Meaning |
|---|---|
| `main_roles` | Who usually does the work |
| `key_tasks` | What is done in the step |
| `information_sources` | Documents and data the step depends on |
| `inputs_from`, `outputs_to` | Hand-overs between steps (used to draw the map, including feedback loops) |
| `pain_points` | Recurring problems, mostly around finding and keeping track of information |

Pain points are where AI use cases come from: each use case in `data/use_cases.csv` targets one
or more pain points of a specific step.

## 3. Scoring the use cases

Each use case gets nine sub-scores on a 1-5 scale, grouped into three dimensions:

| Dimension | Sub-scores (1 = low, 5 = high) |
|---|---|
| **Value** | `time_saving`, `frequency`, `quality_impact` |
| **Feasibility** | `data_availability`, `tool_maturity`, `integration_ease` |
| **Risk** | `error_consequence`, `confidentiality`, `verification_difficulty` |

Each dimension is the mean of its sub-scores. The priority score is

```
priority = w_value * value + w_feasibility * feasibility + w_low_risk * (6 - risk)
```

rescaled from the 1-5 range to 0-100. The default weights are in `data/weights.json`
(value 0.40, feasibility 0.35, low risk 0.25).

`verification_difficulty` is included on purpose: an AI tool only saves time if an engineer can
check its output quickly. A use case where errors are hard to spot carries a hidden review cost.

## 4. Shortlisting

The shortlist holds the highest-priority use cases whose risk is at or below a threshold (3.5 by
default). High-risk use cases are not discarded: the report lists them separately as candidates
for a later evaluation with extra safeguards.

## 5. Sensitivity check

Because the weights are a judgement, the analysis re-runs the shortlist for every weight set
within +/-0.10 of the defaults (in steps of 0.05, always summing to 1). The report shows how often
each use case makes the shortlist. A use case that stays on the shortlist across all variants is
a robust choice.

## 6. Limitations

- The workflow is a generic model from public sources, not any company's real process.
- The scores are the author's judgements, each with a written rationale. They are meant to be
  reviewed and adjusted together with practising engineers, which is why all inputs are plain CSV
  and JSON files.
- AI tools change quickly, so `tool_maturity` should be re-scored over time.

## References

- Ulrich, K. T. and Eppinger, S. D. *Product Design and Development*. McGraw-Hill.
- Cooper, R. G. (1990). Stage-gate systems: a new tool for managing new products. *Business Horizons*, 33(3).
- AIAG and VDA (2019). *FMEA Handbook: Design FMEA, Process FMEA, Supplemental FMEA for Monitoring and System Response*.
- Jarratt, T. A. W., Eckert, C. M., Caldwell, N. H. M. and Clarkson, P. J. (2011). Engineering change: an overview and perspective on the literature. *Research in Engineering Design*, 22(2).
- ISO 20474-1. *Earth-moving machinery — Safety — Part 1: General requirements*.
