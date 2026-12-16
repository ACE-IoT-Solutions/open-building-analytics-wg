# OA-1 alias and validation-priority hand controls

Frozen before any renderer execution of these controls. These 23 independent
source-derived expectations use renderer148–166 from the exact16b source.
The renderer copies overrides, pops the legacy key and setdefault inserts it
only if the new key is absent. Thus an ignored old value is never validated;
a surviving new value is validated at its original insertion position. A sole
legacy value is appended after other overrides. Retired-key checks precede the
ordered numeric/unknown-key validation loop. No detector output is inferred.

`orderedOverrides` records ordered pairs, including explicit NULL/Boolean/string
controls. JSON object decoding and Python dict both preserve this pair order;
there are no duplicate keys. Expected success values are independently stated
source control values, not evaluated scientific answers. Errors state the source
class and identifying message substring. This source adapter is distinct from
any future strict canonical parameter namespace. No PG rerun or candidate.
