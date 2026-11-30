---
name: review-by-questioning
description: >-
  Review PR claims through one to three focused plain-language questions, verify the answers,
  and uncover implementation gaps. Use for question-led PR walkthroughs or targeted scrutiny
  of a change summary; also supports evaluating which question sets improve review.
---

# Question-led Review

Treat a PR description as a set of claims to examine, not an implementation oracle.
Use a curious outside-reader perspective: unclear terms, seemingly simple changes and plausible
confusion can expose assumptions that a checklist or an approving explanation misses.
Do not feign ignorance, manufacture objections or assume that every claim hides a bug.

## Select the claim and questions

Establish the exact PR revision and the requested scope. If the description is incomplete,
inspect the changed-file inventory for consequential changes it omits. Do not change an active
checkout to do this. Keep the questions tied to an actual claim or reachable behavior.

Ask **one to three questions per round**, normally about one claim or a closely related pair.
Count independent requests, not question marks; do not hide a checklist inside one question.
If asked only for questions, stop there. In an interactive review, let the person answer before
pursuing a dependent question. If asked to investigate, answer from the artifacts yourself.

Before detailed investigation, state the selected claim and questions briefly. For adaptive
follow-ups, state the next question when the answer makes it relevant. This records what guided
the review rather than presenting questions reconstructed from findings afterward.

Choose questions for information gain, rather than using the same three every time:

- Clarify an overloaded term, the input/output or the responsible decision owner.
- Separate a relocation from a behavior change; examine necessity, value and trade-offs.
- Check what existing behavior remains active alongside the change and how they interact.
- Follow a concrete consequence across a failure, time, version or consumer boundary.
- Ask which assertion, example or observation establishes the claimed behavior.

Use the optional [question families](references/question-families.md) when choosing a set.
Keep questions short, specific and answerable. A plain question is often enough:
"When you say mapper, what does it take in and produce?"
A skeptical question should identify a real assumption, not suggest its desired answer.

## Answer, then test the answer's implications

Distinguish what the author intended, what the code does and what the evidence demonstrates.
Trace the relevant entrypoint through the consequential result and its caller. Where useful,
show one input that should preserve the outcome and one contrast that should change it.
A helper test, simulated response and released-client observation establish different things.

Do not finish at a plausible explanation. Use the answers to choose a specific closure probe:
"What could fail after the write has succeeded, and what would the person see?"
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

When earlier review results are available, distinguish new findings from known issues and
reconfirmed limits. A resolved concern is useful evidence, but is not another discovered bug.
Deduplicate findings by root cause. State uncertainty; do not promote a possibility into a fact.
Tests that pass while asserting an undesirable outcome do not establish the intended contract.
Give the smallest useful correction or check, without adding unrelated capabilities.

## Report and stop

Present the selected claim, questions and grounded answers at the requested level of detail.
Lead with material findings when investigating. Explain the user-visible consequence, source
location, evidence limit and next action. Report no actionable finding when that is the result.
Do not turn a short question round into an exhaustive checklist or an unsolicited full review.
This technique supplements implementation review; summary coverage alone cannot clear a PR.

Review is read-only unless changes are requested. Do not post questions or findings externally,
edit the PR, change source, run paid experiments or delegate without applicable authorization.
Question-only work does not authorize tests. Use the task's testing rules for permitted checks.

## Refine the technique

Use [evaluation and ranking](references/evaluation.md) when comparing question types or sets.
Keep raw case packets separate from adjudication keys. Ground and deduplicate findings before
counting them; report important misses and false alarms as well as useful discoveries.
The [worked example](references/worked-example.md) is retrospective calibration, not a blind test.
