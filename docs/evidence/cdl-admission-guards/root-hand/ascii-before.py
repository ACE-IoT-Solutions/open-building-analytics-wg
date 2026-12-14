from pathlib import Path
import json,sys,hashlib
sys.path.insert(0,'/tmp/oba-cdl4-modelica-20261214')
from packages.cdl.transport import csv_frames
root=Path('/tmp/oba-cdl-root-guard-hand-20261214')
(root/'ascii-expected.json').write_text(json.dumps({'scope':'Previously authored root ASCII fixture; independent pre-fix CDL probe','parsedTemperature':[10,None,None,12],'unicodeFraction':'Reject with invalid_timestamp'},indent=2)+'\n')
card={'roles':{'required':[{'name':'fan'},{'name':'temperature'}]}}
frames=csv_frames(Path('/tmp/oba-ascii-csv-hand-20261214/input.csv'),card)
p=root/'unicode-clock.csv';p.write_text('timestamp_utc,fan,temperature\n2026-01-01T00:00:00.١٢٣٤٥٦Z,1,10\n')
clock=csv_frames(p,card)
r={'sourceSha256':hashlib.sha256(Path('/tmp/oba-cdl4-modelica-20261214/packages/cdl/transport.py').read_bytes()).hexdigest(),'actualParsedTemperature':[f['roles']['temperature'] for f in frames],'unicodeFractionAccepted':clock[0]['timestamp']}
(root/'ascii-observed-before.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
