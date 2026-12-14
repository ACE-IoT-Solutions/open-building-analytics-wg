# Air temperature rise while terminal reheat is commanded closed

This original teaching candidate is not a live rule, commissioned control or proof of a physical defect. NISTIR 6964 §4 governs the three-channel VPACC scope. The reviewed source and operational witnesses are preserved separately.

## Physical question

x = downstream-upstream if currentReheatCommand=0; command>0 forces x=S=T=0 after warmup. Bind only the explicitly qualified own terminal. Its occupancy signal is explicit, never inferred from airflow, schedule text or an AHU fan. Absolute temperature is °C; the error and baseline unit here is K.

## Reading the chart

Subtract the commissioned signed error mean and divide by its positive standard deviation. The upper sum accumulates positive deviations beyond kPlus. The lower sum is shown signed negative; its magnitude equals the older report's lower chart. Compare strictly beyond the configured limits after adding the current observation. Equality is not an alarm. Raw equals confirmed, with no G 36 reporting delay and no automatic alarm reset.

## Baseline and time

The example mu = 0, sigma = 1, k = 3 and h = 5 is a hand-selected educational fixture, never a universal NIST default or a baseline trained from assessment rows. Real metadata must name hardware, channel, exact error definition, SI quantity/unit, cadence and commissioning provenance. Recalibration starts a new state. Our explicit 60 s supplied grid and 3600 s occupied warmup are named operational policy. Missing steps reset sums and occupancy clock without creating held time. Off-grid observations refuse rather than being silently resampled.

## Missing and reset evidence

Every declared role has separate column-admission and current-cell controls. Missing channel data clears that channel's sums while known occupancy continues. Off or unknown occupancy clears the clock and all sums. A terminal with no qualified channel is structurally unavailable, not healthy. The final row contributes no future held duration; endpoint alarms stay visible.

## Reporting and teaching limits

Active time is known occupied held time including warmup. Covered time requires a known comparison after warmup; fault time requires a true held alarm. Positive fault duration wins summary precedence. A pass may coexist with unknown intervals and is not a completeness certificate. Original figures and hand controls are CC-BY-4.0; no source artwork is reproduced. The LBNL fan-powered illustration is observational and cannot validate the governing throttling-box model or supply statistical limits.
