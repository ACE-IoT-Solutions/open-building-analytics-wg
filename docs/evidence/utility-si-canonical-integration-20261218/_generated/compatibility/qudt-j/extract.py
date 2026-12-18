from pathlib import Path
import json,hashlib
from rdflib import Graph,URIRef,RDF,RDFS
root=Path.cwd();b=Path('/tmp/oba-utility-si-qudt-j-witness-20261218');source=b/'qudt-3.4.0-full.ttl';raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='fc7ab1041a382e18fccdda7a99bd2c2a5a3d27e2aaa407561d68c3cf089b562c'
g=Graph().parse(data=raw.decode(),format='turtle');subject=URIRef('http://qudt.org/vocab/unit/J');triples=sorted((s,p,o) for s,p,o in g.triples((subject,None,None)) if p in (RDF.type,RDFS.label));assert triples
lines=sorted(f'{s.n3()} {p.n3()} {o.n3()} .' for s,p,o in triples);addition='\n# Additional exact QUDT 3.4.0 joule term witness.\n'+'\n'.join(lines)+'\n';target=root/'spec/ontologies/qudt-3.4.0-slice.ttl';before=target.read_bytes();beforeg=Graph().parse(data=before.decode(),format='turtle');assert not list(beforeg.triples((subject,None,None)))
target.write_bytes(before+addition.encode());afterg=Graph().parse(target,format='turtle');assert set(afterg)-set(beforeg)==set(triples) and set(beforeg)<=set(afterg)
p=root/'spec/ontologies/lock.json';lock=json.loads(p.read_bytes());entry=next(r for r in lock['files'] if r['name']=='qudt-3.4.0-slice');assert entry['sourceSha256']==hashlib.sha256(raw).hexdigest();entry['selection'].append(str(subject));entry['sha256']=hashlib.sha256(target.read_bytes()).hexdigest();p.write_text(json.dumps(lock,indent=2)+'\n')
receipt={'source':str(source),'sourceSha256':hashlib.sha256(raw).hexdigest(),'version':'3.4.0','subject':str(subject),'addedTriples':len(triples),'previousTriplesPreserved':True,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':entry['sha256'],'scope':'Term rdf:type/label witness only; no general cumulative-meter semantics'}
(b/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');(b/'joule-triples.nt').write_text('\n'.join(lines)+'\n');print(json.dumps(receipt))
