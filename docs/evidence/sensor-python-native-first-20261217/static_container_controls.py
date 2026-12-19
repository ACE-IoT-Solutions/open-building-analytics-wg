"""Frozen static-component routes/default NIM only; no detector calls."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import traceback


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--controls',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--dependencies',type=Path,required=True);args=parser.parse_args()
    args.out.mkdir(exist_ok=False)
    raw=args.controls.read_bytes();assert hashlib.sha256(raw).hexdigest()=='cf16bf53edc5b79a98c4a7cc82b18de596cf38d0ad5998a2a6bfbcb633286957'
    cases=json.loads(raw)['cases']
    sys.path[:0]=[str(args.source),str(args.dependencies)]
    from open_building_analytics.sensor_sweeps.contracts import SweepError,PROFILES
    from open_building_analytics.sensor_sweeps import public
    counter={'touches':0}
    def touch(*a,**kw):counter['touches']+=1;raise AssertionError('Unavailable caller touched')
    class Poison:
        __getattribute__=touch;__bytes__=touch;__bool__=touch;__iter__=touch;__str__=touch
    guards=[]
    for selected,profile in PROFILES.items():
        for route in ['json','csv']:
            actual=(public.evaluate_sensor_sweep_json(selected,profile,Poison()) if route=='json' else
                    public.evaluate_sensor_sweep_csv(selected,profile,Poison(),Poison()))
            guards.append(dict(selected=selected,route=route,actual=actual,touches=counter['touches']))
            assert actual['error']['code']=='not_implemented' and counter['touches']==0
    (args.out/'default8-NIM.json').write_text(json.dumps(guards,indent=2)+'\n')
    assert 'open_building_analytics.sensor_sweeps.engine' not in sys.modules
    from open_building_analytics.sensor_sweeps.validation import request,csv_configuration
    from open_building_analytics.sensor_sweeps.lexical import loads
    from open_building_analytics.sensor_sweeps.limit_validation import validate
    count=0
    try:
        with (args.out/'actual-first.jsonl').open('x') as ledger:
            for case in cases:
                for route in ['json','csv']:
                    q=deepcopy(case['request'])
                    if route=='csv':
                        frame=q['frames'][0]
                        frame['index']['ticks']=[]
                        for column in frame['columns'].values():column['values']=[]
                    outcome=None
                    try:
                        if route=='json':
                            checked=request(q['ruleId'],loads(json.dumps(q).encode()))
                        else:
                            config=dict(transportPolicyId='openfdd-sensor-tagged-csv-v1',requestTemplate=q,indexColumn='__index')
                            checked=csv_configuration(q['ruleId'],loads(json.dumps(config).encode()))['requestTemplate']
                        normalized=validate(checked['frames'][0]['attributes']['sweep_limits'])
                        outcome=dict(outcome='accept',normalizedFallback=normalized['fallback'])
                    except SweepError as error:
                        outcome=dict(outcome='refuse',code=error.code,path=error.path,message=error.message)
                    ledger.write(json.dumps(dict(caseId=case['id'],route=route,actual=outcome))+'\n');ledger.flush()
                    assert outcome==case['expected'],(case['id'],route,outcome,case['expected'])
                    count+=1
        (args.out/'complete.json').write_text(json.dumps(dict(componentComparisons=count,defaultNIM=8,
            payloadTouches=counter['touches'],detectorCalls=0,positivePublicOrInstalledClaim=False),indent=2)+'\n')
    except BaseException:
        (args.out/'first-error.txt').write_text(traceback.format_exc());raise


if __name__=='__main__':main()
