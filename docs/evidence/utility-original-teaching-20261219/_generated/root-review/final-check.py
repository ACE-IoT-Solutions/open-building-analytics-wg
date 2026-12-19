from pathlib import Path
import hashlib,json,re
from conformance.utility_si import profile_digest
from scripts.utility_si_presentation import presentation
root=Path.cwd();out=Path('/tmp/oba-utility2-parent-current-review-20261219');author=Path('/tmp/oba-utility2-original-teaching-source-final1-20261218')
manifest=json.loads((author/'MANIFEST.json').read_bytes())
assert hashlib.sha256((author/'MANIFEST.json').read_bytes()).hexdigest()=='e7c5b3801d2a3274d817f22d2336e210a27ee70c2a8953ab13be23e8a49ed12d'
for item in manifest['files']:
 b=(author/item['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==item['sha256'] and len(b)==item['bytes']
basis=json.loads((author/'BASIS.json').read_bytes())['sourceInputs']
unchanged=0
for item in basis:
 if item['path'] in {'rules/openfdd/util-interval/notes.md','rules/openfdd/util-monthly/notes.md'}:
  slug=Path(item['path']).parent.name;b=(out/f'{slug}-notes-before.md').read_bytes()
 else:
  b=(root/item['path']).read_bytes();unchanged+=1
 assert hashlib.sha256(b).hexdigest()==item['sha256'] and len(b)==item['bytes']
for slug in ['util-interval','util-monthly']:
 folder=root/f'rules/openfdd/{slug}';notes=(folder/'notes.md').read_text();assert [int(n) for n in re.findall(r'^## (\d+)\.',notes,re.M)]==list(range(1,15))
 public={};value=presentation(folder/'card.yaml',public);data=json.loads((root/f'web/src/data/generated/rule-openfdd.{slug}.json').read_bytes())
 assert data['notes']==notes and data['utilitySIPresentation']==value
 assert 'class="katex"' in data['notesHtml'] and 'katex-error' not in data['notesHtml']
 for name,body in public.items():assert (root/'web/public/vectors'/name).read_bytes()==body
current={'profileDigest':profile_digest(root,'sql'),'reportSha256':hashlib.sha256((root/'conformance/profile-results/utility-si-sql.json').read_bytes()).hexdigest()}
assert current==json.loads((out/'before-digest.json').read_bytes())
receipt={'state':'EDITORIAL_AND_PRESENTATION_CHECKS_PASS','authorMembers':len(manifest['files']),'unchangedBasisInputs':unchanged,'archivedNotesBeforeimages':2,'sectionsPerPage':14,'originalFigures':6,'publishedVectorJSONFiles':56,'digestUnchanged':current,'scientificCalls':0,'publicPromotion':False,'pageDoDComplete':False,'remaining':'Native language breadth, broader domains, aggregate-specific DoD interpretation and other original-plan gates remain separate.'}
(out/'final-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
