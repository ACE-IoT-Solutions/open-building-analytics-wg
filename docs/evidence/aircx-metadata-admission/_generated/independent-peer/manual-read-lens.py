"""Read-only data projection for manual review; no detector or expected arithmetic."""
import json,sys
from pathlib import Path
ROOT=Path('/tmp/oba-aircx-reviewed-hand-corpus-20261214')
def metric(v):
 if isinstance(v,dict):return {k: ([[q.get('hourStartMicros'),q.get('localHourWithOffset'),q.get('unoccupiedSampleCount'),q.get('onCount'),q.get('runPercent')]for q in x] if k=='hourlyObservations' else metric(x))for k,x in v.items()if k not in ('wireHex','parameterEvidence')}
 if isinstance(v,list):return [metric(x)for x in v]
 return v
condition=sys.argv[1]
index=json.loads((ROOT/'docs/evidence/aircx-final-pre-native-handoff/condition-index'/f'{condition}.json').read_text())
for row in index['cases']:
 c=json.loads((ROOT/row['casePath']).read_text());
 if len(sys.argv)>2 and c['id'] not in sys.argv[2:]:continue
 e=json.loads((ROOT/row['expectedPath']).read_text());env=e.get('envelope',e)
 b=c['binding'];print('\nCASE',c['id'],c['kind'],'PARAMS',c.get('parameters',{}),'TZ',b['reportingTimezone'],'PROOF',{k:v for k,v in b['proof'].items()if k!='cohort'},[m['column']for m in b['proof']['cohort']['members']])
 print('BIND', {k:[m['column']for m in v['members']]for k,v in b['cohorts'].items()},'TARGETS',b.get('optionalTargets'), 'EXTRA', {k:v for k,v in b.items()if k not in ['profileId','conditionId','groupId','equipmentId','identityColumn','reportingTimezone','intendedSamplePeriodSeconds','scopeProvenance','proof','cohorts','optionalTargets']})
 print('INPUT',c['input']);print('BASIS',c['basis']['derivation'])
 if 'error'in e:print('REFUSAL',e['error']);continue
 print('RECORDS',json.dumps(metric(env.get('completedRecords',[])),ensure_ascii=False,separators=(',',':')))
 print('PENDING',json.dumps(env.get('pendingState',[]),separators=(',',':')),'ABORTS',json.dumps(env.get('abortedBanks',[]),separators=(',',':')))
 rowblocks=e.get('observationBlocks',env.get('observationEligibility',[]))
 compact=[]
 for block in rowblocks:
  row=block.get('value',block)
  compact.append([block.get('repeat',1),*[row.get(k)for k in ['localDate','proof','parentEligibility','collectionEligibility','dailyEligibility','reason','unavailableCohortIds','sensorQualification','sensorLatches','sensorPassAtMicros']]])
 print('ROWS [repeat,date,proof,parent,collection,daily,reason,holes,qualification,latches,passAt]',json.dumps(compact,ensure_ascii=False,separators=(',',':')))
