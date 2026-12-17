The first inline source-only metadata observer compared historical native/card/spec
bytes, then assumed nine knitr chunks. The tool returned `AssertionError: 8`:
there are eight chunks. This was a reviewer/author metadata-count assumption,
not R parsing or vignette/native execution. Its raw stderr was only retained in
the tool transcript; no raw log is reconstructed here. The committed independent
`check_source.py` uses the actual eight chunks and Git diff plus untracked-file
closure for unchanged native/card/spec source. It passes all nine literal asset
copies. No source, asset, expected value, or native behavior was changed to pass.
