import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {deserialize} from 'node:v8';
import {pathToFileURL} from 'node:url';
const [source,folder,inputs,out]=process.argv.slice(2);
const imported=async name=>import(pathToFileURL(path.join(source,'web/performance/szvav-diagnostic',name)));
const {validateBoundCapture}=await imported('prefix.ts');
const {assertWallCaptureScope}=await imported('wall-contract.ts');
const {smokePresentation}=await imported('smoke-projection.ts');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const read=name=>JSON.parse(fs.readFileSync(path.join(folder,name),'utf8'));
const capture=read('capture.json'),main=read('main.json'),author=read('receipt.json'),witness=read('witness.json');
assert.equal(capture.targets.length,1);assert.deepEqual(capture.errors,[]);assertWallCaptureScope(capture);
const target=capture.targets[0];
const contract=[{instanceId:main.instances[0],id:1,type:'evaluate',outcome:'success'}];
assert.equal(main.instances.length,1);assert.deepEqual(main.phases,[{instanceId:main.instances[0],phase:'smoke'}]);
assert.equal(target.metadata.profilerTokenAtPrelude,null);
validateBoundCapture(main,[{instanceId:target.metadata.instanceId,targetId:target.targetId,capture:target.metadata}],1,contract);
const stops=capture.protocol.filter(e=>e.stage==='profiler-stop-ack');
assert.equal(stops.length,1);assert.equal(stops[0].targetId,target.targetId);assert.equal(stops[0].quiescenceReached,true);
assert.ok(!capture.protocol.some(e=>/script-realm|breakpoint/.test(e.stage)));
assert.equal(author.status,'PASS');assert.deepEqual(author.contracts,contract);assert.equal(author.cpuAttributionAllowed,false);
const inputBytes=fs.readFileSync(inputs);assert.equal(hash(inputBytes),'9d32586cf914132c109b4316761396b427f9ecc8e5b2155a081b197981236b37');
const cases=JSON.parse(inputBytes);assert.equal(cases.length,253);
const original=cases.filter(c=>c.id==='fc02-healthy');assert.equal(original.length,1);
assert.equal(witness.id,original[0].id);assert.equal(witness.requestSha256,hash(original[0].request));
const replies=deserialize(fs.readFileSync(path.join(folder,'actual-replies.v8')));assert.equal(replies.length,1);assert.equal(replies[0].id,1);assert.equal(replies[0].error,undefined);
const {token,...body}=replies[0].result;assert.equal(typeof token,'string');assert.ok(token);assert.deepEqual(body,smokePresentation(original[0].expected));
const files=[];
for(const name of fs.readdirSync(folder).sort()) {
 const p=path.join(folder,name),st=fs.lstatSync(p);assert.ok(st.isFile()&&!st.isSymbolicLink());
 const bytes=fs.readFileSync(p);files.push({name,bytes:bytes.length,sha256:hash(bytes)});
}
for(const name of [target.targetId+'.cpuprofile','main.cpuprofile','trace.json']) assert.ok(files.find(f=>f.name===name&&f.bytes>0));
const native=fs.readFileSync('/tmp/oba-szdiag-root-functional-20261217/pkg/oba_wasm_bg.wasm');
assert.equal(hash(native),'a9242804856ec487a0763479f6c7c2983d5e1ca27567ef89836d2224ddbf7128');
assert.equal(fs.existsSync(out),false);
fs.writeFileSync(out,JSON.stringify({status:'CLEAR',scope:'saved-only, no native/browser/replay; one existing independent healthy case',files,
 fullSnapshotIndependentComparison:'PASS',actualConstructorTargetBinding:'PASS',completeRpcPrefixMainTriplesRequiredPairs:'PASS',quiescentStopAcknowledgement:'PASS',
 wallStageAttributionAllowed:true,cpuAttributionAllowed:false,coldCPU:'UNQUALIFIED',postStartCpuExclusiveAttribution:'UNCLAIMED',
 authorDomAssertions:'PASS per completed author receipt/source; no independent visual replay',nativeFrozenFunctionalPackageSha256:hash(native),
 noTimingStatistics:true,no630Seed:true,firstWrongPathAndPriorRealmFailuresPreserved:true},null,2)+'\n');
