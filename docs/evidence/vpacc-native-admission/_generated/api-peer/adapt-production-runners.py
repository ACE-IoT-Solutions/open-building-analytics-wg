from pathlib import Path
r=Path('/tmp/oba-vpacc-native-api-independent-peer-20261215');p=Path('/tmp/oba-vpacc-native-production-20261215');out=r/'production-replay';out.mkdir(exist_ok=True)
s=(r/'probe.py').read_text().replace("sys.path.insert(0,'/tmp/oba-vpacc-python-blind-20261215')",f"sys.path.insert(0,{str(p/'packages/python/src')!r})").replace('from vpacc_candidate import evaluate_candidate,Refusal','from open_building_analytics import evaluate_vpacc as evaluate_candidate,VPACCError as Refusal').replace('from vpacc_candidate.__main__ import process','from open_building_analytics.vpacc import evaluate_request as process').replace("ROOT=pathlib.Path('/tmp/oba-vpacc-native-api-independent-peer-20261215')",f'ROOT=pathlib.Path({str(out)!r})')
old="rust=subprocess.run(['/tmp/oba-vpacc-rust-blind-20261215/target/debug/oba-vpacc-private-candidate'],input=wire,text=True,capture_output=True)"
new="""outputs=[]; errors=[]
for i,((name,q,e),line) in enumerate(zip(cases,wire.splitlines())):
 path=ROOT/f'rust-request-{i}.json';path.write_text(line)
 one=subprocess.run(['/tmp/oba-vpacc-native-production-20261215/target/debug/oba-cli','vpacc','--rule',q['ruleId'],'--request',str(path)],text=True,capture_output=True)
 outputs.append(one.stdout);errors.append(one.stderr)
rust=type('Receipt',(),{'stdout':''.join(outputs),'stderr':''.join(errors)})()"""
assert old in s;s=s.replace(old,new);(r/'production-primary-probe.py').write_text(s)
s=(r/'all-metadata-type-probe.py').read_text().replace("ROOT=ns['ROOT'];evaluate=ns['evaluate_candidate'];Refusal=ns['Refusal']",f"ROOT=pathlib.Path({str(out)!r});sys.path.insert(0,{str(p/'packages/python/src')!r});from open_building_analytics import evaluate_vpacc as evaluate,VPACCError as Refusal")
s=s.replace("name='all-metadata-first-results.json' if len(sys.argv)==1 else 'all-metadata-production-results.json'","name='all-metadata-production-results.json'")
(r/'production-metadata-probe.py').write_text(s)
