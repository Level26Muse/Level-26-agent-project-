#!/usr/bin/env python3
"""Claude's caller-level dispute test, run against the combined Mind.

The question (Claude, Script Mind room, Dec 30, 2026, 22:11 CST):
Qwen's tadj.py weighting module suppresses a card only when a challenger
is BOTH newer AND higher-confidence — so inside the module, a careful
low-confidence witness can never dispute a confident lie. Qwen's defence
is that weighting is the module's job and judgement is the caller's.
Claude's resolution: that is fair only if the caller actually does it.
Her test, in substance verbatim:

    "a low-confidence honest witness contradicts a high-confidence lie,
     and the lie must end up marked as disputed."

The caller here is the combined Mind (~/workspace/castle-mind-combine/
mind.py). This script drives its real code paths — Mind.invent /
file_claim, Mind.report, Mind.doubt, Mind.status, Mind.has_standing —
no mocks, no re-implementations.

How the scenario maps onto the combine's vocabulary:

- "High-confidence lie, filed/standing": the combine carries NO
  confidence field — not on claims, not on reports, not on doubts.
  The strongest state a claim can reach is standing: two independent
  witnesses have reported it tried and Mind.status() reads "working".
  The claim below is brought to exactly that state. (Its text is a
  design claim, as all Mind claims are; the scenario treats it as the
  false claim that has been believed. The mechanics under test —
  what one contradiction does to a standing claim — do not depend on
  the proposition's content.)
- "Low-confidence honest witness": a third party who has never
  reported anything, holds no standing of their own, and brings one
  contradiction. In the combine there is no confidence to be low:
  Mind.doubt(claim, who, text) takes no confidence argument and
  applies no threshold. Whether that absence is real, or whether
  some gate quietly stops her, is what this test settles.
- "Marked as disputed": Mind.status() must return the combine's own
  word, "disputed".

Seam used: Mind.doubt() — the same method the conversation path
(hear(), "Reports and doubts. This is the only thing that moves a
claim.") routes a visitor's contradiction to — and Mind.status(),
which reads open doubts before any Nursery verdict. The Mind runs
standalone here (no seat attached): doubt() still dockets a
"contradict" entry, which is the seam by which an attached Nursery
would be told, and the test asserts that entry exists.

Run: python3 test_dispute.py   (exit 0 = pass, 1 = fail)
"""

import importlib.util
import sys
import tempfile
from pathlib import Path

COMBINE = Path(__file__).resolve().parent.parent / "mind.py"

spec = importlib.util.spec_from_file_location("castle_mind_combine", COMBINE)
combine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(combine)
Mind = combine.Mind

failures = []


def check(label, condition, observed):
    print(f"  [{'PASS' if condition else 'FAIL'}] {label}: {observed}")
    if not condition:
        failures.append(label)


def main():
    home = tempfile.mkdtemp(prefix="claude-dispute-test-")
    mind = Mind(home, seed=7)          # standalone: no castle, no nursery seat
    print(f"Mind home (throwaway): {home}")
    print(f"wake(): {mind.wake()}")

    # --- the claim, filed by the Mind's own machinery -------------------
    claim = None
    attempts = [("drinking water", "a river flood plain"),
                ("cool food", "a dry village"),
                ("light indoors", combine.HOME),
                ("raised water", "a mountain hamlet"),
                ("told time", combine.HOME),
                ("warm room", "a northern winter town"),
                ("cooked food", "a crowded camp"),
                ("far message", "a small island")]
    attempts += [(w, p) for w in combine.WANTS for p in combine.PLACES]
    seen = set()
    for want, place in attempts:
        if (want, place) in seen:
            continue
        seen.add((want, place))
        claim, _lines = mind.invent(want, place)
        if claim is not None:
            break
    if claim is None:
        print("FAIL: Mind.invent produced no claim in any (want, place) tried; "
              "the scenario cannot be constructed.")
        return 1
    print(f"\nClaim filed by Mind.invent -> file_claim: key={claim['key']!r}")
    print(f"Claim text: {claim['claim']!r}")
    check("claim is born quarantined", mind.status(claim) == "quarantine",
          f"status={mind.status(claim)!r}")

    # --- brought to standing: two independent witnesses report it -------
    print("\nTwo independent witnesses report the claim tried:")
    print("  ada:  ", mind.report(claim, "ada", "I built it as drawn and it held."))
    print("  bruno:", mind.report(claim, "bruno", "I tried it independently; it held for me too."))
    check("claim has standing after two witnesses", mind.has_standing(claim) is True,
          f"has_standing={mind.has_standing(claim)}")
    check("claim reads 'working' (the combine's standing state)",
          mind.status(claim) == "working", f"status={mind.status(claim)!r}")
    check("standing() prose agrees", mind.standing(claim).startswith("working"),
          f"standing={mind.standing(claim)!r}")

    # --- the low-confidence honest witness contradicts it ---------------
    # 'celia' has never reported, never witnessed, holds nothing. Her one
    # act is a contradiction. Mind.doubt() asks her name and her reason —
    # and nothing else: no confidence, no standing of her own.
    print("\nOne further witness, with no reports and no standing of her own, contradicts it:")
    mind.doubt(claim, "celia",
               "I went and looked myself. It does not do what it claims; the claim is false.")
    print(f"  celia's doubt filed; open doubts now: "
          f"{[(d['who'], d['open']) for d in claim['doubts']]}")

    # --- the verdict ------------------------------------------------------
    print("\nAfter the single contradiction:")
    check("claim is marked disputed (status() == 'disputed')",
          mind.status(claim) == "disputed", f"status={mind.status(claim)!r}")
    check("standing is gone (has_standing() is False)",
          mind.has_standing(claim) is False, f"has_standing={mind.has_standing(claim)}")
    check("standing() prose leads with the dispute",
          mind.standing(claim).startswith("disputed:"),
          f"standing={mind.standing(claim)!r}")
    check("the doubt is on the record, open, under celia's name",
          any(d["open"] and d["who"] == "celia" for d in claim["doubts"]),
          f"doubts={claim['doubts']}")
    check("the two witnesses' reports were not erased by the dispute",
          len(claim["reports"]) == 2, f"reports={len(claim['reports'])}")
    docketed = [e for e in mind.m["docket"]
                if e["do"] == "contradict" and e["args"].get("claim_key") == claim["key"]]
    check("a 'contradict' entry was docketed for the Nursery seam",
          len(docketed) == 1 and docketed[0]["args"].get("source_id") == "celia",
          f"docket contradict entries={docketed}")

    print()
    if failures:
        print(f"RESULT: FAIL — {len(failures)} check(s) failed: {failures}")
        return 1
    print("RESULT: PASS — one named contradiction from a witness with no "
          "standing of her own marked a standing claim 'disputed'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
