---
name: handoff-brief
description: Create or check a HANDOFF.md. Use when an idea or PRD is being passed to a Project PM, when a new Project PM takes over, or when the user mentions a handoff or change of owner.
---

# Handoff Brief

Let the next owner start correctly without reading the chat history.

## Sender: create HANDOFF.md
1. Use only the confirmed PRD and conversation. Write "Unknown" where there is no answer. Do not guess.
2. Aim for one to two pages. Link to the PRD for detail instead of repeating it.
3. Create the file from the template below with status Draft.
4. Run the "Receiving check" yourself to find gaps first.
5. Ask the Product Owner to approve. Change the status to Approved only after explicit agreement.

## Template
```markdown
# HANDOFF: <project name>

Status: Draft
Approved: <date, filled in after Product Owner approval>
Sources: <locations of PRD.md and IDEA.md>

## In one sentence
<whose problem this solves, and what it is>

## What success looks like
| Metric | Pass threshold | Verification method |
|---|---|---|

## MVP scope
| Feature | Acceptance criterion |
|---|---|

## Out of scope
-

## Decisions already made
| Decision | Reason | Rejected options |
|---|---|---|

## Constraints
<time, cost, data, permissions, privacy, systems to stay compatible with>

## Assumptions
<treated as true for now, but not verified>

## Needs experiment
| Question | Why it matters | If the answer is no |
|---|---|---|

## Open questions
| Question | Who decides | By when |
|---|---|---|

## Suggested first milestone
<the smallest result that can be demonstrated>
```

## Receiver: receiving check
Answer yes or no to each, citing the location in the document:
- [ ] The status is Approved, with a date
- [ ] Every MVP feature has a verifiable acceptance criterion
- [ ] "What success looks like" has metrics, thresholds, and methods
- [ ] Out-of-scope items are stated
- [ ] Assumptions are separate from confirmed facts
- [ ] No requirements contradict each other
- [ ] Every open question blocking the first milestone is resolved

All yes: restate your understanding in five sentences or fewer, give the first step, and wait for the Product Owner to confirm.
Any no: list the gaps and the answers you need. Do not start dispatching.

## Changing owners mid-project
Use the same template and add:
- Current progress, with evidence
- Active Tasks, branches, and worktrees
- Known problems, and approaches that were tried and failed
