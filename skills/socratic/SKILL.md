---
name: socratic
description: >-
  Review PRs, design docs, and change summaries by examining their claims through one to three
  focused plain-language questions, verifying answers against evidence, and tracing implications
  to uncover hidden assumptions or gaps; also supports evaluating which question sets improve
  review.
---

# Socratic

Treat a PR description, design doc or change summary as a set of claims to examine, not an
implementation oracle. Use a curious outside-reader perspective: plain questions about unclear
terms, seemingly simple changes and implied guarantees expose assumptions that checklists and
approving explanations miss. Do not feign ignorance, play dumb, manufacture objections or assume
that every claim hides a bug.

## Select the claim and questions

Establish the exact revision or document version and the requested scope. If a PR description is
incomplete, inspect the changed-file inventory for consequential changes it omits without
changing an active checkout. Keep every question tied to an actual claim or reachable behavior.

Ask **one to three questions per round**, normally about one claim or a closely related pair.
Count independent requests, not question marks; do not hide a checklist inside one question.
If asked only for questions, stop there. In an interactive review, let the person answer before
pursuing a dependent question. If asked to investigate, answer from the artifacts yourself.

Before detailed investigation, state the selected claim and questions briefly. For adaptive
follow-ups, state the next question when the answer makes it relevant. This records what guided
the review rather than presenting questions reconstructed from findings afterward.

Choose questions for information gain, rather than using the same three every time:

- Pin down a fuzzy or overloaded label ("safe", "idempotent", "mapper", "normalized") to its
  concrete inputs, outputs and decision owner before debating correctness.
- Separate a relocation from a behavior change; examine necessity, value and trade-offs.
- Check what existing behavior remains active alongside the change and how they interact.
- Follow a concrete consequence across a failure, time, version or consumer boundary.
- Ask which assertion, example or observation establishes a universal or quantitative claim.

Use the optional [question families](references/question-families.md) when choosing a set.
Keep questions short, specific and answerable. A plain question is often enough:
"When you say mapper, what does it take in and produce?"
A skeptical question should surface a real assumption, not suggest its desired answer.

## Answer, then test what must follow

Distinguish what the author intended, what the code does and what the evidence demonstrates.
Trace the relevant entrypoint through the consequential result and its caller. For universal
claims ("always", "never", "preserves behavior", "for all users"), pair one boundary case that
must hold with the smallest counterexample that would falsify the claim if an assumption failed.
A helper test, simulated response and released-client observation establish different things.

Do not stop at a plausible explanation. Take the answer as true for a moment and follow one
consequence that must also hold:
"If `saveAndShow` only returns false on a failed save, what happens when the save commits and
the follow-up read throws?"
or "Which part of that compatibility claim have we actually exercised?"
An open "What have we missed?" can help, but must not substitute for tracing the implication.
Follow-ups still count within the round's three-question limit; start another round explicitly.

Classify each result before calling it a finding:

| Result | Required distinction |
| --- | --- |
| Bug | Expected behavior, reachable contrary behavior and code/test grounding |
| Evidence gap | What remains unproved and the smallest useful check; not an invented defect |
| Scope or policy choice | Added behavior, authority and trade-off; not automatically a defect |
| Wording problem | A misleading claim or term; no assertion that the implementation is broken |
| Resolved concern | Evidence explains why the suspected problem does not occur |

Reaching a clear boundary of what is and is not proved is a valid outcome. When earlier review
results are available, distinguish new findings from known issues and reconfirmed limits. A
resolved concern is useful evidence, not another discovered bug. Deduplicate findings by root
cause. State uncertainty; do not promote a possibility into a fact. Tests that pass while
asserting an undesirable outcome do not establish the intended contract. Give the smallest
useful correction or check, without adding unrelated capabilities.

## Report and stop

Present the selected claim, questions and grounded answers at the requested level of detail.
Lead with material findings when investigating. Explain the user-visible consequence, source
location, evidence limit and next action. Report no actionable finding when that is the result.
Do not turn a short question round into an exhaustive checklist or an unsolicited full review.
This technique supplements implementation review; summary coverage alone cannot clear a change.

Review is read-only unless changes are requested. Do not post questions or findings externally,
edit the PR, change source, run paid experiments or delegate without applicable authorization.
Question-only work does not authorize tests. Use the task's testing rules for permitted checks.

## Refine the technique

Use [evaluation and ranking](references/evaluation.md) when comparing question types or sets.
Keep raw case packets separate from adjudication keys. Ground and deduplicate findings before
counting them; report important misses and false alarms as well as useful discoveries.
The [worked example](references/worked-example.md) is retrospective calibration, not a blind test.
