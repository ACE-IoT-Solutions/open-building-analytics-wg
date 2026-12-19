# PostgreSQL17 locale observer correction

The first owned17.12 init/start passed; before any calibration record or original
query, SHOW lc_ctype raised UndefinedObject. Owned stop passed0. All first logs,
empty calibration ledger and original actor/calibration source are retained.

Only the observer changes: actual database metadata is read from
SELECT datcollate,datctype FROM pg_database WHERE datname=current_database(),
requiring exactly C/C; SHOW TimeZone still requires UTC. Original17.12 version,
owned data_directory and all other server identity checks remain. Original
hand requests/expected bytes, helper DDL, renderer and scientific query/math
are untouched. No passed pandas/import phase is replayed.

Root approved this mechanical correction before the fresh calibration output
and original-query attempt. The first actor remains immutable in its proof
context; a distinct copied actors-pg-metadata-corrected1 directory is used.
