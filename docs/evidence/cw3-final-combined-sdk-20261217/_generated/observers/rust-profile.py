import hashlib,json,shutil,subprocess,sys
from pathlib import Path
b=Path(__file__).parent;s=b/'source';sys.path.insert(0,str(s))
from conformance.condenser_water import run
from conformance.condenser_water_protocol import compare,RULES
exe=b/'consumer-target/debug/oba-cli';used=b/'used-oba-cli';shutil.copy2(exe,used)
manifest=json.loads((s/'spec/evaluation-profiles/_generated/cw3-primary-v1.json').read_bytes())
# Separate direct public core consumer21; CLI normal producer below is another route.
consumer=b/'consumer-target/debug/cw-primary-current-consumer';copy=b/'used-core-consumer';shutil.copy2(consumer,copy)
out=b/'core-public21';out.mkdir()
for row in manifest['cases']:
 folder=out/row['caseId'];folder.mkdir();request=(s/row['request']['path']).read_bytes();expected=(s/row['expected']['path']).read_bytes()
 assert hashlib.sha256(request).hexdigest()==row['request']['sha256'];assert hashlib.sha256(expected).hexdigest()==row['expected']['sha256']
 (folder/'request.json').write_bytes(request);(folder/'expected.json').write_bytes(expected)
 p=subprocess.run([str(copy),row['ruleId'],str(folder/'request.json')],capture_output=True);(folder/'stdout').write_bytes(p.stdout);(folder/'stderr').write_bytes(p.stderr);(folder/'exit.json').write_text(json.dumps(p.returncode)+'\n')
 assert p.returncode==0 and not compare(json.loads(p.stdout),json.loads(expected)),row['caseId']
report,captures=run(s,'rust',rust_cli=used);(b/'cw-primary-rust-report.json').write_text(json.dumps(report,indent=2)+'\n');(b/'cw-primary-rust-captures.json').write_text(json.dumps(captures,indent=2)+'\n');assert len(report['results'])==21 and all(r['pass'] for r in report['results']),report
# Unknown selector preflight must run before trying to open a nonexistent file.
p=subprocess.run([str(used),'condenser-water','--rule','unknown','--request',str(b/'NEVER-EXISTS')],capture_output=True);(b/'cli-preaccess-unknown.stdout').write_bytes(p.stdout);(b/'cli-preaccess-unknown.stderr').write_bytes(p.stderr);assert p.returncode==1 and json.loads(p.stdout)['error']['code']=='rule_identity'
(b/'current-used-rust-binaries.json').write_text(json.dumps([{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [used,copy]],indent=2)+'\n');print('PASS core21/normalCLI21/whole-file preaccess guard')
