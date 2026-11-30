---
name: audit-state-machines
description: >-
  Audit a codebase or subsystem to map local and higher-order state machines and cross-machine
  seams, prove reachable invalid states or transitions with minimal failing tests, group
  confirmed bugs into prioritized draft issues, and derive boundary-level architectural remedies.
disable-model-invocation: true
---

# Audit State Machines

Map how a codebase manages state — both inside individual components and across end-to-end seams —
prove which invalid states or transitions are truly reachable, group confirmed defects into
root-cause draft issues, and derive evidence-backed architectural remedies.

## Scope and discovery (read-only)

Record the target repository, revision, included scope, and explicit exclusions. Before analyzing
code, discover existing architecture docs, documented invariants, ADRs, issue-writing conventions,
and local test/emulator runners. Treat docs as intended authority and **code as ground truth**;
never assume docs match implementation.

Default to read-only operation. Write **one** self-contained Markdown report outside tracked
repository source (for example, an artifact or scratch path) — or, for large systems, a primary
audit report plus a companion higher-order/seam architecture report. Keep reports strictly
**current-state** for the audited revision (no prior-audit delta commentary unless requested) and
use **repo-relative paths** rather than personal/host filesystem paths (no `file:///Users/...`).
Do not leave modified source files, commit anything, or create/update issues in any external issue
tracker unless explicitly authorized.

## Map local state machines

Identify and document both:

- **Explicit state machines:** status enums, workflow states, dispositions, lifecycle phases.
- **Implicit state machines:**
  - **Composite field tuples** encoding phase (e.g., status + version/generation + lease ID/expiry +
    retry owner/deadline + attempt/recovery counters).
  - **Cross-entity / cross-store coupled states** (e.g., work item ↔ audit/decision log ↔ canonical
    record ↔ idempotency/dedupe lock ↔ progress counters ↔ derived projections ↔ object storage).
  - **Sub-protocol lifecycles** (e.g., fallback/routing gates, cache/replay reuse, recovery watchdogs,
    operator overrides, cancellation/disconnect/deletion fences).

## Compose higher-order state machines and map seams

Before finalizing bug discovery, step up from local machines to map how they compose end to end:

- **Trace end-to-end lifecycles** from initial ingress/admission through canonical persistence to
  user-visible projection/display and client or operator feedback mutations.
- **Identify multiplicity shifts** (e.g., 1-to-1 work items converging N-to-1 onto a canonical
  entity, or fanning out to projections, notifications, and review queues) and **orthogonal
  control/interrupt planes** (authorization, cancellation/disconnect/deletion fences, retries,
  watchdogs, operator overrides).
- **Distinguish enforced boundaries from leaky seams:**
  - *Enforced boundary:* callers interact through one narrow interface or aggregate that hides
    internal state machines and enforces invariants on every entry.
  - *Leaky seam:* multiple callers read or mutate shared raw state across separate transactions,
    shared locks/indices, async triggers, cron jobs, or cross-language/RPC hops with duplicated or
    partial guards.
- **Catalog named seams (`S1`, `S2`, …):** for each boundary where machines couple, record the
  coupled machines/stores, why the boundary is non-atomic or leaky, and the implicit contract
  (what one side assumes vs. what the other side actually enforces).

On large codebases you may iterate between local mapping, higher-order composition, and probing,
but run the proof bar below against higher-order invariants and seams before finalizing confirmed
bugs, draft issues, and remedies.

## Prove reachable bugs (falsify and reproduce)

Actively probe **both local state machines and higher-order seams** across retries, duplicate
deliveries, concurrent workers, recovery/watchdog races, split-transaction ordering permutations,
N-to-1 convergence, concurrent inputs for the same entity, partial failures between non-atomic
writes, cross-stage/cross-language contract drift, projection-to-mutation feedback loops,
fallback/replay handoffs, and lifecycle interrupts (cancel, disconnect, revocation, deletion) for
invalid states, illegal transitions, invariant violations, stuck/orphaned work, split-brain writes,
or non-idempotent effects.

Enforce this 3-step proof bar for every candidate bug (local or seam-level):

1. **Concrete static trace:** exact `file:line` anchors, initial durable state, step-by-step
   interleaving/retry sequence, and resulting invalid state.
2. **Falsification check:** inspect surrounding transactions, locks, CAS/version/lease fences, and
   caller preconditions to verify nothing blocks the trace. Drop blocked cases and briefly note
   notable falsifications in the report.
