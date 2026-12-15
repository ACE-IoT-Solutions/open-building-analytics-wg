import { readFileSync,writeFileSync } from 'node:fs';
import { initSync,preflight_aircx_configuration } from '/tmp/oba-aircx-config-positive-proof-20261215/web/pkg/oba_wasm.js';
import { csvFrame } from '/tmp/oba-aircx-csv-config-priority-20261215/web/src/lib/aircx/transport.ts';
const folder='/tmp/oba-aircx-config-priority-independent-peer-20261215';
const hand=JSON.parse(readFileSync(folder+'/fragment-hand-control.json','utf8'));
initSync({module:readFileSync('/tmp/oba-aircx-config-positive-proof-20261215/web/pkg/oba_wasm_bg.wasm')});
let standaloneError='';try{JSON.parse(hand.bindingJson);}catch(e){standaloneError=String(e);}
const configuration=JSON.parse(preflight_aircx_configuration(hand.conditionId,`{"aircx_binding":${hand.bindingJson},"parameters":${hand.parametersJson}}`));
let csvFailure='';try{csvFrame(new TextEncoder().encode(hand.csv).buffer,hand.clockColumn,hand.clockKind,configuration.identityColumn);}catch(e){csvFailure=String(e);}
const actual={standaloneError,nativeConfiguration:configuration,csvFailure,workerSourceCatchWouldReturn:{code:'invalid_shape',path:'/input/csv'},expected:hand.expectedError};
writeFileSync(folder+'/fragment-probe.json',JSON.stringify(actual,null,2)+'\n');console.log(JSON.stringify(actual));
