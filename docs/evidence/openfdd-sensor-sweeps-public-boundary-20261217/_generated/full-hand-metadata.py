"""Literal envelope metadata worksheet; no predicate/window/source/candidate execution.

The original 28 science expected objects remain the authority for masks/durations.
Rows below separately own generic evidence/statistical metadata and prose.
"""
# generic eligible hours (rounded4), active hours (rounded6), confirmed stats median,
# contiguous true interval first/last row, duration(round4), literal sensor stats,
# source final notes. All divisions/roundings are hand declared here.
ROWS = {
 'sv-range-healthy': (.5,.5,0,[],None,'No confirmed faults'),
 'sv-range-fault': (.5,.5,1,[(0,1,.5)],(80,80,80),'0.5h fault'),
 'sv-range-boundary': (.5,.5,0,[],None,'No confirmed faults'),
 'sv-range-missing': (.5,.5,0,[(0,0,.25)],(80,80,80),'0.5h fault'),
 'sv-range-gap': (.25,.25,1,[(0,1,.25)],(80,80,80),'0.8h fault'),
 'sv-range-gate_off': (.5,0,0,[],None,'No confirmed faults'),
 'sv-range-irregular': (.3333,.333333,1,[(0,1,.3333)],(80,80,80),'0.3h fault'),
 'sv-flatline-healthy': (.5,.5,0,[],None,'No confirmed faults'),
 'sv-flatline-fault': (.5,.5,0,[(1,1,.25)],(20,20,20),'0.2h fault'),
 'sv-flatline-boundary': (.5,.5,0,[(1,1,.25)],(20.062,20.062,20.062),'0.2h fault'),
 'sv-flatline-missing': (.5,.5,0,[],None,'No confirmed faults'),
 'sv-flatline-gap': (.5,.5,0,[(2,2,.25)],(20,20,20),'0.2h fault'),
 'sv-flatline-gate_off': (.5,0,0,[],None,'No confirmed faults'),
 'sv-flatline-irregular': (.5833,.583333,0,[(2,2,.1667)],(20,20,20),'0.2h fault'),
 'sv-spike-healthy': (.5,.5,0,[],None,'No confirmed faults'),
 'sv-spike-fault': (.5,.5,0,[(1,1,.25)],(50,50,50),'0.2h fault'),
 'sv-spike-boundary': (.5,.5,0,[],None,'No confirmed faults'),
 'sv-spike-missing': (.5,.5,0,[],None,'No confirmed faults'),
 'sv-spike-gap': (.5,.5,0,[(2,2,.25)],(80,80,80),'0.2h fault'),
 'sv-spike-gate_off': (.5,0,0,[],None,'No confirmed faults'),
 'sv-spike-irregular': (.3333,.333333,0,[(1,1,.25)],(50,50,50),'0.2h fault'),
 'sv-stale-healthy': (1,1,0,[],None,'No confirmed faults'),
 'sv-stale-fault': (1,1,.5,[(0,0,1)],(20,20,20),'0.5h fault'),
 'sv-stale-boundary': (1,1,0,[],None,'No confirmed faults'),
 'sv-stale-missing': (1,1,0,[(0,0,.25)],(20,20,20),'0.5h fault'),
 'sv-stale-gap': (0,0,.5,[(0,0,0)],(20,20,20),'1.5h fault'),
 'sv-stale-gate_off': (1,1,.5,[(0,0,1)],(20,20,20),'0.5h fault'),
 'sv-stale-irregular': (1,1,0,[(1,1,.6667)],(20,20,20),'0.2h fault'),
}
# Original product defaults after CookbookParam normalization, explicit overrides,
# _ensure_confirm_param_defaults and _params_for_rule; no candidate evaluation.
PARAMS = {
 'SV-RANGE': {'range_scale_temperature':1.0,'range_scale_humidity':1.0,
  'range_scale_pressure':1.0,'confirm_min':0,'max_silence_hours':.5,
  'require_operational_gate':0.0,'require_run_proof':1},
 'SV-FLATLINE': {'flatline_tol':.0625,'flatline_hours':.25,'max_silence_hours':.5,
  'require_operational_gate':1.0,'confirm_min':5.0,'require_run_proof':1},
 'SV-SPIKE': {'minimum_active_coverage_pct':5.0,'require_operational_gate':1.0,
  'spike_scale':1.0,'spike_scale_temperature':1.0,'spike_scale_humidity':1.0,
  'spike_scale_pressure':1.0,'confirm_min':0,'max_silence_hours':.5,
  'require_run_proof':1},
 'SV-STALE': {'stale_after_hours':.5,'confirm_min':0.0,'require_operational_gate':0.0},
}
