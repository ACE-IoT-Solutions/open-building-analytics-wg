from pathlib import Path
import json,hashlib
B=Path('/tmp/oba-utility-si-native20-installed-precall-20261218');O=Path('/private/tmp/oba-utility-si-native20-first-20261218');R=Path(__file__).parent
j=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=j(B/'native-plan.json'); t=j(O/'terminal.json')
assert t['pass'] is False and t['stopExit']==0 and t['serverPidAbsent'] and t['zeroDrift'] and t['firstFailure']
assert j(O/'native20-command.json')['exit']==1 and j(O/'stop-command.json')['exit']==0
for stage in ('before','after'):
 c=j(O/(stage+'-custody.json'));assert c['actual']=={g:p[g] for g in ('inputs','external','runtime')} and c['zeroDrift'] and c['drift']==[]
 assert j(O/(stage+'-installed-trees.json'))==p['installedTrees']
assert not (O/'db/postmaster.pid').exists() and not (O/'actual/complete.json').exists()
assert sorted(x.name for x in (O/'actual').glob('native-*'))==['native-00']
assert not list((O/'actual').glob('conversion-*'))
d=O/'actual/native-00';controls=j(Path(p['actorCwd'])/'native14.json')['cases'];assert j(d/'input.json')==controls[0]
a=j(d/'raw-error.json');assert a['type']=='TypeError' and a['code'] is None and a['path'] is None
assert "unexpected keyword argument 'cursor_factory'" in a['message']
trace=(d/'traceback.txt').read_text();assert 'native_actor.py", line 96' in trace and 'engine.py", line 43' in trace
assert 'self.connection.cursor(cursor_factory=psycopg.Cursor)' in trace
selected=j(d/'selected-sql.json');site=Path(p['artifact']);query=site/'open_building_analytics/utility_si/rules/util-interval.sql'
assert selected['sql']==query.read_text()
assert not any((d/name).exists() for name in ('stored-inputs.json','raw-fetched.json','raw-return.json','comparison.json'))
r={'scope':'Independent saved first native20 observer failure; no full-result qualification','phaseExit':1,'apiAttempts':1,'selectedAggregateDelegations':0,'remainingNativeCasesUntouched':13,'allSixConversionsUntouched':True,'error':a,'inputAndSelectedSqlPreserved':True,'ownedStopExit':0,'pidAbsent':True,'beforePostInputsAndBothInstalledTreesExact':True,'rawErrorSha256':sha(d/'raw-error.json'),'tracebackSha256':sha(d/'traceback.txt'),'noRetry':True}
(R/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
