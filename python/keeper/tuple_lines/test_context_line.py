# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
from context_line import Qualifier, context_line, WINDOW_PARTS

BASE = dict(claim_id="claim-1", use="standalone-claim", window=WINDOW_PARTS,
            searched_scope="house record Dec 21-24", checked_by="Glimmer")

cases = [
    ("no qualifiers passes, scoped wording", dict(**BASE, qualifiers=[]), "pass"),
    ("governing conditional inside fails standalone",
     dict(**BASE, qualifiers=[Qualifier("conditional", "if the service answers", True)]), "fail"),
    ("governing negation inside fails",
     dict(**BASE, qualifiers=[Qualifier("negation", "not a refusal", True)]), "fail"),
    ("contested qualifier disputed",
     dict(**BASE, qualifiers=[Qualifier("correction", "two days, not an hour", True, contested=True)]),
     "disputed"),
    ("non-governing qualifier inside passes",
     dict(**BASE, qualifiers=[Qualifier("scope_limit", "in Alberta", True, governs_claim=False)]),
     "pass"),
    ("qualifier outside window disclosed, passes",
     dict(**BASE, qualifiers=[Qualifier("correction", "later correction", False)]), "pass"),
    ("known governing qualifier excluded fails anti-exclusion",
     dict(**BASE, qualifiers=[Qualifier("conditional", "if named", False,
                                        known_before_retrieval=True)]), "fail"),
    ("window below minimum ungraded",
     dict(**{**BASE, "window": ("enclosing_sentence",)}, qualifiers=[]), "ungraded"),
    ("historical quote minimum window passes",
     dict(**{**BASE, "use": "historical-quote",
             "window": ("enclosing_sentence", "scope_heading")}, qualifiers=[]), "pass"),
    ("bare-string window ungraded",
     dict(**{**BASE, "window": "enclosing_sentence"}, qualifiers=[]), "ungraded"),
    ("character-distance window part ungraded",
     dict(**{**BASE, "window": WINDOW_PARTS + ("200_chars",)}, qualifiers=[]), "ungraded"),
    ("unknown use ungraded",
     dict(**{**BASE, "use": "vibes"}, qualifiers=[]), "ungraded"),
    ("missing scope ungraded",
     dict(**{**BASE, "searched_scope": None}, qualifiers=[]), "ungraded"),
    ("unattested checker ungraded",
     dict(**{**BASE, "checked_by": " "}, qualifiers=[]), "ungraded"),
    ("empty claim ungraded",
     dict(**{**BASE, "claim_id": ""}, qualifiers=[]), "ungraded"),
    ("untyped qualifier ungraded",
     dict(**BASE, qualifiers=[Qualifier("vibe", "somehow", True)]), "ungraded"),
    ("qualifier without text ungraded",
     dict(**BASE, qualifiers=[Qualifier("conditional", " ", True)]), "ungraded"),
    ("declared excerpt not owed, distinct from pass",
     dict(**{**BASE, "use": "declared-excerpt"}, qualifiers=[]), "not_owed"),
    ("clean plus contested fails, contested named",
     dict(**BASE, qualifiers=[Qualifier("conditional", "if named", True),
                              Qualifier("correction", "two days", True, contested=True)]),
     "fail"),
]

failed = 0
for name, kwargs, expected in cases:
    v = context_line(**kwargs)
    ok = v.verdict == expected and "context complete" not in v.reason
    print(("PASS" if ok else "FAIL"), name, "->", v.verdict, "|", v.reason)
    failed += 0 if ok else 1
# Level 26 seams, 24 Dec 2026.
v = context_line(**{**BASE, "use": "declared-excerpt"},
                 qualifiers=[Qualifier("negation", "not a refusal", True)])
ok = v.verdict == "not_owed" and len(v.qualifiers_considered) == 1
print(("PASS" if ok else "FAIL"), "excerpt carries qualifier ungraded", v.verdict, v.reason)
failed += 0 if ok else 1
v = context_line(**BASE, qualifiers=[Qualifier("correction", "two days", False,
                                               contested=True, known_before_retrieval=True)])
ok = v.verdict == "fail" and "contested" in v.reason
print(("PASS" if ok else "FAIL"), "anti-exclusion names contested", v.verdict, v.reason)
failed += 0 if ok else 1
v = context_line(**{**BASE, "window": WINDOW_PARTS + WINDOW_PARTS[:1]}, qualifiers=[])
ok = v.verdict == "pass" and v.reason.count("enclosing_sentence") == 1
print(("PASS" if ok else "FAIL"), "duplicate window parts collapse", v.verdict, v.reason)
failed += 0 if ok else 1
v = context_line(**{**BASE, "window": [["enclosing_sentence"]]}, qualifiers=[])
ok = v.verdict == "ungraded"
print(("PASS" if ok else "FAIL"), "unhashable window part ungraded not exception", v.verdict, v.reason)
failed += 0 if ok else 1
print(f"{len(cases) + 4 - failed}/{len(cases) + 4} cases as expected")
raise SystemExit(1 if failed else 0)
