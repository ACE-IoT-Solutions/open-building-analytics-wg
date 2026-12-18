from pathlib import Path
import subprocess,json,time
O=Path(__file__).parent
for version in ['current','previous']:
 f=O/(version+'-install-first.json')
 while not f.exists():
  assert 'Traceback'not in(O/'run-first.log').read_text();time.sleep(3)
 assert json.loads(f.read_bytes())['exit']==0
 name='oba-r12-final-default-corrected1-'+version+'-20261217'
 jobs=[('runtime-pins',['sh','-c','R RHOME; sha256sum /usr/local/bin/Rscript /usr/local/lib/R/bin/exec/R /usr/local/lib/R/lib/libR.so']),('installed-before-normal',['sh','-c','cd /work/installed/openbuildinganalytics && find . -type f -exec sha256sum {} +']),('used-runtime-export',['tar','-czf','-','/usr/local/bin/Rscript','/usr/local/lib/R/bin/exec/R','/usr/local/lib/R/lib/libR.so'])]
 for label,tail in jobs:
  with(O/(version+'-'+label+('.tar.gz'if label=='used-runtime-export'else'.stdout'))).open('xb')as so,(O/(version+'-'+label+'.stderr')).open('xb')as se:q=subprocess.run(['podman','exec',name,*tail],stdout=so,stderr=se)
  assert q.returncode==0,(version,label,q.returncode)
 print(version,'runtime/installed pins captured afterinstall beforeordinarynormal',flush=True)
