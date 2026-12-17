"""Source-only proposal from pinned integration bytes; does not apply live metadata."""
from pathlib import Path
import difflib,hashlib,json,subprocess
root=Path(__file__).resolve().parents[3]
out=Path(__file__).parent/'_generated/production-admission-proposal'
out.mkdir(exist_ok=True)
base='c0ee9c52'
read=lambda name:subprocess.check_output(['git','show',base+':'+name],cwd=root)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
post={}
notes=('Explicit commissioned binding and calibration; original-order 60-second batch only, '
       'exact microsecond/grid admission and complete signed CUSUM diagnostics. '
       'Owned strict UTF-8 scalar JSON transport preserves NUL identities; typed R inputs '
       'retain strict kinds. Educational reference screening, not commissioned controls.')
for channel in ('airflow','zone-temperature','reheat-differential'):
 name='rules/vpacc/'+channel+'/card.yaml';raw=read(name);card=json.loads(raw)
 before=card['implementations']['r'].copy()
 assert before['status']=='not_implemented' and before['path'] is None
 card['implementations']['r'].update(status='implemented',path='packages/r/R/vpacc-api.R',notes=notes)
 updated=(json.dumps(card,ensure_ascii=False,indent=2)+'\n').encode()
 # Three value replacements preserve every other source byte and member order.
 assert json.loads(updated)['implementations']['python']==json.loads(raw)['implementations']['python']
 post[name]=updated;post['packages/r/inst/cards/vpacc.'+channel+'.json']=updated
name='packages/r/tests/testthat/test-catalog.R';text=read(name).decode()
text=text.replace('expect_length(native, 59L)','expect_length(native, 62L)')
# Integration already includes the qualified OA metadata card; the old assertion is stale.
text=text.replace('expect_length(catalog, 116L)','expect_length(catalog, 117L)')
text=text.replace('c(vpacc, unitary, screening, aircx, economizer, reset_trim, schedule)',
                  'c("openfdd.oa-1", unitary, screening, aircx, economizer, reset_trim, schedule)')
text=text.replace('expect_true(all(apar %in% native))','expect_true(all(apar %in% native))\n  expect_true(all(vpacc %in% native))')
old='''test_that("VPACC metadata refuses before input or commissioning preprocessing", {
  for (id in paste0("vpacc.", c("airflow", "zone-temperature", "reheat-differential"))) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$vpacc$policyId, "oba-vpacc-6964-corrected-60s-v1")
    expect_identical(card$implementations$r$status, "not_implemented")
    expect_error(oba_run(id, NULL, list(bad = TRUE)), class = "oba_not_implemented")
  }
})'''
new='''test_that("VPACC metadata admits only the dedicated batch API", {
  for (id in paste0("vpacc.", c("airflow", "zone-temperature", "reheat-differential"))) {
    card <- oba_describe(id)
    expect_identical(card$pipeline$vpacc$policyId, "oba-vpacc-6964-corrected-60s-v1")
    expect_identical(card$implementations$r$status, "implemented")
    expect_identical(card$implementations$r$path, "packages/r/R/vpacc-api.R")
    expect_error(oba_run(id, stop("frame forced"), stop("params forced")),
      class = "oba_vpacc_batch_only")
    expect_error(oba_run_with_diagnostics(id, stop("frame forced")),
      class = "oba_vpacc_batch_only")
  }
})'''
assert old in text;text=text.replace(old,new);post[name]=text.encode()
name='packages/r/DESCRIPTION';text=read(name).decode()
text=text.replace('Config/oba/native-apar-policies: oba-apar-table-v1\n',
 'Config/oba/native-apar-policies: oba-apar-table-v1\nConfig/oba/native-vpacc-policies: oba-vpacc-6964-corrected-60s-v1\n')
