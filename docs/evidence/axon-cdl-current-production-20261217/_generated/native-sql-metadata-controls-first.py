"""Literal metadata-only native helper and current full-preflight controls."""
import hashlib,json,sys,uuid
from pathlib import Path
B=Path(__file__).parent;R=B/'source';sys.path.insert(0,str(R))
from packages.axon.harness.apar_api import parse_native
from packages.axon.harness.run import execute_script,ARTIFACTS
from packages.axon.harness.source_transport import literal
ids=[f'apar.r{n:02}' for n in range(1,29)]
forged=[dict(id='wrong-path',field='path',value='packages/sql/apar/rules/r02.sql'),dict(id='wrong-status',field='status',value='verified'),dict(id='wrong-notes',field='notes',value='forged'),dict(id='extra-field',field='extra',value='unreviewed'),dict(id='wrong-expressible',field='expressible',value=False),dict(id='wrong-reason',field='reason',value='not-qualified')]
unknown=['apar.r00','apar.r29','apar.r1',None,True]
folder=B/'native-sql-metadata-first';folder.mkdir();plan=dict(ids=ids,forged=forged,unknown=unknown,expectedPositive=84,expectedForeignRefusals=6,expectedUnknownRefusals=5,refusalExpected=dict(code='invalid_configuration',path='/card/implementations/sql'),unknownExpected=dict(code='not_implemented',path='/ruleId'),limits='Unrelated parameter/other-language changes are Python-only controls plus native equality source review; no forged native full-preflight claim')
(folder/'plan-before.json').write_text(json.dumps(plan,indent=2)+'\n')
script='''rows: []
'''+literal(ids)+'''.each((identity) => do
  card: obaAparDeclared(identity)
  baseline: obaAparBaseline(identity)
  oldCard: card.set("implementations",card["implementations"].set("sql",baseline["implementations"]["sql"]))
  rows = rows.add({identity:identity,kind:"current-inverse",actual:obaAparForeignSQLInverse(card,baseline,identity)})
  rows = rows.add({identity:identity,kind:"original-inverse",actual:obaAparForeignSQLInverse(oldCard,baseline,identity)})
  rows = rows.add({identity:identity,kind:"current-full-preflight",actual:obaAparPreflight(identity)["card"]})
end)
card: obaAparDeclared("apar.r01")
baseline: obaAparBaseline("apar.r01")
'''+literal(forged)+'''.each((c) => do
  changed: card.set("implementations",card["implementations"].set("sql",card["implementations"]["sql"].set(c["field"],c["value"])))
  error: try do obaAparForeignSQLInverse(changed,baseline,"apar.r01"); {accepted:true} end catch (e) {accepted:false,message:e["dis"]}
  rows = rows.add({identity:c["id"],kind:"forged-sql",actual:error})
end)
'''+literal(unknown)+'''.each((identity) => do
  error: try do obaAparForeignSQLInverse(card,baseline,identity); {accepted:true} end catch (e) {accepted:false,message:e["dis"]}
  rows = rows.add({identity:identity,kind:"unknown-id",actual:error})
end)
echo("OBA_BEGIN"); echo(obaAparJson(rows)); echo("OBA_END")
'''
(folder/'request.axon').write_text(script);label='apar-foreign-sql-metadata-'+uuid.uuid4().hex;(folder/'invocation.json').write_text(json.dumps(dict(label=label,scriptSha256=hashlib.sha256(script.encode()).hexdigest()))+'\n')
try:stdout=execute_script(script,label=label,library=True,repository=R,isolated_inputs=False,output_error_parser=parse_native)
finally:
 for suffix in ('stdout','stderr'):
  p=ARTIFACTS/'generated'/(label+'-'+suffix+'.log')
  if p.exists():(folder/(suffix+'.txt')).write_bytes(p.read_bytes())
rows=parse_native(stdout);(folder/'actual-first.json').write_text(json.dumps(rows,indent=2)+'\n');assert len(rows)==95
expected=[]
for identity in ids:
 card=json.loads((R/f'rules/apar/{identity[-3:]}/card.yaml').read_bytes())
 before=json.loads((R/'docs/evidence/apar-sql-native-20261217/_generated/integration-proposal/card-preimages'/f'rules/apar/{identity[-3:]}/card.yaml').read_bytes())
 expected.extend([(identity,'current-inverse',before),(identity,'original-inverse',before),(identity,'current-full-preflight',card)])
for row,(identity,kind,value) in zip(rows[:84],expected,strict=True):assert row['identity']==identity and row['kind']==kind and row['actual']==value
for row in rows[84:]:
 assert row['actual']['accepted'] is False
 text=row['actual']['message'];p=text.index('OBA_APAR_ERROR:')+len('OBA_APAR_ERROR:');error=json.JSONDecoder().raw_decode(text[p:])[0]
 e=plan['refusalExpected'] if row['kind']=='forged-sql' else plan['unknownExpected'];assert error['code']==e['code'] and error['path']==e['path']
(folder/'receipt.json').write_text(json.dumps(dict(passed=True,currentAndOriginalInversions=56,actualCurrentFullPreflights=28,foreignRefusals=6,unknownRefusals=5,scientificEvaluations=0,limits=plan['limits']),indent=2)+'\n');print('NATIVE METADATA95 PASS',flush=True)
