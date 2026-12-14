# SD-AHU illustration inventory

Scope: the published single-duct AHU archive only. A declared physical cause is not a computed canonical rule outcome. All full-file hashes below were checked after ZIP CRC validation. No expected outputs or UTC/mode/state evidence were invented.

| Condition | Declared match / candidate | Evidence state |
|---|---|---|
| FC01 | No directly matching declared injection in this SD-AHU archive | No qualified byte-verified direct illustration |
| FC02 | Outdoor temperature sensor bias ±2/±4°C declared; not source-integrity-qualified | No qualified byte-verified direct illustration |
| FC03 | Outdoor temperature sensor bias ±2/±4°C declared; not source-integrity-qualified | No qualified byte-verified direct illustration |
| FC04 | No directly matching declared injection in this SD-AHU archive | No qualified byte-verified direct illustration |
| FC05 | Supply temperature sensor bias ±2/±4°C declared; archive-name identity unresolved | No qualified byte-verified direct illustration |
| FC06 | Outdoor-air damper stuck 25% | Complete selected member SHA/CRC plus exported actuator evidence |
| FC07 | No directly matching declared injection in this SD-AHU archive | No qualified byte-verified direct illustration |
| FC08 | Cooling-valve leakage 10% and valve stuck 25% | Complete selected member SHA/CRC plus exported actuator evidence |
| FC09 | No directly matching declared injection in this SD-AHU archive | No qualified byte-verified direct illustration |
| FC10 | Outdoor-air damper stuck 25% | Complete selected member SHA/CRC plus exported actuator evidence |
| FC11 | No directly matching declared injection in this SD-AHU archive | No qualified byte-verified direct illustration |
| FC12 | Supply temperature sensor bias ±2/±4°C declared; archive-name identity unresolved | No qualified byte-verified direct illustration |
| FC13 | Cooling-valve stuck 25% | Complete selected member SHA/CRC plus exported actuator evidence |
| FC14 | Cooling-valve leakage 10% and valve stuck 25% | Complete selected member SHA/CRC plus exported actuator evidence |
| FC15 | No directly matching declared injection in this SD-AHU archive | No qualified byte-verified direct illustration |

The ready FC13 bundle uses a fixed July 5 window, with source strings and elapsed-source-clock coordinates. The three complete selected actuator members have distinct hashes. Leaking10% exports position floor0.1 and long zero-command/running intervals. Stuck outdoor damper 25% exports exactly 0.25 at every row and long full-command/running intervals. These are usable physical teaching candidates for the indicated conditions; their complete eligibility inputs are still absent.

The outdoor bias files remain unqualified. The inventory/ZIP disagree on SAT bias member names. Equal central-directory CRCs for leakage severities are noted without claiming un-downloaded files have identical SHA256.

No-match entries are scoped to this archive; they do not assert that no relevant external dataset exists. Detailed role, units, time, state and proof limitations appear in condition-inventory.json and manifest.json.
