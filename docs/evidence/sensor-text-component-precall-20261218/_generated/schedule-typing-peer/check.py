"""Source/AST-only typing delta review; no schedule module import or call."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
OUT=Path(__file__).parent
BASE='5882cfc32'
FILES=['admission.py','clock.py','codec.py','engine.py','metadata.py']

class Inverse(ast.NodeTransformer):
 def visit_ImportFrom(self,node):
  if node.module=='typing' or node.module=='collections.abc':return None
  return node
 def visit_FunctionDef(self,node):
  node.returns=None
  for arg in [*node.args.posonlyargs,*node.args.args,*node.args.kwonlyargs]:arg.annotation=None
  return self.generic_visit(node)
 def visit_AnnAssign(self,node):
  if node.value is None:return node
  return self.visit(ast.parse(ast.unparse(node.target)+' = '+ast.unparse(node.value)).body[0])
 def visit_Call(self,node):
  if isinstance(node.func,ast.Name) and node.func.id=='cast':
   assert len(node.args)==2
   return self.visit(node.args[1])
  return self.generic_visit(node)
 def visit_Assign(self,node):
  node=self.generic_visit(node)
  if len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and isinstance(node.value,ast.Name) and node.targets[0].id==node.value.id=='capability':return None
  return node
 def visit_Return(self,node):
  if isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='refuse':
   return ast.Expr(value=node.value)
  return self.generic_visit(node)

pins={};returns=0
for file in FILES:
 name='packages/sql/schedule_runtime/'+file
 before=subprocess.check_output(['git','-C',str(ROOT),'show',BASE+':'+name]);after=(ROOT/name).read_bytes()
 (OUT/('before-'+file)).write_bytes(before);(OUT/('after-'+file)).write_bytes(after)
 old,new=ast.parse(before),ast.parse(after)
 if file=='clock.py':returns=sum(isinstance(n,ast.Return) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='refuse' for n in ast.walk(new))
 assert ast.dump(Inverse().visit(new),include_attributes=False)==ast.dump(Inverse().visit(old),include_attributes=False),file
 pins[name]={'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest()}
assert returns==4
admission=ast.parse((ROOT/'packages/sql/schedule_runtime/admission.py').read_bytes())
cls=next(n for n in admission.body if isinstance(n,ast.ClassDef) and n.name=='Admission')
refuse=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='refuse')
assert len(refuse.body)==2 and isinstance(refuse.body[1],ast.Raise) and ast.unparse(refuse.body[1].exc)=='Refusal(self.source, entry[\'kind\'], path, entry[\'message\'])'
calls=[]
for path in (ROOT/'packages/sql/schedule_runtime').glob('*.py'):
 for n in ast.walk(ast.parse(path.read_bytes())):
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='microtick':calls.append({'path':str(path.relative_to(ROOT)),'call':ast.unparse(n)})
assert len(calls)==1 and calls[0]['call']=='microtick(clock, path, self.refuse)'
for name,row in pins.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==row['afterSha256']
receipt={'scope':'SOURCE_ONLY_NO_IMPORT_TEST_FUNCTION_CALL','result':'SOURCE_CLEAR','base':BASE,'files':pins,'fourReturnRefuseChanges':returns,'actualMicrotickCallers':calls,'callbackAlwaysRaisesSameRefusal':True,'inverseASTExactAfterAnnotationIdentityCastRemoval':True,'rootWrites':0,'scheduleImports':0,'sqlOrNativeCalls':0}
(OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
