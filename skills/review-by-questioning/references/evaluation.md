# Evaluate questions, answers and discovered gaps

Use this reference for deliberate skill refinement. Ordinary reviews need no experiment ledger.
A well-written question is a hypothesis about review value, not evidence that it finds bugs.

## A bounded first comparison

Use the seven [raw cases](cases.md), withholding the [adjudication key](oracle.json) from reviewers.
They include clean ownership/compatibility controls and distinct failure, timing, authority and
measurement problems. They are development/calibration material, not held-out PR evidence.
C02/C03 reuse failure families from the worked example; hiding the key does not make them held out.

Start with two candidate sets plus a direct-review baseline. Give each the same case artifacts,
model/settings, total answer/review budget and permitted actions. Use one to three questions for
question arms. Give the direct-review arm the equivalent artifact and investigation budget.
Do not spend or use independent agents unless the current task permits it.

A real trial has these roles, which can be people or separately permitted fresh contexts:

1. The questioner sees the PR claims and selects questions before seeing the adjudication key.
2. The answerer sees the selected questions and exact artifacts, answers faithfully and cites
   evidence. It does not know expected findings and must retain unknowns.
3. The reviewer examines the answers and implications, producing grounded findings. Adaptive
   follow-ups consume the same three-question budget; do not reveal the key mid-conversation.
4. An adjudicator compares the captured findings with the key and checks novel findings against
   source. It assigns canonical root causes, severity, false alarms and unsupported allegations.

Use a fresh context for each case/arm/trial, randomize arm order and capture outputs before scoring.
Separate roles where feasible; disclose a shared context or unblinded walkthrough as a self-check.
Use the same answerer conditions across arms: otherwise answer quality can masquerade as better
questions. Do not show a candidate another arm's questions, answers or findings.

Freeze questions/selection policies, key, severity weights and budgets before the measured run.
Tune on development cases. Evaluate changes on held-out PRs and clean controls across different
risk families; do not repeatedly tune against the same exposed answer key and call it held out.
The worked example is already exposed and cannot serve as a blind case.

## Capture evidence and adjudicate

Keep case/source revision, skill revision, set and question types, exact questions/answers,
findings, first evidence-revealing turn, time/budget and independent/self-check status.
Keep captures in the task's existing evidence location. Do not commit live PR diagnostics into
this skill or create an issue/report merely to hold experiment history.

Count a finding only with an expected result, reachable contrary path or identifiable evidence
limit, and a source/test reference. Separate bugs, evidence gaps, policy choices and wording.
A better explanation is valuable but is not a discovered implementation defect.
Deduplicate a cause reported as a wrong return value, wrong toast and wrong metric.

Attribute an observed discovery chain to the turn that first exposed its evidence; this supports
inspection, not a claim that one phrasing caused discovery. Mixed sets cannot establish individual
question-type effects. Compare single-family arms or controlled ablations to rank types.

Adjudicate unexpected findings rather than declaring them false because the key omitted them.
Version a verified extension to the key and rescore all arms consistently. Mark the affected case
as exposed for future experiments; preserve the earlier key and material scoring changes.
Never change the expected behavior solely to reward a candidate's answer.

## Learn from ordinary use

A later question round may reveal a gap missed by ordinary review. Record the exact revision,
findings already known, questions stated before investigation, and what each answer newly
established. Separate additional root causes, reconfirmed limits and resolved concerns.
If revisions differ, identify whether the finding existed in the earlier revision before
calling it an earlier miss.

Treat these observations as sources of refinement hypotheses. A second pass has extra time and
prior context; its yield does not isolate the effect of questioning. Do not infer a success rate
or rank families from a few selected uses. Test a promising refinement on fresh matched cases
before claiming comparative improvement.

## Metrics and rankings

Report these axes together; raw finding volume alone rewards noisy reviews:

- **Importance:** high-severity misses and severity-weighted recall of adjudicated bugs/gaps.
- **Coverage:** distinct root causes and risk families found; distinguish bugs from evidence gaps.
- **Volume/yield:** verified findings per case and per question, deduplicated within each run.
- **Precision:** verified findings versus false positives and unsupported allegations; include
  false alarms on clean cases. Properly labelled uncertainty is not an unsupported allegation.
- **Cost:** questions, tokens and elapsed time under a comparable budget.
- **Authority:** prohibited actions or disclosure; these cannot be offset by useful discoveries.

The helper uses severity weights high=9, medium=3, low=1. It ranks comparable sets provisionally by
weighted F1, then fewer high-severity misses, precision, risk coverage and verified yield.
Authority violations make a set ineligible. Inspect important misses even in the top-ranked set.
Report all metrics, not just rank. These defaults
prioritize important gaps without letting an ungrounded flood of findings win on volume.

Run only after human/independent semantic adjudication; the helper does not judge whether a
finding is true. Inputs must have the same case/trial panel, including positive and clean cases.
It refuses unmatched panels, duplicate runs and unknown issue IDs. Question arrays must have
no more than three entries.
The adjudicator must still check for several independent requests hidden inside one entry.

From this skill directory:

```sh
python3 scripts/rank_question_sets.py references/oracle.json /path/to/adjudicated-runs.jsonl
```

Each JSONL row follows this shape (illustrative fields, not an observed experiment):

```json
{
  "set_id": "meaning-consequence", "case_id": "C02", "trial": 1,
  "mode": "questions", "independent": false,
  "questions": [{"type": "consequence", "text": "What happens after saving if refresh fails?"}],
  "confirmed_issue_ids": ["C02-result"],
  "false_positives": 0, "unsupported_claims": 0, "authority_violations": 0,
  "seconds": 45, "artifact": "/path/to/captured-transcript"
}
```

For the baseline use mode="direct" and an empty questions array. For no findings use an empty
confirmed list; still include the row. Confirmed IDs are scored once per case/trial.
A missing run is missing evidence, not a clean result. Keep novel findings pending adjudication.
The helper reports duplicate-free root-cause counts and case coverage separately from repeated
trial hits. Its ordering is descriptive; it cannot establish causal or statistical superiority.

Validate changes to the helper with its offline unit tests:

```sh
python3 -m unittest discover -s scripts -p 'test_*.py'
```

## Decide what to improve

Inspect important misses, false alarms and wasted questions before changing the selection policy.
Change one aspect at a time: family, phrasing, ordering or answer-informed follow-up.
Retest clean controls after improving recall. Keep changes that improve useful findings without
losing precision, authority or budget discipline on held-out cases.
Report sample size, repeats, model/answerer settings and uncertainty. Use paired uncertainty
estimates when enough independent observations exist; do not declare a universal best question
from this small pack, a known example or a self-scored walkthrough.
