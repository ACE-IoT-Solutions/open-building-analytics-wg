# SZ arithmetic source review before native author freeze

This source-only review inspects existing prose and typed registry, not detector
implementations, expected arrays, SDK fixtures or native candidate outputs.
No full native expected mathematics is projected here.

The pinned registry's FC06 derivedExpressions specifies ordered thermal fraction
100*((current M-current R)/(current O-current R)); station percentage
100*(current outdoor flow/current total flow); minimum percentage
100*(current active minimum/current total flow); and linear derived total
(current fan speed percent*design cooling flow)/current maximum-cooling speed percent.
There is no squared fan-speed ratio in this record. Replacing that expression with
a square or moving factors across division would change the source contract.

The shared guard is abs(mean R-mean O)>=minimumSeparationK, fixed default6K.
Equality is admitted by the non-strict guard. The distance comparison and absolute
percentage difference comparison are strict greater-than; their literal registry
operators remain governing. Exact-zero thermal denominator fails readiness;
a nonzero tiny denominator has no epsilon floor. Positive finite MaxCoolSpeed is
allowed down to its representable admitted domain; zero is not valid static config.
Invalid current MaxCoolSpeed affects the selected fraction branch, never proof.

Existing C7 operational contract, SZ6 method and three-valued OR, says nonfinite
arithmetic makes only its dependent branch unknown and another known-true branch
may still establish fault after the shared guard is known true. Shared-guard
unavailability cannot be bypassed by a true OR operand. The unitary README says
unrepresentable arithmetic is unknown and distinguishes zero from small denominator.
Explicitly inherited FCU numerical policy requires ordered binary64 primitives:
nonfinite intermediate makes its dependent value unknown, with no reassociation,
fused substitution or epsilon. Finite input overflow is therefore not a real-number
result followed by an infinity comparison, nor permission to continue inf/inf to
obtain an answer. History-token nonfinite input remains separate ingress evidence.

The review addendum assigns invalid current flow domains unknown/input_ineligible.
C7 lists arithmetic_unavailable in summary vocabulary, but does not explicitly map
every finite-input intermediate overflow and exact-zero-denominator diagnostic to
one closed branch reason. Root must resolve that projection as original OBA policy
before full native hand math, rather than attribute binary64 behavior to G36.

Exact source hashes:

- spec/unitary/registry.json: 45d01af6ff94fcaf9a96e9c2a495a5627b72b7b8f4e43e0c10ddcf47b3dfc995
- spec/unitary/README.md: 95fe0c9d593e0065ef0add1046e1afeb568b7b4635cf6ba4c9763dc293a1f041
- C7 operational-witnesses/contract.md: ba2dbc961ed5fccf9bc8a28619e75018245f546b55391f5b4839f2e7cbe4917c
- C7 operational-witnesses/review-addendum/policy.md: 74998d48daa4ad04e98ec18282fb4b6b5d4ccf8f3084550181a6e7823583ce4d
- docs/unitary-native/fcu-science.md: a0b5cf0e39625cb5252f1b84c26c4c73f7433f06188236c50fd18173bbe12cab

C7 paths are rooted at
 docs/evidence/unitary-metadata/_generated/candidate-witnesses/.
Source statements are operational OBA policy and public-source reference logic;
they do not claim full G36-2024 text verification or commissioned controls.
