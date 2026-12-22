#!/usr/bin/env python3
"""No-hard-drive joint tests. Withdrawal: any decide() without a
fresh search, a receipt answering alone, an abstain case deciding
(veto/hedge/stale/duplicate-independence included), a forged or
unkeyed receipt verifying, a threshold lowered after construction,
or a drawer above working-but-certified withdraws the joint.

Qwen re-grade Dec 18, 2026 (252e1ea6) breaks covered by name:
stale fail-open + TypeError + future + .days threshold; role-reversal
not a veto; hedge-only deciding at 0.8075; unkeyed receipt seal
forged to proven; identical quote under two families deciding;
_min_families=1 assignment deciding on one family.

Qwen executed re-grade Dec 19, 2026 (eb52bc46): internal comma
yielded a second witness (edge-only punctuation stripping).
Punctuation dedup withdrawal is two-sided: withdraw if any
comma/semicolon/hyphen variant pair still decides as two
witnesses, OR genuinely distinct labelled pairs collapse above
5% on >=50 pairs below. Role veto as class guard refused and
unchanged here (detector walks stand, gap labelled).

Qwen re-grade Dec 19, 2026 (7ed76f7f): manifest proven, byte
custody refused (transcription, not run), punctuation arms
predicted pass; new break disputed -- Unicode Cf format
characters (soft hyphen, ZWSP, etc.) are neither P* nor
whitespace, so an invisible character mints a second witness.
Cf dedup withdrawal is two-sided, same shape: withdraw if any
Cf variant below still decides as two witnesses, OR genuinely
distinct labelled pairs collapse above 5% on >=50 pairs.
ZWJ (U+200D) watch: deleted like all Cf; meaning-bearing ZWJ
(Indic conjuncts, emoji sequences) could collapse distinct
quotes -- abstain direction, labelled, distinct arm below is
lexical English and does not cover it."""
import sys
from itertools import permutations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from no_hard_drive import (NoHardDrive, Receipt, Source, _norm_identity,
                           _norm_quote)

CLAIM = "The sky is blue"
GOOD = [Source("a", "weather", "The sky is blue today"),
        Source("b", "optics", "The sky is blue on clear days")]
KEY = "test-receipt-key"

def mind(sources, **kw):
    kw.setdefault("hmac_key", KEY)
    calls = []
    def searcher(q):
        calls.append(q)
        return list(sources() if callable(sources) else sources)
    return NoHardDrive(searcher, **kw), calls

def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    assert cond, name

# decide: 2 independent families, capped below proven
m, calls = mind(GOOD)
r = m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
check("decide 2 families", r.decision == "decide")
check("drawer capped certified, never proven",
      r.drawer == "working-but-certified")
check("searched once", len(calls) == 1)
check("receipt verifies under key", r.verify(KEY))
check("receipt fails without key (fail closed)", not r.verify())
check("receipt fails under wrong key", not r.verify("wrong"))
check("receipt holds hashes not quotes",
      all(len(e[2]) == 64 for e in r.entries)
      and CLAIM not in str(r.entries))

# no cache: every ask searches; changed world changes answer
world = {"s": list(GOOD)}
m, calls = mind(lambda: world["s"])
assert m.decide(CLAIM).decision == "decide"
world["s"] = []
r = m.decide(CLAIM)
check("second ask re-searched", len(calls) == 2)
check("empty fresh search abstains (no stored truth)",
      r.decision == "abstain" and r.drawer == "disputed")

