# Additional LBNL observational illustrations

Three paired simulation extracts illustrate physical causes relevant to FC06,
FC08, FC10 and FC14. They add observations, not canonical expected outputs or
complete rule assessments. The original FC13 illustration remains available.

| Source scenario and clock window | Related conditions | Unavailable assessment evidence |
|---|---|---|
| Cooling-valve minimum-opening leakage proxy 10%, Apr 25 06:01–10:00 | FC08, FC14 | Diagnostic state, mode history, fan-included rise; MAT/SAT are not qualified coil-reference stations |
| Outdoor damper stuck 25%, full command, Jan 2 09:14–13:13 | FC10 | Complete state 3/endpoints, heating command, served-group mode history |
| Outdoor damper stuck 25%, 10% command, Jul 5 06:01–10:00 | FC06 | Minimum outdoor-airflow target and qualified total flow, state and mode history |

The year is 2018. Each paired window has 240 one-minute rows spanning 239 elapsed
source-clock minutes. No offset, UTC/DST or absolute timeline is inferred.
Commands and actual actuator positions remain separate. Opening percentages are
not measured air or water-flow fractions. No thermal ratio, state, fan rise,
flow target, fault bands, duration or verdict is calculated in TypeScript.

The 17-file source bundle is preserved byte-for-byte from its independent curation
freeze 27b8cecf26855b5617c96287985125af185e2cc82fea2f66325c3ad6b17cd9f6.
Each case manifest retains annual member SHA256, ZIP CRC32, selected source
strings, units, attribution, source URLs and unavailable bindings. The bundled
CSV checker verifies all 12 hashes, six 240-row raw/converted pairs and each
conversion. No whole-archive hash is claimed.

Fahrenheit→Celsius is (F−32)×5/9; actuator fraction→percent is 100×x. Display C/F
switching and two-decimal table rounding do not alter downloaded files. The
original raw crops remain downloadable alongside converted crops and manifests.

Attribution: Lawrence Berkeley National Laboratory / Pacific Northwest National
Laboratory, LBNL FDD Data Sets, DOI 10.25984/1881324, CC BY 4.0. The inventory's
printed DOI 10.25984/1881321 discrepancy remains explicit. These are published
EnergyPlus–Modelica simulation observations, not field measurements. Windows
were selected after inspection, not as blind benchmarks or threshold tuning.

## Reproduction

Provide the three complete annual members named AHU_annual.csv,
coi_leakage_010_annual.csv and damper_stuck_025_annual.csv in a local directory.
Their acquisition URLs and immutable individual hashes are in the packaged
manifests. Do not substitute members with similar names. With locked pandas 2.3.3:

```
uv run python -m scripts.reproduce_lbnl_observations --members /path/to/members
uv run python scripts/check_lbnl_observations.py
```

Optional --out writes the reproduced crops outside the immutable source bundle.
The actual reproduction checked all three complete annual SHA256 values and all
12 crop bytes identically. The normal portal build checks packaged hashes and
conversion semantics without downloading the large annual members.

Focused actual browser coverage includes all four pages, literal values/clocks,
C/F display, all 20 raw/converted/manifest downloads byte-for-byte, seven 240-point
visible plot paths per page, lazy requests, mobile 390 in both themes, keyboard
panning, serious/critical axe and explicit missing-asset errors. All 9 focused
browser checks passed, including the original 3 FC13 checks. The existing same-
origin assertion now derives the configured test origin instead of hardcoding
port 4173. No application network policy was changed.

This evidence is local isolated verification. No deployment, source completeness
claim, human approval or native runtime rule conformance is inferred from it.

Root admission atop Axon20e144d verifies all36 owned hashes, all12 CSV
hashes/conversions, and passes make lint/cards,10 Node tests, types/format/
boundary/build. All9 focused production-browser checks pass in10.8s on
isolated54174, including the original3 FC13 checks. The existing make cards
target also runs the additional-data checker. The [root receipt](root-integration.json)
pins exact logs; narrow Git/pre-commit exclusions preserve raw evidence bytes.
No remote CI or actual public acceptance is claimed by this local receipt.

After rebasing onto W7 b572ac8, the combined application rebuilds and all9
focused LBNL tests pass again in11.8s. Current native implementations/cards/
golden vectors remain untouched. Full combined92-browser CI is a separate
required gate; no broader local92 run is claimed.

After PR23 merges as39c55e4, this batch is rebased onto main. All27 C2
maintained source/data pins remain unchanged; the inherited mounted-output
retention fix changes no C2 application/data logic. Prior stacked CI49276407992
passes; final retargeted CI is required independently.

Final retargeted head d355ada passes CI49279988553:92 browsers in2.7min
plus mounted acceptance and all required native/artifact gates (SQL job
legitimately skipped; the independent conformance job reruns both engines).
The change merges as41770fb8941693049bcc4dafaf47c5c643f4d4e1. Main CI and
actual public illustration acceptance remain separate gates.
