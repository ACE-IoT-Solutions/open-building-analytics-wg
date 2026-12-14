# Actual Linux structural acceptance

PR 29 merged as `1dc28c6ee1a1f5e396743810c3d08a008e627cfb` after normal CI run 49316689538 and external-tool CI run 49316689952 passed at exact head `f2ac9a0bb8b55d28167c5cf9f00f72e196d3ab3f`.

The actual Linux/amd64 run uses OpenModelica 1.27.1 and Node 26.13.1 from the recorded image digests. All 16 models retain structure, values, units, bounds and the complete final-parameter set through parser, bounded adapter, re-export and compiler. All 6 raw-parser controls and 10 re-export CLI controls pass. The original extractor's final-flag loss is retained as separate evidence.

`generated/` contains byte-exact selected receipts from artifact 16768987690. `acceptance.json` records the downloaded 8,721,233-byte archive checksum and individual retained file hashes. The pinned gate runs parser/compiler without network access after provisioning. No numerical Modelica simulation is claimed. Earlier macOS receipts remain historical evidence rather than being relabeled as Linux execution.
