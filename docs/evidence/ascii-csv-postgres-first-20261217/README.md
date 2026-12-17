# Actual PostgreSQL ASCII CSV ingress check

The PostgreSQL arm skipped by the broad regression suite was executed against a new owned PostgreSQL17.12 Homebrew cluster. Its existing pre-authored hand fixture passed:1test,0failures,0skips. This is stage/transport regression evidence, not a new rule oracle or whole SQL catalog qualification.

The cluster used a private Unix socket and no TCP listener. It was initialized independently of all retained proof databases and unrelated containers, then stopped and its disposable database directory removed. Logs, JUnit output, source/fixture hashes, four actual executable hashes and server settings remain in the receipt. No source or expected value changed.
