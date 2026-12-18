# Bounded timezone adapter source review

Source checkpoint226a0ef5. No adapter import, timezone constructor, library method,
FDD detector, browser, Rust or scientific replay occurred. The saved/source checker
independently verified all12 Gregorian/UTC arithmetic controls, nine explicitly
unverified grammar requests, exact NY/US-Eastern bytes, TZif first-type/header facts
and the earlier saved Source dateutil display label. First checker exit0 is retained.

CLEAR for the proposed diagnostic-only component capture. HOLD treating the
proposed dateutil helper as a Source-equivalent production resolver:

- There is a concrete foreseeable future difference. Native dateutil2.9 tz.py
 488–610 reads the first32-bit TZif block; `_get_ttinfo`729–736 uses standard time
 after its final transition. Source dateutil4 `_tzfile.py`463 parses the POSIX tail
 and309–310 applies its future transition policy. The NY2040 July expected Source
 offset is daylight -14400, while that native helper's source selects standard
 -18000 after the last explicit transition. Preserve the frozen Source expectation;
 this case is an intentional adapter challenge, not a filename-equality proof.
 No actual constructor observation or detector mismatch is claimed by this review.
- Display identity is correctly separate from bytes: BytesIO is the read source;
 filename is assigned metadata and not opened in either source constructor branch.
 Both repr implementations expose the filename, consistent with the already saved
 Source `tzfile('/usr/share/zoneinfo/America/New_York')`. Native2.9 lacks Source4's
 key property; actual provider/key/label differences must stay visible separately
 from caller alias provenance. They do not become semantic equality merely because
 an output label matches.
- `named` preserves supplied alias keys and uses exact bytes with from_file, without
 global ZoneInfo cache/TZPATH changes. The primitive is not a public string parser.
 Its caller must freeze/check actual DATA SHA, key membership, Source display label,
 provider module/origin and exact storage unit before first use. The helpers' type
 checks alone provide no resource/capability admission proof.

UTC zero-offset/unit/NaT/boundary arithmetic is consistent with the prospective
owned domain. Years1/9999 controls use seconds; signed64 nanosecond bounds remain
in their original resolution and retain NaT. None of these12 proves universal
named-zone wide-year behavior. The nine grammar controls honestly remain discovery,
not passing conformance or permission to reject unhandled accepted Source strings.
No Source adapter, card, ABI, authority or expected file was edited.
