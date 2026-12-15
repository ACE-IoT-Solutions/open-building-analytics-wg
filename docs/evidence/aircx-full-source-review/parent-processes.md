# Parent and leaf execution are one source contract

## Airside: Figures2.1–2.8, printed2.1–2.12

The report requires own supply-fan proof, then its actual global point cohorts. Fig2.1 requires SAT, duct pressure, served-zone reheat and served-zone damper arrays; missing targets only log limitations. Status resolves by MAX(current status array); speed by AVG(current speed array), used for proof only if status is unavailable. The prose speed threshold is>20%. The figure's maximum-speed context95% conflicts with main prose100%; this changes messages/correction eligibility, not the underlying damper predicate.

Schedule-reset processing is called before fan-off and fan-warmup returns. Thus daily targets and unoccupied fan evidence are not simply running-only sensor banks. The global missing-data gate still precedes this schedule call, coupling otherwise unrelated inputs. Default schedule is illustrative, not inferred building occupancy.

Fan-off sets warm_up_flag. Next fan-on starts warm_up_start; assessment waits while elapsed<warm_up_time. The figure names this duration but the report lists no numeric default. The pinned VOLTTRON agent fallback15minutes is a different witness, not a published report default. First-call initialization and existing window state across fan-off/missing points are not fully specified.

The pressure and SAT parents CHECK OLD timestamps before appending the current observation. When old span>=configured window and count is sufficient, they diagnose old arrays, clear them, then seed a fresh window with the current observation. They are nonoverlapping sample-mean windows, not canonical G36 held rolling means. A sample that triggers completion is not included in the window it closes.

Fig2.7 count failure is LEN<required; success is therefore>=required. Main defaultcount10/window15min conflicts with leaf count>5/default5. Any adopted profile must name one coherent caller configuration and distinguish repeated explanatory leaf checks from a second independent gate. Parent tracking checks have no suppressing return value; diagnosis continues after either tracking message.

Fig2.6 check_data only tests DATE changes and a23-to0 hour transition, not every adjacent sample interval. Its difference-one-day wording can mean date distance or24h timestamp delta; the figure does not define that type. Same-day large gaps are not explicitly rejected. Do not silently import a60s/5min maximum gap or G36 reset model.

SAT per-row fractions count commands>10(reheat) and>90(damper), divided by that row's actual cohort length. Each row has equal weight in the later AVG; pooling all individual zone samples gives a different result if cohort sizes change. Report does not define allowable cohort changes or partial missing-member admission. Low-SAT data prose uses>=10, inconsistent with this parent count.

Pressure parent stores AVG(all current zone damper commands), then the leaf sorts that ARRAY OF ROW MEANS. Sorting current per-zone values is a distinct interpretation, despite the leaf's zone-half prose. Odd count half-split rounding and outlier/critical-zone handling need explicit resolution. A descriptive time-weighted sentence is not implemented by the shown unweighted AVG.

Daily schedule parent detects an observed date change BEFORE appending current row, tests prior arrays with>=required, invokes daily diagnostics, clears their arrays, then adds current row. timestamp clearing is omitted in Fig2.2 while fan/pressure/schedule/target arrays explicitly clear. This can mix an all-run count with per-day values unless corrected. Calendar timezone, missing midnight, first partial day, skipped days, DST repeated hours, empty hours and end-of-file completion remain open.

## Economizer: Figures3.1–3.7, printed3.1–3.27

The global envelope includes own fan proof, current cooling command, OA damper command, OAT/RAT/MAT, sensor limits and separation. Fan speed is optional in the figure but listed as available in prose; it is not an invented constant when missing. Main prose chooses status-first fallback; diamond literally permits statusTrue OR speed>threshold, which could override explicit statusFalse. Low-speed default is not listed in the economizer main parameters, although the variable is used.

