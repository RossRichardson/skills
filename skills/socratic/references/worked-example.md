# Retrospective worked example

This is a sanitized summary of the motivating review conversation, not a new or blind
effectiveness experiment. Its known answers must not be supplied to a reviewer evaluating an
unrelated case.

## Explanatory round

A PR summary said it would move a "mapper" into Presentation, add serialized view fields to an
order-update response, preserve display behavior and cover a secondary summary consumer.
The reader asked what the mapper meant, whether the response addition was extra scope, what
the secondary consumer was, and whether older apps remained compatible.

These questions separated four different answers:

- The moved function derived display fields from an existing resolved order. It came from a
  shared directory, not the Mapping layer. This resolved a wording/ownership concern.
- Adding fields to the response and removing client-side reconstruction was a real API/client
  behavior change, beyond relocation. Whether to keep it together was a scope choice.
- The secondary summary consumer read the same display fields. Its date ordering was existing
  list behavior, not a new scheduling feature. Most of its production diff was an import change.
- The older response parser ignored additional fields; new clients read the server when an old
  response lacked the new fields. This supported a bounded code-level compatibility claim,
  not evidence that every released binary had been run.

None of those explanations alone established an implementation bug.

## Closure round

The reader then asked whether gaps remained. Following the extra read through its caller exposed:

1. A successful status-update command followed by an active-session confirmation-read failure
   returned false; the caller displayed a failure toast and invited retry (in the client service's
   confirmation catch block and the view-model action caller). An existing test expected false.
2. The configured snapshot timeout did not cover the new initial compatibility read or final
   server fallback read in the service's confirmation helper. This established missing
   application-level deadline coverage; actual SDK stall duration was not measured here.

These are separate causes: correcting the returned command result does not bound a stalled read.
The review also retained a released-client smoke-test gap rather than claiming incompatibility.

## What this teaches, and what it does not

Explanation made a new dependency visible. The closure question prompted tracing its downstream
consequence; a passing test was found to preserve the undesirable result. A plain vocabulary
question also prevented a false accusation that one layer's decisions had been moved into another.

This sequence motivates explanation plus consequence/evidence probes. It does not prove that
"any gaps?" is best, that the earlier questions were necessary, or how another reviewer/model
would perform. The conversation had prior context and no matched control. Use independent,
matched trials before ranking question families by discovery effectiveness.