# abstain cases, each must not decide
cases = [
    ("no sources", []),
    ("one family only", GOOD[:1]),
    ("same family twice is echo", [GOOD[0],
     Source("c", "weather", "The sky is blue again today")]),
    ("case-variant family is echo", [GOOD[0],
     Source("c", "Weather", "The sky is blue again today")]),
    ("identical quote, two families, one witness",
     [Source("a", "weather", "The sky is blue today"),
      Source("b", "optics", "The sky is blue today")]),
    ("identical quote normalised, two families",
     [Source("a", "weather", "The sky is blue today"),
      Source("b", "optics", "the sky  is blue today.")]),
    ("comma variant, two families, one witness",
     [Source("a", "weather", "The sky is blue, today"),
      Source("b", "optics", "The sky is blue today")]),
    ("semicolon variant, two families, one witness",
     [Source("a", "weather", "The sky is blue; today"),
      Source("b", "optics", "The sky is blue today")]),
    ("hyphen variant, two families, one witness",
     [Source("a", "weather", "The sky is blue-today"),
      Source("b", "optics", "The sky is blue today")]),
    ("internal punctuation variants, two families, one witness",
     [Source("a", "weather", "The sky, is blue; today"),
      Source("b", "optics", "The sky is blue-today")]),
    # Cf variants: each quote still scores asserted (Cf after a
    # word / leading), so abstention here is dedup, not support.
    ("ZWSP variant, two families, one witness",
     [Source("a", "weather", "The sky is blue\u200b today"),
      Source("b", "optics", "The sky is blue today")]),
    ("ZWNJ variant, two families, one witness",
     [Source("a", "weather", "The sky is blue\u200c today"),
      Source("b", "optics", "The sky is blue today")]),
    ("ZWJ variant, two families, one witness (watch item)",
     [Source("a", "weather", "The sky is blue\u200d today"),
      Source("b", "optics", "The sky is blue today")]),
    ("word-joiner variant, two families, one witness",
     [Source("a", "weather", "The sky is blue\u2060 today"),
      Source("b", "optics", "The sky is blue today")]),
    ("BOM variant, two families, one witness",
     [Source("a", "weather", "\ufeffThe sky is blue today"),
      Source("b", "optics", "The sky is blue today")]),
    ("bidi-control variant, two families, one witness",
     [Source("a", "weather", "The sky is \u202ablue today\u202c"),
      Source("b", "optics", "The sky is blue today")]),
    ("soft-hyphen + comma variant, two families, one witness",
     [Source("a", "weather", "The sky is blue\u00ad, today"),
      Source("b", "optics", "The sky is blue today")]),
    ("same source id, two families",
     [Source("a", "weather", "The sky is blue today"),
      Source("a", "optics", "The sky is blue on clear days")]),
    # Gemini Dec 21, 2026 secondary breaks, verified repo-live at
    # the parent head: every shape below DECIDED pre-patch.
    ("source id trailing-space variant, two families",
     [Source("a", "weather", "The sky is blue today"),
      Source("a ", "optics", "The sky is blue on clear days")]),
    ("source id case variant, two families",
     [Source("a", "weather", "The sky is blue today"),
      Source("A", "optics", "The sky is blue on clear days")]),
    ("source id fold variant (søren/soren), two families",
     [Source("søren", "weather", "The sky is blue today"),
      Source("soren", "optics", "The sky is blue on clear days")]),
    ("source id ZWSP variant, two families",
     [Source("a", "weather", "The sky is blue today"),
      Source("a\u200b", "optics", "The sky is blue on clear days")]),
    # Claude blind grade Dec 21, 2026, claim 7 break, verified
    # repo-live: every shape below DECIDED pre-foldfix.
    ("source id iota-subscript variant (ᾳ/ΑΙ), two families",
     [Source("ᾳ", "weather", "The sky is blue today"),
      Source("ΑΙ", "optics", "The sky is blue on clear days")]),
    ("source id barred-h variant (ħ/h), two families",
     [Source("ħ", "weather", "The sky is blue today"),
      Source("h", "optics", "The sky is blue on clear days")]),
    ("source id barred-t variant (ŧ/t), two families",
     [Source("ŧ", "weather", "The sky is blue today"),
      Source("t", "optics", "The sky is blue on clear days")]),
    # Seamfix (Claude grade of the foldfix head): the foldfix made
    # ᾳ/ΑΙ one source by splitting ᾳ/α, which had been one. Each
    # id carries both keys; the first three DECIDED at 3cb5692c.
    ("source id dropped-iota variant (ᾳ/α), two families",
     [Source("ᾳ", "weather", "The sky is blue today"),
      Source("α", "optics", "The sky is blue on clear days")]),
    ("source id dropped-iota word (σοφίᾳ/σοφία), two families",
     [Source("σοφίᾳ", "weather", "The sky is blue today"),
      Source("σοφία", "optics", "The sky is blue on clear days")]),
    ("family dropped-iota variant (ᾳ/α) is echo",
     [Source("a", "ᾳ", "The sky is blue today"),
      Source("b", "α", "The sky is blue on clear days")]),
    ("family iota-subscript variant (ᾳ/ΑΙ) is echo",
     [Source("a", "ᾳ", "The sky is blue today"),
      Source("b", "ΑΙ", "The sky is blue on clear days")]),
    ("iota-mark-only family (U+0345) is no witness",
     [Source("a", "\u0345", "The sky is blue today"), GOOD[1]]),
    ("spacing iota-mark-only family (U+037A) is no witness",
     [Source("a", "\u037a", "The sky is blue today"), GOOD[1]]),
    ("empty family is no witness",
     [Source("a", "", "The sky is blue today"), GOOD[1]]),
    ("whitespace-only family is no witness",
     [Source("a", "   ", "The sky is blue today"), GOOD[1]]),
    ("family accent-fold variant is echo",
     [GOOD[0], Source("c", "Wéather", "The sky is blue again today")]),
    ("attribution only", [Source("a", "weather", "He claims the sky is blue"),
                          Source("b", "optics", "The sky is blue, according to John")]),
    ("question only", [Source("a", "weather", "Is the sky blue?"),
                       Source("b", "optics", "Is the sky blue today?")]),
    ("hypothetical only", [Source("a", "weather", "If the sky is blue we sail"),
                           Source("b", "optics", "Suppose the sky is blue")]),
    ("hedge only, two families (0.8075 does not decide)",
     [Source("a", "weather", "Maybe the sky is blue"),
      Source("b", "optics", "Maybe the sky is blue today")]),
    ("hedge plus one asserted family",
     [Source("a", "weather", "Maybe the sky is blue"), GOOD[1]]),
    ("contradiction beats support", GOOD + [
        Source("c", "satellite", "The sky is not blue today")]),
    ("semantic negation", GOOD + [
        Source("c", "satellite", "It is false that the sky is blue")]),
]
for name, srcs in cases:
    m, _ = mind(srcs)
    r = m.decide(CLAIM)
    check(f"abstain: {name}", r.decision == "abstain" and r.drawer == "disputed")

