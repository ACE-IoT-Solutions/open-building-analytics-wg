"""Exercise the exact embedded context copier and guard on disposable copies."""
from pathlib import Path
import json
import runpy
import subprocess
import sys
import tempfile

ROOT = Path('/tmp/oba-vpacc-native-production-20261215')
OUT = Path('/tmp/oba-vpacc-r-context-closure-20261215')
digest = runpy.run_path(str(ROOT / 'conformance/provenance.py'))['corpus_digest']

def program(text):
    return text.split('python3 - "$oba_root" "$oba_context" <<\'PY\'\n', 1)[1].split('\nPY\n', 1)[0]

old = subprocess.check_output(['git', 'show', 'HEAD:packages/r/container/check.sh'], cwd=ROOT, text=True)
fixed = (ROOT / 'packages/r/container/check.sh').read_text()
(OUT / 'before-check.sh').write_text(old)
(OUT / 'after-check.sh').write_text(fixed)
(OUT / 'before-copy.py').write_text(program(old) + '\n')
(OUT / 'after-copy.py').write_text(program(fixed) + '\n')
rows = []
with tempfile.TemporaryDirectory(prefix='oba-r-context-proof.') as temporary:
    tmp = Path(temporary)
    for label, source in [('old', old), ('fixed', fixed)]:
        context = tmp / label
        context.mkdir()
        result = subprocess.run([sys.executable, '-c', program(source), str(ROOT), str(context)], capture_output=True, text=True)
        row = {'case': label, 'returncode': result.returncode, 'rootDigest': digest(ROOT, 'r'), 'contextDigest': digest(context, 'r'), 'stderr': result.stderr}
        row['equal'] = row['rootDigest'] == row['contextDigest']
        assert result.returncode == 0
        assert row['equal'] == (label == 'fixed')
        rows.append(row)
    context = tmp / 'fixed'
    guard = program(fixed).split('digest=runpy.run_path', 1)[1]
    guard = 'from pathlib import Path\nimport runpy,sys\nroot,context=map(Path,sys.argv[1:])\ndigest=runpy.run_path' + guard
    candidates = sorted((context / 'docs/evidence/vpacc-rich-hand-contracts/_generated').rglob('*.json'))
    target = candidates[0]
    original = target.read_bytes()
    for label in ['missing-rich-input', 'changed-rich-input']:
        if label.startswith('missing'):
            target.unlink()
        else:
            target.write_bytes(original + b'\n')
        result = subprocess.run([sys.executable, '-c', guard, str(ROOT), str(context)], capture_output=True, text=True)
        assert result.returncode != 0 and 'Isolated R context omits or changes conformance inputs' in result.stderr
        rows.append({'case': label, 'path': target.relative_to(context).as_posix(), 'returncode': result.returncode, 'stderr': result.stderr, 'rootDigest': digest(ROOT, 'r'), 'contextDigest': digest(context, 'r')})
        target.write_bytes(original)
    assert digest(ROOT, 'r') == digest(context, 'r')
(OUT / 'context-proof.json').write_text(json.dumps({'proof': rows, 'realGoldenInputsModified': False}, indent=2) + '\n')
print(json.dumps(rows, indent=2))
