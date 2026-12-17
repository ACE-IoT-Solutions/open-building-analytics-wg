from pathlib import Path
import subprocess,json,hashlib,shutil
ours=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg');root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');out=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode().strip();status=subprocess.check_output(['git','status','--porcelain=v1'],cwd=root).decode()
(out/'root-status-before.txt').write_text(status)
changed=subprocess.check_output(['git','diff','--name-only','cdd1f938','341c259a','--','packages/r','conformance/provenance.py','scripts/check_file_length.py'],cwd=ours).decode().splitlines()
regenerate={'packages/r/inst/source-manifest.json'}
paths=[n for n in changed if n not in regenerate];assert not any(n.startswith(('spec/','rules/','packages/r/inst/cards/'))for n in paths)
records=[]
for name in paths:
 before=root/name;after=ours/name;assert after.is_file()
 if before.is_file():
  q=out/'before'/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(before,q)
 q=out/'after'/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(after,q)
 records.append({'path':name,'before':sha(before.read_bytes())if before.is_file()else None,'after':sha(after.read_bytes()),'mode':after.stat().st_mode&0o777,'scope':'source-only'})
# Root current files must match the actual reviewed source base before taking ours.
basefiles=[n for n in paths if(root/n).is_file()]
for name in basefiles:
 if name in ['conformance/provenance.py','scripts/check_file_length.py']:continue
 original=subprocess.check_output(['git','show','cdd1f938:'+name],cwd=ours);assert(root/name).read_bytes()==original,name
# Shared paths differ ONLY by the already reviewed R collector/registry additions.
for name in ['conformance/provenance.py','scripts/check_file_length.py']:
 diff=subprocess.run(['git','diff','--no-index','--',str(root/name),str(ours/name)],capture_output=True);assert diff.returncode==1
 (out/(Path(name).name+'.patch')).write_bytes(diff.stdout)
# TEST-ONLY target compatibility: exact3 new global/profileR NIM records, not broad catalog tolerance.
test=out/'after/packages/r/tests/testthat/test-catalog.R';text=test.read_text();assert text.count('expect_length(catalog, 118L)')==1
text=text.replace('expect_length(catalog, 118L)','cw3 <- paste0("openfdd.", c("cw-fan-1", "cw-apr-1", "cw-opt-1"))\n  expect_length(catalog, 121L)')
text=text.replace('"openfdd.oa-1", "openfdd.chw-1", unitary, unavailable_screening, unavailable_aircx,','"openfdd.oa-1", "openfdd.chw-1", cw3, unitary, unavailable_screening, unavailable_aircx,')
text=text.replace('unavailable_schedule_reset, "openfdd.chw-1")','unavailable_schedule_reset, "openfdd.chw-1", cw3)')
anchor='  expect_true(all(native %in% catalog))'
extra='''  for (id in cw3) {
    card <- oba_describe(id)
    capability <- card$implementations$r
    expect_identical(card$specVersion, "0.7.0")
    expect_identical(capability$status, "not_implemented")
    expect_null(capability$path)
    selected <- capability$profiles[["openfdd-condenser-water-pandas-16b34032-v1"]]
    expect_identical(selected$status, "not_implemented")
    expect_null(selected$path)
    expect_identical(selected$outputContractId, "oba-cw3-primary-source-samples-v1")
    expect_error(oba_run(id, stop("payload forced"), stop("params forced")),
      class = "oba_not_implemented"
    )
  }
'''
assert text.count(anchor)==1;text=text.replace(anchor,extra+anchor);test.write_text(text)
for record in records:
 if record['path'].endswith('test-catalog.R'):record['after']=sha(test.read_bytes());record['scope']='reviewedR12 tests + proposedexactCW3 catalog121/NIM compatibility; unexecuted'
