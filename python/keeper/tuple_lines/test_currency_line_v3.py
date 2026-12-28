# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: pins and breaks for the Castle line; see the build record
from currency_line_v3 import Link, currency_line

C = "foldfix-head-3cb5692c"
BASE = dict(claim_id=C, use="standing-claim", as_of="2026-12-23",
            searched_scope="house record Dec 21-23", searched_by="Level 26")
D = "2026-12-22"  # link date on/before as-of

cases = [
    ("no links passes, scoped wording", dict(**BASE, links=[]), "pass"),
    ("supersedes this use fails", dict(**BASE, links=[Link("supersedes", C, "Level 26", link_date=D)]), "fail"),
    ("retracts fails", dict(**BASE, links=[Link("retracts", C, "Patrick", link_date=D)]), "fail"),
    ("contested ending disputed", dict(**BASE, links=[Link("supersedes", C, "Level 26", contested=True, link_date=D)]), "disputed"),
    ("supersedes another use leaves standing", dict(**BASE, links=[Link("supersedes", C, "Level 26", uses=("historical-grade",), link_date=D)]), "pass"),
    ("historical use fails there", dict(**{**BASE, "use": "historical-grade"}, links=[Link("supersedes", C, "Level 26", uses=("historical-grade",), link_date=D)]), "fail"),
    ("narrows does not end", dict(**BASE, links=[Link("narrows", C, "Glimmer", link_date=D)]), "pass"),
    ("corrects does not end", dict(**BASE, links=[Link("corrects", C, "Glimmer", link_date=D)]), "pass"),
    ("other-claim link ignored", dict(**BASE, links=[Link("supersedes", "other", "Level 26", link_date=D)]), "pass"),
    ("missing use ungraded", dict(**{**BASE, "use": None}, links=[]), "ungraded"),
    ("missing as-of ungraded", dict(**{**BASE, "as_of": None}, links=[]), "ungraded"),
    ("missing scope ungraded", dict(**{**BASE, "searched_scope": None}, links=[]), "ungraded"),
    ("unattested search ungraded", dict(**{**BASE, "searched_by": None}, links=[]), "ungraded"),
    ("untyped target link ungraded", dict(**BASE, links=[Link("newer-than", C, "Level 26", link_date=D)]), "ungraded"),
    ("authority-less target link ungraded", dict(**BASE, links=[Link("supersedes", C, "", link_date=D)]), "ungraded"),
    # Glimmer break 1: future link must not fail a historical verdict
    ("future supersedes excluded at earlier as-of",
     dict(**{**BASE, "as_of": "2026-12-21"},
          links=[Link("supersedes", C, "Level 26", link_date="2026-12-23")]), "pass"),
    ("same link fails once as-of reaches it",
     dict(**BASE, links=[Link("supersedes", C, "Level 26", link_date="2026-12-23")]), "fail"),
    ("governing link without date ungraded",
     dict(**BASE, links=[Link("supersedes", C, "Level 26")]), "ungraded"),
    ("non-ISO as-of ungraded", dict(**{**BASE, "as_of": "Dec 23"}, links=[]), "ungraded"),
    # Glimmer break 2: contested non-ending must not pass silently
    ("contested corrects disputed",
     dict(**BASE, links=[Link("corrects", C, "Glimmer", contested=True, link_date=D)]), "disputed"),
    ("contested narrows disputed",
     dict(**BASE, links=[Link("narrows", C, "Glimmer", contested=True, link_date=D)]), "disputed"),
    # Glimmer break 3: one validation rule
    ("untyped other-claim link ignored whole",
     dict(**BASE, links=[Link("newer-than", "other", "", link_date=D)]), "pass"),
    ("authority-less target link for another use still poisons",
     dict(**BASE, links=[Link("supersedes", C, "", uses=("historical-grade",), link_date=D)]), "ungraded"),
    ("empty claim_id ungraded", dict(**{**BASE, "claim_id": ""}, links=[]), "ungraded"),
    ("bare-string uses ungraded, no substring scope",
     dict(**{**BASE, "use": "stand"}, links=[Link("supersedes", C, "Level 26", uses="standing-claim", link_date=D)]), "ungraded"),
    ("whitespace authority seat ungraded",
     dict(**BASE, links=[Link("supersedes", C, " ", link_date=D)]), "ungraded"),
    ("whitespace searched_by ungraded",
     dict(**{**BASE, "searched_by": " "}, links=[]), "ungraded"),
    ("clean ending plus contested qualifier fails, contested named",
     dict(**BASE, links=[Link("supersedes", C, "Level 26", link_date=D),
                         Link("corrects", C, "Glimmer", contested=True, link_date=D)]), "fail"),
    ("as-of with time component ungraded, date-only contract",
     dict(**{**BASE, "as_of": "2026-12-23T10:00:00"}, links=[]), "ungraded"),
]

failed = 0
for name, kwargs, expected in cases:
    v = currency_line(**kwargs)
    ok = v.verdict == expected
    print(("PASS" if ok else "FAIL"), name, "->", v.verdict, "|", v.reason)
    failed += 0 if ok else 1

# Future-link exclusion is named, not silent
v = currency_line(**{**BASE, "as_of": "2026-12-21"},
                  links=[Link("supersedes", C, "Level 26", link_date="2026-12-23")])
ok = len(v.links_after_as_of) == 1 and "after as-of" in v.reason
print(("PASS" if ok else "FAIL"), "future link named in stamp ->", v.reason)
failed += 0 if ok else 1
total = len(cases) + 1
v = currency_line(**BASE, links=[Link("supersedes", C, "Level 26", link_date=D),
                                 Link("corrects", C, "Glimmer", contested=True, link_date=D)])
ok = v.verdict == "fail" and "contested corrects" in v.reason
print(("PASS" if ok else "FAIL"), "fail reason names contested qualifier ->", v.reason)
failed += 0 if ok else 1
total += 1
print(f"{total - failed}/{total} cases as expected")
raise SystemExit(1 if failed else 0)
