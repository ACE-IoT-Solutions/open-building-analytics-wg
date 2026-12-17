from pathlib import Path
import hashlib,json,shutil,subprocess
import psycopg
root=Path('/Users/acedrew/aceiot-projects/open-building-analytics-wg'); out=Path(__file__).parent
packet=root/'docs/evidence/r-schedule-reset-native-source-20261217/_generated/ascii-lower-controls-before.json'
controls=json.loads(packet.read_bytes())['controls'];shutil.copy2(packet,out/'controls-before.json')
assert shutil.disk_usage(out).free>=3*1024**3
pg=Path('/opt/homebrew/opt/postgresql@17/bin'); data=out/'data'; sock=out/'socket';sock.mkdir()
def run(label,args,allowed=(0,)):
 with (out/(label+'.stdout')).open('xb') as so,(out/(label+'.stderr')).open('xb') as se:
  r=subprocess.run(args,stdout=so,stderr=se)
 (out/(label+'.json')).write_text(json.dumps({'command':list(map(str,args)),'exit':r.returncode},indent=2)+'\n')
 assert r.returncode in allowed,(label,r.returncode)
run('port-unused',['lsof','-nP','-iTCP:55461','-sTCP:LISTEN'],(1,))
run('version-first',[str(pg/'postgres'),'--version'])
assert '17.12' in (out/'version-first.stdout').read_text()
(out/'tools-before.json').write_text(json.dumps({str((pg/n).resolve()):hashlib.sha256((pg/n).read_bytes()).hexdigest() for n in ['postgres','initdb','pg_ctl']},indent=2)+'\n')
run('init-first',[str(pg/'initdb'),'-D',str(data),'--locale-provider=libc','--locale=C','--encoding=UTF8','--auth=trust','-U','r12_lower_owner'])
started=False
try:
 run('start-first',[str(pg/'pg_ctl'),'-D',str(data),'-l',str(out/'postgres-first.log'),'-o',f"-k {sock} -h '' -p 55461 -c timezone=UTC",'-w','start']);started=True
 with psycopg.connect(host=str(sock),port=55461,user='r12_lower_owner',dbname='postgres') as conn:
  with conn.cursor() as cur:
   cur.execute("SELECT version(),current_setting('server_version_num'),current_setting('server_encoding'),current_setting('client_encoding'),current_setting('lc_ctype'),current_setting('lc_collate')")
   runtime=cur.fetchone();(out/'runtime-first.json').write_text(json.dumps(runtime,indent=2)+'\n')
   assert runtime[1:]==('170012','UTF8','UTF8','C','C'),runtime
   with (out/'actual-first.jsonl').open('x') as actual:
    for c in controls:
     payload=c['input'].encode('utf-8')
     cur.execute("SELECT encode(%s::bytea,'hex'),encode(convert_to(lower(convert_from(%s::bytea,'UTF8')),'UTF8'),'hex')",(payload,payload))
     row=cur.fetchone();record={'id':c['id'],'inputUtf8Hex':row[0],'actualLowerUtf8Hex':row[1],'expectedLowerUtf8Hex':c['expectedCLower'].encode().hex()}
     actual.write(json.dumps(record)+'\n');actual.flush()
     assert row[0]==payload.hex() and row[1]==record['expectedLowerUtf8Hex'],record
 (out/'complete.json').write_text(json.dumps({'scope':'builtin LOWER only; no FDD or evaluator','count':len(controls),'pass':True,'packetSha256':hashlib.sha256(packet.read_bytes()).hexdigest()},indent=2)+'\n')
finally:
 if started:run('stop-first',[str(pg/'pg_ctl'),'-D',str(data),'-m','fast','-w','stop'])
print('C/POSIX ASCII LOWER8 builtin controls PASS; owned PG stopped; no FDD calls',flush=True)
