# Generated catalog index custody

The daily card checks require the generated rule index to match all authored cards.
The older schedule custody inventory also pins the previous 112-card index. The
combined 116-card catalog changes that generated index through four additional
schedule cards, fourteen native-profile revisions and six SQL capability revisions.

The original index bytes remain under `_generated/preimage-index.yaml`, with the
main source commit and both byte hashes in `receipt.json`. The custody exception
accepts only this exact original hash and exact generated postimage hash at
`rules/index.yaml`; aliases, other paths and arbitrary edits remain rejected.
`build_rule_index.py --check` separately recomputes every index row and family count.
Rule and vector custody checks remain unchanged. No review state is promoted.
