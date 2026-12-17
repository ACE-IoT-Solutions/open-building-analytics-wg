# Installed Python qualification at CHW authority v3 and OA authority v2

Source epoch `fc6b0a32` produced an actual sdist, a wheel built from that extracted
sdist, and a noneditable external Python 3.13.14 installation. Dependencies came
from the frozen workspace lock. The installed consumer verified all 118 bundled
cards and all 3,405 native cases through each of two card loaders. Two loader runs
do not create additional independent scientific cases.

The installed public aggregate byte APIs returned complete expected bodies for
101 OA cases and 66 CHW cases. Comparisons preserved object keys, arrays, scalar
kinds, binary64 values and decimal strings. All original request and expected-byte
hashes were checked; no source evaluator or expectation generator was rerun.

After all 101 OA comparisons passed, an observer supplied the report validator's
arguments in the wrong order. The saved complete bodies were independently checked
again without replaying those 101 evaluations, then assembled into the recovered
report. The original observer and its failure are preserved. A separate corrected
observer ran only the 66 CHW cases successfully. Its generic completion description
mentions 167 cases; that file's actual `profiles` list and saved cohort contain only
66. The OA cohort is documented separately and is counted once.

Physical disposable copies of the actual installed package passed baseline and six
missing/changed/alias/incomplete-bundle controls for each profile: 14 checks total.
The negative controls touched no poisoned payload and imported no native business
module. The original installed package remained unchanged.

`_generated/archive-receipt.json` identifies the stream-verified retained archive,
including installed package bytes, distributions, observers, complete aggregate
responses, first failure/recovery and clone controls. The two saved profile reports
are historical evidence of this epoch. A later fixture-source repair changed the
CHW report digest; validation refused publication as a current report. Current
reports must be executed against the final authority and source, without restamping
these results. These are educational screening references, not commissioned controls.
