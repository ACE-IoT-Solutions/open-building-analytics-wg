# FC6 editor glyph investigation

The same exported 852-block FC6 project was loaded in the actual sibling editor build,
without editing its files. The first glyph measured 269.75 × 269.75 pixels inside a header
54.25 pixels high. Its matching CSS rules contained positioning but no width/height rule.
The published component stylesheet defines the glyph as 36 × 36 pixels; that stylesheet
was absent from the host document. Node coordinates and CXF annotations do not control
this SVG CSS sizing, so rearranging the export cannot honestly repair the host integration.

A diagnostic-only page injection of the unmodified published component stylesheet changed
the actual glyph measurement to exactly 36 × 36 pixels. The paired screenshots show the
cause and effect. This injection was not saved into an application or an exported graph.
It is diagnostic evidence, not a completed product repair. No sibling source was modified.

The original graph remains structurally importable and its layout positions are preserved.
The missing stylesheet integration remains an explicit CDL2 visual gap until the host loads
its component CSS. No workaround is silently embedded in CXF. The temporary browser and
HTTP server were closed after the probe. Source/build hashes, the probe and screenshots
are pinned by the candidate manifest.
