"""Data-only source custody, teaching structure and link checks; no rendering/evaluation."""
from pathlib import Path
import ast
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET

P = Path(__file__).parent
B = json.loads((P / 'BASIS.json').read_bytes())
R = Path(B['root'])

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

for row in B['sourceInputs']:
    path = R / row['path']
    assert path.stat().st_size == row['bytes'] and sha(path) == row['sha256'], row['path']
    assert oct(path.stat().st_mode & 0o777) == row['mode'], row['path']
assert len(B['sourceInputs']) == 75
old = P / 'prior-checkpoint' / 'CHECKPOINT.json'
checkpoint = json.loads(old.read_bytes())
assert len(checkpoint['files']) == 15
for name, row in checkpoint['files'].items():
    path = Path(checkpoint['packet']) / name
    assert path.stat().st_size == row['bytes'] and sha(path) == row['sha256'], name
report = json.loads((R / B['report']['path']).read_bytes())
assert sha(R / B['report']['path']) == B['report']['sha256']
assert report['corpusDigest'] == B['report']['corpusDigest']
assert len(report['results']) == 14 and all(x['pass'] is True for x in report['results'])
minimum = {'healthy', 'fault', 'boundary', 'missing', 'gap', 'gate_off', 'irregular'}
maprows = []
for rule in ['util-interval', 'util-monthly']:
    page = P / 'pages' / rule / 'notes.md'
    text = page.read_text()
    headings = [(i + 1, line) for i, line in enumerate(text.splitlines()) if line.startswith('## ')]
    assert len(headings) == 14
    assert [int(line.split('.')[0][3:]) for _, line in headings] == list(range(1, 15))
    assert 'seven passing public cases' in text and 'generic series Level 2' in text
    assert 'Source operating-status exemption' in text and 'No final power hold' in text
    assert '\\[' not in text and '![' not in text
    math = re.findall(r'\$([^$]+)\$', text)
    assert math and all('\n' not in x for x in math)
    for target in re.findall(r'\]\(([^)]+)\)', text) + re.findall(r'^\[S\d\]: (\S+)', text, re.M):
        resolved = page.parent / target if target.startswith('figures/') else R / 'rules/openfdd' / rule / target
        assert resolved.exists(), target
    for i, (line, heading) in enumerate(headings):
        maprows.append(dict(rule=rule, item=i+1, section=heading.split('. ',1)[1], path=str(page.relative_to(P)), line=line))
    own = [x for x in report['results'] if x['ruleId'] == 'openfdd.' + rule]
    assert len(own) == 7 and all(x['level'] == 1 for x in own)
    assert {json.loads(p.read_bytes())['kind'] for p in (R/'rules/openfdd'/rule/'vectors').glob('*/case.json')} == minimum
    for svg in (page.parent / 'figures').glob('*.svg'):
        root = ET.fromstring(svg.read_bytes())
        assert root.tag == '{http://www.w3.org/2000/svg}svg'
        assert root.find('{http://www.w3.org/2000/svg}title') is not None
        assert root.find('{http://www.w3.org/2000/svg}desc') is not None
        assert 'CC BY 4.0' in svg.read_text()
        assert not any(k.endswith('href') for element in root.iter() for k in element.attrib)
assert len(list((P / 'pages').rglob('*.svg'))) == 6
for source in [P/'author.py', P/'check_source.py']:
    ast.parse(source.read_bytes())
    assert len(source.read_text().splitlines()) < 500
print(json.dumps(dict(status='SOURCE_METADATA_PASS', inputPins=75, preservedCheckpointFiles=15,
    pages=2, sections=28, svg=6, publicReportCases=14, perRule=7,
    reportDigest=report['corpusDigest'], maprows=maprows, interpreter=sys.executable,
    interpreterVersion=sys.version, scienceCalls=0, sourceImports=0, renderCalls=0, rootWrites=0), indent=2))
