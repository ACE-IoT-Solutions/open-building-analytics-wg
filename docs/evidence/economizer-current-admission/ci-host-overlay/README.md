# Pin CI hosts after the rolling Ubuntu runner changed

PR47 run49565684471's Axon job152617499916 stopped before any project test.
The hosted ubuntu-latest image used Ubuntu26.04/resolute; apt-get update failed
with403 for the image's preinstalled Microsoft package repository. The decoded
first job log is retained under _generated/first-axon-job.log. No Axon numerical,
packaging or source-conformance result was produced by that failed setup.

The14 existing Linux job host labels are now ubuntu-24.04 instead of
ubuntu-latest. The R matrix keeps its existing ubuntu-24.04-arm host. Original
workflow files are retained under _generated/before/. Parsed job definitions were
compared after restoring their original runs-on field; every other job value is
identical. Triggers, permissions, commands, artifacts, toolchains and native runtime
pins are unchanged. This also keeps deploy, native-pod, Modelica and drift jobs
on the same explicit host release. Final CI will exercise the actual new hosts.

No native algorithm, card, fixture, expected output, source registry or scientific
parameter changed. The seven current native report digests remain applicable.
