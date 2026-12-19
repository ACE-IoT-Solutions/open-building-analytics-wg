"""Saved-only inspection of 43 trusted locally created original pickle files.

Never point this script at untrusted pickle. No FDD entry point is invoked.
"""
import hashlib
import json
from pathlib import Path
import pickle
import sys

ROOT=Path('/tmp/oba-openfdd-sensor-reference-first-20261217')
env=json.loads((ROOT/'environment-science-source-plus-dynamic1.json').read_bytes())
sys.path[:0]=[str(Path(__file__).resolve().parent),env['sourceRoot'],env['dependencyRoot'],str(ROOT/'actors')]
import numpy as np
import pandas as pd
from index_records import result_indices
out=Path(sys.argv[1]);out.mkdir(exist_ok=False)
rows=[]
for file in sorted((ROOT/'pandas-source-plus-dynamic1-first').rglob('*-RuleResult.pickle')):
    raw=file.read_bytes()
    assert raw[:2]==b'\x80\x05'
    request=json.loads((file.parent/'request.json').read_bytes())
    frame=request['frames'][int(file.stem.split('-')[1])]
    if frame['index']['kind']=='datetime':
        spec=frame['index'];ticks=[-(1<<63) if t is None else int(t) for t in spec['ticks']]
        caller=pd.DatetimeIndex(np.asarray(ticks,dtype='int64').view('datetime64['+spec['unit']+']'),tz=spec['timezone'])
    else:
        from pandas_reference import scalar
        spec=frame['index'];caller=pd.Index([scalar(v) for v in spec['values']],dtype=spec['dtype'])
    # Locally authored trusted original snapshot, not arbitrary external pickle.
    actual=pickle.loads(raw)
    records=result_indices(actual,pd,np)
    alignment={}
    for name,series in [('raw',actual.raw_fault),('confirmed',actual.confirmed_fault),*actual.plot_series.items()]:
        alignment[name]=None if series is None else series.index.equals(caller)
    key=file.parent.relative_to(ROOT/'pandas-source-plus-dynamic1-first').as_posix()
    dest=out/key;dest.mkdir(parents=True)
    (dest/'actual-indices.json').write_text(json.dumps(records,indent=2)+'\n')
    rows.append(dict(case=key,pickleSha256=hashlib.sha256(raw).hexdigest(),callerIndex=frame['index'],alignment=alignment))
(out/'receipt.json').write_text(json.dumps(dict(scope='Saved trusted43pickle index inspection only; no evaluator calls',
    snapshots=len(rows),allNonNullSeriesAlign=all(v is not False for r in rows for v in r['alignment'].values()),cases=rows),indent=2)+'\n')
print(json.dumps(dict(snapshots=len(rows),allNonNullSeriesAlign=all(v is not False for r in rows for v in r['alignment'].values()))))
