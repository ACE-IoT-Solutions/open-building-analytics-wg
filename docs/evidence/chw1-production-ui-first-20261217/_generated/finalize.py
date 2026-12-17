from pathlib import Path
import json,hashlib,subprocess,urllib.request,shutil,zipfile,tarfile
P=Path(__file__).resolve().parent;R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');H=lambda b:hashlib.sha256(b).hexdigest()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='3cec34b0a3afe7f18eb58c0ba80d439cf4ea944d'
assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
before=json.loads((P/'before.json').read_bytes());assert all(H((R/'web/pkg'/name).read_bytes())==rec['sha256'] for name,rec in before['pkg'].items())
http=[]
for port,records in [(4364,json.loads((P/'browser-freeze-first.json').read_bytes())['http']),*[(r['port'],r['http']) for r in json.loads((P/'negative-http-before.json').read_bytes())]]:
 for rec in records:
  raw=urllib.request.urlopen(f'http://127.0.0.1:{port}/'+rec['path']).read();assert len(raw)==rec['bytes'] and H(raw)==rec['sha256'];http.append({'port':port,**rec})
reports={};total=0
for name,want in [('browser-first',1),('browser-discoveryfixed-first',4),('browser-async-first',2),('browser-bound-si-first',1),('browser-negatives-first',2),('browser-many-groups-first',1),('browser-unicode-first',1)]:
 d=json.loads((P/(name+'.json')).read_bytes());stats=d['stats'];assert stats['expected']==want and stats.get('unexpected',0)==(1 if name=='browser-first' else 0)
 if name!='browser-first':assert stats.get('skipped',0)==0
 total+=want;reports[name]={'sha256':H((P/(name+'.json')).read_bytes()),'stats':stats}
assert total==12
# Saved-source archive closes the exact reviewed source, independent of later evidence HEADs.
with tarfile.open(P/'source-3cec34b0-root-lock.tar') as t:
 source=[]
 for m in t:
  if m.isdir():continue
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
  b=t.extractfile(m).read();git=subprocess.check_output(['git','show','3cec34b0:'+m.name],cwd=R);assert b==git;source.append({'path':m.name,'bytes':len(b),'sha256':H(b)})
(P/'source-members.json').write_text(json.dumps(source,indent=2)+'\n')
for v in ['nim','badcard']:shutil.copytree(Path('/tmp/oba-chw-wasm-physical-negatives-20261217')/v/'pkg',P/('actual-'+v+'-pkg'))
# Freeze server logs only after final HTTP observations; active logs remain outside archive closure.
for log in P.glob('server-*.log'):shutil.copy2(log,P/(log.stem+'-frozen.log'))
trace=P/'browser-first/chw-ui-frozen-native-envel-f2f61-empty-batch-and-atomic22003/trace.zip';agents=set();playwright=set()
with zipfile.ZipFile(trace) as z:
 for n in z.namelist():
  if n.endswith('.trace'):
   record=json.loads(z.read(n).splitlines()[0]);playwright.add(record.get('playwrightVersion'))
  if n.endswith('.network'):
   for line in z.read(n).splitlines():
    for header in json.loads(line).get('snapshot',{}).get('request',{}).get('headers',[]):
     if header['name'].lower()=='user-agent':agents.add(header['value'])
receipt={'decision':'functional qualification PASS with stated scope','sourceHead':'3cec34b0a3afe7f18eb58c0ba80d439cf4ea944d','sourceClean':True,'positiveNativeWasmSha256':before['pkg']['oba_wasm_bg.wasm']['sha256'],'newNativeBuild':False,'uniqueSuccessfulUITests':12,'reports':reports,'sourceMembersComparedToGit':len(source),'sourceArchiveSha256':H((P/'source-3cec34b0-root-lock.tar').read_bytes()),'httpPost':http,'positivePkgUnchanged':len(before['pkg']),'actualBrowserFromFirstTrace':{'userAgent':sorted(agents),'playwrightVersion':sorted(x for x in playwright if x),'binaryPathAndHash':'not captured during original launches; no guessing'},'node':subprocess.check_output(['node','--version'],text=True).strip(),'npm':subprocess.check_output(['npm','--version'],text=True).strip(),'limits':['No performance/latency/acceptance claim; no newWASM/Rust build.','Original66 scientific request/expected bytes unchanged; representative UI subset only, prior132 direct native66 executions are separate.','Additional bound/SI envelopes use pinned originalPG aggregate rows with declared outer metadata; oldP/R actuals not independent goldens. Boundempty is later Root-authorized hand nullable projection.','403group/2418observation hand packet independently reviewed before first call; all403rows7columns, pages200/200/3 and exactcompleteexports checked. This is not a2k/100k performance cohort.','Four theme/viewport scopedaxe analyses and keyboard textarea/next/previous checked;200% witness is CSSzoom, not browserchromezoom. No universal accessibility claim.','Zero outbound/page errors recorded in5core UI tests; supplemental tests have narrower targeted assertions.','Three preserved setup failures: successstatus incorrectly awaited on expected22003 refusal; outputmkdir discovery/worker collision; negativeVite /tmp versus/private/tmp root. Source archive first wronglock path also preserved, no browsercall. No product-source or scientific mismatch.','Convenience healthy download filenames can repeat; complete per-core-test worker event ledgers preserve each underlying actual export/request response.','Production globals and unrelated stale reports unmodified; this is not source/legal or global capability admission.']}
(P/'qualification-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({'tests':12,'sourceFiles':len(source),'HTTPassets':len(http),'sourceClean':True,'wasm':receipt['positiveNativeWasmSha256']}))