post[name]=text.encode()
name='packages/r/README.md';text=read(name).decode()
text+='''
## Commissioned terminal performance screens

`oba_run_vpacc(rule_id, frame, vpacc_binding, params = list())` evaluates the three
VPACC channels with explicit own-terminal hardware, roles and commissioned
calibration. The result has `policyId`, `raw`, `confirmed`, `diagnostics` and
`summary`; all 17 diagnostic members are retained. It has no canonical timeline.
The dedicated API is batch only; generic `oba_run` routes refuse with
`oba_vpacc_batch_only` before accessing payloads.

`oba_run_vpacc_json(rule_id, request)` accepts plain scalar UTF-8 text, an exact
scalar `json` carrier or unclassed raw UTF-8 bytes. Its owned decoder preserves
NUL-bearing identities and decoded duplicate-last/null semantics, rejects
malformed UTF-8 and lone surrogates, and permits at most 127 nested containers
including the root. Typed R values retain strict classes and numeric kinds.
Clocks use independent exact microticks and the declared 60-second grid;
POSIXct and inferred occupancy/equipment are not accepted. Number output uses
locale-independent exact binary64 decimal values; text can exceed 17 digits.
These educational reference screens are not commissioned controls or field
qualification. See `spec/vpacc/transport.md` and the owned-codec R evidence.
'''
post[name]=text.encode()
name='scripts/check_file_length.py';text=read(name).decode()
needle='            or relative.as_posix() == "web/public/conformance.json"\n'
assert needle in text
text=text.replace(needle,needle+
 '            # Generated R card/source/function hashes; sync-cards.R --check verifies it.\n'
 '            # This exact manifest exemption leaves authored R and cards under the cap.\n'
 '            or relative.as_posix() == "packages/r/inst/source-manifest.json"\n')
post[name]=text.encode()
patch=[];ledger=[]
for name,raw in post.items():
 before=read(name)
 dest=out/'postimages'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
 patch.extend(difflib.unified_diff(before.decode().splitlines(True),raw.decode().splitlines(True),fromfile='a/'+name,tofile='b/'+name))
 ledger.append({'file':name,'beforeSha256':sha(before),'proposedSha256':sha(raw)})
(out/'proposed.patch').write_text(''.join(patch))
# The source overlay deliberately excludes the old private manifest and missing OA mirror.
sourcepatch=subprocess.check_output(['git','diff',base,'--','packages/r',':(exclude)packages/r/inst/source-manifest.json',':(exclude)packages/r/inst/cards/openfdd.oa-1.json'],cwd=root)
(out/'qualified-source-overlay.patch').write_bytes(sourcepatch)
qualified=json.loads((root/'packages/r/inst/source-manifest.json').read_bytes())
base_manifest=json.loads(read('packages/r/inst/source-manifest.json'))
files=dict(base_manifest['files']);files.update(qualified['files'])
for name,raw in post.items():
 if name in files:files[name]=sha(raw)
# Preserve the integration-only qualified OA canonical/mirror hashes.
for name in ['rules/openfdd/oa-1/card.yaml','packages/r/inst/cards/openfdd.oa-1.json']:
 assert name in base_manifest['files'];files[name]=base_manifest['files'][name];assert sha(read(name))==files[name]
projection={'formatVersion':1,'files':dict(sorted(files.items())),'functions':qualified['functions']}
(out/'source-manifest.semantic-projection.json').write_text(json.dumps(projection,indent=2)+'\n')
(out/'proposal-ledger.json').write_text(json.dumps({'base':subprocess.check_output(['git','rev-parse',base],cwd=root,text=True).strip(),'qualifiedSource':'7ac05b8e6a1691688f3a60962333674640418691','changes':ledger,'functionCount':len(projection['functions']),'sourceManifestFiles':len(files),'protectedOaFiles':{name:files[name] for name in files if 'oa-1' in name},'scope':'SOURCE-ONLY, unapplied. Manifest projection requires actual R regeneration/check after authorized integration; preserve OA and every other card/implementation.'},indent=2)+'\n')
print('Source-only proposal prepared; no live cards/mirrors/manifest changed')
