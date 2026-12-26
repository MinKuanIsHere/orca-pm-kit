---
name: research-experiment
description: Design, run, and record a technical experiment or proof of concept with a stop condition. Use when the answer is unknown, approaches need comparing, feasibility needs checking, or the user asks whether something would work.
---

# Research Experiment

Get a trustworthy answer at the lowest cost. Proving that something does not work is also a successful experiment.

## Before running: write the plan
Create `docs/experiments/Exxx-<slug>.md` and run it only after approval:
```markdown
# Exxx: <question>

Status: Planned

## Decision this informs
<What will the result change? If it changes nothing, do not run it.>

## Hypothesis
<If we do X, metric Y will change by Z, because...>

## Comparison
<the simplest baseline, or the current approach>

## Metrics and thresholds
| Metric | Adopt threshold | Reject threshold |
|---|---|---|

## Data
<source, size, split, possible leakage>

## Limits
Time:
Runs:
Cost or quota:

## Fixed conditions
<commit, model version, parameters, random seed, environment>
```

If the project already has a VALIDATION.md, reuse its metrics and methods so results are directly comparable.

Do not change thresholds after seeing results. If a change is needed, create a new experiment and explain why.

## Run
1. Run the whole pipeline on a very small dataset first to confirm the measurement is correct.
2. Run the baseline first.
3. Change one factor at a time.
4. If results are random, repeat them and record the mean and variation. Do not report only the best run.
5. Keep raw output and commands so others can reproduce the result.

Keep the code on its own branch, named with the `exp/` prefix. It may be rough, but the result must be reproducible.

## Stop conditions
Stop and report when any of these is true:
- The time, run, or cost limit is reached
- Results are already below the reject threshold
- The data or measurement is flawed and the results cannot be trusted
- Three consecutive adjustments brought no clear progress

Do not extend on your own. If more resources are needed, explain what new information they would bring and let the Product Owner decide.

## Conclusion
Add to the same file:
```markdown
## Results
| Approach | Metric | Runs | Variation |
|---|---|---|---|

## Conclusion: Adopt / Reject / Insufficient evidence
<two or three sentences against the original thresholds>

## Limitations
<conditions under which this result may not hold>

## Next step
-
```

- Keep "what was observed" separate from "how you interpret it".
- Record failed approaches too, with the reason.
- Cite the source of any paper or document. Do not cite what you have not read.

## Moving into the product
When the conclusion is Adopt:
1. Ask the Product Owner for approval.
2. Open a separate delivery Task and reimplement to product standards.
3. Use the results as a reference for thresholds. Updating VALIDATION.md requires approval again.
4. If it improves an existing feature, return to the prioritization phase of `legacy-audit`.
