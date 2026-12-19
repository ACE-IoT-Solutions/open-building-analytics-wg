# Successor2 policy differences and pinned evidence

No native/Source/import/materialization call. Freeze1, HAND21, Source25 and actual61 remain unchanged. This successor corrects proposed metadata/policy, not qualified Source math.

## Fan signal units

Pinned original16b cookbook_catalog.py lines979–995 explicitly calls FAN_ON_MIN=0.05 a fraction threshold, accepts a status0/1 **or fraction**, and calls command normalization representation='fraction'. Lines1499–1512 use numeric status first, fraction command fallback and strict >0.05 for ZONE-RH. norm_cmd lines42–61 distinguishes percent from fraction and explicitly makes no magnitude guess. The role-resource Haystack records for supply_fan_command/status are Bool/no unit; they do not justify narrowing the actual implemented arithmetic to Boolean or changing command threshold to5percent. This is a vocabulary/runtime domain mismatch that requires an honest local extension, not relabeling an upstream ontology term.

Propose two numeric dimensionless local signals, zone_comfort_fan_status_signal and zone_comfort_fan_command_signal, grounded in this exact algorithm contract, retaining raw numeric values and >0.05. Both use unit1, number, no0/1 enum/no inferred0..1 cap. Other fields retain their actual carriers. Source conditional quality's command bound0..100 is an existing algorithm-quality policy over a fractional-declared channel, not proof the quantity is percent; keep that literal quality policy explicitly traced if adopted, and never normalize50 to0.5 by magnitude. The canonical proposal adopts that existing conditional quality bound over the dimensionless command signal, with physical cleanup controlled by apply_quality. Status has no new numeric range cap. Configuration can declare percent-to-fraction transport /100 with a saved witness; that is a different commissioned input representation, not the default or a guessed operation.

Original local/global Boolean roles remain unchanged. These local signals cannot assert exact upstream Boolean membership; propose oba: grounding, quantity-kind dimensionless, and null unavailable Brick/Haystack mapping with a specific reason and traceable extension proposal.

## apply_quality=False

Semantic numeric admission is always finite/unknown: wrong-kind/nonfinite numerical cells become missing in the numeric view with original typed diagnostics, never request refusal. apply_quality controls only optional physical-invalid cleanup/early-skip after that view. This is the explicit canonical finite-number contract; it is not a claim that Source pd.to_numeric treats +Infinity or numeric strings the same. Existing Source entry remains byte-identical and retains those quirks. No canonical whole-request refusal or magnitude cap has been added.

W4 gives complete19 for +Infinity/string cells with cleanup disabled: rawTFFT, confirmedTFFF,300 fault seconds out of900active. W5/W6 distinguish finite50C outside the existing37.777778 upper bound with cleanup disabled/enabled. W3 gives a real fractional fan0.5 return-RH fault; it prevents a Boolean-only implementation from satisfying the packet by accident. Extra alias/status-null/command-threshold-neighbour controls remain necessary before claiming those individual boundary paths, not grounds to alter existing Source controls.
