from pathlib import Path
import json,gzip
root=Path('/tmp/oba-reset-pending-opacity-proof-20261216');base=root/'attempt2';records=[]
scenarios=['dark-desktop','light-desktop','mobile390','text200percent','font-loaded','resized-last-page']
for scenario in scenarios:
 for stage in ['ready','pending','pending-mutated','fresh']:
  pair=json.loads(gzip.decompress((base/f'{scenario}-{stage}.json.gz').read_bytes()));assert len(pair)==2;a,b=pair
  assert a['groups']==b['groups'] and a['page']==b['page'] and a['evaluations']==b['evaluations']
  assert {k:v for k,v in a['root'].items() if k!='token'}=={k:v for k,v in b['root'].items() if k!='token'}
  assert len(a['entries'])==len(b['entries'])
  for index,(x,y) in enumerate(zip(a['entries'],b['entries'])):
   assert {k:v for k,v in x.items() if k not in ('style','before')}=={k:v for k,v in y.items() if k not in ('style','before')}
   for key in ['style','before']:
    if stage.startswith('pending'):
     assert {k:v for k,v in x[key].items() if k not in ('visibility','opacity')}=={k:v for k,v in y[key].items() if k not in ('visibility','opacity')}
     assert x[key]['visibility']=='hidden' and y[key]['visibility']=='visible'
     assert x[key]['opacity']=='1' and y[key]['opacity']==('0' if index==0 and key=='style' else '1')
    else:assert x[key]==y[key]
  records.append({'scenario':scenario,'stage':stage,'entries':len(a['entries']),'allStyleValuesTextGeometryEqualExceptDeclaredProperties':True})
 for stage in ['ready','pending']:
  assert (base/f'{scenario}-0-{stage}.png').read_bytes()==(base/f'{scenario}-1-{stage}.png').read_bytes()
 for stage in ['ready','fresh']:
  assert gzip.decompress((base/f'{scenario}-0-{stage}.json.gz').read_bytes())==gzip.decompress((base/f'{scenario}-1-{stage}.json.gz').read_bytes())
out=Path('/tmp/oba-reset-opacity-root-independent-review-20261216');(out/'pairs-receipt.json').write_text(json.dumps({'pairedSnapshots':records,'exactPNGpairs':12,'exactFullNativeExports':12,'kernelBrowserReplays':0},indent=2)+'\n');print('PASS24pairedfullCSS/text/geometry snapshots;12PNGs;12completeexports')
