from pathlib import Path
import hashlib,json,re
R=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');O=Path('/tmp/oba-make-profile-orchestration-peer-20261217')
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
registry=json.loads((R/'spec/evaluation-profiles/registry.json').read_bytes())['profiles'];counts={}
for pid,ref in registry.items():
 assert sha(ref['path'])==ref['sha256'];m=json.loads((R/ref['path']).read_bytes());assert m['profileId']==pid
 records=m['cases'];ids=[(x['ruleId'],x['caseId'])for x in records];assert len(ids)==len(set(ids));counts[pid]=len(ids)
assert sorted(counts.values())==[66,101,253]
make=(R/'Makefile').read_text();target=make.split('conformance-profiles:\n',1)[1].split('\nwasm:',1)[0]
for pid in registry:
 assert target.count('--profile '+pid+' ')==2
 assert '--profile '+pid in target
assert target.count(' --out conformance/profile-results/')==6
conformance=make.split('\nconformance:\n',1)[1].split('\nconformance-profiles:',1)[0]
assert 'check_sql_portability.py' in conformance and 'packages/sql/harness/run.py'not in conformance
assert '$(MAKE) conformance-profiles' in conformance and '--profile-reports $(PROFILE_REPORTS)'in conformance
sql=(R/'scripts/check_sql_portability.py').read_text();assert 'for engine in ("duckdb", "postgres"):'in sql
paths=['Makefile','conformance/README.md','scripts/check_sql_portability.py','conformance/profiles.py','conformance/profile_runner.py','conformance/build_matrix.py','packages/python/src/open_building_analytics/conformance.py','packages/rust/crates/oba-cli/src/main.rs','.github/workflows/ci.yml','.github/workflows/deploy.yml','spec/evaluation-profiles/registry.json']+[v['path']for v in registry.values()]
receipt={'decision':'SOURCE CLEAR, no orchestration/native execution by reviewer','sourceHead':'ba9b0770cf2b5dc15d72db780c95b5dd840f8431 with reviewed uncommitted Makefile/README changes','memberships':counts,'sixRoutes':'Python --profile and Rust profile-conformance --profile match registered dispatcher IDs; no --rules subset; explicit six independent profile-results output paths.','sql':'Portability script already executes DuckDB and PostgreSQL once and writes both reports; removed standalone DuckDB invocation was duplicate. Full target still requires OBA_POSTGRES_DSN.','ciDeploy':'CI conformance job and deploy both invoke make conformance; both supply PostgreSQL service/DSN and uv environment. CI uploads normal and profile reports. No workflow mutation.','matrix':'Explicit six named reports passed to existing disjoint strict profile loader; global loader/coverage semantics unchanged.','limits':'No new native run or dependency build; source membership/route review only. Aggregate L1 profile reports never establish global L2/sample-fault coverage.','pins':{p:sha(p)for p in paths}}
(O/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(counts))
