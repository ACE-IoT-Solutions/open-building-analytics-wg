from pathlib import Path
import hashlib,json
B=Path('/tmp/oba-r-s6-public-normal79-proof-20261217');O=Path('/tmp/oba-r-s6-public-independent-review-20261217');P=Path('/tmp/oba-r-s6-installed-current-20261217/normal79-current.json')
raw=(B/'r.json').read_bytes();current=json.loads(raw);prior=json.loads(P.read_bytes());assert hashlib.sha256(raw).hexdigest()=='fc90f78914a3548162d887c831ef384727932c212616c51fa6079e209d27d42f'
a=current['results'];b=prior['results'];pairs=[(x['ruleId'],x['caseId'])for x in a];assert len(a)==len(b)==len(pairs)==len(set(pairs))==2296
assert pairs==[(x['ruleId'],x['caseId'])for x in b]and len({r for r,c in pairs})==79
assert all(x['pass']is True and x['level']==2 and x['differences']==[]for x in a)
assert current['language']=='r'and current['corpusDigest']=='1a6eb58320cfbb47f914743e28d95bf54aa0c23421b9f5243b196d585cf23836'
record={'decision':'SEPARATE NORMAL79 SAVED ADDENDUM CLEAR','reportSha256':hashlib.sha256(raw).hexdigest(),'rules':79,'uniqueOrderedCases':2296,'membership':'Matches prior independent physical-card/vector derived79 membership/order; allLevel2/pass/differences[]','actualCorpusDigest':current['corpusDigest'],'digestScope':'Compared Root saved/current digest witness; no helper/candidate/evaluator executed by reviewer.','sealedArchive':'Unchanged82cc archive intentionally excludes this later actualnormal report. No restamp or inferred rerun.','limits':'Saved report flags/membership only; no per-case numerical replay or complete native body capture claimed from this normal report; six new R capabilities remainNIM.'}
(O/'normal-addendum-receipt.json').write_text(json.dumps(record,indent=2)+'\n')