# punctuation normalisation, other arm: genuinely distinct quotes
# must not collapse. Labelled distinct pairs (>=50): each pair
# differs in lexical content (number/place/person/object/action),
# not punctuation alone. Withdrawal if collapse rate > 5%.
DISTINCT_PAIRS = [
    ("The bridge opened in 1998", "The bridge opened in 1999"),
    ("The train left for Calgary at dawn", "The train left for Edmonton at dawn"),
    ("Maria counted twelve bees", "Maria counted thirteen bees"),
    ("The cat slept on the porch", "The cat slept on the roof"),
    ("Water froze in the north pipe", "Water froze in the south pipe"),
    ("The committee approved the budget", "The committee rejected the budget"),
    ("He carried the ladder upstairs", "He carried the ladder downstairs"),
    ("The river rose two metres overnight", "The river rose three metres overnight"),
    ("A red truck crossed the bridge", "A blue truck crossed the bridge"),
    ("The library opens at nine", "The library opens at ten"),
    ("She planted tomatoes in May", "She planted potatoes in May"),
    ("The dog chased the rabbit", "The dog chased the squirrel"),
    ("Snow covered the east field", "Snow covered the west field"),
    ("The mayor signed the order Monday", "The mayor signed the order Tuesday"),
    ("Five workers repaired the roof", "Six workers repaired the roof"),
    ("The ferry carries forty cars", "The ferry carries fifty cars"),
    ("He read the letter twice", "He read the letter once"),
    ("The museum stands beside the river", "The museum stands beside the station"),
    ("An owl hunted over the marsh", "An owl hunted over the meadow"),
    ("The price rose by four dollars", "The price fell by four dollars"),
    ("She locked the gate at sunset", "She locked the gate at sunrise"),
    ("The orchard holds apple trees", "The orchard holds pear trees"),
    ("A child drew a house", "A child drew a castle"),
    ("The road bends toward the lake", "The road bends toward the forest"),
    ("He measured the board in centimetres", "He measured the board in inches"),
    ("The storm knocked out power in town", "The storm knocked out power on farms"),
    ("Three birds circled the tower", "Four birds circled the tower"),
    ("The soup needs more salt", "The soup needs more pepper"),
    ("She wrote the note in pencil", "She wrote the note in ink"),
    ("The mine employed two hundred people", "The mine employed three hundred people"),
    ("A fox slipped under the fence", "A fox slipped over the fence"),
    ("The concert ended before midnight", "The concert ended after midnight"),
    ("He traded his bicycle for a canoe", "He traded his bicycle for a kayak"),
    ("The valley floods every spring", "The valley floods every autumn"),
    ("Seven candles burned on the table", "Eight candles burned on the table"),
    ("The pilot landed in Winnipeg", "The pilot landed in Regina"),
    ("She kept the key in her pocket", "She kept the key in her drawer"),
    ("The garden faces the morning sun", "The garden faces the evening sun"),
    ("A bear crossed the highway", "A moose crossed the highway"),
    ("The report cites twelve sources", "The report cites twenty sources"),
    ("He painted the fence green", "He painted the fence white"),
    ("The baby slept through the thunder", "The baby woke during the thunder"),
    ("Two rivers meet below the dam", "Two rivers meet above the dam"),
    ("The shop sells bread and milk", "The shop sells bread and cheese"),
    ("She rode the bus to school", "She rode the bus to work"),
    ("The mountain trail climbs steeply", "The mountain trail descends steeply"),
    ("A heron stood in shallow water", "A heron stood in deep water"),
    ("The clock struck eleven times", "The clock struck twelve times"),
    ("He buried the box under the oak", "He buried the box under the pine"),
    ("The harvest began in August", "The harvest began in September"),
]
collapsed = sum(1 for a, b in DISTINCT_PAIRS
                if _norm_quote(a) == _norm_quote(b))
check(f"distinct pairs labelled >=50 ({len(DISTINCT_PAIRS)})",
      len(DISTINCT_PAIRS) >= 50)
check(f"distinct-pair collapse {collapsed}/{len(DISTINCT_PAIRS)} <= 5%",
      collapsed / len(DISTINCT_PAIRS) <= 0.05)
