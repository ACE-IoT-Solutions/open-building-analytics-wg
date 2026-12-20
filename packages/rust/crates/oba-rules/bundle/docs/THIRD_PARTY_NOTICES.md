# Third-party notices

The portal's `datasets/lbnl-sdahu/` contains attributed cropped simulation data from the
LBNL/PNNL FDD Data Sets, DOI10.25984/1881324, under CC BY 4.0. Its manifest identifies
the publisher, source members, hashes, differing inventory DOI and crop/unit-conversion
changes. These observations are illustrative, separate from original conformance vectors.

The portal’s `datasets/lbnl-fpu/` contains an attributed 240-row crop of the published
parallel fan-powered fault-free simulation member, by Lawrence Berkeley National Laboratory
and Drexel University (2022), DOI 10.25984/1881324, under CC BY 4.0. Raw rows are preserved;
the paired SI observations apply only stated unit conversions. The manifest pins the selected
member, crop and acquisition range; no whole-archive hash or VPACC verdict is claimed.

Original code is provided under the root MIT license. Original teaching prose and figures are
licensed under Creative Commons Attribution 4.0 International (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/ . Attribute the Open Building Analytics contributors,
link the license, and identify changes. Source-specific terms override these original-work terms.

This is a source register, not a claim that each source has already been imported. Imported files
must preserve their actual upstream notices in licenses/ and carry a source/license in their card
or header. Do not substitute this register for verifying a pinned file's license.

| Source | License / attribution | Import state |
|---|---|---|
| Open-FDD | MIT; bbartling/open-fdd | Role JSON/schema copied unchanged; raw registry/math metadata drafts retain MIT notice |
| LBNL FDD datasets | CC BY 4.0; DOI 10.25984/1881324 | Not imported by foundation |
| VOLTTRON applications | Apache-2.0 / BSD-3, inspect per application | Not imported by foundation |
| Modelica Buildings Library | Revised BSD with additional enhancements grant | Source/operator witness; exact licence declaration retained below |
| cdl-* crates | Verify each pinned crate license | Not imported by foundation |
| open-control-library | MIT OR Apache-2.0; Justin Scott; MIT selected for registry copies | Registry and licence at commit `48bc61c112ee0a5dce28d7001727e3bc7f875735`; physical-idea cross-links only, no executable graphs imported |

No GPL code may be imported into the native package implementations. Results from a separately
executed reference can be used as an identified independent oracle without copying its source.

## Imported ontology witnesses

The lock at spec/ontologies/lock.json records upstream versions, source hashes and local asset
hashes. Brick 1.5.0 is the complete, unchanged release asset, replacing the earlier term slice. QUDT and Haystack remain reduced witnesses. Selection is an OBA modification:
QUDT retains only selected subject type/label triples; Haystack retains only
complete definition blocks for required markers. The lock identifies each selection and its scope.

| Import | Attribution and license | Retained license |
|---|---|---|
| Complete Brick 1.5.0 release asset | Copyright (c) 2016–2026 Brick Consortium, Inc.; BSD-3-Clause; unmodified | licenses/Brick-1.5.0-BSD-3-Clause.txt |
| QUDT 3.4.0 unit slice | QUDT.org; Creative Commons Attribution 4.0 International; modified by selecting terms | licenses/QUDT-3.4.0-CC-BY-4.0.txt |
| Haystack definitions at 52f092f334d02f3873c78cef995d61728b46b89b | Project Haystack contributors; Academic Free License 3.0; modified by selecting definition blocks | licenses/Haystack-defs-AFL-3.0.txt |
| Open-FDD role vocabulary and schema at 16b34032255f76fc4ff527c094c1b63f6f7085bd | See upstream copyright notice; MIT; copied unchanged | licenses/Open-FDD-MIT.txt |

Pinned source license witnesses:

- [Brick BSD-3-Clause](https://github.com/BrickSchema/Brick/blob/v1.5.0/LICENSE).
- [QUDT CC BY 4.0 declaration](https://github.com/qudt/qudt-public-repo/blob/v3.4.0/LICENSE.md).
- [Haystack AFL-3.0](https://github.com/Project-Haystack/haystack-defs/blob/52f092f334d02f3873c78cef995d61728b46b89b/LICENSE).
- [Open-FDD MIT](https://github.com/bbartling/open-fdd/blob/16b34032255f76fc4ff527c094c1b63f6f7085bd/LICENSE).

QUDT's legal text was preserved from the SPDX license-list distribution of CC-BY-4.0; the upstream
QUDT declaration above establishes which license applies. The local witness files are source text,
so notices and the selection record accompany source distribution. Retain these notices and license
texts in any release redistributing the witnesses.

## Confirmed original-work terms and visual-source decision

The owner confirmed MIT for original code and CC BY 4.0 for original prose/figures on 2026-12-13.
These grants cover original work only. Third-party imports keep their own terms.

The owner chose an original OBA stylesheet rather than redistributing ACE Visual System CSS.
The inspected ACE pin had no declared source licence; no MIT or other grant was assumed and its
upstream terms were not changed. Copied ACE CSS is removed from the current build. The original
theme and hand-drawn Vue/SVG schematics do not distribute ACE logo assets or remote font imports.

## Modelica Buildings public-source audit

The source pin is 13.0.1, commit 3a4069890867437c9d23780f289de1d01d68d442. Its licence is a
revised three-clause BSD licence **with an additional grant for contributed enhancements**; it
must not be flattened to an unqualified generic BSD label. The exact declaration, including DOE
rights, named copyright holders, disclaimer, enhancement grant and bundled NetBSD notice, is
retained unchanged as `licenses/Modelica-Buildings-13.0.1-License.mo`. This file is licence text,
not an executable control artifact. No Modelica source implementation was copied into a native
package; the pin is used for control-structure/operator review and is explicitly not an FC1/FC4
predicate oracle. `spec/upstream/lbnl-buildings.lock.json` hashes all seven inspected source files.

## Portal runtime and generated presentation

- Vue's distributed MIT licence is retained with Yuxi (Evan) You's notice. The upstream tag also
  names Vue contributors; that supplemental exact notice is retained alongside the npm notice.
- KaTeX code/CSS is MIT, copyright Khan Academy and other contributors. Its **bundled font
  metadata** declares SIL Open Font License 1.1, copyright Design Science and Khan Academy, with
  reserved KaTeX family names. Both `licenses/KaTeX-fonts-OFL-1.1.txt` and the exact extracted
  family-specific declarations in `licenses/KaTeX-font-notices.txt` accompany the unmodified fonts.
  The general KaTeX MIT text alone is not treated as covering those font declarations.
- Shiki's MIT licence (Pine Wu and Anthony Fu) is retained for the build-time highlighting engine,
  themes and generated presentation context. Language source shown on pages belongs to the
  corresponding rule package and retains that package's source terms.

`licenses/manifest.json` records exact retained bytes and source URLs where a matching immutable
file is available. Local-only entries identify declarations extracted from locked npm distributions;
they are not falsely equated to an upstream file with different copyright wording. The online
source checker verifies document bytes, complete ontology source pins and every LBNL audit file,
while local checks verify retained declarations and imported witness bytes.

## Locked Rust dependency declarations

`licenses/generated/rust/manifest.json` records the complete resolved Cargo graph, package versions,
Cargo.lock archive checksums and hashes of exact retained licence/copyright files. It conservatively
includes build-only and other-target dependencies, rather than claiming that all packages link into
every binary. The licence texts are copied from the installed locked crate sources. The ts-rs crate
archives omit their workspace MIT declaration, so the exact 11.1.0 tag declaration is retained as a
separate witness. No GPL expression occurs in this locked dependency graph.

Run `python scripts/sync_dependency_notices.py` after Cargo dependencies change. Its `--check`
mode compares retained bytes with the installed locked dependency source. `--web-only` assembles
already retained declarations without requiring Cargo. The build distributes these notices under
`web/public/licenses/`, including source licence declarations, browser/font notices and conservative
Rust dependency notices. Package releases must include the corresponding notice files as required
by their distribution format; generating the browser bundle does not prove that future package
archives contain them.

The current browser WASM build also uses Rust 1.99.0 standard-library code. Its exact MIT/Apache
licence declarations are retained from toolchain source commit
b940084d7eb6a299eb4bfeb8e34901bc051e7ac4. A toolchain change requires checking these declarations
again; the MSRV check is a compatibility gate and does not identify the browser build compiler.
