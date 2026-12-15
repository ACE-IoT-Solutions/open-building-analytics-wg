# Exact calendar-grid correction

Independent review found that `timedelta.total_seconds()` loses a lone microsecond across a long calendar span. The preserved probe states its manual expected refusal before calling the helper: whole days are multiples of 60 seconds, while the added microsecond leaves a remainder of one. The original 47a author archive and six-file composition freeze remain unchanged.

The metadata clock helper now constructs an integer microsecond difference from the timedelta day, second and microsecond fields. It tests strict positivity and divisibility by 60,000,000 without a float conversion. Nine literal controls cover whole-grid acceptance, positive and negative off-grid residuals, backward clocks, missing steps and finer lexical precision. The affected metadata, custody and public refusal batch passes 110 checks.

No rule kernel, schema, card, frozen input or expected value changes. Existing native report digests and installed numerical artifacts remain valid; those runtimes do not execute this unavailable family.