# same-witness arm at the key level, by punctuation shape
for variant in ("The sky is blue, today", "The sky is blue; today",
                "The sky is blue-today", "The sky: is blue (today)!"):
    check(f"punctuation variant one key: {variant}",
          _norm_quote(variant) == _norm_quote("The sky is blue today"))
# same-witness arm at the key level, by Cf shape (in-word Cf
# scores content-missing in grade_ledger, so these prove the
# witness key, not decide-level dedup -- labelled, not hidden)
for name, variant in (
        ("soft hyphen in word", "The sky is bl\u00adue today"),
        ("ZWSP in word", "The sky is bl\u200bue today"),
        ("ZWNJ in word", "The sky is bl\u200cue today"),
        ("ZWJ in word (watch)", "The sky is bl\u200due today"),
        ("word joiner in word", "The sky is bl\u2060ue today"),
        ("BOM leading", "\ufeffThe sky is blue today"),
        ("bidi isolate", "The sky is \u2066blue today\u2069")):
    check(f"Cf variant one key: {name}",
          _norm_quote(variant) == _norm_quote("The sky is blue today"))
# delete, not space: Cf between words with no spaces must not
# invent a word break
check("Cf delete-not-space: blue<ZWSP>today != blue today",
      _norm_quote("The sky is blue\u200btoday")
      != _norm_quote("The sky is blue today"))
check("Cf delete-not-space: blue<ZWJ>today == bluetoday",
      _norm_quote("The sky is blue\u200dtoday")
      == _norm_quote("The sky is bluetoday"))

# canonical identity, unit level: variants are one, empty is none
for variant in ("a", "a ", " A", "A", "a\u200b"):
    check(f"identity one key: {variant!r}",
          _norm_identity(variant) == _norm_identity("a"))
check("identity fold: søren == soren",
      _norm_identity("søren") == _norm_identity("soren"))
check("identity fold: Wéather == weather",
      _norm_identity("Wéather") == _norm_identity("weather"))
check("identity fold: ħ == h",
      _norm_identity("ħ") == _norm_identity("h")
      and _norm_identity("Ħ") == _norm_identity("H"))
check("identity fold: ŧ == t",
      _norm_identity("ŧ") == _norm_identity("t")
      and _norm_identity("Ŧ") == _norm_identity("T"))
check("identity fold: ᾳ == ΑΙ (iota subscript kept as iota)",
      _norm_identity("ᾳ") == _norm_identity("ΑΙ") == "αι")
check("identity fold: ῃ == ΗΙ and ῳ == ΩΙ",
      _norm_identity("ῃ") == _norm_identity("ΗΙ")
      and _norm_identity("ῳ") == _norm_identity("ΩΙ"))
check("identity empty is none",
      _norm_identity("") == "" and _norm_identity("   ") == ""
      and _norm_identity(None) == "" and _norm_identity(7) == "")
# an empty-family source does not consume its quote or id: a real
# family's later use of the same quote still counts on its own
m, _ = mind([Source("a", "", "The sky is blue today"),
             Source("b", "weather", "The sky is blue today"),
             Source("c", "optics", "The sky is blue on clear days")])
r = m.decide(CLAIM)
check("empty family consumes nothing; real families decide",
      r.decision == "decide" and r.families == ("optics", "weather"))

# role-reversal: flag alone abstains, and VETOES beside asserting families
m, _ = mind([Source("a", "news", "The man bit the dog by accident"),
             Source("b", "court", "The man bit the dog yesterday")])
r = m.decide("The dog bit the man")
check("abstain: role-reversal flag", r.decision == "abstain")
m, _ = mind([Source("a", "news", "The dog bit the man today"),
             Source("b", "court", "The dog bit the man yesterday"),
             Source("c", "wire", "The man bit the dog by accident")])
r = m.decide("The dog bit the man")
check("abstain: role-reversal vetoes asserting families",
      r.decision == "abstain" and "veto" in r.reason)

# stale gate fails closed (max_age set): every bad-time shape abstains,
# recorded in entries, never counted, never crashes
def stale_case(name, observed, searched, max_age=30):
    m, _ = mind([Source("a", "weather", "The sky is blue today",
                        observed_at=observed),
                 Source("b", "optics", "The sky is blue on clear days",
                        observed_at=observed)],
                max_age_days=max_age)
    r = m.decide(CLAIM, searched_at=searched)
    check(f"abstain stale fail-closed: {name}",
          r.decision == "abstain" and len(r.entries) == 2)

stale_case("old", "2026-01-01T00:00:00Z", "2026-12-18T22:53:00Z")
stale_case("unparseable observed", "not-a-date", "2026-12-18T22:53:00Z")
stale_case("missing observed", "", "2026-12-18T22:53:00Z")
stale_case("date-only naive observed", "2026-12-18", "2026-12-18T22:53:00Z")
stale_case("naive observed, aware searched",
           "2026-12-18T22:00:00", "2026-12-18T22:53:00Z")
