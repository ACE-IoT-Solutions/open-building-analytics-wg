from pathlib import Path
import gzip,hashlib,json,subprocess,urllib.request,sys
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');P=Path('/tmp/oba-bank-capture-integrated-wasm-proof-20261216');B=Path('/tmp/oba-szvav-typed-owner-proof-20261216');OLD=Path('/tmp/oba-szvav-optimized-installed-large-20261216');O=Path(__file__).parent;sha=lambda b:hashlib.sha256(b).hexdigest();sys.path.insert(0,str(R))
from conformance.build_matrix import load_reports
from conformance.profiles import load_profile_reports
reports=load_reports(sorted((R/'conformance/results').glob('*.json')),R)+load_profile_reports(sorted((R/'conformance/profile-results').glob('*.json')),R)
assert len(reports)==9 and all(not r['_stale'] and all(x['pass'] for x in r['results']) for r in reports)
(O/'currentness.json').write_text(json.dumps({'sourceHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'reports':[{'report':r['_path'],'rows':len(r['results']),'current':not r['_stale'],'pass':all(x['pass'] for x in r['results']),'corpusDigest':r['corpusDigest']} for r in reports]},indent=2)+'\n')
native=Path('/tmp/oba-szvav-input-map-reuse-20261216');files=subprocess.check_output(['git','ls-files','packages/rust','Cargo.toml','Cargo.lock'],cwd=native,text=True).splitlines();pins={}
for rel in files:
 a=(R/rel).read_bytes();assert a==(native/rel).read_bytes(),rel;pins[rel]=sha(a)
(O/'rust-source-custody.json').write_text(json.dumps({'nativeSource':'c6658048a9650f43aefe1c8b43224026fe17537e','allMergedRustPackageFilesAndRootCargoExact':True,'files':pins},indent=2)+'\n')
parity=json.loads((P/'byte-parity.json').read_text());assert (parity['cases'],parity['success'],parity['errors'],parity['pages'])==(277,258,19,1533) and parity['fullRawByteEqual'] and parity['snapshotAndPageBytesEqual']
assert parity['oldWasm']=='32c907b3228edbdc556afed809dd28367639a61a4a9e121921cd8bcaf776f0e2' and parity['newWasm']=='a90a8b62754e34180a1e42d7625a914251ea0e8872ea2ef3237936cf3a2494ce'
assert sha((R/'web/pkg/oba_wasm_bg.wasm').read_bytes())==parity['newWasm'];rows=[]
records=json.loads((P/'large36/receipt.json').read_text())['records'];prior={f"{c['recipe']}-{c['rows']}":c for c in json.loads((B/'large36/receipt.json').read_text())['records']};assert len(records)==36
for c in records:
 name=f"{c['recipe']}-{c['rows']}";raw=gzip.decompress((P/'large36'/(name+'.json.gz')).read_bytes());old=gzip.decompress((OLD/name/'rust-cli.json.gz').read_bytes()).removesuffix(b'\n');assert raw==old and sha(raw)==c['rawSha256']==prior[name]['rawSha256'];assert c['counts']['rows']==c['rows'] and c['counts']['segments']>0;assert c['requestSha256']==prior[name]['requestSha256'];rows.append({'case':name,'completeSavedBytes':len(raw),'sha256':sha(raw),'exactOriginal0381':True})
D=R/'web/dist';assets=[D/'index.html',*D.glob('assets/index-*.js'),*D.glob('assets/unitarySZVAV.worker-*.js'),*D.glob('assets/*.wasm')];http=[]
for f in assets:
 url='http://127.0.0.1:4337/'+str(f.relative_to(D));body=urllib.request.urlopen(url).read();assert body==f.read_bytes();http.append({'path':str(f.relative_to(D)),'bytes':len(body),'sha256':sha(body)})
assert any(x['sha256']==parity['newWasm'] for x in http)
(O/'http-custody.json').write_text(json.dumps({'baseUrl':'http://127.0.0.1:4337','actualBytesEqualDisk':True,'assets':http},indent=2)+'\n')
paths=[Path('/tmp/oba-bank-capture-wasm-parity-20261216.mjs'),R/'scripts/szvav_wasm/large.mjs',P/'byte-parity.json',P/'large36/receipt.json'];pkg={str(f.relative_to(R/'web/pkg')):sha(f.read_bytes()) for f in (R/'web/pkg').rglob('*') if f.is_file()}
(O/'receipt.json').write_text(json.dumps({'verdict':'CLEAR bounded source/pkg/HTTP/currentness and saved36 bytes','mergedRustFilesExactNative':len(pins),'allNineCurrentPassing':True,'sourceHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),'wasmBuildSource':'bd88ce6b','webBuildSource':'bd88ce6b','wasmSha256':parity['newWasm'],'authorParity':parity,'independentSavedLarge':rows,'files':{str(f):sha(f.read_bytes()) for f in paths},'pkgFiles':pkg,'reviewerKernelWasmPageBuildTimingRuns':0,'limits':'277raw/258snapshot/1533page actual executions are Root author evidence; independently reviewed driver/results, full36savedbytes and source/pkg/HTTP'},indent=2)+'\n');print('CLEAR:9current reports,',len(pins),'identical Rust files,36saved full rawbytes,actualHTTP/pkg; no kernel/WASM/page/timing rerun')
