# Question families

These are candidate lenses, not a required checklist or an established effectiveness ranking.
Choose one to three questions for the ambiguity and consequences of the actual claim.
A set can mix families; keep each question focused on one decision.

| Family | Example |
| --- | --- |
| Meaning and ownership | What enters and leaves this function? |
| Scope and necessity | Which part changes behavior rather than its location? |
| Value and trade-off | What does the user gain, and what new dependency appears? |
| Existing state and coexistence | What else remains active that can produce the same effect? |
| Consequence and failure | If confirmation fails after saving, what does the user see? |
| Time and authority | What if the user changes this while the work is waiting? |
| Compatibility and consumers | What does the older client do with this response? |
| Evidence and contrast | Which test would fail if this guarantee were removed? |
| Closure | Which part of that explanation still relies on an assumption? |

## Candidate sets to compare

- **Meaning-first:** clarify the term, ask what changes, then probe a consequence.
- **Scope-first:** ask necessity, trade-off, then whether evidence covers the added behavior.
- **Consequence-first:** follow a failure or timing boundary, then ask for the contrasting test.
- **Coexistence-first:** identify existing behavior, trace its interaction with the addition,
  then ask what evidence covers their combined effect.
- **Compatibility-first:** identify the two versions/consumers, follow their interaction,
  then ask what has actually been exercised.
- **Explanation plus closure:** ask a plain explanatory question, then use its answer to choose
  a concrete gap probe. Reserve the third question for the most consequential remaining doubt.

These sets use at most three questions, not three questions for each family. Compare sets with
one or two questions too; filling the budget is not itself useful.
An adaptive set has a fixed selection policy but chooses its follow-up from the preceding answer.

## Improve questions without injecting the answer

Prefer "What happens if the read fails after saving?" to "Does this incorrectly report failure?"
Prefer "Which decision moved?" to "Why did you violate the domain boundary?"
Prefer "How does the old client parse this?" to a broad unsupported claim of incompatibility.
Avoid generic "Is this safe?" when the specific authority, consequence or version is available.
Do not force a compatibility question into a change with no relevant producer/reader boundary.
For additions or migrations, inspect what stays active: alerts, jobs, writers and retry paths
can interact even when each works alone. Coexistence is not inherently wrong; establish the
combined outcome before alleging duplication or conflict.
