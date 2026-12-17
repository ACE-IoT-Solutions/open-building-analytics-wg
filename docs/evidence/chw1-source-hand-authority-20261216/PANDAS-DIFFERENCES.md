# CHW-1 source routes are distinct

Pinned commit: `16b34032255f76fc4ff527c094c1b63f6f7085bd`. No upstream module,
query or candidate has been executed for this packet. Locators refer to original
source bodies, not the generated intake descriptions.

| Aspect | PostgreSQL | pandas | Consequence |
| --- | --- | --- | --- |
| Physical proof | Per row: first non-NULL pump status, chiller status, current, power, flow, pump command, resolved status (SQL33–40) | First entire column with any non-NULL, broader role list (`operational_gate.py:125–146,190–200,225–234`) | NULL rows can fall through in SQL but become off in pandas. Freeze `rowwise-null-proof-fallback`. |
| Proof thresholds | Strict >0.05 status, >0.5 current/power, >0.0630902 flow, >0.5 command | Hydronic status/current/power/flow and command fallback all use >0.05 | Equality/above and between-threshold cases distinguish them. No magnitude-based percent normalization. |
| Resolved proof | Explicit `operating_status`; all NULL with gate on gives NULL fault/pct and covered/active0 (SQL7–14,139–142) | `derive_run_proof` can fall back to own roles unless attrs `run_proof_resolved=True` (`run_proof.py:281–307`) | Any future pandas probe must declare actual attrs/model context. Do not set attrs to force parity or invent a feeder. |
| Gate aliases | Renderer removes old name; new wins; resulting flag controls resolved gate only (`render_rule.py:148–152`) | New name disables resolved gate; legacy `require_operational_gate` separately switches hydronic gate/startup (`runner.py:447–464`) | SQL legacy0 still requires physical proof/startup. New0 does not disable pandas hydronic startup; legacy0 does. |
| Startup | Fixed900s converted to max(1,ceil900/poll) consecutive on rows, current included (SQL46–58) | Same row rule when hydronic gate applies (`operational_gate.py:309–342`) | Third five-minute sample is ready; this is not elapsed15min. Gap alone does not reset row startup. |
| Temperature predicate | Lazy float8 subtraction after CASE gates (SQL63–72) | `chw1` computes subtraction before later masks (`cookbook_catalog.py:1887–1894`) | Overflow/laziness must not be assumed identical. |
| Quality | NULL temp gives raw0 while eligible coverage remains | Runner normalizes sentinels/bounds and may skip all-invalid required data (`quality.py`; `runner.py:635–664`) | Source missing column and defined all-NULL column are distinct. No automatic quality filtering in SQL-primary contract. |
| Confirmation | Forward held intervals≤1h, gap break, entire crossing interval, last hold0 (SQL76–134) | Datetime-index analogue (`base.py:32–86`); non-datetime fallback uses row polling | Reuse only genuinely matching primitives, with explicit datetime domain. |
| Output | Five aggregate columns, exact PostgreSQL NUMERIC scale/text | Status/masks/metrics; hours/pct rounded2 decimals, per-hold binary64 hour sum (`base.py:328–366`) | Partial projections cannot establish full pandas parity. Zero fault hours do not imply PASS or physical health. |

For the clean six-row fault, hand arithmetic gives raw 001111 and confirmed 000011:
300 fault seconds, 1500 covered/active seconds, fault 1/12h and 20%. Pandas' matching
internal interval selection still rounds fault hours to 0.08; active-mask sample
count 4 and fault sample count 2 include the zero-held last observation. Its ABI
therefore differs even for this matching predicate/interval example. These are
source deductions, not executed pandas outputs or a full pandas result golden.

The executable pandas closure has not been materialized. Original quality,
run-proof, model/catalog and mapping dependencies missing from the old 108-member
packet are now pinned separately; the old packet is unchanged. A future original
pandas probe needs explicit equipment kind, attrs, quality settings, original
catalog and complete output capture. Preserve disagreements and skip/assessment
statuses; do not advertise full pandas parity from this static review.
