// Actual rebuilt WASM; frozen independent vectors, full typed outputs before comparisons.
import {readFileSync, readdirSync, statSync, writeFileSync, mkdirSync, appendFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join, dirname} from 'node:path';
import {pathToFileURL} from 'node:url';
import {isDeepStrictEqual} from 'node:util';

const root = '/tmp/oba-native-profiles-sql-portal-integration-20261216';
const out = '/tmp/oba-rust-zerohex-wasm-continuation1-20261218';
const prior = '/tmp/oba-rust-zerohex-wasm-first-20261218';
const hash = raw => createHash('sha256').update(raw).digest('hex');
const load = p => JSON.parse(readFileSync(p, 'utf8'));
const save = (p, x) => writeFileSync(p, JSON.stringify(x, null, 2) + '\n', {flag:'wx'});
function* walk(path) {
  for (const name of readdirSync(path).sort()) {
    const child = join(path, name);
    if (statSync(child).isDirectory()) yield* walk(child); else yield child;
  }
}
function typed(value) {
  if (typeof value === 'number') {
    const bits = Buffer.alloc(8); bits.writeDoubleBE(value);
    return {kind:'number', bits:bits.toString('hex')};
  }
  if (ArrayBuffer.isView(value)) return {kind:value.constructor.name,
    bytes:Buffer.from(value.buffer, value.byteOffset, value.byteLength).toString('hex')};
  if (Array.isArray(value)) return value.map(typed);
  if (value !== null && typeof value === 'object') return Object.fromEntries(
    Object.entries(value).map(([k,v]) => [k,typed(v)]));
  return value;
}
const decode = series => Array.from(series, x => x < 0 ? null : Boolean(x));
const cardPaths = [...walk(join(root,'rules'))].filter(p => p.endsWith('/card.yaml'));
const canonical = cardPaths.filter(p => {
  const id = load(p).id; return id.startsWith('g36.mzvav.') || id === 'oba.sensor.flatline';
});
const cases = canonical.flatMap(p => [...walk(join(dirname(p),'vectors'))]
  .filter(x => x.endsWith('/case.json')).map(test => ({card:p,test,
    input:join(dirname(test),'input.csv'),expected:join(dirname(test),'expected.json')})));
if (canonical.length !== 16 || cases.length !== 1005) throw Error('Frozen canonical membership differs');
const zero = load(join(prior,'zerohex-inputs-before.json'));
const files = new Set([...cardPaths,...cases.flatMap(r => Object.values(r)),
  ...[...walk(join(root,'web/pkg'))],...zero.cases.flatMap(r => [r.request.path,r.expected.path])]);
const pins = Object.fromEntries([...files].sort().map(p => [p, hash(readFileSync(p))]));
save(join(out,'consumer-before.json'), {runtime:process.version,canonicalCases:cases.length,
  canonicalRules:16,zeroHexCases:10,observerSha256:hash(readFileSync(new URL(import.meta.url))),pins});
