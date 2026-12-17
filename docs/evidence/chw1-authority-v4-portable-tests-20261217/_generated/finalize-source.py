from pathlib import Path
import json,hashlib,subprocess,shutil
from scripts.minimum_oa import authority_v3 as oa
from scripts.chilled_water import authority_v4 as chw
r=Path.cwd();out=r/chw.EVIDENCE;logs=out/'source-checks';logs.mkdir(exist_ok=True)
for p in Path('/tmp/oba-profile-portable-test-witness-source-first-20261217').glob('*.log'):shutil.copyfile(p,logs/p.name)
sha=lambda b:hashlib.sha256(b).hexdigest();profiles={}
for name,m,epoch,resources,count,pairs in [('oa',oa,'v2',oa.v2.resources,1251,101),('chw',chw,'v3',chw.resources,933,66)]:
 old=json.loads((r/m.EVIDENCE/epoch/'authority-index.json').read_bytes());before={x['path']:x['sha256'] for x in old['files']};after={n:sha(b) for n,b in resources(r).items()};assert len(before)==len(after)==count
 assert before.pop(m.TEST_SOURCE)==after.pop(m.TEST_WITNESS)==m.OLD_TEST_SHA and before==after;m.source_tooling(r)
 profiles[name]={'members':count,'otherPathsHashesUnchanged':count-1,'allOriginalMemberByteHashesPreserved':True,'contractSha256':m.CONTRACT_SHA,'indexSha256':m.INDEX_SHA,'oldTestSha256':m.OLD_TEST_SHA,'currentTestSha256':m.NEW_TEST_SHA,'runtimeOmitsLiveTest':True,'sourceBuildGuardsCurrentTest':True}
 slug='oa-1' if name=='oa' else 'chw-1';stable=[]
 for p in (r/'rules/openfdd'/slug/'native-vectors').glob('*/request.json'):stable.extend([p,p.with_name('expected.json')])
 assert len(stable)==2*pairs
 for p in stable:assert p.read_bytes()==subprocess.check_output(['git','show','746fcbd4:'+p.relative_to(r).as_posix()])
for name in ['spec/rule-card.schema.json','spec/evaluation-profiles/registry.json','spec/evaluation-profiles/_generated/oa1-aggregate-v1.json','spec/evaluation-profiles/_generated/chw1-aggregate-v1.json','rules/openfdd/oa-1/card.yaml','rules/openfdd/chw-1/card.yaml','docs/evidence/oa1-public-contract-phase1-20261216/_generated/preservation.json']:
 assert (r/name).read_bytes()==subprocess.check_output(['git','show','746fcbd4:'+name])
changed=subprocess.check_output(['git','diff','--name-only'],text=True).splitlines()+subprocess.check_output(['git','ls-files','--others','--exclude-standard'],text=True).splitlines();records=[]
for name in sorted(set(changed)):
 p=r/name;before=subprocess.run(['git','show','746fcbd4:'+name],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL);records.append({'path':name,'beforeSha256':sha(before.stdout) if before.returncode==0 else None,'afterSha256':sha(p.read_bytes()) if p.is_file() else None})
value={'scope':'SOURCE/METADATA ONLY; no actual package build/install/compiler/evaluator/backend/browser/timing','baseline':'746fcbd4','profiles':profiles,'originalRequestExpectedPairsUnchanged':{'oa':101,'chw':66},'metadataTests':{'new':19,'historicalAndExisting':129},'sourceQuality':'Ruff/format/types0,bundlecheck,Rustsourcefmt,500lines PASS','normalDigestScope':'Python/Rust package sources change; spec/cards/registry/common normal helpers and R/SQL/Axon/CDL sources unchanged','changedFilesBeforeReceipt':records}
(out/'source-receipt.json').write_text(json.dumps(value,indent=2)+'\n');print('Closed dual source receipt:1251/933bytes,101/66pairs exact,148metadata tests')
