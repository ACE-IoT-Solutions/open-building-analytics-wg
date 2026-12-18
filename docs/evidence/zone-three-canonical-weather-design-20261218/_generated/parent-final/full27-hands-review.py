"""Independent literal hand arithmetic; no candidate/scientific imports or calls."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import Counter
from fractions import Fraction
import hashlib
import json
import struct

BASE = Path('/tmp/oba-zone-three-canonical-contract-hand-20261218/freeze3')
CASES = sum([json.loads((BASE/n).read_bytes())['cases'] for n in
    ('HAND21.json', 'WEATHER-AUX-QUALITY-HAND6.json')], [])

def strict(a, b, path=''):
    assert type(a) is type(b), (path, type(a), type(b))
    if type(a) is float:
        assert struct.pack('>d', a) == struct.pack('>d', b), path
    elif type(a) is dict:
        assert a.keys() == b.keys(), (path, a.keys(), b.keys())
        for k in a:
            strict(a[k], b[k], path+'/'+k)
    elif type(a) is list:
        assert len(a) == len(b), path
        for i, (x,y) in enumerate(zip(a,b)):
            strict(x,y,path+'/'+str(i))
    else:
        assert a == b, (path,a,b)

def labels(clock):
    epoch = datetime(1970,1,1,tzinfo=timezone.utc)
    return [str(epoch+timedelta(seconds=x)) for x in clock]

def semantic(value):
    return float(value) if type(value) in (int,float) else None

def assess(role, values, clock):
    reasons=[]
    for v in values:
        if v is None:
            reasons.append('NULL')
        elif type(v) is dict:
            reasons.append('NON_FINITE' if v['kind']=='number' else 'NON_NUMERIC')
        elif role=='zone_air_temperature' and not 4.444444 <= v <= 37.777778:
            reasons.append('OUT_OF_RANGE')
        else:
            reasons.append(None)
    valid=[i for i,r in enumerate(reasons) if r is None]
    record=dict(role=role,valid_sample_count=len(valid),invalid_sample_count=len(values)-len(valid),
        valid_coverage=round(len(valid)/len(values),4),reason_counts=dict(Counter(r for r in reasons if r)),
        first_valid_timestamp=clock[valid[0]] if valid else None,
        last_valid_timestamp=clock[valid[-1]] if valid else None,
        quality_confidence=round(len(valid)/len(values),4))
    return record,reasons

series_cases=early_cases=0
for c in CASES:
    identity,inp=c['rule'],c['input']
    rows=inp['rows'];n=len(rows);clock=inp['indexSeconds'];idxlabels=labels(clock)
    assert c['expectedIndexLabels']==idxlabels
    params=dict(confirm_seconds=300.0,startup_seconds=0.0,minimum_active_coverage_pct=5.0,
        min_valid_coverage=0.5,require_occupied=True,require_operational_gates=True)
    if identity.endswith('co2-hi'):params['co2_high_ratio']=0.001
    elif identity.endswith('zone-rh'):params.update(rh_low_ratio=0.3,rh_high_ratio=0.6)
    else:params['temp_tol']=2.777778
    params.update(inp['parameters']);strict(params,c['resolvedParameters'])
    preimage=json.dumps(dict(profile=c['profile'],rule_id=identity,params=params),sort_keys=True,separators=(',',':'),ensure_ascii=True)
    assert preimage==c['fingerprintPreimageASCII']
    result=dict(rule_id=identity,equipment_id='ZONE-1',site_id='',building_id='',equipment_type='VAV',
        status=None,applicable=False,missing_roles=[],fault_hours=None,fault_pct=None,sample_count=0,
        fault_sample_count=0,metrics={},debug=None,notes=None,raw_fault=None,confirmed_fault=None,
        plot_series={},params_fingerprint=hashlib.sha256(preimage.encode('ascii')).hexdigest()[:12])
    required='zone_air_co2' if identity.endswith('co2-hi') else 'zone_air_temperature' if identity.endswith('temp-sp') else None
    missing=required and all(required not in row for row in rows)
    active=[r['occupancy_status']>0.05 for r in rows]
    web='weather' in inp;bas=any('outdoor_air_intake_temperature' in r for r in rows)
    metrics=dict(gate_kind='conditional',gate_applied=True,gate_source='occupancy_status',
        active_sample_count=sum(active),active_coverage_pct=round(100*sum(active)/n,2),startup_delay_seconds=0.0,
        weather_source='web' if web else None,has_web_weather=web,has_bas_oat=bas,oa_t_source='web' if web else None)
    quality_roles=list(dict.fromkeys(k for r in rows for k in r if k!='outdoor_air_intake_temperature'))
    assessed={role:assess(role,[r.get(role) for r in rows],idxlabels) for role in quality_roles}
    cleaned={role:[semantic(r.get(role)) if not inp['applyQuality'] or assessed[role][1][i] is None else None
        for i,r in enumerate(rows)] for role in quality_roles}
    if missing:
        result.update(status='SKIPPED_MISSING_ROLES',missing_roles=[required],notes='SKIPPED — missing roles: '+required)
    elif not any(active):
        result.update(status='SKIPPED_EQUIPMENT_OFF',metrics=metrics,
            notes="SKIPPED_EQUIPMENT_OFF — operational gate 'conditional' via occupancy_status: no proven-on samples.")
    elif required and inp['applyQuality'] and all(v is None for v in cleaned[required]):
        result.update(status='SKIPPED_MISSING_ROLES',missing_roles=[required],notes='SKIPPED — no valid samples after quality normalization')
    else:
        series_cases+=1
        roles={k:v[0] for k,v in assessed.items()}
        valid=sum(r['valid_sample_count'] for r in roles.values());invalid=n*len(roles)-valid
        reasons=Counter()
        for r in roles.values():reasons.update(r['reason_counts'])
        valid_indices=[i for i in range(n) if any(v[1][i] is None for v in assessed.values())]
        confidence=min(r['quality_confidence'] for r in roles.values())
        metrics.update(quality=dict(valid_sample_count=valid,invalid_sample_count=invalid,
            valid_coverage=round(valid/(n*len(roles)),4),reason_counts=dict(reasons),
            first_valid_timestamp=idxlabels[valid_indices[0]] if valid_indices else None,
            last_valid_timestamp=idxlabels[valid_indices[-1]] if valid_indices else None,
            quality_confidence=confidence,roles=roles),quality_confidence=confidence,total_sample_count=n)
        if confidence < params['min_valid_coverage']:metrics['quality_below_minimum']=True
        if web and not bas:metrics['oa_t_injected_from']='web'
        if web and bas:
            # Both independently literal weather controls use exactly zero C.
            assert all(r['outdoor_air_intake_temperature']==0 for r in rows)
            assert all(r['weather_service_air_temperature']==0 and r['weather_service_air_relative_humidity']==1
                and r['weather_service_air_wet_bulb_temperature']==0 for r in inp['weather']['rows'])
            metrics.update(oat_meteo_mean_abs_diff_K=0.0,oat_meteo_max_abs_diff_K=0.0)
        raw=[]
        for i in range(n):
            if identity.endswith('co2-hi'):
                v=cleaned['zone_air_co2'][i];flag=v is not None and v>params['co2_high_ratio']
            elif identity.endswith('zone-rh'):
                v=cleaned.get('zone_air_relative_humidity',[None]*n)[i]
                if v is None and cleaned.get('supply_fan_operating_status',[0]*n)[i]>0.05:
                    v=cleaned.get('return_air_relative_humidity',[None]*n)[i]
                flag=v is not None and (v<params['rh_low_ratio'] or v>params['rh_high_ratio'])
            else:
                v=cleaned['zone_air_temperature'][i];sp=cleaned['zone_air_temperature_setpoint'][i]
                flag=v is not None and (v>sp+params['temp_tol'] or v<sp-params['temp_tol'])
            raw.append(flag and active[i])
        deltas=[b-a for a,b in zip(clock,clock[1:])]+[0]
        holds=[d if 0<d<=3600 else 0 for d in deltas]
        cumulative=0;confirmed=[]
        for i,fault in enumerate(raw):
            if not i or fault!=raw[i-1] or deltas[i-1]>3600:cumulative=0
            cumulative+=holds[i] if fault else 0
            confirmed.append(fault and cumulative>=params['confirm_seconds'])
        seconds=sum(h for h,f in zip(holds,confirmed) if f);denom=sum(h for h,a in zip(holds,active) if a)
        hours=float(Fraction(seconds,3600));pct=float(Fraction(seconds*100,denom)) if denom else 0.0
        plots={}
        if required:plots[required]=cleaned[required]
        if identity.endswith('temp-sp') and 'supply_fan_operating_status' in cleaned:
            plots['supply_fan_operating_status']=cleaned['supply_fan_operating_status']
        result.update(status='FAULT' if any(confirmed) else 'PASS',applicable=True,sample_count=n,
            fault_sample_count=sum(confirmed),fault_hours=round(hours,2),fault_pct=round(pct,2),metrics=metrics,
            raw_fault=raw,confirmed_fault=confirmed,plot_series=plots,
            notes=f'{hours:.1f}h fault ({pct:.1f}% of active)' if any(confirmed) else 'No confirmed faults')
    if result['raw_fault'] is None:early_cases+=1
    strict(result,c['expected19'],c['id'])
    side=dict(index=dict(className='pandas.DatetimeIndex',dtype='datetime64[us, UTC]',name=None,labels=idxlabels),
        raw=None,confirmed=None,plots={},debug=None)
    if result['raw_fault'] is not None:
        side.update(raw=dict(dtype='bool',name=None,index='input'),confirmed=dict(dtype='bool',name=None,index='input'),
            plots={k:dict(dtype='float64',name=k,index='input',unit=inp['units'][k]) for k in result['plot_series']})
    strict(side,c['expectedSidecars'],c['id']+'/sidecars')

assert len(CASES)==27
receipt=dict(result='PASS',cases=27,seriesCases=series_cases,earlyCases=early_cases,
    complete19FieldsAndTypedSidecars=True,integerHoldsAndRationalDurations=True,
    directCanonicalPredicatesAndFiniteUnknownPolicy=True,qualityMetricsAndFingerprints=True,
    scope='These27 literal hand cases only; not a rule implementation or general domain proof',
    candidateCalls=0,SourceCalls=0,expectationsWritten=False)
Path(__file__).with_name('receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
