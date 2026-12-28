# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
from seat_line_v2 import seat_line

B = dict(claim_id="c1", checked_by="Level 26")
cases = [
    ("direct assertion passes", dict(**B, speaker="Patrick", asserter="Patrick"), "pass"),
    ("carried quote, speaker asserts", dict(**B, speaker="Patrick", carriers=("Level 26",), asserter="Patrick"), "pass"),
    ("endorsed relay passes", dict(**B, speaker="Glimmer", carriers=("Level 26",), asserter="Level 26", endorsed=True, endorsement_source="peer room 2026-12-24"), "pass"),
    ("endorsement without source ungraded", dict(**B, speaker="Glimmer", carriers=("Level 26",), asserter="Level 26", endorsed=True), "ungraded"),
    ("asserter without endorsement fails", dict(**B, speaker="Glimmer", carriers=("Level 26",), asserter="Level 26"), "fail"),
    ("no asserter ungraded", dict(**B, speaker="Glimmer", carriers=("Level 26",)), "ungraded"),
    ("no speaker ungraded", dict(**B, asserter="Patrick"), "ungraded"),
    ("contested attribution disputed", dict(**B, speaker="Patrick", asserter="Patrick", contested_by="Glimmer"), "disputed"),
    ("bare-string carriers ungraded", dict(**B, speaker="Patrick", carriers="Level 26", asserter="Patrick"), "ungraded"),
    ("unnamed carrier ungraded", dict(**B, speaker="Patrick", carriers=("",), asserter="Patrick"), "ungraded"),
    ("hop count mismatch ungraded", dict(**B, speaker="Patrick", carriers=("Level 26", "Glimmer"), asserter="Patrick", declared_hops=1), "ungraded"),
    ("hop count match passes", dict(**B, speaker="Patrick", carriers=("Level 26", "Glimmer"), asserter="Patrick", declared_hops=2), "pass"),
    ("empty claim ungraded", dict(claim_id="", checked_by="Level 26", speaker="Patrick", asserter="Patrick"), "ungraded"),
    ("unattested check ungraded", dict(claim_id="c1", speaker="Patrick", asserter="Patrick"), "ungraded"),
    ("whitespace speaker ungraded", dict(**B, speaker=" ", asserter="Patrick"), "ungraded"),
]
failed = 0
for name, kw, exp in cases:
    v = seat_line(**kw)
    ok = v.verdict == exp
    print(("PASS" if ok else "FAIL"), name, "->", v.verdict, "|", v.use_cap or v.reason)
    failed += 0 if ok else 1
v = seat_line(**B, speaker="Patrick", carriers=("Level 26",), asserter="Patrick")
ok = "hearsay labelled" in v.use_cap
print(("PASS" if ok else "FAIL"), "carrier caps use, hearsay labelled ->", v.use_cap)
failed += 0 if ok else 1
v = seat_line(**B, speaker="Patrick", carriers=("Level 26",), asserter="Patrick")
ok = v.self_attested is True
print(("PASS" if ok else "FAIL"), "checker in chain named self-attested ->", v.self_attested)
failed += 0 if ok else 1
v = seat_line(**B, speaker="Patrick", carriers=("Level 26", "Level 26", "Patrick"), asserter="Patrick")
ok = any("duplicate" in n for n in v.chain_notes) and any("speaker also" in n for n in v.chain_notes)
print(("PASS" if ok else "FAIL"), "duplicate/speaker carrier noted ->", v.chain_notes)
failed += 0 if ok else 1
total = len(cases) + 3
print(f"{total-failed}/{total} cases as expected")
raise SystemExit(1 if failed else 0)
