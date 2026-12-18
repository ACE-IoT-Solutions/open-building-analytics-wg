"""Source-only annotation/cast inverse review; does not import transferred modules."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216')
files=['packages/sql/reset_trim/identities.py','packages/sql/source_batch/metadata.py','packages/sql/source_transport/native.py']
class Normalize(ast.NodeTransformer):
    def visit_ImportFrom(self,node):
        if node.module in ('typing','collections.abc'):return None
        return node
    def visit_FunctionDef(self,node):
        node.returns=None
        for arg in (*node.args.posonlyargs,*node.args.args,*node.args.kwonlyargs):arg.annotation=None
        return self.generic_visit(node)
    def visit_AnnAssign(self,node):
        if node.value is None:return None
        return self.visit(ast.Assign(targets=[node.target],value=node.value))
    def visit_Call(self,node):
        if isinstance(node.func,ast.Name) and node.func.id=='cast':
            assert len(node.args)==2 and not node.keywords
            return self.visit(node.args[1])
        return self.generic_visit(node)
    def visit_Assign(self,node):
        node=self.generic_visit(node)
        if len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and isinstance(node.value,ast.Name) and node.targets[0].id==node.value.id:return None
        if len(node.targets)==1 and isinstance(node.targets[0],ast.Tuple) and isinstance(node.value,ast.Tuple):
            assert len(node.targets[0].elts)==len(node.value.elts)
            return [ast.Assign(targets=[target],value=value) for target,value in zip(node.targets[0].elts,node.value.elts,strict=True)]
        return node

rows=[]
for rel in files:
    before=subprocess.run(['git','show','d1e8c0858:'+rel],cwd=root,capture_output=True,check=True).stdout
    after=(root/rel).read_bytes()
    a=ast.dump(Normalize().visit(ast.parse(before)),include_attributes=False)
    b=ast.dump(Normalize().visit(ast.parse(after)),include_attributes=False)
    assert a==b,rel
    rows.append({'path':rel,'before':hashlib.sha256(before).hexdigest(),'after':hashlib.sha256(after).hexdigest(),'normalizedAstEqual':True})
receipt={'scope':'Only strip annotations/typing imports/identity casts and normalize tuple initialization; no package imports or calls','files':rows,'scientificCalls':0,'productionArtifactQualification':False}
out=Path('/tmp/oba-sql-eight-type-annotation-review-20261218/receipt.json')
with out.open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(receipt))
