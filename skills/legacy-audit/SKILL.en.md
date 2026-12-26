---
name: legacy-audit
description: Audit an existing project, establish a baseline and validation standard, and plan small optimizations. Use when the user wants to optimize, refactor, speed up, reduce technical debt, or take over an old project.
---

# Legacy Audit

Audit first, set the standard second, change code last. Without a validation standard, do not start optimizing.

## Phase 1: Audit (read-only)
Do not modify product code in this phase.

1. **Confirm the goal**: what matters most to the Product Owner? Speed, stability, cost, maintainability, or development efficiency? Pick only one or two.
2. **Confirm it runs**: install, build, and test by following the documentation. Record failures without fixing them along the way.
3. **Take inventory**:
   - Main modules, entry points, external dependencies, and data flow
   - What tests cover, and critical paths without tests
   - Files that are both complex and frequently changed
   - Outdated dependencies or those with known vulnerabilities
   - Places where documentation and code disagree
4. **Measure the baseline**: record the command, environment, data size, and number of runs for every figure. Measure performance at least three times and report the median and range.

Create `docs/management/AUDIT.md`:
```markdown
# Audit: <project name> (<date>, commit <hash>)

## Conclusion
<three sentences at most: biggest problem, best first step, what to leave alone>

## Baseline
| Metric | Current value | Command | Environment |
|---|---|---|---|

## Findings
| Problem | Evidence (file or output) | Impact | Risk | Effort |
|---|---|---|---|---|

## Unexplained design choices to ask about
-
```

Strange-looking code may have a reason. Check the Git history first, then ask. Do not assume it is a mistake.

## Phase 2: Set the validation standard (gate)
Based on the baseline, write in `docs/management/VALIDATION.md`:
| Metric | Baseline | Pass threshold | Metrics that must not get worse | Command |
|---|---|---|---|---|

- Continue only after Product Owner approval.
- If there is no reliable way to verify, add tests or measurement tools first. Do not start optimizing.
- If the approach is uncertain, validate it with `research-experiment` before scheduling it.

## Phase 3: Prioritize
Score each item from 1 to 3 on impact, risk, and effort.
- Do first: high impact, low risk, low effort
- Add tests, then do: high impact, high risk
- Do not do: low impact, however easy

Propose at most five items for the Product Owner to choose from. Put the rest in BACKLOG.md.
Do not recommend a full rewrite unless you can explain why incremental change will not work, and get approval.

## Phase 4: Change in small steps
Each Task improves one thing:
1. If the area has no tests, first write tests that pin down current behavior, including odd behavior.
2. Make the change without altering external behavior. Get separate approval if behavior must change.
3. Run the full test suite, then measure again with the same command and environment as the baseline.
4. If nothing improved, or another metric clearly got worse, revert and record the result.

## Done when
- [ ] The threshold in VALIDATION.md is met
- [ ] All existing tests pass
- [ ] Before and after figures exist, measured the same way
- [ ] Rollback steps are described
- [ ] AUDIT.md and BACKLOG.md are updated

Report format: `<metric>: <before> → <after> (<command>, median of <n> runs)`

Stop when the agreed target is reached. Do not optimize forever.
