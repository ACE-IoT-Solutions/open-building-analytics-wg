"""Closed corrected900 evidence bytes; no unpickling, evaluator or helper imports."""
from pathlib import Path
import hashlib,gzip,json,os,stat
B=Path(__file__).resolve().parent
ROOT=Path('/private/tmp/oba-native-profiles-sql-portal-integration-20261216')
REL=Path('docs/evidence/vav2-source-oracle-20261219')
PARENT=ROOT/REL
D=B/'overlay'/REL/'corrected900';G=D/'_generated';O=G/'objects';O.mkdir(parents=True)
def h(b):return hashlib.sha256(b).hexdigest()
def put(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
names=[
'oba-vav2-corrected900-continuation-design-20261219',
'oba-vav2-corrected900-design-independent-peer-20261219',
'oba-vav2-original14-corrected900-precall-20261219',
'oba-vav2-corrected900-continuation-independent-source-peer-20261219',
'oba-vav2-corrected900-outer-independent-source-peer-20261219',
'oba-vav2-original14-corrected900-first-20261219',
'oba-vav2-original14-corrected900-outer-first-20261219',
'oba-vav2-corrected900-root-supervisor-20261219',
'oba-vav2-corrected900-independent-saved-peer-20261219',
]
selected=[]
for n in names:
 root=Path('/tmp')/n
 for p in sorted(root.rglob('*')):
  if p.is_dir() and not p.is_symlink():continue
  assert p.is_file() and not p.is_symlink(),str(p)
  assert '__pycache__' not in p.parts and p.suffix not in {'.pyc','.pyo','.pod','.xetolib','.so','.dylib'}
  info=p.stat();b=p.read_bytes();selected.append({'source':str(p),'logical':n+'/'+str(p.relative_to(root)),'sha256':h(b),'bytes':len(b),'mode':stat.S_IMODE(info.st_mode)})
parent_readme=PARENT/'README.md';body=parent_readme.read_bytes()
selected.append({'source':str(parent_readme),'logical':'parent-readme-before-corrected900-admission','sha256':h(body),'bytes':len(body),'mode':stat.S_IMODE(parent_readme.stat().st_mode),'historicalPreimage':True})
put(G/'SOURCE-SELECTION.json',selected);os.chmod(G/'SOURCE-SELECTION.json',0o444)
old_objects={p.stem:p for p in (PARENT/'_generated/objects').glob('*.gz')}
logical=[];reused=set();new=set()
for row in selected:
 b=Path(row['source']).read_bytes();assert h(b)==row['sha256']
 assert b[:4] not in [b'PK\x03\x04',b'\x7fELF',b'\xcf\xfa\xed\xfe']
 if row['source'].endswith('.json'):
  v=json.loads(b)
  def private(x):
   if type(x) is dict:return '__CF_USER_TEXT_ENCODING' in x or any(private(y) for y in x.values())
   if type(x) is list:return any(private(y) for y in x)
   return False
  if private(v):
   assert Path(row['source']).name=='environment-before-assert.json'
   assert all(type(x) is dict and set(x)=={'bytes','sha256'} for x in v['unexpectedNamesAndValuePins'].values())
 digest=row['sha256']
 if digest in old_objects:
  p=old_objects[digest];packed=p.read_bytes();assert gzip.decompress(packed)==b and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o444
  stored='../_generated/objects/'+p.name;ownership='existing-initial-archive';reused.add(digest)
 else:
  p=O/(digest+'.gz');stored=str(p.relative_to(D));ownership='new-corrected900-archive';new.add(digest)
  if not p.exists():
   with p.open('wb') as out:
    with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=9) as stream:stream.write(b)
   os.chmod(p,0o444)
  packed=p.read_bytes();assert gzip.decompress(packed)==b
 logical.append(dict(row,stored=stored,storedOwnership=ownership,storedSHA256=h(packed),storedBytes=len(packed),storedMode=292,encoding='gzip/mtime0/empty-name'))
put(G/'COPY-INDEX.json',{'logicalFiles':logical,'uniqueNewObjects':len(new),'uniqueReferencedInitialObjects':len(reused),'sourceSelectionSHA256':h((G/'SOURCE-SELECTION.json').read_bytes()),'scope':'Existing initial objects are referenced only, not recopied; no initial prefix replay or heavy archive duplication.'})
old='A separately captured corrected continuation is undergoing independent saved-data review. This directory preserves the initial failed epoch; it does not claim that later result.'
replacement='The separately captured [corrected900 continuation](corrected900/README.md) has now passed independent saved review for 14 new original calls. Its one saved healthy prefix plus 14 new observations form 15 logical observations exactly once. The initial campaign remains failed; there was no single fifteen-case passing process, native qualification or code/capability/report promotion.'
text=body.decode();assert text.count(old)==1
(B/'before').mkdir();(B/'before/parent-README.md').write_bytes(body)
(B/'overlay'/REL/'README.md').write_text(text.replace(old,replacement))
put(G/'PARENT-README-PREIMAGE.json',{'path':str(REL/'README.md'),'sha256':h(body),'bytes':len(body),'mode':stat.S_IMODE(parent_readme.stat().st_mode),'storedInCopyIndexLogical':'parent-readme-before-corrected900-admission','onlyChange':'Replace the pending-review paragraph with the linked closed corrected900 context; all initial failure/hypothesis prose retained.'})
prefix=Path('/tmp/oba-vav2-original14-firstfailure-independent-saved-peer-20261219/receipt.json');saved=Path('/tmp/oba-vav2-corrected900-independent-saved-peer-20261219/receipt.json')
put(G/'COMPOSITE-REFERENCE.json',{'logicalCoverage':{'savedInitialHealthy':1,'newCorrectedContinuation':14,'total':15,'exactlyOnce':True},'initialCampaignPassed':False,'singleFifteenCaseProcessClaim':False,'initialReceiptSHA256':h(prefix.read_bytes()),'newReceiptSHA256':h(saved.read_bytes()),'initialArchive':'../_generated/COPY-INDEX.json','initialPrefixReference':'../_generated/SAVED-PREFIX-REFERENCE.json','prefixReplayed':False,'newCapabilityCodeReportOrNativePromotion':False})
print(json.dumps({'logicalFiles':len(logical),'newObjects':len(new),'reusedInitialObjects':len(reused),'newStoredBytes':sum(p.stat().st_size for p in O.iterdir())}))
