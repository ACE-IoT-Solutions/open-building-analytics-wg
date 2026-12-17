from pathlib import Path
import subprocess,json,hashlib,tarfile,shutil
root=Path(__file__).parent;out=root/'generation';out.mkdir();name='oba-vpacc-r-combined-current-20261216'
image='4f83f7b8d585507be79c0793ed5698c425a96b342d283655319b32f90c2ee37e'
def run(label,args,allowed=(0,)):
 with (out/(label+'.stdout')).open('xb') as o,(out/(label+'.stderr')).open('xb') as e:r=subprocess.run(args,stdout=o,stderr=e)
 (out/(label+'.json')).write_text(json.dumps({'command':args,'exit':r.returncode},indent=2)+'\n')
 assert r.returncode in allowed,(label,r.returncode)
def inside(label,*args,cwd='/work'):run(label,['podman','exec','--workdir',cwd,name,*args])
run('name-absent',['podman','container','exists',name],(1,))
run('create',['podman','create','--name',name,'--pull=never','--network=none','--no-healthcheck','--read-only','--tmpfs','/work:rw,size=2g','--tmpfs','/tmp:rw,size=512m','--cpus=1','--memory=1g','--pids-limit=256',image,'sleep','infinity'])
run('start',['podman','start',name]);run('inspect',['podman','inspect',name])
inside('headroom-before-extract','df','-k','/work','/tmp');inside('directories','mkdir','/work/source','/work/build','/work/library','/work/check')
run('copy-input',['podman','cp',str(root/'input-source.tar'),name+':/work/input.tar'])
inside('extract','tar','-xf','/work/input.tar','-C','/work/source')
inside('input-hashes','sha256sum','-c','INPUT-SHA256SUMS',cwd='/work/source')
inside('version','Rscript','--vanilla','-e','dput(R.version)')
inside('sync-first','Rscript','--vanilla','/work/source/packages/r/tools/sync-cards.R','/work/source')
inside('sync-check-first','Rscript','--vanilla','/work/source/packages/r/tools/sync-cards.R','/work/source','--check')
run('copy-manifest',['podman','cp',name+':/work/source/packages/r/inst/source-manifest.json',str(root/'generated-source-manifest.json')])
actual=json.loads((root/'generated-source-manifest.json').read_bytes());expected=json.loads((root/'reviewed-proposal/source-manifest.semantic-projection.json').read_bytes())
assert actual==expected and len(actual['functions'])==257
# Canonical card/mirror postimages already exactly match; only manifest may change.
inside('generation-hashes-post','sha256sum','-c','INPUT-SHA256SUMS',cwd='/work/source')
print('GENERATION exact257 semantic projection and check PASS')
