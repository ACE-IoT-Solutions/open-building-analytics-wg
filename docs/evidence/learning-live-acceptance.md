# First five lessons: public acceptance

The actual [public learning path](https://ace-iot-solutions.github.io/open-building-analytics-wg/#learn)
passes at `de1ab7b6bcd3cba1721d40e8f23059deb678fe9e`. PR17 CI49226098629 and mainCI49227172787
pass; deployment49227357466 succeeds. The [HTTPS receipt](learning-live-de1ab7b.json)
records seven passes in6.4s with no skips, failures, retries or flaky results.

All five lesson demos load and execute their actual native worked examples. Tests verify
deferred rule loading, stable section links, card-derived state membership, state-free versus
state-gated checks, mobile390px light/dark navigation, keyboard opening and serious/critical
axe checks. State links open their actual rule pages. Each lesson demo has no page errors.

Copied tests change only navigation string prefixes and server configuration; regular-expression
assertions remain unchanged. Reversible source/copy hashes are retained. Local fixture card
revisions/R metadata differ from this deployed version, but removing precisely those fields
reproduces the deployed card objects; numeric fields, sources and expected files are unchanged.
The product itself is served by public HTTPS, with no local server.

This accepts the first-five-lesson phase publicly. The remaining nine lessons, broader browse/
playground/glossary features, other catalog/language work and overall workplans remain open.
The earlier [fifteen-condition public receipt](fc13-fc15-live-acceptance.md) retains its own
1,005-case and fixed-performance scope; these seven learning checks add no new timing claim.
