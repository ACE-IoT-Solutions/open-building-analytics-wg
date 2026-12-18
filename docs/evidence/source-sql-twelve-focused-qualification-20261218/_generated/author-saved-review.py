"""Saved current reports/new950 authorities only; no native/SDK/SQL/oracle calls."""
import hashlib,json,struct,sys
from pathlib import Path
import jsonschema

BASE=Path('/tmp/oba-source-sql-twelve-focused-production-corrected1-20261218')
PACKET=Path('/tmp/oba-source-sql-twelve-production-plan-20261218/focused-execution-freeze3')
ROOT=BASE/'root-source'
sys.path.insert(0,str(ROOT))
from packages.sql.harness import source_cases


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(Path(path).read_bytes())


def equal(actual,expected,path=''):
    if type(expected) is dict:
        if type(actual) is not dict or actual.keys()!=expected.keys():raise ValueError('Object keys '+path)
        for key,value in expected.items():equal(actual[key],value,path+'/'+key)
    elif type(expected) is list:
        if type(actual) is not list or len(actual)!=len(expected):raise ValueError('Array '+path)
        for i,(a,b) in enumerate(zip(actual,expected,strict=True)):equal(a,b,path+'/'+str(i))
    elif type(expected) in (int,float):
        if type(actual) not in (int,float) or struct.pack('>d',float(actual))!=struct.pack('>d',float(expected)):raise ValueError('Numeric bits '+path)
        if '/flags/' in path and type(actual) is not int:raise ValueError('Integer flag kind '+path)
    elif type(actual) is not type(expected) or actual!=expected:raise ValueError('Scalar '+path)


def declared(actual,expected,rule):
    if rule.startswith('openfdd.econ-') and 'error' in expected:
        if set(actual)!={'error'} or type(actual['error']) is not dict:raise ValueError('ECON whole-batch error shape')
        equal({k:actual['error'].get(k) for k in expected['error']},expected['error'],'/error')
        return 'adopted-ECON-error-code-state-scope'
    equal(actual,expected)
    return 'complete-original-envelope'


def main():
    complete=read(BASE/'complete.json');final=read(BASE/'finally-receipt.json')
    if complete['sourceCommit']!='a2319184ce8d3d6caea883db7247eccc9ec2a577' or final!={'failures':{},'postmasterPidAbsent':True}:raise ValueError('Terminal/source/stop')
    membership=read(PACKET/'FOCUSED-MEMBERSHIP.json')['engines'];schema=read(ROOT/'conformance/results.schema.json')
    output={}
    for engine in ('duckdb','postgres'):
        report=read(ROOT/'conformance/results'/('sql-source12-'+engine+'.json'));jsonschema.validate(report,schema)
        expected={(r['ruleId'],r['caseId']) for r in membership[engine]['rows']};actual={(r['ruleId'],r['caseId']) for r in report['results']}
        if actual!=expected or len(actual)!=len(report['results']):raise ValueError('Closed membership '+engine)
        if report['corpusDigest']!='3be65191ee13f0a68250335d04541b089b021b9165474c39e72925e47aadb2dc' or report.get('engine')!=engine or report['language']!='sql':raise ValueError('Report identity/digest')
        if any(r['level']!=2 or r['pass'] is not True or r['differences']!=[] for r in report['results']):raise ValueError('Report row '+engine)
        prefix=ROOT/'conformance/results'/('sql-source12-'+engine+'.json.source-first');records=[json.loads(line) for line in (prefix/'actual-bodies.jsonl').read_bytes().splitlines()]
        keys={(r['ruleId'],r['caseId']) for r in records};wanted={(r['ruleId'],r['caseId']) for r in membership[engine]['rows'] if r['source12']}
        if keys!=wanted or len(keys)!=950 or len(records)!=950:raise ValueError('Source950 membership '+engine)
        bykey={(r['ruleId'],r['caseId']):r for r in records};scopes={}
        for cardpath in sorted((ROOT/'rules').rglob('card.yaml')):
            card=read(cardpath)
            if card['id'] not in source_cases.SCHEDULE|source_cases.FIXED:continue
            for case in source_cases.cases(ROOT,card):
                row=bykey[(card['id'],case['id'])];directory=prefix/'cases'/card['id']/case['id'];raw=(directory/'stdout').read_bytes()
                if (directory/'request.json').read_bytes()!=case['request'] or row['requestSha256']!=sha(case['request']) or row['stdoutSha256']!=sha(raw):raise ValueError('Request/raw provenance')
                body=json.loads(raw);equal(body,row['actual']);equal(body,read(directory/'actual.json'))
                if read(directory/'exit.json')!={'exit':0}:raise ValueError('CLI exit')
                scope=declared(body,case['expected'],card['id']);scopes[scope]=scopes.get(scope,0)+1
        output[engine]={'rules':len({r['ruleId'] for r in report['results']}),'cases':len(actual),'sourceCases':len(records),'sourceComparisonScopes':scopes,'reportSha256':sha((ROOT/'conformance/results'/('sql-source12-'+engine+'.json')).read_bytes())}
    for label,count in [('frozen-source',24168),('working-source',24168),('runtime',608)]:
        before=read(BASE/(label+'-before.json'));after=read(BASE/(label+'-after.json'))
        if before!=after or len(after['files'])!=count:raise ValueError('Post custody '+label)
        for row in after['files']:
            raw=Path(row['path']).read_bytes()
            if len(raw)!=row['bytes'] or sha(raw)!=row['sha256']:raise ValueError('Current closure '+row['path'])
    result={'sourceCommit':complete['sourceCommit'],'engines':output,'sourceOriginalRequestsPerEngine':950,'sourceOracleCalls':0,'candidateCalls':0,'savedOnly':True,'ownedStopped':True,'scope':'Original950 declared full success/error scopes plus exact maintained PARTIAL12/950 membership/schema/levels/digest; not a global current SQL report; no new oracle or universal parity claim.'}
    path=Path('/tmp/oba-source-sql-twelve-production-plan-20261218/FOCUSED-SAVED-HANDOFF.json')
    with path.open('x') as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps(result))


if __name__=='__main__':main()