3. **Executable reproduction:** write and run a minimal local failing unit/integration test via the
   repo's test runner. Embed the repro snippet, exact command, and failing output in the report,
   then delete/revert any temporary files and verify `git status` is clean.

Classify strictly:

- `Confirmed (reproduced)`: static trace + falsification check + failing local test output.
- `Code-proved (repro blocked: <reason>)`: static trace + falsification check when local execution
  is genuinely blocked. Never upgrade this to `Confirmed (reproduced)`.
- Never report unproven speculation — including architectural smells — as a confirmed bug.

## Prioritize, group draft issues, and derive architectural remedies

Rank confirmed bugs by impact:

- **P0:** data/state corruption or authorization/isolation breach.
- **P1:** silent data loss, permanently stuck/unrecoverable work, or runaway retry/cost loops.
- **P2:** operational/counter drift, redundant work/cost waste, or degraded visibility.
- **P3:** minor metadata inconsistency, type/contract drift, or defensive hardening.

1. **Report defect localization objectively:** classify every confirmed and code-proved bug by
   origin — **single-machine local defect** vs. **multi-machine seam defect** — and report observed
   counts and severity distribution without assuming in advance where defects cluster.
2. **Group into draft issues:** group related bugs by **shared root cause and owning architectural
   boundary** (not one issue per symptom; note vendored/upstream ownership where applicable). Follow
   any issue-writing conventions discovered in the repo. For each draft issue, include: title,
   priority, owning boundary, behavior and consequence, included bug IDs, root cause and fix
   direction (at the owning layer, no bypasses), observable acceptance criteria, and regression test
   scenarios.
3. **Derive boundary-level architectural remedies (separate from bug-level issues):**
   - Ground every recommendation strictly in patterns evidenced by the proved findings; avoid
     speculative redesigns or generic checklists.
   - Focus on encapsulating leaky seams behind narrow, invariant-enforcing domain interfaces so
     internal state machines become private implementation details and a legible, verifiable
     high-level state machine emerges in code:
     - Identify which coupled local state machines belong behind one narrow interface or aggregate
       so external callers cannot observe intermediate states or desync shared locks/indices.
     - Identify which cross-cutting invariants (such as authorization, cancellation/disconnect/
       deletion fences, lifecycle status gates, liveness/timeout contracts, or producer↔consumer
       predicates) should move from per-caller checks into mandatory interface or commit boundaries.
     - Describe the high-level state machine and explicit interface boundaries that become legible
       and testable once those seams are encapsulated.
   - Close with a **seam-hardening test checklist**: minimal cross-machine contract tests (ordering
     permutations, concurrency, lifecycle interrupts, projection-to-mutation round-trips) covering
     the verified failure classes.

## Report structure

Include these sections (all in one report, or split Sections 3 and 7 into a companion report for
large systems):

1. **Executive Summary & Scope Map:** discovered components, entrypoints, persistence stores,
   doc-vs-code drift highlights, and observed bug localization breakdown (local vs. seam).
2. **Local State Machine Catalog:** for each machine, owning module(s), persisted store/fields,
   entrypoints, Mermaid `stateDiagram-v2` (legal + confirmed invalid transitions), states with field
   signatures, invariants (*Documented* vs. *Inferred from code*), and transition table
   (`From | Trigger / Actor | Guards | To | Side Effects | Concurrency Control | file:line`).
3. **Higher-Order State Machines & Seam Map:** end-to-end composition (multiplicity shifts,
   orthogonal planes, enforced boundaries vs. leaky seams), Mermaid `flowchart` with named seams
   (`S1`, `S2`, …), composite `stateDiagram-v2`, cross-machine seam/race matrix (coupled machines,
   boundary mechanics, broken implicit contracts), and Mermaid `sequenceDiagram` for the
   highest-impact multi-step interleavings, if any.
4. **Confirmed Bugs (Prioritized):** only findings passing the 3-step proof bar (local and seam).
5. **Code-Proved (Repro Blocked) & Falsified Hypotheses:** blocked code-proved findings (with exact
   blocker), plus notable suspected bugs ruled out by existing guards.
6. **Grouped Draft Issues:** ready-to-file issue specs grouped by shared root cause.
7. **Architectural Remedies & Seam-Hardening Checklist:** boundary-level interface recommendations
   derived from proved findings, plus cross-machine contract tests.
