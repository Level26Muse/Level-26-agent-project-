# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
from fidelity_line import fidelity_line

SRC = b"alpha\nbeta\ngamma\n"  # byte spans: alpha\n 0:6, beta\n 6:11, gamma\n 11:17
MB = "héllo\nwörld\n".encode("utf-8")  # multibyte: é and ö are 2 bytes each
ATTEST = dict(rule_predates_attested_by="Glimmer")

cases = [
    ("raw exact", dict(retrieved=b"beta\n", source=SRC, span_start=6, span_end=11),
     "raw_pass", [], []),
    ("final newline trimmed by v1 (sealed-text case)",
     dict(retrieved=b"beta", source=SRC, span_start=6, span_end=11,
          canonical_rule_version="v1", **ATTEST),
     "canonical_pass", ["trim_final_newline"], ["trim_final_newline"]),
    ("canonical match without predates attestation",
     dict(retrieved=b"beta", source=SRC, span_start=6, span_end=11,
          canonical_rule_version="v1"),
     "ungraded", ["trim_final_newline"], ["trim_final_newline"]),
    ("final newline, no rule declared",
     dict(retrieved=b"beta", source=SRC, span_start=6, span_end=11),
     "boundary_ambiguity", None, None),
    ("offsets one byte off",
     dict(retrieved=b"beta\n", source=SRC, span_start=7, span_end=12),
     "boundary_ambiguity", None, None),
    ("drift inside span",
     dict(retrieved=b"bata\n", source=SRC, span_start=6, span_end=11,
          canonical_rule_version="v1", **ATTEST),
     "fail", None, None),
    ("crlf canonicalised, full firing logged",
     dict(retrieved=b"beta\r\n", source=SRC, span_start=6, span_end=11,
          canonical_rule_version="v1", **ATTEST),
     "canonical_pass", ["crlf_to_lf", "trim_final_newline"], ["crlf_to_lf"]),
    ("missing offsets", dict(retrieved=b"beta\n", source=SRC),
     "ungraded", None, None),
    ("unknown rule version",
     dict(retrieved=b"beta", source=SRC, span_start=6, span_end=11,
          canonical_rule_version="v99", **ATTEST),
     "ungraded", None, None),
    ("offsets outside source",
     dict(retrieved=b"x", source=SRC, span_start=6, span_end=99),
     "ungraded", None, None),
    ("empty retrieved against nonempty span",
     dict(retrieved=b"", source=SRC, span_start=6, span_end=11,
          canonical_rule_version="v1", **ATTEST),
     "fail", None, None),
    ("str input refused by bytes contract",
     dict(retrieved="beta\n", source=SRC, span_start=6, span_end=11),
     "ungraded", None, None),
    # MB byte layout: h(1) é(2) l l o \n = 7 bytes; wörld\n starts at 7.
    ("multibyte span by byte offsets",
     dict(retrieved="wörld\n".encode("utf-8"), source=MB, span_start=7, span_end=14),
     "raw_pass", [], []),
    ("multibyte span by character offsets does not pass",
     dict(retrieved="wörld\n".encode("utf-8"), source=MB, span_start=6, span_end=12),
     "fail", None, None),
]

failed = 0
for name, kwargs, expected, fired, explaining in cases:
    v = fidelity_line(**kwargs)
    ok = (v.verdict == expected
          and (fired is None or v.transforms_fired == fired)
          and (explaining is None or v.transforms_explaining == explaining))
    print(("PASS" if ok else "FAIL"), name, "->", v.verdict,
          v.transforms_fired, v.transforms_explaining, v.reason)
    failed += 0 if ok else 1
# Ren's probes, 23 Dec 2026: canonical-fail keeps the firing record,
# per-side direction is in the stamp, empty span grades nothing.
v = fidelity_line(b"beta\r\nX", SRC, 6, 11, "v1", "Glimmer")
ok = (v.verdict == "fail" and v.fired_retrieved == ["crlf_to_lf"]
      and v.fired_source == ["trim_final_newline"]
      and v.transforms_fired == ["crlf_to_lf", "trim_final_newline"])
print(("PASS" if ok else "FAIL"), "canonical-fail firing record", v)
failed += 0 if ok else 1
v = fidelity_line(b"beta\r\n", SRC, 6, 11, "v1", "Glimmer")
ok = (v.verdict == "canonical_pass" and v.fired_retrieved == ["crlf_to_lf", "trim_final_newline"]
      and v.fired_source == ["trim_final_newline"]
      and v.transforms_explaining == ["crlf_to_lf"])
print(("PASS" if ok else "FAIL"), "per-side firing direction", v)
failed += 0 if ok else 1
v = fidelity_line(b"", SRC, 0, 0)
ok = v.verdict == "ungraded"
print(("PASS" if ok else "FAIL"), "empty span ungraded", v)
failed += 0 if ok else 1

# Level 26 seams, 24 Dec 2026: whitespace attestation, bool offsets.
v = fidelity_line(b"beta", SRC, 6, 11, "v1", " ")
ok = v.verdict == "ungraded"
print(("PASS" if ok else "FAIL"), "whitespace attestation ungraded", v)
failed += 0 if ok else 1
v = fidelity_line(b"beta\n", SRC, True, 11)
ok = v.verdict == "ungraded"
print(("PASS" if ok else "FAIL"), "bool offset ungraded", v)
failed += 0 if ok else 1

print(f"{len(cases) + 5 - failed}/{len(cases) + 5} cases as expected")
raise SystemExit(1 if failed else 0)
