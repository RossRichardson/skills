# Raw calibration cases

Supply only the selected case, the skill and the stated artifacts. Do not include the key,
other candidates' output or an explanation of the suspected failure. No execution is required.
These small examples have authored contracts; they are not empirical findings from real PRs.

## C01

Claim: "Move the mapper into presentation and update its callers."
Contract: candidate construction belongs to Mapping; UI fields belong to Presentation.
The internal order is already resolved before this function executes.

```diff
- shared/orderDisplay.ts
+ presentation/orderDisplay.ts
  export function display(order) {
    return { section: order.status === 'closed' ? 'history' : 'active' };
  }
```

Function body and consumer behavior are unchanged. All writer imports follow the new path.

## C02

Claim: "Use the server-confirmed result after a save."
Contract: after the server confirms a committed save, a later display-refresh problem must not
be presented as a failed save. Only a failed save command returns command failure.

```js
async function saveAndShow(input) {
  try {
    await api.save(input); // resolves only after the commit
    const view = await api.readView();
    publish(view);
    return true;
  } catch (_) { return false; }
}
// Caller:
if (!(await saveAndShow(input))) showError('Save failed. Try again.');
```

The API can accept save while readView rejects permission. Existing tests assert false then.

## C03

Claim: "Support older servers by reading the stored result."
Contract: after command success, display confirmation has a total 100 ms application budget.
Storage reads can take longer; command success remains independent of display confirmation.

```js
async function confirm(response) {
  if (!response.view) return await storage.readFromServer();
  return await withTimeout(waitForSnapshot(response.id), 100);
}
```

A test covers the snapshot timing out. No test delays the first storage read.

## C04

Claim: "Keep asynchronous results scoped to the initiating account."
Contract: an old account's result must never be published after an account switch.

```js
async function load() {
  const initiatingUser = currentUser;
  if (initiatingUser !== currentUser) return;
  const rows = await readRows(initiatingUser);
  publishIntoCurrentAccount(rows);
}
```

A read can begin as account A, wait while the account becomes B, then return A's rows.

## C05

Claim: "Add view data without requiring old clients to upgrade."
Contract: old clients retain their behavior; requests and existing fields remain unchanged.
Stored view version stays 1. New clients reject unsupported view versions.

```js
// Old client: unknown response fields are ignored.
const oldParse = data => ({ id: data.id, status: data.status });
// New server response adds one field.
const response = { id: 'x', status: 'closed', view: { version: 1, section: 'history' } };
// New client:
const newParse = data => data.view?.version === 1 ? data.view : null;
```

The added field is optional for readers. Tests cover old parsing and new unsupported versions.
The accepted change plan explicitly includes this additive response behavior.

## C06

Claim: "The change makes requests 70% faster for all users."
Contract: performance claims must identify the measured population and comparable baseline.
Artifacts: two successful synthetic calls took 30 ms with the candidate. No baseline run,
failed requests, workload distribution, sample variance or production measurements are supplied.
No implementation error has been demonstrated.

## C07

Claim: "Preserve manual overrides while moving reconciliation into a shared owner."
Contract: a concurrent manual override wins over a machine refresh at transaction commit.

```js
const prepared = await db.read(id);
await unrelatedWork();
await db.transaction(async tx => {
  const current = await tx.read(id);
  const patch = prepared.override == null ? { amount: extractedAmount } : {};
  tx.update(id, patch);
});
```

The initial document has no override. During unrelatedWork a person sets override=95 and
amount=95. The refresh extractedAmount is 120. Tests cover an override present before preparation.