const wasm = await import(pathToFileURL(join(root,'web/pkg/oba_wasm.js')));
wasm.initSync({module:readFileSync(join(root,'web/pkg/oba_wasm_bg.wasm'))});
if (wasm.list_rules().length !== cardPaths.length) throw Error('Metadata count differs');
for (const p of cardPaths) if (!isDeepStrictEqual(wasm.describe(load(p).id),load(p))) {
  throw Error('WASM metadata mismatch: '+p);
}
// Saved-only review of the completed first25 golden comparisons, including the
// failed observer's captured virtual-expiry case. No first25 evaluator replay.
if (!isDeepStrictEqual(pins,load(join(prior,'consumer-before.json')).pins)) throw Error('Prior input/package pins differ');
const saved = readFileSync(join(prior,'canonical-actual-first.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
if (saved.length !== 25) throw Error('Prior case prefix differs');
const decodeBits = x => Buffer.from(x.bytes,'hex');
const scalar = x => x && x.kind === 'number' ? Buffer.from(x.bits,'hex').readDoubleBE() : x;
for (let i=0;i<saved.length;i++) {
  const row=cases[i], record=saved[i], expected=load(row.expected), test=load(row.test);
  if (record.ruleId !== load(row.card).id || record.caseId !== test.id) throw Error('Prefix identity differs');
  for (const key of ['raw','confirmed']) {
    const values=Array.from(decodeBits(record.actual[key]),x=>x===255?null:Boolean(x));
    if (!isDeepStrictEqual(values,expected[key])) throw Error('Saved prefix '+key+' differs');
  }
  for (const [key,value] of Object.entries(expected.summary)) {
    const actual=scalar(record.actual.summary[key]);
    const good=key.endsWith('Seconds')?Math.abs(value-actual)<=(test.tolerance?.absoluteSeconds??0):isDeepStrictEqual(value,actual);
    if (!good) throw Error('Saved prefix summary differs');
  }
}
const last=saved.at(-1), firstTime=Date.parse(readFileSync(cases[24].input,'utf8').trim().split(/\r?\n/)[1].split(',')[0])/1000;
const rawTimes=decodeBits(last.actual.timeline.timestamps);
const timeline=Array.from({length:rawTimes.length/8},(_,i)=>rawTimes.readDoubleLE(i*8));
if (last.caseId!=='sparse-mode-expiry'||!isDeepStrictEqual(timeline,[firstTime,firstTime+120,firstTime+300])||
    last.actual.timeline.raw.bytes!=='ff0101'||last.actual.timeline.confirmed.bytes!=='ff0101') {
  throw Error('Hand-derived sparse expiry timeline differs');
}
save(join(out,'saved-prefix-review.json'),{goldenCases:25,sparseExpiryHandTimeline:true,priorObserverExit:1,replayed:0});
let count = 25;
for (const row of cases.slice(25)) {
  const card = load(row.card), test = load(row.test), expected = load(row.expected);
  const [head,...lines] = readFileSync(row.input,'utf8').trim().split(/\r?\n/).map(x => x.split(','));
  const times = Float64Array.from(lines,x => Date.parse(x[0])/1000);
  const columns = Object.fromEntries(head.slice(1).map((name,i) => [name,
    Float64Array.from(lines,x => x[i+1] === '' ? NaN : Number(x[i+1]))]));
  const actual = wasm.run(card.id,times,columns,test.params);
  appendFileSync(join(out,'canonical-actual-first.jsonl'),JSON.stringify({ruleId:card.id,
    caseId:test.id,actual:typed(actual)})+'\n');
  for (const key of ['raw','confirmed']) if (!isDeepStrictEqual(decode(actual[key]),expected[key])) {
    throw Error(`${card.id}/${test.id}: ${key}`);
  }
  for (const [key,value] of Object.entries(expected.summary)) {
    const good = key.endsWith('Seconds') ? Math.abs(value-actual.summary[key]) <=
      (test.tolerance?.absoluteSeconds ?? 0) : isDeepStrictEqual(value,actual.summary[key]);
    if (!good) throw Error(`${card.id}/${test.id}: summary.${key}`);
  }
  count++;
}
mkdirSync(join(out,'zerohex-actual'));
for (const row of zero.cases) {
  for (const key of ['request','expected']) if (hash(readFileSync(row[key].path)) !== row[key].sha256) {
    throw Error('Frozen derived zero-hex input changed');
  }
  const raw = wasm.run_schedule_runtime('openfdd.sched-1',readFileSync(row.request.path,'utf8'));
  writeFileSync(join(out,'zerohex-actual',row.id+'.txt'),raw,{flag:'wx'});
  if (!isDeepStrictEqual(JSON.parse(raw),load(row.expected.path))) throw Error('Zero-hex mismatch: '+row.id);
}
for (const [p,h] of Object.entries(pins)) if (hash(readFileSync(p)) !== h) throw Error('Input changed: '+p);
save(join(out,'consumer-complete.json'),{canonicalCases:count,canonicalRules:16,
  metadataCards:cardPaths.length,zeroHexWholeBodies:10,inputsUnchanged:true,
  rawBeforeComparison:true,performanceAcceptance:false});
console.log('WASM: saved25 + new980 canonical vectors, 121 metadata cards, 10 derived zero-hex bodies PASS');