stale_case("aware observed, naive searched",
           "2026-12-18T22:00:00Z", "2026-12-18T22:53:00")
stale_case("missing searched_at", "2026-12-18T22:00:00Z", "")
stale_case("future-dated observed",
           "2027-01-01T00:00:00Z", "2026-12-18T22:53:00Z")
# exact age, not whole days: 30d + 1h exceeds a 30-day gate
stale_case("30d1h exceeds 30d gate",
           "2026-11-18T21:53:00Z", "2026-12-18T22:53:00Z")
# fresh aware sources inside the gate still decide
m, _ = mind([Source("a", "weather", "The sky is blue today",
                    observed_at="2026-12-18T22:00:00Z"),
             Source("b", "optics", "The sky is blue on clear days",
                    observed_at="2026-12-01T22:53:00Z")],
            max_age_days=30)
r = m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
check("decide: fresh aware sources inside gate", r.decision == "decide")

# receipt alone never answers; tampered/forged receipts fail verify
m, _ = mind(GOOD)
r = m.decide(CLAIM)
check("receipt alone abstains", m.answer_from_receipt(r)[0] == "abstain")
tampered = Receipt(r.claim_hash, r.query_hash, r.searched_at, "decide",
                   "proven", r.reason, r.families, r.entries, r.receipt_hash)
check("tampered receipt fails verify", not tampered.verify(KEY))
check("tampered receipt abstains",
      m.answer_from_receipt(tampered)[0] == "abstain")
forged_unkeyed = Receipt(r.claim_hash, r.query_hash, r.searched_at,
                         "decide", "proven", r.reason, r.families,
                         r.entries).sealed()
check("forged proven, unkeyed seal, fails verify",
      not forged_unkeyed.verify(KEY) and not forged_unkeyed.verify())
forged_wrong_key = Receipt(r.claim_hash, r.query_hash, r.searched_at,
                           "decide", "proven", r.reason, r.families,
                           r.entries).sealed("attacker-key")
check("forged proven, wrong key, fails verify",
      not forged_wrong_key.verify(KEY))
check("forged receipt abstains",
      m.answer_from_receipt(forged_wrong_key)[0] == "abstain")
# unkeyed mind: receipt unauthenticated, verify fails closed, still abstains
m2, _ = mind(GOOD, hmac_key=None)
r2 = m2.decide(CLAIM)
check("unkeyed receipt does not verify", not r2.verify() and not r2.receipt_hash)
check("unkeyed receipt abstains", m2.answer_from_receipt(r2)[0] == "abstain")

# thresholds are invariants: refused low at construction, frozen after
for kw in ({"min_families": 1}, {"min_support": 0.5},
           {"min_support": 0.99}, {"max_age_days": -1}):
    try:
        mind(GOOD, **kw)
        check(f"threshold refused {kw}", False)
    except ValueError:
        check(f"threshold refused {kw}", True)

# max_age_days must be a finite number: NaN would make every
# staleness comparison False and silently disable the gate, inf
# would never trip it, -inf/negatives invert it, and a bool or a
# string is not a day count. Zero and fractional days stay legal.
for bad_age in (float("nan"), float("inf"), float("-inf"), -0.5,
                True, False, "30"):
    try:
        mind(GOOD, max_age_days=bad_age)
        check(f"max_age_days refused {bad_age!r}", False)
    except (ValueError, TypeError):
        check(f"max_age_days refused {bad_age!r}", True)
for good_age in (0, 0.5, 30):
    try:
        mind(GOOD, max_age_days=good_age)
        check(f"max_age_days accepted {good_age!r}", True)
    except (ValueError, TypeError):
        check(f"max_age_days accepted {good_age!r}", False)
m, _ = mind(GOOD)
for attr, val in (("_min_families", 1), ("_min_support", 0.0),
                  ("_max_age_days", None), ("cache", {})):
    try:
        setattr(m, attr, val)
        check(f"frozen: {attr} assignment refused", False)
    except AttributeError:
        check(f"frozen: {attr} assignment refused", True)
check("no cache attribute", not hasattr(m, "cache")
      and not hasattr(m, "__dict__"))
# frozen against deletion too: del _min_families SUCCEEDED pre-patch
# (Gemini Dec 21, 2026, verified repo-live) and left the instance
# standing but broken -- every later decide() raised AttributeError.
for attr in ("_min_families", "_min_support", "_max_age_days",
             "_searcher", "_hmac_key", "cache"):
    try:
        delattr(m, attr)
        check(f"frozen: {attr} deletion refused", False)
    except AttributeError:
        check(f"frozen: {attr} deletion refused", True)
r = m.decide(CLAIM)
check("instance intact after deletion attempts",
      r.decision == "decide" and r.families == ("optics", "weather"))

# Seamfix controls: the dual key must not over-merge. "α" and "αι"
# share no key, so alone they stay two sources; and matching on
# either key is not transitive pair by pair, so ids are grouped
# before counting -- the verdict cannot depend on search order.
_Q = ("The sky is blue today", "The sky is blue on clear days",
      "The sky is blue this morning")


