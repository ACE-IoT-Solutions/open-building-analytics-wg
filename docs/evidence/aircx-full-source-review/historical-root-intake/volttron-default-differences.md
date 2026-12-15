# VOLTTRON witness differences

The exact witness is `VOLTTRON/volttron-pnnl-applications` commit
`68aedb237b945060bafd4fc0d8e1bb65aabdd9d1`; six complete source/documentation
files are authenticated by [volttron-pins.json](volttron-pins.json). Git blob
SHA1 and decoded-byte SHA256 were checked. Source bytes stay in the local intake
cache; no agent was imported or executed.

| Scope | PNNL-27338 | Pinned VOLTTRON witness | Interpretation |
|---|---|---|---|
| Airside collection | Low/high SAT and duct-pressure leaves list 15 minutes | Airside README lines 119–120 says omitted window runs on the hour; agent lines 373–375 reads window=None and count 10 | Hour-aligned configuration is not the report's15-minute leaf default |
| Airside count | Those windowed leaf procedures require more than 5 observations | Agent line 373 reads count 10 | Preserve exact count/comparator contracts separately |
| Unoccupied runtime | Section 2.5 lists 30 percent | Agent line 397 reads 40 percent; its normal sensitivity keeps this value | A materially different detection threshold |
| High-pressure retuning floor | Section 2.7 lists 0.3 inches water | Agent line 377 reads 0.5 | Control-action configuration difference; no actuator action is implemented here |
| Economizer README example | Report leaves list 30-minute windows | README lines 107–108 configures window 1/count 1 | An example configuration, not proof of runtime defaults |
| Economizer runtime arguments | Report temperature-sensor procedure lists count 20; other four leaves list count 10 | Agent lines 282–284 reads window 30/count 15 | A third, explicit configuration distinct from both the report and README sample |

The Airside README's commented warm-up example is 5 minutes, while the agent's
argument fallback at line 374 is 15 minutes. That discrepancy is within the
VOLTTRON witness itself; the example must not be described as its effective
runtime fallback.

The economizer agent also constructs low/normal/high sensitivity diagnostics
and can overwrite argument values in its configuration branch. A literal
`read_argument` fallback alone does not establish the final threshold consumed
by a diagnostic. Full per-diagnostic binding and sensitivity maps remain a
source-review obligation; this bounded comparison does not assert whole-agent
parity or adoption of its defaults.

These differences are documentation/source observations. They neither repair
the report's independent prose/figure conflicts nor authorize a merged hybrid
algorithm. The report's 17-card intake and pending parent-process contracts
remain separate.
