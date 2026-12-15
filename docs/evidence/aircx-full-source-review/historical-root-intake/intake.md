# AIRCx source intake

This is a source-review proposal for C6. No new rules, default timing policy,
schemas, vectors or kernels have been admitted. The primary witness is
[PNNL-27338](https://www.pnnl.gov/main/publications/external/technical_reports/PNNL-27338.pdf),
SHA256 `58d7b662086a87ec38ee36877b78cb6d8481240ec46aa6f6b40afee5f6ab7f11`.
The report contains seven airside, five economizer and five hot-water diagnostics.
Control actions described in the report are outside this detector-only project.

| Group | Candidate diagnostic | Primary section | Review focus |
|---|---|---|---|
| Airside | Low supply temperature | 2.2.3 | Zone-reheat aggregate and command thresholds; 15-minute window, more than five observations |
| Airside | High supply temperature | 2.3.3 | High-damper and low-reheat aggregates; percentage scaling differs from the low-temperature prose |
| Airside | Supply-temperature target not reset | 2.4.2 | Daily range at or below 2 Fahrenheit degrees; more than ten observations |
| Airside | Unoccupied supply-fan operation | 2.5.2 | Explicit building schedule; greater-than-30-percent run fraction; pressure fallback and empty hours |
| Airside | Low duct pressure | 2.6.3 | High/low sorted zone-command aggregates, rather than a measured-pressure residual |
| Airside | High duct pressure | 2.7.3 | Highest-command aggregate at or below 30 percent; sorting/cohort definition |
| Airside | Duct-pressure target not reset | 2.8.2 | Daily range, 0.25 inches water allowance and observation count |
| Economizer | Temperature sensor inconsistency | 3.2.2 | Four-degree Fahrenheit allowance, separate fully-open test and five-minute stabilization |
| Economizer | Insufficient economizing | 3.3.2 | Damper and estimated outdoor-fraction branches; 80-percent and 60-percent thresholds |
| Economizer | Economizing unnecessarily | 3.4.2 | Prose derives 30-percent damper limit; figure displays 20 percent |
| Economizer | Excess outdoor intake | 3.5.2 | Independent damper/fraction diagnoses; admissible fraction strictly between zero and 125 percent |
| Economizer | Insufficient outdoor intake | 3.6.2 | Desired fraction 10 percent, shortfall allowance five percentage points; unreliable fraction is unassessed |
| Hot water | High differential pressure | 4.2.2 | Pump command above 45 percent and outdoor temperature above 60 Fahrenheit |
| Hot water | Differential-pressure target not reset | 4.3.2 | Daily range below 2.5 psi |
| Hot water | High supply temperature | 4.4.2 | Pump command below 35 percent and supply above 130 Fahrenheit |
| Hot water | Supply-temperature target not reset | 4.5.2 | Daily range below ten Fahrenheit degrees; listed window is inconsistent with daily completion |
| Hot water | Low supply-return difference | 4.6.2 | Difference deficit from 20 Fahrenheit degrees exceeds ten degrees; no added low-load gate |

## Policies requiring source review

The main and leaf hot-water processes list different collection windows. Several
figures disagree with prose about thresholds or observation-count inclusivity.
High-supply-temperature airside prose omits a percentage multiplier that appears
in the related low-temperature process. These differences need explicit witness
comparisons and a named interpretation before any expected array is frozen.

Daily diagnostics require an explicit reporting calendar and time zone, including
daylight-saving transitions. UTC timestamps alone do not establish local midnight
or the building's schedule. The report's sample schedule is illustrative and
cannot become an inferred occupied-state input.

The proposed contract must separately specify collected observations, invalid
context, eligibility, completed windows, count thresholds, gaps, empty cohorts,
missing sensors, denominator degeneracy, overflow and end-of-history behavior.
Source diagnostics use their own completed-window assessment; canonical G36
averaging and confirmation cannot be substituted. SI conversions must distinguish
absolute temperature from temperature difference and preserve evaluation order.

VOLTTRON comparisons remain pending an exact repository/revision and defaults
inventory. That implementation is a secondary witness, not a replacement for
the report's documented differences.

## Code-requirements mapping

The official [2025 California reference appendices](https://www.energy.ca.gov/sites/default/files/2025-07/CEC-400-2025-010-AP.pdf)
provide the JA6.3 certification requirements. Their five fault categories include
sensor failures, missed economizing, unnecessary economizing, damper modulation
failure and excess outdoor intake. These categories are requirements, not five
additional numerical algorithms. A mapping must link actual admitted rule
coverage and identify missing categories without implying certification.

The planning reference to IECC C403.5.5 needs edition-specific verification.
The official 2024 final-edition page was inaccessible during this intake; a
public code-development proposal is insufficient to establish final numbering
or adopted requirements. Keep the 2024 citation unresolved until a primary final
witness is accessible. Do not infer an adopting jurisdiction or legal applicability.
