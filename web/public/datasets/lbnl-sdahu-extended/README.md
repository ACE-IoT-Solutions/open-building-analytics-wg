# Additional qualified LBNL source-cause illustrations

These three compact paired source/converted windows extend the separately frozen
FC13 candidate. They are LBNL/PNNL EnergyPlus–Modelica simulation observations,
not field measurements, benchmark outcomes or complete canonical rule verdicts.

- `cooling-valve-leak10`: the published minimum-opening leakage proxy shows
  command zero and position 10%, supporting physical causes relevant to FC08/14.
  Ten percent valve opening does not mean a measured 10% water-flow leak.
- `outdoor-damper-stuck25-full-command`: outdoor command 100%, position 25% and
  nonzero cooling command illustrate a cause relevant to FC10. This does not
  establish a complete diagnostic state3 or actual outdoor airflow fraction.
- `outdoor-damper-stuck25-minimum-demand`: outdoor command 10% and position 25%
  illustrate a possible excess-ventilation cause relevant to FC06. Neither
  position is a minimum outdoor-flow setpoint or measured flow percentage.

Every case includes 240 literal raw rows and 240 converted observations for fault
and baseline on identical source strings. The axis is 239 elapsed source-clock
minutes. No UTC/DST/offset is assigned. Published MAT/SAT remain named air sensors;
they are not qualified coil-reference aliases. No heating command, diagnostic
state, endpoint, mode history, fan rise, flow target or native result is invented.

Conversion is F→C=(F−32)×5/9 and fraction→percent=100×x. Feedback and command
channels remain separate. SF_SPD_DM is the documented binary status; no fan
command substitutes for proof. Each complete input member was SHA256-rechecked
while preserving the raw crops; ZIP CRC verification is reused from download.
Only downloaded member hashes are claimed, never a whole-archive digest.

Attribution: Lawrence Berkeley National Laboratory / Pacific Northwest National
Laboratory, LBNL FDD Data Sets, DOI 10.25984/1881324, CC BY 4.0. The inventory prints
DOI 10.25984/1881321; that discrepancy remains explicit. Manifests link source
records and document selected windows, changes and unavailable eligibility.
All windows were selected after inspection, not as blind performance tests.
No project source, canonical input, expected output, card or runtime was edited.
