"""Independent source/input/runtime custody; no helper or scientific imports."""
from pathlib import Path
from fractions import Fraction
import json,hashlib,stat,struct,math,subprocess
p=Path('/tmp/oba-zone-three-weather-oracle-proposal-20261218/actor-freeze2')
mraw=(p/'MANIFEST.json').read_bytes()
assert hashlib.sha256(mraw).hexdigest()=='743b9a072feb2805b9e35517da6b6cfbfa8187eac1b2e3266c305c08f4035f93'
m=json.loads(mraw)
assert {str(x.relative_to(p)) for x in p.rglob('*') if x.is_file()}=={r['relative'] for r in m['files']}|{'MANIFEST.json'}
for r in m['files']:
 q=p/r['relative'];raw=q.read_bytes()
 assert not q.is_symlink() and len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256'] and stat.S_IMODE(q.stat().st_mode)==r['mode']
s=json.loads((p/'SOURCE-AUTHORITY.json').read_bytes());raw=(p/'source/weather_psychrometrics.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()==s['gitBlobSHA256']
assert raw==subprocess.check_output(['git','-C',s['gitRepository'],'show',s['commit']+':'+s['gitPath']])
for k in ['physicalOriginal','qualifiedWitness']:assert raw==Path(s[k]['path']).read_bytes()
cases=json.loads((p/'INPUTS.json').read_bytes())['cases'];assert len(cases)==20
for c in cases:
 ratio=struct.unpack('>d',bytes.fromhex(c['canonicalRH']['float64Bits']))[0];e=c['oracleFormulaRHOperand']['expectedBits']
 if math.isfinite(ratio) and ratio!=0:
  try:value=float(Fraction.from_float(ratio)*100)
  except OverflowError:value=math.copysign(math.inf,ratio)
 else:value=ratio
 assert (math.isnan(value) and e is None) or struct.pack('>d',value).hex()==e,c['id']
runtime=json.loads((p/'RUNTIME.json').read_bytes())
for r in runtime['files']:
 q=Path(r['path']);data=q.read_bytes()
 assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256'] and stat.S_IMODE(q.stat().st_mode)==r['mode'],q
 assert (str(q.readlink()) if q.is_symlink() else None)==r['symlinkTarget'],q
for r in runtime['inventories'].values():
 base=Path(r['root']);assert sorted(str(q.relative_to(base)) for q in base.rglob('*') if q.is_file())==sorted(r['members'])
output=Path('/tmp/oba-zone-three-weather-formula-oracle-first-20261218')
assert not output.exists() and not Path(str(output)+'.launch.stdout').exists() and not Path(str(output)+'.launch.stderr').exists()
receipt=dict(result='PASS',manifestSHA256=hashlib.sha256(mraw).hexdigest(),payloads=len(m['files']),runtimeFiles=len(runtime['files']),closedRuntimeInventories=len(runtime['inventories']),originalHelperExactGitAndTwoPhysicalWitnesses=True,independentRatioToPercentOperandWitnesses=20,actorSourceReview='All4modules read; successor2 fixes initialized-state postflight; no setters/new Source imports or limits',outputAbsent=True,helperCalls=0,expectationsWritten=False,parentCheckerCorrection='Initial rational product check dropped negativezero sign; corrected identity/sign rule only, no expected edits')
Path(__file__).with_name('receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