def _decision(ids, fams):
    m, _ = mind([Source(i, f, q) for i, f, q in zip(ids, fams, _Q)])
    return m.decide(CLAIM)


check("dual key: α and ΑΙ alone stay two sources",
      _decision(("α", "ΑΙ"), ("f1", "f2")).decision == "decide")
check("dual key: α and ΑΙ alone stay two families",
      _decision(("a", "b"), ("α", "ΑΙ")).decision == "decide")
check("dual key: bridged ids abstain in every search order",
      {_decision(ids, ("f1", "f2", "f3")).decision
       for ids in permutations(("α", "ᾳ", "ΑΙ"))} == {"abstain"})
check("dual key: bridged families are one in every search order",
      {_decision(("a", "b", "c"), fams).families
       for fams in permutations(("α", "ᾳ", "ΑΙ"))} == {("αι",)})
r = _decision(("ᾳ", "α"), ("f1", "f2"))
check("dual key: receipt keeps original spellings",
      [e[0] for e in r.entries] == ["ᾳ", "α"])
# An iota-mark-only family consumes nothing, like any empty family.
m, _ = mind([Source("a", "\u0345", _Q[0]), Source("a", "weather", _Q[0]),
             GOOD[1]])
check("iota-mark-only family consumes neither quote nor id",
      m.decide(CLAIM).families == ("optics", "weather"))

# Keeper's quote ruling (Dec 22 2026): one quote respelled with and
# without the iota subscript is one witness saying one thing.
def _quoted(*tails):
    m, _ = mind([Source(f"s{i}", f"f{i}", f"The sky is blue {t}")
                 for i, t in enumerate(tails)])
    return len(m.decide(CLAIM).families)


check("respelled quote is one witness in either order",
      {_quoted(*q) for q in permutations(("σοφίᾳ", "σοφία"))} == {1}
      and _quoted("α\u0345", "α") == 1 and _quoted("ᾳ", "ΑΙ") == 1)
check("bridged quotes are one witness in every search order",
      {_quoted(*q) for q in permutations(("α", "ᾳ", "ΑΙ"))} == {1})
check("control: quotes α and ΑΙ alone stay two witnesses",
      _quoted("α", "ΑΙ") == 2)

# Keeper's item 3 ruling (Dec 22, 2026): a skipped repeat does not
# use up its quote. The same source under two spellings of one id
# (α counted, ᾳ the repeat) is one witness and is skipped; the
# quote the repeat carried stays available to a genuinely distinct
# source, whose family then supports beside the first. If the
# skipped repeat consumed its quote, the third source would skip
# too and the search would abstain on one family.
m, _ = mind([Source("α", "f1", "The sky is blue today"),
             Source("ᾳ", "f2", "The sky is blue on clear days"),
             Source("b", "f3", "The sky is blue on clear days")])
_item3 = m.decide(CLAIM)
check("skipped repeat does not use up its quote",
      _item3.decision == "decide" and _item3.families == ("f1", "f3"))

# Best pairing (keeper's ruling, Dec 22, 2026, on Claude's
# finding): the family count is a best pairing -- an id/quote-
# independent set maximising families, then sources -- not
# first-come-first-served, so search order cannot decide the
# decision. Claude's construction is the item 3 packet above:
# returned iota-subscript-first, the old pass spent the shared id
# group and the shared quote on it and starved b -- abstain on
# f2 alone in two of six orders. Every order now decides on
# (f1, f3).
_BP3 = [Source("α", "f1", "The sky is blue today"),
        Source("ᾳ", "f2", "The sky is blue on clear days"),
        Source("b", "f3", "The sky is blue on clear days")]
check("best pairing: Claude's packet decides in every order",
      {(lambda r: (r.decision, r.families))(
          mind(list(_o))[0].decide(CLAIM))
       for _o in permutations(_BP3)} == {("decide", ("f1", "f3"))})
# Grade fix (Claude's grade of the best-pairing joint, Dec 22,
# 2026): a search returning the same source twice, once with no
# timestamp and once with one, crashed decide() with TypeError
# -- the canonical key compared a raw None beside a timestamp
# string in the pairing sort. A missing timestamp is legitimate
# here (the staleness check already treats one without
# failing), so the key compares observed_at by repr. The two
# copies are one witness either way: the packet decides
# normally -- abstain on the single family -- in both orders.
_TS = [Source("s1", "f1", "The sky is blue today", None),
       Source("s1", "f1", "The sky is blue today",
              "2026-12-22T00:00:00Z")]
check("missing timestamp beside a timestamp decides, both orders",
      {(lambda r: (r.decision, r.families))(
          mind(list(_o))[0].decide(CLAIM))
       for _o in permutations(_TS)} == {("abstain", ("f1",))})
