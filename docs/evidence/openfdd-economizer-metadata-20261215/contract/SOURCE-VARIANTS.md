# Pinned SQL and pandas are related source variants

This is a source-read comparison, not an executed parity claim. cookbook_catalog.py
contains actual ECON-1/2/4/5 functions at1365–1416, while economizer_weather.py contains
the actual ECON-3/6 functions. ECON-3's cookbook declaration deliberately has the econ2
placeholder; runner.py explicitly substitutes econ3_compute. Null registry pandas_function
for 3/5/6 does not mean these twins are absent. All six are in the83-rule cookbook.

Pandas command normalization divides percent by100 with no magnitude guess. SQL uses
percent directly. ECON-2's actual SQL threshold42 is therefore compatible with pandas
0.42; the SQL header's0.42/fraction example is stale. ECON-1's pandas compute hardcodes
0.05 closed threshold and exposes only OAT/confirmation in its cookbook declaration;
SQL additionally has configurable econ1_damper_max. ECON-3's SQL cooling-open minimum
is configurable, pandas compute hardcodes0.01; ECON-5 similarly hardcodes0.01 in pandas
while SQL htg_open_min is configurable. Do not present all overrides as twin-equivalent.

The current registry/tuning catalog carries OA separation default1.222222, whereas the
ECON-4 direct pandas fallback is1.2222222222222223. This is a fallback-source difference,
not proof that a catalog-fed normal run differs. Exact defaults/bounds of all wire tuners
are preserved in records, independent of the smaller cookbook parameter declarations.
ECON-4 bound minimum0, fallback21 and margin5 logic is explicitly present in both sources.
ECON-5 strict OAT greater/less target branches are also present in both sources.

Pandas operational_gate.py assigns every ECON rule a fan-running gate and300s startup
for ECON-2,600s for the others. SQL ECON-2 has neither fan nor startup gate. Operational
pandas proof supports additional candidate evidence roles; SQL's own fan expression is
only status then command. Generic pandas minimum-active-coverage defaults5%, while these
SQL templates have no such sample-fraction floor. Never copy a pandas skip into SQL.

Pandas runner.py `_weather_asof` drops null variable readings and retains the LAST duplicate
weather timestamp, versus SQL MAX at duplicate timestamps. Both have per-variable backward
as-of matching with inclusive1500s default age and history nonnull preference. The pandas
preprocessor may enrich DB+RH into dewpoint; its dedicated ECON-3 resolver explicitly
permits that Magnus path. SQL consumes supplied web DB/DP only and cannot derive dewpoint.
A global resolver's BAS fallback documentation is not permission to override strict web
ECON-3/6 SQL branches. No measured BAS OAT fallback is added here.

Pandas base.confirm_fault uses eligible forward datetime holds and same>= confirmation
comparison, with long gaps breaking streaks and final hold0. Its non-datetime input fallback
is row-count based, not this proposed UTC PG profile. parity.pandas_ref sorts/deduplicates
history and weather (keep last); production admission should refuse ambiguous equipment
ordering while retaining SQL's explicit weather duplicate MAX rule. Parity transport can
apply quality=False; the normal runner contains additional quality/skip logic. Preserve
that distinction; no claim of normal pandas/SQL full-output equivalence is made here.

The old notebook equations are only mathematical presentation. In particular a concise
max-target or fan-on sentence does not supersede the SQL branch, startup or rp behavior.
Future pages must label source version and profile, display actual readiness/suppression,
and preserve different source variants rather than silently reconciling them.
