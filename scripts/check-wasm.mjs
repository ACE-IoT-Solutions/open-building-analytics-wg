// Actual compiled-WASM golden-vector check; no native evaluator or expected-output generation.
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual } from 'node:util';
import { resolve, dirname, join } from 'node:path';
import { initSync, list_rules, describe, run, source_utc_seconds } from '../web/pkg/oba_wasm.js';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
initSync({ module: readFileSync(join(root, 'web/pkg/oba_wasm_bg.wasm')) });
const load = (path) => JSON.parse(readFileSync(path, 'utf8'));
const decode = (series) => Array.from(series, value => value < 0 ? null : Boolean(value));
const folders = new Map(list_rules().map(card => [card.id, card]));
function* walk(path) {
  for (const name of readdirSync(path)) {
    const child = join(path, name);
    if (statSync(child).isDirectory()) yield* walk(child);
    else yield child;
  }
}
let cases = 0;
let unavailableDefinitions = 0;
for (const cardPath of walk(join(root, 'rules'))) {
  if (!cardPath.endsWith('/card.yaml')) continue;
  const card = load(cardPath);
  if (!folders.has(card.id) || !isDeepStrictEqual(describe(card.id), card)) {
    throw Error(`Missing or stale WASM catalog metadata: ${card.id}`);
  }
  if (card.implementations.rust.status === 'not_implemented') {
    let rejected = false;
    try { run(card.id, new Float64Array([NaN]), {}, { invalid: true }); }
    catch (error) {
      if (!String(error).includes('not_implemented')) throw error;
      rejected = true;
    }
    if (!rejected) throw Error(`Unavailable Rust definition executed: ${card.id}`);
    unavailableDefinitions++;
    continue;
  }
  if (!card.implementations.rust.path) throw Error(`Claimed Rust capability has no path: ${card.id}`);
  for (const casePath of walk(join(dirname(cardPath), 'vectors'))) {
    if (!casePath.endsWith('/case.json')) continue;
    const folder = dirname(casePath), test = load(casePath), expected = load(join(folder, 'expected.json'));
    // Golden input columns contain no commas, quotes or embedded line breaks.
    const [head, ...lines] = readFileSync(join(folder, 'input.csv'), 'utf8').trim().split(/\r?\n/).map(line => line.split(','));
    const columns = Object.fromEntries(head.slice(1).map((name, index) => [name,
      Float64Array.from(lines, row => row[index + 1] === '' ? NaN : Number(row[index + 1]))]));
    const source = Boolean(card.pipeline.profile);
    const timestamps = source ? source_utc_seconds(lines.map(row=>row[0])) : Float64Array.from(lines, row => Date.parse(row[0]) / 1000);
    const params = {...test.params,...(source && test.pollSeconds != null ? {pollSeconds:test.pollSeconds} : {})};
    const actual = run(card.id, timestamps, columns, params);
    for (const key of ['profileId','sourceSummary']) {
      if (key in expected && !isDeepStrictEqual(actual[key],expected[key])) throw Error(`${card.id}/${test.id}: ${key} mismatch`);
    }
    if (source && actual.sourceExecution?.version !== 'oba-source-execution-v1') throw Error('Missing actual Source capture');
    for (const key of ['raw', 'confirmed']) {
      if (JSON.stringify(decode(actual[key])) !== JSON.stringify(expected[key])) {
        throw Error(`${card.id}/${test.id}: ${key} mismatch`);
      }
    }
    for (const [key, value] of Object.entries(expected.summary)) {
      const tolerance = test.tolerance?.absoluteSeconds ?? 0;
      const valid = key.endsWith('Seconds') ? Math.abs(value - actual.summary[key]) <= tolerance : value === actual.summary[key];
      if (!valid) throw Error(`${card.id}/${test.id}: summary.${key} mismatch`);
    }
    cases++;
  }
}
const n=2000;
const times=Float64Array.from({ length:n }, (_, i)=>i*60);
const columns={zone_group_mode_last_changed_at:new Float64Array(n).fill(-10000),discharge_air_static_pressure:new Float64Array(n).fill(100),
  discharge_air_static_pressure_setpoint:new Float64Array(n).fill(250),
  supply_fan_speed_command:new Float64Array(n).fill(100),
  supply_fan_operating_status:new Float64Array(n).fill(1)};
const durations=[];
for(let i=0;i<25;i++) {
  const start=performance.now(); run('g36.mzvav.fc01',times,columns,{}); durations.push(performance.now()-start);
}
durations.sort((a,b)=>a-b);
const report={runtime:process.version, casesPassed:cases, catalogDefinitions:folders.size,
  unavailableDefinitionsRejected:unavailableDefinitions, samples:n, iterations:25,
  medianMilliseconds:durations[12],p95Milliseconds:durations[23],
  scope:'Node compiled WASM; browser worker latency is a separate acceptance check'};
if (!cases) throw Error('No cases evaluated');
writeFileSync(join(root,'docs/evidence/wasm-smoke.json'),JSON.stringify(report,null,2)+'\n');
console.log(`WASM: ${cases}/${cases} vectors; 2000-sample median ${durations[12].toFixed(3)}ms`);