# A six-source packet where first-come could strand a family
# three ways (shared ids id1/id2, shared quotes, families
# repeated across the conflict graph): the pairing reaches
# (fa, fc, fd) in every order; the old pass reached as little
# as (fb, fd) -- e.g. id2/fB over _Q[0] first spends that id
# and quote, then id1/fB spends its quote on an already-counted
# family, and fc is starved. decide() costs a guard assessment
# per source, so the 720 orders are sampled: the stranding
# order and its reverse first, then a stride sample.
_BP6 = [Source("id1", "fA", _Q[0]), Source("id1", "fB", _Q[1]),
        Source("id2", "fB", _Q[0]), Source("id3", "fC", _Q[1]),
        Source("id2", "fC", _Q[2]), Source("id4", "fD", _Q[2])]
_BP6_ORDERS = [(_BP6[2], _BP6[1], _BP6[4], _BP6[3], _BP6[0], _BP6[5]),
               (_BP6[5], _BP6[0], _BP6[3], _BP6[4], _BP6[1], _BP6[2])]
_BP6_ORDERS += [o for i, o in enumerate(permutations(_BP6))
                if i % 7 == 0 and o not in _BP6_ORDERS]
check("best pairing: six-source packet in every sampled order",
      {(lambda r: (r.decision, r.families))(
          mind(list(_o))[0].decide(CLAIM))
       for _o in _BP6_ORDERS} == {("decide", ("fa", "fc", "fd"))})

import random as _rnd
from no_hard_drive import _group_keys, _identity_groups, _quote_keys
try:
    from no_hard_drive import EXACT_PAIRING_CAP as _CAP
except ImportError:  # the parent head has no cap to import
    _CAP = 24


def _greedy_families(sources):
    """Reference first-come family count over a GIVEN order,
    built from the module's own groupings (the pre-pairing
    algorithm, kept here as the measuring stick)."""
    _qs = _group_keys(_quote_keys(s.quote) for s in sources)
    _is = _identity_groups(s.source_id for s in sources)
    _fs = _identity_groups(s.family for s in sources)
    _si, _sq, _fams = set(), set(), set()
    for s in sources:
        _ik = _is[_norm_identity(s.source_id)]
        _qk = _qs[_norm_quote(s.quote)]
        if _ik in _si or _qk in _sq:
            continue
        _si.add(_ik)
        _sq.add(_qk)
        _fams.add(_fs[_norm_identity(s.family)])
    return len(_fams)


def _triples(sources):
    _qs = _group_keys(_quote_keys(s.quote) for s in sources)
    _is = _identity_groups(s.source_id for s in sources)
    _fs = _identity_groups(s.family for s in sources)
    return [(_is[_norm_identity(s.source_id)],
             _qs[_norm_quote(s.quote)],
             _fs[_norm_identity(s.family)]) for s in sources]


# Property, brute-forced on generated packets below the cap:
# the pairing's family count equals the maximum, over every
# search order, of the reference first-come count -- it
# certifies nothing the best honest ordering did not already
# yield -- and the supporting family SET is one set in every
# order. The pools include bridged quotes (sofia with and
# without the iota subscript are one quote group).
_rng = _rnd.Random(20261222)
_IDS = ["a", "b", "α", "ᾳ", "c"]
_FAMS = ["f1", "f2", "f3"]
_QPOOL = list(_Q) + ["The sky is blue σοφίᾳ",
                     "The sky is blue σοφία"]
for _t in range(40):
    _srcs = [Source(_rng.choice(_IDS), _rng.choice(_FAMS),
                    _rng.choice(_QPOOL))
             for _ in range(_rng.randint(1, 5))]
    _want = max(_greedy_families(list(_o))
                for _o in permutations(_srcs))
    check(f"best pairing == best first-come order, packet {_t}",
          len(mind(_srcs)[0].decide(CLAIM).families) == _want)
    _shuffles = set()
    for _s in range(8):
        _sh = list(_srcs)
        _rnd.Random(4000 + _t * 10 + _s).shuffle(_sh)
        _shuffles.add(tuple(_sh))
    check(f"best pairing: one family set in every order, packet {_t}",
          len({mind(list(_o))[0].decide(CLAIM).families
               for _o in _shuffles}) == 1)

# Past the cap (Claude's improvement, reasoned-not-run when she
# proposed it; run here): the greedy-blocker shape -- one source
# (and its exact copies) sharing its quote with one family and
# its id with another, sorted first by the fixed source rule,
# blocks both under canonical greedy -- must still DECIDE at
# the default threshold, because a valid pair exists, and the
# receipt's families must be exactly that pair's families.
_BLOCK = [Source("m", "f0", _Q[1])] * (_CAP + 1) + \
         [Source("m", "f2", _Q[0]), Source("z", "f1", _Q[1])]
check("past cap: canonical greedy alone is blocked to one family",
      _greedy_families(sorted(_BLOCK, key=lambda s: (
          s.source_id, s.quote, s.family, s.observed_at))) == 1)
