from pathlib import Path
import json,hashlib
p=Path(__file__).parent
hand=json.loads((p/'extra-hand-controls-corrected2-before.json').read_bytes());expect={r['handId']:r for r in hand['records']};result={}
for v in ['current','previous']:
 files=[p/(v+'-extra-hand-corrected1.jsonl')]
 if v=='current':files.insert(0,p/'current-extra-hand-first.jsonl')
 got={};refused=[];locale={}
 for f in files:
  for line in f.read_text().splitlines():
   row=json.loads(line)
   if 'rawJson'in row:
    actual=json.loads(row['rawJson'])
    if 'error'in actual:refused.append(row);continue
    assert row['id']not in got;got[row['id']]=actual
   else:
    assert row['actual'] is row['expected'];locale[row['id']]=row
 assert set(got)==set(expect)
 for id,actual in got.items():
  wanted=expect[id]
  for k,x in wanted.get('expectedTrace',{}).items():assert actual['trace'][k]==x
  if 'expectedRaw'in wanted:assert actual['trace']['raw']==wanted['expectedRaw']
  if 'expectedTailRaw'in wanted:assert actual['trace']['raw'][-3:]==wanted['expectedTailRaw']
  for k,x in wanted.get('expectedSummaryFields',{}).items():assert actual['summary'][k]==x
  for k,x in wanted.get('expectedTimelineFields',{}).items():assert [r[k]for r in actual['timeline']]==x
  if 'expectedFaultSeconds'in wanted:assert sum(t for t,c in zip(actual['trace']['countedSeconds'],actual['trace']['confirmed'])if c)==wanted['expectedFaultSeconds']
  if 'expectedCoveredSeconds'in wanted:assert sum(actual['trace']['countedSeconds'])==wanted['expectedCoveredSeconds']
 skip=got['reset-not-trim-fan-null']['source_summary'];assert len(skip)==1 and skip[0]['fault_hours']is None and skip[0]['fault_pct']is None and skip[0]['covered_hours']=='0.0'and skip[0]['active_hours']=='0.0'
 assert set(locale)=={'ascii-setback','kelvin-keyword','ascii-off','ascii-unoccupied'}
 assert len(refused)==(1 if v=='current'else 0)
 if refused:assert json.loads(refused[0]['rawJson'])['error']=={'kind':'parameter','path':'/params/confirm_seconds','message':'Unknown parameter for this rule profile.'}
 result[v]={'sevenFullRequestHandProjections':list(got),'localeControls':list(locale),'preservedFirstAdapterRefusals':len(refused),'globalSkipProjectionSaved':True,'scope':'Other two original stage lemmas occupancy/proof covered by primitive unit controls. These seven full saved envelopes own only worksheet projections, not new complete independent goldens.'}
(p/'extra-saved-review.json').write_text(json.dumps(result,indent=2)+'\n');print('SAVED extra7+locale4 each PASS; original adapter refusal retained;no evaluator calls')
