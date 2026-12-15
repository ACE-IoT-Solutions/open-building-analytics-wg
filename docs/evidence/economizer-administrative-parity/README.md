# Economizer administrative error parity

Root independent production review found Rust used invalid_card and collapsed identity
fields into /card/pipeline, while Python used invalid_configuration with field pointers.
The new family now uses invalid_configuration for actual card-integrity failures at
/card/id, /card/family, /card/specVersion, /card/pipeline, /card/roles, /card/parameters
and /card/logic. Unknown foreign implemented IDs return unknown_rule at /ruleId after
ordinary availability. Foreign unavailable IDs retain their earlier availability error.

The Python correction changes only its foreign-profile error;54 actual public guard
checks pass. The separate Rust correction preserves its frozen0346759 source and is
reviewed with compiled diagnostic catalogs and Proxy/getter controls. No mathematical
operation, default, binding, input, expected output or capability changes here. Before
source bytes and the first discrepancy explanation are retained, not silently replaced.
