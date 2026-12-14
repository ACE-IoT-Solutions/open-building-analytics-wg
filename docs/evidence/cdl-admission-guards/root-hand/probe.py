from pathlib import Path
import json,sys,shutil
root=Path('/tmp/oba-cdl-root-guard-hand-20261214')
source=Path('/tmp/oba-cdl4-modelica-20261214')
controls=[{'id':'duplicate-card-id','expected':'Reject duplicate card ID before native execution or report write'}, {'id':'duplicate-case-id','expected':'Reject duplicate selected case ID before native execution or report write'}, {'id':'extra-selected-runtime-source','expected':'Reject selected/runtime source file-set mismatch before a canonical report'}, {'id':'post-execution-source-mutation','expected':'Reject source/corpus change between before and after actual execution; remove stale report'}, {'id':'copied-altered-executing-driver','expected':'Reject executing CLI bytes that differ from selected/imported runtime'}, {'id':'missing-duplicate-unknown-native-result','expected':'Reject incomplete or mismatched claimed/result identity multiset before report write'}]
(root/'expected.json').write_text(json.dumps({'scope':'Root-authored pre-fix admission controls; no numerical oracle','controls':controls},indent=2)+'\n')
sys.path.insert(0,str(source))
from packages.cdl.generator.run import registry,collect
from packages.cdl.runner import digest
cardpath=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg/rules/g36.mzvav/fc01/card.yaml')
selected=root/'duplicate-cards'
for folder in ['one','two']:
 p=selected/'rules'/folder/'card.yaml';p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(cardpath,p)
observed={'duplicateCards':{'files':2,'registryEntries':len(registry(selected)),'rejected':False}}
selected=root/'duplicate-cases';out=selected/'rules/one';out.mkdir(parents=True,exist_ok=True);shutil.copy2(cardpath,out/'card.yaml')
for folder in ['one','two']:
 shutil.copytree(cardpath.parent/'vectors/below-fan',out/'vectors'/folder,dirs_exist_ok=True)
rows=collect(selected,'*',candidate=True);observed['duplicateCases']={'count':len(rows),'identities':[[r['ruleId'],r['caseId']] for r in rows],'rejected':False}
selected=root/'extra-selected';shutil.copytree(source/'packages/cdl',selected/'packages/cdl',ignore=shutil.ignore_patterns('target','build','__pycache__'),dirs_exist_ok=True)
p=selected/'conformance/provenance.py';p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/'conformance/provenance.py',p)
a=digest(selected);(selected/'packages/cdl/unexecuted-extra.py').write_text('# Extra source in selected runtime only\n');b=digest(selected)
observed['extraSelectedRuntime']={'before':a,'after':b,'digestChanged':a!=b,'rejected':False}
(root/'observed-before.json').write_text(json.dumps(observed,indent=2)+'\n')
print(json.dumps(observed,indent=2))
