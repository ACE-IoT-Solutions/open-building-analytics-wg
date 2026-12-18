"""Read-only metadata digest path observer; no source/native namespace patch or science call."""
import hashlib,json,sys
from pathlib import Path
B=Path(__file__).parent;R=B/'root-source';sys.path.insert(0,str(R))
from conformance import provenance
assert Path(provenance.__file__).resolve()==(R/'conformance/provenance.py').resolve()
observed=[]
def observe(frame,event,arg):
 if event=='return' and frame.f_code is provenance.corpus_digest.__code__:
  observed.extend(sorted({p for p in frame.f_locals['paths'] if p.is_file() and '__pycache__' not in p.parts}))
sys.setprofile(observe)
try:digest=provenance.corpus_digest(R,'sql')
finally:sys.setprofile(None)
rows=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in observed]
assert rows and len(rows)==len({r['path'] for r in rows})
with (B/'actual-digest-inputs-first.json').open('x') as f:json.dump(dict(digest=digest,files=rows,metadataOnly=True,observer='return-frame paths, unmodified corpus_digest; no evaluator/backend import or call'),f,indent=2)
print('Digest inputs',len(rows),digest)
