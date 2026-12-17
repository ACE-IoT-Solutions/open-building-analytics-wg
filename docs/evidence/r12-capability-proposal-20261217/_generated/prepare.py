import copy
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
OUT = Path('/tmp/oba-r12-admission-proposal-20261217')
DEC = json.JSONDecoder()
IDS = [f'econ-{n}' for n in range(1, 7)] + ['sched-1', 'sched-247', 'sched-motor-offhrs', 'short-cycle', 'reset-1', 'trim-1']

def sha(b):
    return hashlib.sha256(b).hexdigest()

def spans(s):
    found = {}
    def skip(i):
        while i < len(s) and s[i].isspace(): i += 1
        return i
    def visit(i, path):
        i = skip(i); start = i
        if s[i] == '{':
            i = skip(i + 1)
            while s[i] != '}':
                key, i = DEC.raw_decode(s, i); i = skip(i)
                assert s[i] == ':'
                i = visit(i + 1, path + (key,)); i = skip(i)
                if s[i] == ',': i = skip(i + 1)
                else: break
            i += 1
        elif s[i] == '[':
            i = skip(i + 1); n = 0
            while s[i] != ']':
                i = visit(i, path + (n,)); n += 1; i = skip(i)
                if s[i] == ',': i = skip(i + 1)
                else: break
            i += 1
        else:
            _, i = DEC.raw_decode(s, i)
        found[path] = (start, i)
        return i
    visit(0, ())
    return found

def save(rel, before, after, metadata):
    for sub, body in [('before', before), ('proposed', after)]:
        dest = OUT / sub / rel; dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(body)
    return {'path': rel, 'beforeSha256': sha(before), 'proposedSha256': sha(after), **metadata}

records = []
head = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
for rid in IDS:
    rel = f'rules/openfdd/{rid}/card.yaml'; raw = (ROOT / rel).read_bytes(); text = raw.decode(); old = json.loads(text)
    r = copy.deepcopy(old['implementations']['r'])
    assert r['path'] is None and r['status'] == 'not_implemented'
    r.update(path=f'packages/r/R/{rid}.R', status='implemented', notes='Handwritten native R batch screen with a per-rule teaching entry and shared native stages. Installed R 4.6.2 and R 4.5.3 qualification preserves the independent source cases and complete result envelopes; ordinary 97-rule, 3405-case regression passed on both versions. Educational reference screening, not commissioned controls; no streaming implementation.')
    assert (ROOT / r['path']).is_file()
    limitation = old['applicability']['limitations']
    if rid.startswith('econ-'):
        limitation = limitation.replace('native Python and Rust batch APIs', 'native Python, Rust and R batch APIs').replace('SQL, R and Axon remain unavailable', 'SQL and Axon remain unavailable')
    elif rid in ('reset-1', 'trim-1'):
        limitation = limitation.replace('native Python and Rust retrospective batches', 'native Python, Rust and R retrospective batches')
    else:
        limitation = limitation.replace('Draft educational source profile;', 'Draft educational source profile with native Python, Rust and R retrospective batch APIs;')
    changes = {('revision',): old['revision'] + 1, ('implementations', 'r'): r, ('applicability', 'limitations'): limitation}
    pos = spans(text); edits = []
    for path, value in changes.items():
        a, b = pos[path]; edits.append((a, b, json.dumps(value, ensure_ascii=False, indent=2).replace('\n', '\n    ') if path == ('implementations', 'r') else json.dumps(value, ensure_ascii=False)))
    after = text
    for a, b, value in sorted(edits, reverse=True): after = after[:a] + value + after[b:]
    projected = json.loads(after)
    for path in changes:
        target = projected; original = old
        for key in path[:-1]: target = target[key]; original = original[key]
        target[path[-1]] = original[path[-1]]
    assert projected == old
    # Independently peel replacements at their new spans; all other lexical bytes must be exact.
    peeled = after; newpos = spans(after)
    for a, b, original in sorted([(newpos[p][0], newpos[p][1], text[pos[p][0]:pos[p][1]]) for p in changes], reverse=True): peeled = peeled[:a] + original + peeled[b:]
    assert peeled == text
    records.append(save(rel, raw, after.encode(), {'changedPointers': ['/revision', '/implementations/r', '/applicability/limitations'], 'exactLexicalInverse': True, 'allOtherLanguagesExact': True}))
    notes = ROOT / f'rules/openfdd/{rid}/notes.md'
    if not notes.exists(): continue
    nrel = str(notes.relative_to(ROOT)); before = notes.read_text(); updated = before
    if rid.startswith('econ-'):
        updated = updated.replace('This is an original pre-native teaching contract for the pinned Open-FDD SQL profile.\nIt is not a commissioned control, an implemented evaluator or a healthy-equipment test.', 'This is an original teaching contract for the pinned Open-FDD SQL profile.\nNative Python, Rust and R provide qualified batch screens. These educational reference\nscreens are not commissioned controls or healthy-equipment tests.')
        updated = updated.replace('Python and Rust provide separate native fixed-profile batch APIs and Rust/WASM worked examples. SQL, R and Axon remain unavailable;', 'Python, Rust and R provide separate native fixed-profile batch APIs, with Rust/WASM worked examples. SQL and Axon remain unavailable;')
        assert updated != before and 'SQL, R and Axon remain unavailable' not in updated
    else:
        marker = '## 13. Implementations\n\n'
        assert before.count(marker) == 1
        current = ('Python, Rust and R now provide native retrospective batch screens. The R implementation\nwas qualified on installed R 4.6.2 and R 4.5.3 against the unchanged independent cases\nand the ordinary 97-rule, 3405-case regression. SQL, Axon and CDL remain unavailable.\nCards remain draft; source conformance does not establish commissioned applicability.\n\nThe original metadata-intake declaration below is retained as historical evidence,\nnot current availability:\n\n')
        updated = before.replace(marker, marker + current)
        assert updated.replace(current, '', 1) == before
    records.append(save(nrel, before.encode(), updated.encode(), {'scope': 'current availability teaching prose only; historical source/math/vector content preserved'}))
for rec in records: assert sha((ROOT / rec['path']).read_bytes()) == rec['beforeSha256']
packet = {'status': 'PROPOSAL_ONLY_NOT_APPLIED', 'rootHeadAtRead': head, 'cardCount': 12, 'notesCount': len(records) - 12, 'records': records, 'qualification': {'source': '64284f4a0e5ee040e5bda4160459ae1a81eeeada', 'archiveSha256': '040caafa47db4a43ca8e68ec93f6a3c02cc43011994e508295d37fbf52c26e3e', 'independentCasesPerRuntime': 950, 'ordinaryRulesPerRuntime': 97, 'ordinaryCasesPerRuntime': 3405}, 'limits': ['No shared schema, role, registry, expected, scientific or other-language implementation edits.', 'Prior private qualification does not replace final combined default artifact qualification or report refresh.', 'Root owns application and exact custody/semantic guard updates.']}
(OUT / 'proposal.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps({'cards': 12, 'notes': len(records)-12, 'rootHead': head, 'proposalSha256': sha((OUT / 'proposal.json').read_bytes())}))
