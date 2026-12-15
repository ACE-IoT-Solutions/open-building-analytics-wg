# Generated index provenance clarification

The preserved 2fce C5 snapshot computed its preservation count before regenerating the rule inventory and accidentally named `rules/index.json` in its generated exclusions. The actual generated path is `rules/index.yaml`. Exclude that generated inventory from the maintained admission merge and rebuild it after combining metadata layers.

The corrected count is 4,563 byte-identical prior rule files excluding the generated inventory; all 31 prior cards, 1,418 expectations, prior sources, 30 role objects and 31 analyses remain unchanged. This narrows the receipt label only. No normative card, input, expected value, implementation or current schema changes.