_bp_receipt = mind(_BLOCK)[0].decide(CLAIM)
check("past cap: blocker packet still decides on the pair",
      _bp_receipt.decision == "decide"
      and _bp_receipt.families == ("f1", "f2"))
check("past cap: receipt marks the family list possibly incomplete",
      "possibly incomplete" in _bp_receipt.reason)


def _first_pair_families(sources):
    """Family groups of the canonically first pair differing in
    id, quote and family groups, or None (independent scan)."""
    _tri = _triples(sources)
    _order = sorted(range(len(sources)), key=lambda i: (
        sources[i].source_id, sources[i].quote, sources[i].family,
        sources[i].observed_at))
    for _pos, _i in enumerate(_order):
        for _j in _order[_pos + 1:]:
            if _tri[_i][0] != _tri[_j][0] and _tri[_i][1] != _tri[_j][1] \
                    and _tri[_i][2] != _tri[_j][2]:
                return {_tri[_i][2], _tri[_j][2]}
    return None


# Past the cap, generated packets: the decision is exactly the
# pair check (decide iff a differing pair exists), the receipt
# carries the found pair's families, and decision + families
# are identical under deterministic shuffles of the search.
for _t in range(12):
    _srcs = [Source(_rng.choice(_IDS), _rng.choice(_FAMS),
                    _rng.choice(_QPOOL))
             for _ in range(_CAP + 3)]
    _base = mind(_srcs)[0].decide(CLAIM)
    _outs = set()
    for _s in range(6):
        _sh = list(_srcs)
        _rnd.Random(9000 + _t * 100 + _s).shuffle(_sh)
        _r = mind(_sh)[0].decide(CLAIM)
        _outs.add((_r.decision, _r.families))
    check(f"past cap: order-invariant, packet {_t}", len(_outs) == 1)
    _pf = _first_pair_families(_srcs)
    check(f"past cap: decision is the pair check, packet {_t}",
          _base.decision == ("decide" if _pf else "abstain"))
    check(f"past cap: receipt carries the pair, packet {_t}",
          _pf is None or _pf <= set(_base.families))


# ---- Foldquote joint: the missing quote cap, closed ----
# Rule: NHD decides under the same shared folded bounds; a
# fold-expanding quote refuses decide() with a teaching size
# refusal naming the bound hit, before any guard work runs.
_m, _calls = mind([Source("a", "weather", "\ufdfa" * 9999),
                   Source("b", "optics", "The sky is blue today")])
try:
    _m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
    _fq_err = ""
except ValueError as _e:
    _fq_err = str(_e)
check("foldquote: NHD expanding quote refused", "size refusal" in _fq_err)
check("foldquote: NHD bound named", "per-quote folded bound" in _fq_err)
check("foldquote: NHD expanding char named", "U+FDFA" in _fq_err)


# ---- Foldquote FIX ROUND 1 ----
# Break 4: the folded length is the TRUE folded length --
# U+1FB3 counts 1 raw, folds to 2. 5,000 stand (exactly 10,000
# folded; decide runs); 5,001 refuse (10,002 folded, stated).
_m, _calls = mind([Source("a", "weather", "ᾳ" * 5000)])
try:
    _m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
    _fr_err = ""
except ValueError as _e:
    _fr_err = str(_e)
check("fix round 1: NHD 5000 iota-subscripts stand (10000 folded)",
      "size refusal" not in _fr_err)
_m, _calls = mind([Source("a", "weather", "ᾳ" * 5001),
                   Source("b", "optics", "The sky is blue today")])
try:
    _m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
    _fr_err = ""
except ValueError as _e:
    _fr_err = str(_e)
check("fix round 1: NHD 5001 iota-subscripts refuse (10002 folded)",
      "per-quote folded bound" in _fr_err and "10002" in _fr_err)

# Break 7: NHD's gate is really consulted -- two quotes each
# under the per-quote bound refuse together over the per-claim
# aggregate (a build whose decide() silently skipped the gate
# would decide this instead of refusing).
_m, _calls = mind([Source("a", "weather", "ᾳ" * 3000),
                   Source("b", "optics", "ᾳ" * 3000)])
try:
    _m.decide(CLAIM, searched_at="2026-12-18T22:53:00Z")
    _fr_err = ""
except ValueError as _e:
    _fr_err = str(_e)
check("fix round 1: NHD claim aggregate bound enforced",
      "per-claim aggregate folded bound" in _fr_err)

# Claim text at the true folded length: 5,001 ᾳ as the claim
# refuse by name before any guard work.
_m, _calls = mind([Source("a", "weather", "The sky is blue today")])
try:
    _m.decide("ᾳ" * 5001, searched_at="2026-12-18T22:53:00Z")
    _fr_err = ""
except ValueError as _e:
    _fr_err = str(_e)
check("fix round 1: NHD claim text bound at true folded length",
      "claim text" in _fr_err and "10002" in _fr_err)

print("no-hard-drive tests ALL PASS")
