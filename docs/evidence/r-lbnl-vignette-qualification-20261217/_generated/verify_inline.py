from pathlib import Path
from html.parser import HTMLParser
import sys,re,json,base64,hashlib,xml.etree.ElementTree as ET
p=Path(__file__).parent;version=sys.argv[1];doc=p/(version+'-corrected1-installed/doc');source=(p/'corrected1-source/packages/r/vignettes/lbnl-command-position.Rhtml').read_text();pairs=re.findall(r'<!--begin[.]rcode (?:temperature|actuator|fixture-result)[^\n]*fig[.]cap="([^"]*)"[^\n]*fig[.]alt="([^"]*)"',source);assert len(pairs)==3
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.images=[];self.captions=[];self.incap=False;self.buff=[];self.scripts=[]
 def handle_starttag(self,tag,attrs):
  attrs=dict(attrs)
  if tag=='img':self.images.append(attrs)
  if tag=='figcaption':self.incap=True;self.buff=[]
  if tag=='script':self.scripts.append(attrs)
 def handle_endtag(self,tag):
  if tag=='figcaption':self.captions.append(''.join(self.buff));self.incap=False
 def handle_data(self,value):
  if self.incap:self.buff.append(value)
html=doc/'lbnl-command-position.html';parser=Parser();parser.feed(html.read_text());assert len(parser.images)==len(parser.captions)==3 and not parser.scripts
out=p/(version+'-corrected1-decoded-svg');out.mkdir(exist_ok=False);records=[]
for i,(image,caption,(expected_caption,expected_alt))in enumerate(zip(parser.images,parser.captions,pairs)):
 assert caption==expected_caption and image['alt']==expected_alt
 uri=image['src'];assert uri.startswith('data:image/svg+xml;base64,'),uri[:60]
 raw=base64.b64decode(uri.split(',',1)[1],validate=True);pin=hashlib.sha256(raw).hexdigest();assert pin==image['data-source-svg-sha256']
 assert b'<!DOCTYPE'not in raw and b'<script'not in raw
 root=ET.fromstring(raw);assert root.tag=='{http://www.w3.org/2000/svg}svg'
 for node in root.iter():
  for attr,value in node.attrib.items():
   if attr.endswith('href'):assert value.startswith('#'),value
 file=out/(str(i+1)+'.svg');file.write_bytes(raw);records.append({'svg':file.name,'sha256':pin,'bytes':len(raw),'alt':image['alt'],'caption':caption})
assert (doc/'lbnl-command-position.Rhtml').read_bytes()==(p/'corrected1-source/packages/r/vignettes/lbnl-command-position.Rhtml').read_bytes()
receipt={'scope':'Offline installed HTML/dataURI/SVG exact-byte SHA/labels/source checks; no native/renderer/backend execution','version':version,'images':records,'noExternalImageDependencies':True,'noScripts':True,'nativeLbnlCalls':0,'htmlSha256':hashlib.sha256(html.read_bytes()).hexdigest()}
(p/(version+'-corrected1-inline-receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(version,'INSTALLED all3 inline SVG bytes/alt/captions/selfcontained PASS')
