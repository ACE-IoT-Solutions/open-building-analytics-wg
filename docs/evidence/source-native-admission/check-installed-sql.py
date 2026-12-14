"""External installed internal SQL wheel check; no source-profile expected arrays are written."""
from pathlib import Path
import hashlib,json,sys,zipfile
import oba_openfdd_sql as native
from oba_openfdd_sql import evaluate
from oba_openfdd_sql.transport import read_csv
root=Path('/tmp/oba-c3-native-admission-20261214')
out=Path('/tmp/oba-c3-native-sql-package-20261214')
assert Path.cwd()==Path('/private/tmp')
assert Path(native.__file__).resolve().is_relative_to(Path('/tmp/oba-c3-native-sql-installed-20261214').resolve())
folder=root/'rules/openfdd/fc4/vectors/fault'
case=json.loads((folder/'case.json').read_text()); params=dict(case['params'])
if case.get('pollSeconds') is not None: params['pollSeconds']=case['pollSeconds']
clock,columns=read_csv(folder/'input.csv')
result=evaluate('openfdd.fc4',clock,columns,params,root=root,dsn='postgresql://acedrew@127.0.0.1:55432/postgres')
expected=json.loads((folder/'expected.json').read_text())
assert {key:result[key] for key in expected}==expected
assert result['sourceExecution']['engineLocalCapturePolicy']['id']=='postgres-cte-projection-v1'
wheel=next(out.glob('*.whl'))
with zipfile.ZipFile(wheel) as z:
 metadata=z.read(next(n for n in z.namelist() if n.endswith('.dist-info/METADATA'))).decode()
 assert 'License-Expression: MIT AND CC-BY-4.0' in metadata
 assert 'oba_openfdd_sql/upstream/LICENSE' in z.namelist()
 assert z.read('oba_openfdd_sql/NOTICE')==(root/'packages/sql/openfdd_profile/NOTICE').read_bytes()
receipt={'scope':'Internal development wheel installed outside checkout; actual PG17 FC4 Source5+capture; no public release','module':native.__file__,'cwd':str(Path.cwd()),'wheelSha256':hashlib.sha256(wheel.read_bytes()).hexdigest(),'licenseExpression':'MIT AND CC-BY-4.0','vendorLicenseIncluded':True,'actualSource5Case':'openfdd.fc4/fault','typedCaptureVersion':result['sourceExecution']['version']}
(out/'installed-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
