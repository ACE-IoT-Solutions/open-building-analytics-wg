# Saved compiled-function resolution

All nine original profiles are resolved using only the independently reviewed
byte-exact noncustom-section name reconstruction. Raw frames, indices and complete
call paths remain alongside names in resolved-profiles.json. summary.json has leaf
counts and inclusive ancestor counts separately. Each inclusive count visits a
compiled function at most once per sample, including recursive stacks; nested shares
must not be added. No timing delta is treated as a CPU duration. No replay occurred.

The separate worker profiles contain 410 / 470 / 287 samples for fc02/fc06/fc04.
Their largest compiled WASM leaf is memcmp (#992): 48 / 79 / 32 samples. Other visible
bodies include serde_json string indexing (#760:31/39/7), evaluate_typed_candidate
(#62:29/49/10), strict::Parser::value (#99:12/13/8), f64 FromStr (#194:17/10/6),
serde Value deserialization, allocation/deallocation and Request::role_number (#569).
These counts use the complete profile denominator, including JS marks/startup,
proof/export and idle. They are not request-stage percentages or CPU time. The main
profiles have no indexed WASM frames; UI-worker profiles retain their idle-heavy mix.

Observed paths provide narrower evidence than assigning all string work a stage:
#1093 evaluate_unitary_szvav_owned → #62 → #569 role_number → #760 index_into →
#992 memcmp occurs in the recorded profiles. Other memcmp samples descend directly
from #62 or have incomplete root-only stacks; those cannot be assigned to role
lookup. #62 encloses admission and fold in source and may contain inlined functions.
Its self samples do not isolate either stage. A name is the optimizer's compiled-body
label, not a guarantee that its body contains only that source function. The one
unnamed final function remains unnamed; unknown JS/bridge/profiler frames are retained.

Read-only source inspection confirms Request::role_number in admission.rs obtains a
role's column string, then numeric→cell indexes document[columns][column][row]. That
path repeats dynamic Value lookups during folding; the observed named chain makes it
a concrete representation/lookup hypothesis for subsequent source design. No change
is proposed or authorized here. Resolving role columns once would require preserving
all admission error precedence, absent/null/nonfinite behavior, aliases and row
access semantics; it cannot silently remove validation or reinterpret numeric tokens.

schema.rs independently reparses its pinned raw schema at every recursive validate
call and retains raw declaration order through strict::members. This is a separate
source-visible immutable-metadata hypothesis. The current inlined/sample evidence
does not establish its cost or dominance, nor establish duplicate availability
checks as the main cost. Caching or precompiling it would need an ordered-error proof
and independent refusal/control review before implementation. Do not rewrite the
strict request parser or scientific bank/predicate arithmetic based on these data.

Missing seven RPC entries/four partial science rows and unobserved initial CPU remain
missing. No cold coverage is restored by names. Cross-recipe request/output/binding
shapes remain confounded. No performance acceptance or causal comparison to prior
uninstrumented campaigns follows. Coarse native hooks are unnecessary for this saved
resolution; further source experiments require separate Root review and authorization.
