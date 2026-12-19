"""Independent literal transport worksheet, no integer parse/format or FDD calls."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).with_name('_generated')
rows=[]
for digits in [4300,4301,5001]:
    literal='1'+'0'*(digits-2)+'7'
    for negative in [False,True]:
        token=('-' if negative else '')+literal
        rows.append(dict(id=f'integer-{digits}-'+('negative' if negative else 'positive'),
            inputUtf8=token,arithmetic=('-' if negative else '')+f'(10^{digits-1}+7)',
            expected=dict(category='integer',originalLexeme=token,ownedCanonicalDecimal=token),
            scientificResultAsserted=False))
for negative in [False,True]:
    token=('-' if negative else '')+'1'+'0'*4999+'7'
    encoded='{"gates": true, "params": {"unused_integer": '+token+'}, "rule_id": "SV-RANGE"}'
    digest=hashlib.sha1(encoded.encode('ascii')).hexdigest()
    rows.append(dict(id='fingerprint-index5001-'+('negative' if negative else 'positive'),
        integerTag=dict(kind='integer',decimal=token),expectedIndexScalar=dict(kind='integer',decimal=token),
        expectedFingerprintJson=encoded,expectedFingerprintSha1Full=digest,
        expectedFingerprintSha1First12=digest[:12],scientificResultAsserted=False))
rows.extend([
    dict(id='integer-minus-zero',inputUtf8='-0',expected=dict(category='integer',originalLexeme='-0',ownedCanonicalDecimal='0'),scientificResultAsserted=False),
    dict(id='float-minus-zero',inputUtf8='-0.0',expected=dict(category='float',originalLexeme='-0.0',bits='8000000000000000'),scientificResultAsserted=False),
    dict(id='malformed-leading-zero-tag',integerTag=dict(kind='integer',decimal='01'),expected=dict(malformedIntegerTag=True),scientificResultAsserted=False),
])
packet=dict(status='PREDECLARED_UNEXECUTED_TRANSPORT_ONLY',scope='Owned integer lexical/format/fingerprint/index properties only; no FDD expected',cases=rows)
(OUT/'controls.json').write_text(json.dumps(packet,indent=2)+'\n')
print(json.dumps(dict(controls=len(rows),sha256=hashlib.sha256((OUT/'controls.json').read_bytes()).hexdigest())))
