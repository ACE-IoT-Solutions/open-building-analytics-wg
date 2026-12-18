import hashlib,importlib.metadata as im,json,sys
from pathlib import Path
import vpacc,duckdb,psycopg
B=Path(__file__).parent;root=Path(vpacc.__file__).resolve().parent;assert root==(B/'production-env/lib/python3.13/site-packages/vpacc').resolve();assert sys.version_info[:2]==(3,13)
files={}
def pin(p):
 p=Path(p);return dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
for name in ('duckdb','psycopg','psycopg-binary'):
 d=im.distribution(name)
 for f in d.files or []:
  p=Path(d.locate_file(f))
  if p.is_file():files[str(p.resolve())]=pin(p)
for p in root.rglob('*'):
 if p.is_file() and '__pycache__' not in p.parts:files[str(p.resolve())]=pin(p)
files[str(Path(sys.executable).resolve())]=pin(sys.executable)
with (B/'runtime-before-native.json').open('x') as f:json.dump(dict(python=sys.version,duckdb=duckdb.__version__,psycopg=psycopg.__version__,pq=psycopg.pq.version(),files=files),f,indent=2)
assert duckdb.__version__=='2.0.1'
print('Runtime pinned',len(files))