Prose admits abs(O-R)>=4°F. Figure sidebar says>4; actual branch rejects<4 and its remaining downward edge is also labeledYes, a flowchart label defect. Sensor ranges in Fig3.1 are strict: O30..100°F, R50..90°F, M50..90°F. Cooling is command>5%. Favorable DDB is R-O>1°F; favorable HL is65°F-O>1°F. The figure's two standalone if/else blocks would overwrite DDBtrue withFalse in the second HL check; prose selects the configured type. Neither ambiguity should become an unrecorded implementation repair.

Temperature-sensor diagnostics run first. A detected temperature problem suppresses all four other leaves and causes reinitialization. The state of the problem flag while collecting/not yet assessed, its healthy assignment and persistence across missing global prerequisites are not fully defined. Pinned VOLTTRON explicitly requires knownFalse before adding to other leaves; the report's !=True branch could treat unknown differently.

Unlike airside, the economizer leaves APPEND eligible current data BEFORE checking span/count. Leaf-specific false prerequisites skip collection; figure returns do not explicitly reset their existing arrays. Thus eligible rows can be discontinuous; elapsed span includes excluded time, while no observations are synthesized. A max span60min exists, with prose> versus figures>= boundary conflicts. Complete windows clear; do not import retrospective source-SQL confirmation or G36 timers.

The temperature diagnostic's own Fig3.2 not-ready branch calls the fully-open test and retains its outer arrays; completed comparison clears outer arrays without calling that test. Prose calls the fully-open test even on not-ready paths and then unconditionally clears the outer dataset. That literal prose route prevents accumulation. Fig3.3 requires damper>90, a5min continuous-open timer, then>20 post-stabilization samples. Prose lacks that sample gate and resets open arrays/timer after a result; figure does not draw a post-result reset. Meaning of opening interrupted by missing/global-ineligible observations needs review.

OAF is AVG of aligned per-observation thermal ratios, times100. It is not a ratio of means. Global separation keeps denominator away from0 for admitted observations but arithmetic failures still need fail-closed policy. Excess/insufficient ventilation additionally require0<meanOAF<125%; neither clipping nor a universal0..100 fraction gate is published. Insufficient-economizing has no such range check. Distinct damper and fraction messages must remain distinct evidence.

## Hot water: Figures4.1–4.4 and leaves, printed4.1–4.21

At least one explicitly configured boiler must beON. Each current loop DP/supply/return value is an AVG of its actual cohort; pump command is AVG of ALL configured HW pump commands at each observation, not running-pump-only. Empty/missing arrays exclude the observation. OAT is used by the pressure parent but omitted from Fig4.1's receive-data list; it still must be explicitly bound for that leaf, not invented from a site constant.

Prose global ranges are2.5<DP<25psi,125<S<190°F,115<R<180°F. Fig4.1 lists supply/return minima100/90, tests DP>MaxDP on its onward branch, while its actual rendered return diamond correctly uses MinHWRT/MaxHWRT (pdftotext mis-extracts the lower variable). The pressure and listed-minimum differences are real conflicts, not a reason to claim all branches agree. No adopted envelope yet.

DP and temperature parents APPEND per-row averages BEFORE testing span>=window/count>=required. Main defaultwindow120min/count20; repeated leaf prose lists60min/count>20. Parents call leaves and clear after complete or insufficient-count windows; incomplete-span windows retain data. There is no separate maximum gap/span rule shown for HW.

Optional pressure/supply targets enable tracking companion calculations. Actual physical94/Fig4.2 and95/Fig4.3 arrows show BOTH tracking outcomes converging to leaf calls. Absent target bypasses tracking and still calls leaf. Fig4.3 calls high supply THEN low deltaT. Tracking is not a leaf gate. Its loop bound accidentally names dp_stpt_arr while subtracting supply arrays; align actual corresponding records explicitly, do not borrow unrelated DP length.

Fig4.4 daily reset parent is invoked only after the global HW envelope, so it collects eligible operating rows rather than all plant-day targets. It indexes timestamp[-1] without empty guard, tests date change before current append, uses>=20, clears old arrays, and seeds the new day. Its two boxes both sayDP reset, conflicting with the intended DP+HWST pair. Daily HWST leaf lists60min despite daily trigger. Calendar/completeness/empty initialization policy must be explicit before oracles.
