# Public LBNL Buildings source audit

Inspected 2026-12-13. Witness: Modelica Buildings 13.0.1, tag `v13.0.1`, peeled commit
`3a4069890867437c9d23780f289de1d01d68d442`. The tag object is distinct from its commit.
`spec/upstream/lbnl-buildings.lock.json` pins seven exact source files with SHA256 hashes.
`scripts/check_lbnl_sources.py` re-fetches and checks those bytes without executing them.
The command passed all seven hashes during this audit. Source register id:
`lbnl-buildings-13.0.1`. Licence: the library's revised three-clause BSD with an additional
improvements grant, not an assumed blanket government-work exemption.

The user explicitly accepts Open-FDD as a faithful, representative implementation and identified
LBNL Buildings as a public G36 witness. That permits public implementation evidence; acquisition
of a licensed guideline is not a prerequisite to continuing this project. Each claim still needs
a witness that actually supplies it, and implementation-specific variants retain their identity.

## Positive evidence and its scope

Paths below are relative to the pinned library repository; line numbers refer to those exact bytes.

| File and locator | Verified fact | Consequence for OBA |
|---|---|---|
| `Buildings/Controls/OBC/ASHRAE/G36/AHUs/MultiZone/VAV/SetPoints/SupplyFan.mo`, lines 97–118 | System mode, measured duct pressure in Pa, separate boolean fan command, continuous fan-speed command in 0–1. | Confirms input roles and separation of pressure and fan command. OBA's percent display/input is an explicit ×100 boundary conversion, not a different physical signal. |
| Same file, parameter declarations and equations, lines 122–289 | Pressure target comes from trim-and-respond; the pressure controller modulates fan speed. | Confirms FC1's physical interpretation. Controller tuning constants are not AFDD tolerances. |
| `.../MultiZone/VAV/Controller.mo`, lines 545–565, 780–840, 944–955 | Controller input pressure, proven fan status and commanded speed are distinct; freeze protection exposes its alarm output. | Supports using proven status rather than silently treating a speed command as run proof. The visible alarm output does not prove AHU FC1 orFC4. |
| `Buildings/Controls/OBC/CDL/Reals/MovingAverage.mo`, lines 30–48 | Integral/delayed-integral moving mean over a duration; before a full horizon it uses the available prefix. | OBA full-window mean agrees with this time-weighted form on complete held-forward histories. OBA intentionally returns unknown during warmup instead of a partial mean. |
| `Buildings/Controls/OBC/CDL/Logical/TrueDelay.mo`, lines 8–9, 29–47 | Rising-edge delay, immediate falling reset, optional startup delay controlled by `delayOnInit`, default false. | OBA confirmation matches delayed rising behavior after an assessed raw false, but always delays an initial raw true. A future CDL mapping must configure startup delay explicitly. |
| `Buildings/Controls/OBC/ASHRAE/G36/Types/OperationModes/package.mo`, lines 3–9 | Zone-group modes are a seven-code vocabulary: occupied, cool-down, set-up, warm-up, set-back, freeze protection and unoccupied. | These are not the five AHU diagnostic operating states counted byFC4. Never bind this mode integer directly to FC4's state role. |
| `.../TerminalUnits/Reheat/Subsequences/Alarms.mo`, lines 16–65, 154–171, 399–400, 581–587 | Terminal alarms compose separate persistence delays, fan startup stabilization and occupied-mode evidence. | Corroborates the distinction between holdoff and persistence and the need for mode gates. Terminal alarm defaults do not establish AHU AFDD defaults. |

## Exact predicate witnesses

The complete v 13.0.1 repository tree was fetched from GitHub's recursive tree API with
`truncated=false`. Its G36 multi-zone AHU package contains controller, economizer and setpoint
subsequences; this audit did not find a multi-zone AHU FC1/FC4 AFDD implementation there.
Inspection of the controller's connected alarm output identifies freeze protection, not the
fifteen AHU fault conditions. Therefore the audit does not attribute FC1 thresholds or FC4's
transition-count equation to an unrelated LBNL alarm block.

For those predicates, the pinned public Addendum u and accepted representative Open-FDD sources
are the witnesses listed in `g36-traceability.md`. LBNL establishes control structure and operator
behavior. This is sufficient to proceed with public-source development while stating which
source defines each behavior.

## Declared differences to preserve

- OBA's full-window warmup, explicit missing/gap resets and three-valued outputs are its published
  evaluation contract. They are not implied by an arbitrary continuous-time Modelica simulation.
- OBA inputs already use canonical SI and percent; LBNL's fan-speed fractions require conversion
  at the binding boundary. Evaluators must not guess units from magnitudes.
- OBA's initialtrue confirmation is deliberate. `TrueDelay` with its default startup behavior
  would not implement it faithfully.
- The slice implements the distinct 1800 s zone-group mode suppression and 7200 s bounded
  commissioning override from public Addendum u/Open-FDD's audit. Its required aggregate timestamp
  covers every served group and is not inferred from FC4 diagnostic states. Startup
  `holdoffSeconds=0` is independent of that mode stage. Exact timer events restore normal delays
  even inside sparse observed intervals; proof, warmup, missing data and gaps remain authoritative.

No source code or ASHRAE clause/table content is reproduced in authored rule prose. Source pins,
locators, original explanations and independently authored equations carry the evidence chain.
