---
name: audit-state-machines
description: >-
  Audit a codebase or subsystem to map its explicit and implicit state machines, prove reachable
  invalid states or transitions with minimal failing tests, and group confirmed bugs into
  prioritized draft issues.
disable-model-invocation: true
---

# Audit State Machines

Map how a codebase actually manages state, prove which invalid states or transitions are truly
reachable, and turn confirmed defects into root-cause-grouped draft issues.

## Scope and discovery (read-only)

Record the target repository, revision, included scope, and explicit exclusions. Before analyzing
code, discover existing architecture docs, documented invariants, ADRs, issue-writing conventions,
and local test/emulator runners. Treat docs as intended authority and **code as ground truth**;
never assume docs match implementation.

Default to read-only operation. Write **one** self-contained Markdown report outside tracked
repository source (for example, an artifact or scratch path). Do not leave modified source files,
commit anything, or create/update issues in any external issue tracker unless explicitly authorized.

## Map explicit and implicit state machines

Identify and document both:

- **Explicit state machines:** status enums, workflow states, dispositions, lifecycle phases.
- **Implicit state machines:**
  - **Composite field tuples** encoding phase (e.g., status + version/generation + lease ID/expiry +
    retry owner/deadline + attempt/recovery counters).
  - **Cross-entity / cross-store coupled states** (e.g., work item ↔ audit/decision log ↔ canonical
    record ↔ idempotency/dedupe lock ↔ progress counters ↔ derived projections ↔ object storage).
  - **Sub-protocol lifecycles** (e.g., fallback/routing gates, cache/replay reuse, recovery watchdogs,
    operator overrides, cancellation/disconnect/deletion fences).

Include these sections in the single report file:

1. **Executive Summary & Scope Map:** discovered components, entrypoints, persistence stores, and
   doc-vs-code drift highlights.
2. **State Machine Catalog:** for each machine, provide:
   - Owning module(s), persisted store/fields, and entrypoints.
   - A Mermaid `stateDiagram-v2` showing legal transitions (and confirmed invalid ones, if any).
   - **States:** initial, intermediate, terminal, and failure/hold states with field signatures.
   - **Invariants:** separated into *Documented* (citing source doc/ADR) vs. *Inferred from code*.
   - **Transition Table:** `From | Trigger / Actor | Guards | To | Side Effects | Concurrency Control | file:line`.
3. **Cross-Machine Race Matrix:** where machines couple across non-atomic boundaries, shared locks,
   retries, or lifecycle interrupts.
4. **Confirmed Bugs (Prioritized):** only findings that pass the proof bar below.
5. **Code-Proved (Repro Blocked) & Falsified Hypotheses:** code-proved findings blocked from local
   execution (with exact blocker), plus notable suspected bugs ruled out by existing guards.
6. **Grouped Draft Issues:** ready-to-file issue specs grouped by root cause.

## Prove reachable bugs (falsify and reproduce)

Actively probe retries, duplicate deliveries, concurrent workers, recovery/watchdog races,
concurrent inputs for the same entity, partial failures between non-atomic writes, fallback/replay
handoffs, and lifecycle interrupts (cancel, disconnect, revocation, deletion) for invalid states,
illegal transitions, invariant violations, stuck/orphaned work, split-brain writes, or non-idempotent
effects.

Enforce this 3-step proof bar for every candidate bug:

1. **Concrete static trace:** exact `file:line` anchors, initial durable state, step-by-step
   interleaving/retry sequence, and resulting invalid state.
2. **Falsification check:** inspect surrounding transactions, locks, CAS/version/lease fences, and
   caller preconditions to verify nothing blocks the trace. Drop blocked cases and briefly note
   notable falsifications in Section 5.
3. **Executable reproduction:** write and run a minimal local failing unit/integration test via the
   repo's test runner. Embed the repro snippet, exact command, and failing output in the report,
   then delete/revert any temporary files and verify `git status` is clean.

Classify strictly:

- `Confirmed (reproduced)`: static trace + falsification check + failing local test output.
- `Code-proved (repro blocked: <reason>)`: static trace + falsification check when local execution
  is genuinely blocked. Never upgrade this to `Confirmed (reproduced)`.
- Never report unproven speculation as a confirmed bug.

## Prioritize and group into draft issues

Rank confirmed bugs by impact:

- **P0:** data/state corruption or authorization/isolation breach.
- **P1:** silent data loss, permanently stuck/unrecoverable work, or runaway retry/cost loops.
- **P2:** operational/counter drift, redundant work/cost waste, or degraded visibility.
- **P3:** minor metadata inconsistency, type/contract drift, or defensive hardening.

Group related bugs by **shared root cause and owning architectural boundary** (not one issue per
symptom; note vendored/upstream ownership where applicable). Follow any issue-writing conventions
discovered in the repo. For each draft issue, include: title, priority, owning boundary, behavior
and consequence, included bug IDs, root cause and fix direction (at the owning layer, no bypasses),
observable acceptance criteria, and regression test scenarios.
