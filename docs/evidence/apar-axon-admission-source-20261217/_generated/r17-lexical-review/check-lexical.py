from pathlib import Path
import json,hashlib,subprocess,difflib
r=Path('/tmp/oba-apar-r-native-20261216');out=Path(__file__).resolve().parent
base='docs/evidence/aircx-r-native-20261216/_generated/combined-card-proposal/'
def get(name):
 if name.startswith('chw-notes'):return subprocess.check_output(['git','show','337d13dd:'+base+name],cwd=r)
 target=base.replace('combined-card-proposal/','combined-card-proposal-lexical/')
 return subprocess.check_output(['git','show','0254df17:'+target+name],cwd=r)
sha=lambda b:hashlib.sha256(b).hexdigest()
decoder=json.JSONDecoder()
def span(text,start,key):
 assert text[start]=='{';i=start+1
 while True:
  while text[i].isspace() or text[i]==',':i+=1
  if text[i]=='}':raise ValueError('missing key '+key)
  k,end=decoder.raw_decode(text,i);i=end
  while text[i].isspace():i+=1
  assert text[i]==':';i+=1
  while text[i].isspace():i+=1
  begin=i;_,i=decoder.raw_decode(text,i)
  if k==key:return begin,i

def r_span(body):
 text=body.decode('utf-8');i,j=span(text,len(text)-len(text.lstrip()),'implementations');a,b=span(text,i,'r')
 return len(text[:a].encode()),len(text[:b].encode())
receipt=json.loads(get('receipt.json'));rows=[]
for rec in receipt['cards']:
 name=rec['path'];before=get('preimages/'+name);after=get('postimages/'+name)
 assert sha(before)==rec['beforeSha256'] and sha(after)==rec['proposedSha256']
 old=json.loads(before);new=json.loads(after)
 assert old['id']==new['id']==rec['id'];oldcap=old['implementations']['r'];newcap=new['implementations']['r']
 assert oldcap['status']=='not_implemented' and oldcap['path'] is None
 assert newcap['status']=='implemented' and newcap['path']=='packages/r/R/aircx-api.R'
 allowed={'status','path','notes'};assert {k:v for k,v in oldcap.items() if k not in allowed}=={k:v for k,v in newcap.items() if k not in allowed}
 peeled=json.loads(after);peeled['implementations']['r']=oldcap;assert peeled==old
 a,b=r_span(before);c,d=r_span(after);outside_before=before[:a]+b'<R-CAPABILITY>'+before[b:];outside_after=after[:c]+b'<R-CAPABILITY>'+after[d:]
 rows.append({'id':rec['id'],'beforeSha256':sha(before),'afterSha256':sha(after),'semanticProjectionExact':True,'rawBytesOutsideRRecordEqual':outside_before==outside_after,'beforeLines':len(before.splitlines()),'afterLines':len(after.splitlines()),'outsideBeforeSha256':sha(outside_before),'outsideAfterSha256':sha(outside_after),'newNotes':newcap['notes']})
before=get('chw-notes-before.md');after=get('chw-notes-proposed.md')
oldparas=before.split(b'\n\n');newparas=after.split(b'\n\n');assert len(oldparas)==len(newparas)
changed=[{'index':i,'before':a.decode(),'after':b.decode()} for i,(a,b) in enumerate(zip(oldparas,newparas)) if a!=b]
assert len(changed)==2
for i,(a,b) in enumerate(zip(oldparas,newparas)):
 if i not in {x['index'] for x in changed}:assert a==b
assert all(x['rawBytesOutsideRRecordEqual'] for x in rows) and len(rows)==17
result={'decision':'SOURCE_CLEAR_R17_LEXICAL_AND_CHW_NOTES','source':'0254df17 cards;337d13dd unchanged notes','cards':rows,'rawOutsideEqualCount':sum(x['rawBytesOutsideRRecordEqual'] for x in rows),'semanticEqualCount':len(rows),'notes':{'beforeSha256':sha(before),'afterSha256':sha(after),'changedParagraphs':changed,'otherParagraphsByteExact':True},'mode':'Read-only source/bytes; no schema/card mutation, validator/evaluator/build or test'}
(out/'receipt-lexical.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'cards':len(rows),'rawOutsideEqual':result['rawOutsideEqualCount'],'semanticOnlyRDelta':len(rows),'changedNoteParagraphs':len(changed)}))
