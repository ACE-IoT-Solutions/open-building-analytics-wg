"""Data-only additional original-source requests; no package imports/evaluation."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

BASE = Path('/tmp/oba-openfdd-next-source-intake-20261217')
OUT = Path(sys.argv[1])
OUT.mkdir(exist_ok=False)
rows = []


def write(name, rule, change, *, errors=()):
    request = json.loads((BASE / 'full-hand28-corrected1' / (rule + '-fault') /
                          'pandas-request.json').read_bytes())
    frame = request['frames'][0]
    if rule == 'sv-stale':
        frame['index']['ticks'] = ['1767225600000000000', '1767226500000000000', '1767227400000000000']
        frame['columns']['outdoor_air_intake_temperature']['values'] = [20, None, 20]
        frame['columns']['operating_status']['values'] = [1, 1, 1]
    change(request, frame)
    path = OUT / (name + '.json')
    raw = (json.dumps(request, ensure_ascii=True, indent=2, allow_nan=False) + '\n').encode()
    path.write_bytes(raw)
    rows.append(dict(id=name, path=path.name, bytes=len(raw),
                     sha256=hashlib.sha256(raw).hexdigest(), allowedSourceErrors=list(errors)))


def role_change(role, unit, values):
    def change(q, f):
        f['columns'] = {role: dict(dtype='float64', values=values),
                        'operating_status': dict(dtype='float64', values=[1]*len(values))}
        f['attributes']['units_map'] = {role: unit}
        f['attributes']['series_ids'] = {role: 'POINT-1'}
    return change


quantities = [
    ('humidity', 'outdoor_air_intake_relative_humidity', '%RH', [10, 120, 20]),
    ('pressure', 'discharge_air_static_pressure', 'Pa', [0, 3000, 0]),
    ('flow', 'discharge_air_volume_flow_rate', 'L/s', [0, 6000, 0]),
    ('power', 'chiller_electric_power', 'kW', [0, 20000, 0]),
]
for rule in ['sv-range', 'sv-flatline', 'sv-spike', 'sv-stale']:
    for label, role, unit, values in quantities:
        write(rule+'-'+label, rule, role_change(role, unit, values))

for field, value in [('lo', -100), ('hi', 200), ('spike_delta', 200), ('flat_tol', 100)]:
    rule = {'spike_delta': 'sv-spike', 'flat_tol': 'sv-flatline'}.get(field, 'sv-range')
    def sensor(q, f, field=field, value=value):
        table = f['attributes']['sweep_limits']
        role = deepcopy(next(r for r in table['roles'] if r['role']=='outdoor_air_intake_temperature'))
        role.update(series_id='OAT-1', fields=[field])
        role[field] = value
        table['sensors'] = [role]
        f['attributes']['series_ids'] = {'outdoor_air_intake_temperature': 'OAT-1'}
    write('sensor-own-'+field, rule, sensor)

for rule in ['sv-range', 'sv-flatline', 'sv-spike', 'sv-stale']:
    for mode in ['missing', 'null', 'off', 'unresolved-fallback', 'resolved-no-fallback']:
        def proof(q, f, mode=mode):
            if mode in ['missing', 'unresolved-fallback', 'resolved-no-fallback']:
                f['columns'].pop('operating_status', None)
            else:
                f['columns']['operating_status']['values'] = [None if mode=='null' else 0]*3
            if mode in ['unresolved-fallback', 'resolved-no-fallback']:
                f['columns']['supply_fan_operating_status'] = dict(dtype='float64', values=[1, 1, 1])
            f['attributes']['run_proof_resolved'] = mode != 'unresolved-fallback'
        write(rule+'-proof-'+mode, rule, proof)

for mode in ['duplicate', 'unsorted', 'nat', 's', 'ms', 'us', 'timezone', 'positional', 'integer-labels']:
    for rule in ['sv-range', 'sv-spike', 'sv-stale']:
        def index(q, f, mode=mode):
            spec = f['index']
            ticks = [int(t) for t in spec['ticks']]
            if mode=='duplicate': spec['ticks'] = [str(ticks[0]), str(ticks[0]), str(ticks[2])]
            elif mode=='unsorted': spec['ticks'] = [str(ticks[2]), str(ticks[0]), str(ticks[1])]
            elif mode=='nat': spec['ticks'][1] = None
            elif mode in ['s', 'ms', 'us']:
                factor = {'s': 10**9, 'ms': 10**6, 'us': 1000}[mode]
                spec.update(unit=mode, ticks=[str(t//factor) for t in ticks])
            elif mode=='timezone': spec['timezone'] = 'America/New_York'
            else: f['index'] = dict(kind='non_datetime', dtype='object' if mode=='positional' else 'int64',
                                    values=['a','b','c'] if mode=='positional' else [900,100,500])
        write(rule+'-index-'+mode, rule, index,
              errors=('ValueError', 'TypeError') if mode in ['duplicate', 'nat'] else ())

for label, values in [('bool',[True, False, True]), ('strings',['0','100','bad']),
                      ('mixed',[None,'100',False]), ('whitespace',[' 0 ','\t100\n','NaN'])]:
    def objects(q, f, values=values):
        f['columns']['outdoor_air_intake_temperature'] = dict(dtype='object', values=values)
    write('range-object-'+label, 'sv-range', objects)

for label, overrides in [('defaults', {}), ('legacy-off', {'require_operational_gate':0}),
                         ('legacy-off-new-on', {'require_operational_gate':0,'require_run_proof':1}),
                         ('retired-range', {'sensor_range_lo':-1000,'sensor_range_hi':1000}),
                         ('confirm-null', {'confirm_min':None}), ('empty-cross-context', {'unknown_tuner':3})]:
    def params(q, f, overrides=overrides): q['paramsByRule'] = {'SV-RANGE': overrides}
    write('range-params-'+label, 'sv-range', params, errors=('TypeError','ValueError'))

for age in [0, 300, 301]:
    def weather(q, f, age=age):
        w = deepcopy(f)
        w['index']['ticks'] = [str(int(t)-age*10**9) for t in w['index']['ticks']]
        w['columns'] = {'weather_service_air_temperature': dict(dtype='float64',values=[10,20,30])}
        w['attributes'] = {}
        w.pop('weather', None)
        f['weather'] = w
    write('range-weather-asof-'+str(age), 'sv-range', weather)

manifest = dict(scope='Frozen additional original-source requests before any candidate; not hand expected',
                sourceCommit='16b34032255f76fc4ff527c094c1b63f6f7085bd', cases=rows)
(OUT/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(cases=len(rows),manifestSha256=hashlib.sha256((OUT/'MANIFEST.json').read_bytes()).hexdigest())))