# Preserve qualified manifest only as REFERENCE; current Rootcards/121mirrors require real generator.
q=out/'reference/qualified-source-manifest.json';q.parent.mkdir();shutil.copy2(ours/'packages/r/inst/source-manifest.json',q)
# Separate METADATA PROPOSAL; never place these afterimages in source/after or apply here.
ids=[f'openfdd.econ-{i}'for i in range(1,7)]+['openfdd.'+s for s in ['sched-1','sched-247','sched-motor-offhrs','short-cycle','reset-1','trim-1']]
promotions=[]
for id in ids:
 n=f"rules/openfdd/{id.split('.')[1]}/card.yaml";raw=(root/n).read_bytes();card=json.loads(raw);old=card['implementations']['r'];assert old['status']=='not_implemented'and old['path']is None
 family='ECON'if id.startswith('openfdd.econ-')else('schedule/runtime'if id not in ['openfdd.reset-1','openfdd.trim-1']else'RESET/TRIM')
 notes=f'Handwritten native R per-rule {family} entry, with shared native time/summary stages. Private installed R4.6.2/R4.5.3 qualification covers the unchanged source vectors; canonical metadata admission is separate. Educational reference screening, not commissioned controls.'
 proposed=dict(old,status='implemented',path='packages/r/R/'+id.split('.')[1]+'.R',notes=notes)
 assert proposed['expressible']is True and proposed['reason']is None
 promotions.append({'ruleId':id,'path':n,'wholeBeforeSha256':sha(raw),'beforeR':old,'proposedR':proposed,'qualifiedTeachingPath':proposed['path'],'scienceFieldsChanged':False,'applyAuthorized':False})
(out/'R12-PROMOTION-PROPOSAL-ONLY.json').write_text(json.dumps({'status':'NOT_APPLIED_SCHEMA_SEMANTIC_GUARDS_ROOT_OWNED','records':promotions},indent=2)+'\n')
# Docs are byte-exact qualified copies, separate from source. Include complete new evidence namespaces.
folders=['r-openfdd-economizer-schedule-plan-20261217','r-economizer-native-source-20261217','r-schedule-reset-native-source-20261217','r-openfdd-remaining-twelve-native-20261217','r-lbnl-vignette-source-20261217','r-lbnl-vignette-qualification-20261217']
docpins={}
for folder in folders:
 for f in(ours/'docs/evidence'/folder).rglob('*'):
  if f.is_file():
   name=f.relative_to(ours).as_posix();q=out/'docs'/name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,q);docpins[name]=sha(f.read_bytes())
# Freeze unrelated current Root0.7 files and all121 canonical cards; never export their stale replacements.
protected={}
for base in ['spec','rules']:
 for f in(root/base).rglob('*'):
  if f.is_file()and(base=='spec'or f.name=='card.yaml'):protected[f.relative_to(root).as_posix()]=sha(f.read_bytes())
assert len(list((root/'rules').rglob('card.yaml')))==121
rootafter={n:sha((root/n).read_bytes())for n in protected};assert rootafter==protected
for record in records:
 p=root/record['path'];assert (sha(p.read_bytes())if p.is_file()else None)==record['before']
receipt={'rootHEAD':head,'rootRBaseline':'f51/R85 as instructed; existing modifiedR files exactcdd1 beforeimages','sourceShippingR12':'64284f4a','sourceShippingVignette':'341c259a','packetSourceHead':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ours).decode().strip(),'canonicalCatalog':121,'sourcePaths':records,'regenerateAtTarget':sorted(regenerate),'qualifiedFunctionManifestReferenceOnly':str(q),'docs':docpins,'protectedSpecAndCardFiles':protected,'rootMutations':False,'nativeRExecution':False,'promotionsApplied':False,'testCompatibilityExecution':False}
# q above is only a loop temporary; explicit reference avoids ambiguous path provenance.
receipt['qualifiedFunctionManifestReferenceOnly']='reference/qualified-source-manifest.json'
(out/'packet.json').write_text(json.dumps(receipt,indent=2)+'\n');print('SOURCE PACKET',len(records),'paths, docs',len(docpins),'protected',len(protected),'Rootunchanged;cap12separate;manifestmustregenerate')
