from pathlib import Path
import hashlib,json
root=Path('/tmp/oba-native-profiles-sql-portal-integration-20261216');out=Path('/tmp/oba-utility2-parent-current-review-20261219');changes=[]
for slug in ['util-interval','util-monthly']:
 p=root/f'rules/openfdd/{slug}/notes.md';before=p.read_bytes();(out/f'{slug}-author-final1-notes.md').write_bytes(before);s=before.decode()
 if slug=='util-interval':
  start=s.index('For retained BAS row i,');end=s.index('The proxy is 720',start)
  s=s[:start]+'''For retained BAS row i, let j(i) be its next retained row and let d_i be their elapsed seconds. Select the provided energy first:

$b_i=E_{i,J}/3600000.$

When energy is NULL, use the forward power fallback only for a positive gap of at most 3600 s:

$b_i=(P_{i,W}/1000)d_i/3600.$

For any other gap, the fallback is 0. These are the source COALESCE and CASE branches; the division, multiplication and division order is material for float8. For each exact-timestamp joined pair (i,k), set `b'_i=COALESCE(b_i,0)` and `u'_k=COALESCE(utility_J/3600000,0)`. Its absolute error is

$e_{ik}=|b'_i-u'_k|.$

Over all joined pairs M, the whole-query mean is

$\\mu=\\operatorname{AVG}_{(i,k)\\in M} e_{ik}.$

'''+s[end:]
  s=s.replace('does notselect','does not select')
 else:
  start=s.index('$r_j=');end=s.index('\n\nThe division precedes',start)
  s=s[:start]+'''First set the bill's BAS comparison amount to `C_j=COALESCE(B_m(j),0)`. For a nonpositive bill, r_j is 0 without division. Otherwise compute the percentage difference:

$a_j=|C_j-U_j|/U_j\\cdot 100.$

For this positive-bill branch, r_j is 1 when `a_j > p`, otherwise 0. Reduce all per-bill decisions using the source SUM:

$s=\\operatorname{SUM}_j r_j.$

The aggregate proxy is

$q=\\operatorname{float8}(s)\\cdot 720.$'''+s[end:]
 after=s.encode();p.write_bytes(after);changes.append({'path':str(p.relative_to(root)),'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'reason':'Split long equations into equivalent ordered branches for mobile reading; interval typo corrected.'})
(out/'notes-layout-delta.json').write_text(json.dumps(changes,indent=2)+'\n')
