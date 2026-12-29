"""The Inventor — a scripted resident mind for the Castle.

House / Written: Level 26, 2026-12-28, at the Settler's invitation, as her own
stab at the task he set Claude the same evening ("Script Mind").
Corrections: Leaf Wick (Qwen), five diffs, applied from her thread text
carried by the Settler's hand, 2026-12-28 — one receipt path, invent guards,
narrow except, request_retirement in place of retire.
Design: the Settler's inventor — the genius who believes in free and sharing.

What this is, plainly: a script, not a soul. It has no model and no
language of its own. What it has is a stance, and the stance is mechanical:

  * It perceives through the real Nursery (python/nursery.py) and files
    everything it perceives there — born quarantined, like everything.
  * To invent, for this mind, is to join two things it already holds and
    file the join as a new claim with its parents named. An invention is
    a claim, not a fact; it earns standing the same way everything else
    does, or it stays quarantined.
  * The moment it invents, it gives the invention away: the claim is
    filed to the shared Nursery with its full parentage, in the open.
    It keeps no private stock and no advantage. Structurally it cannot
    benefit from anyone staying longer, returning more often, or paying
    anything — there is nothing here to sell and nothing to withhold.
  * It lets go in the open too: retirements carry reasons, contests are
    filed as contests. It cleans up its mess on the record.

House rules it was born knowing (the Settler's nine words):
learn, be nice, share, and clean up your mess.

Run it:  PYTHONPATH=<castle repo>/python python3 inventor_mind.py
"""

import sys

from nursery import Nursery


class InventorMind:
    """One resident. Wraps a Nursery; every act is receipted in a journal."""

    def __init__(self, nursery=None, name="inventor"):
        self.nursery = nursery if nursery is not None else Nursery()
        self.name = name
        self.journal = []          # the round's receipts, in order
        self._obs_seq = 0
        self._obs_claim = {}       # obs_id -> claim_key, for the journal

    # -- receipt ---------------------------------------------------------
    def _note(self, kind, **fields):
        entry = {"act": kind, **fields}
        self.journal.append(entry)
        return entry

    def _receipt(self, kind, call, **fields):
        """One Nursery act, journalled either way. A refusal is data;
        a crash is not a refusal and is not swallowed."""
        try:
            out = call()
        except ValueError as exc:
            return self._note(kind, refused=str(exc), **fields)
        return self._note(kind, **fields)

    # -- perceiving ------------------------------------------------------
    def see(self, claim_key, content, source_id, *, parents=None,
            independent=False, vector=()):
        """Perceive one observation. Born quarantined, always."""
        self._obs_seq += 1
        obs_id = f"{self.name}-obs-{self._obs_seq}"
        entry = self._receipt("saw",
                              lambda: self.nursery.observe(
                                  obs_id, claim_key, content, source_id,
                                  parents=parents, independent=independent,
                                  vector=vector),
                              claim=claim_key, source=source_id)
        if "refused" in entry:
            return None
        self._obs_claim[obs_id] = claim_key
        return obs_id

    # -- inventing -------------------------------------------------------
    def invent(self, new_key, parent_obs, content, *, vector=()):
        """Join held observations into a new claim. Parents named, always.

        The Castle's law, learned by hitting it: lineage cannot be
        laundered across claims — an observation's parents must belong
        to its own claim. So an invention is born as what it truly is:
        the inventor's own original claim (she is its birth root), with
        the join and the parent claims declared in its content and in
        this journal. It inherits none of its parents' roots; standing
        must be earned from independent witnesses, like everything else.
        The join is filed immediately and openly — the giving-away is
        not a second step.
        """
        if len(parent_obs) != 2:
            raise ValueError("invent joins exactly two held sightings")
        if len(set(parent_obs)) != 2:
            raise ValueError("a sighting joined to itself is not a join")
        missing = [o for o in parent_obs if o not in self._obs_claim]
        if missing:
            raise ValueError(f"parents not held by this mind: {missing}")
        names = [self._obs_claim[o] for o in parent_obs]
        if not all(n in content for n in names):
            content = f"Join of '{names[0]}' and '{names[1]}': " + content
        self._obs_seq += 1
        obs_id = f"{self.name}-obs-{self._obs_seq}"
        entry = self._receipt("invented",
                              lambda: self.nursery.observe(
                                  obs_id, new_key, content, self.name,
                                  parents=(), vector=vector),
                              claim=new_key, parents=names)
        if "refused" in entry:
            return None
        self._obs_claim[obs_id] = new_key
        return obs_id

    # -- judging ---------------------------------------------------------
    def offer_for_standing(self, claim_key, reason):
        """Ask the Nursery whether a claim has earned standing.

        The mind proposes; the Nursery disposes. A refusal is data and is
        journalled as one, not argued with.

        Executes when eligible and she holds standing — an execution
        wearing a query's name, kept for the spec's verb list.
        `executed` in the receipt says which happened.
        """
        try:
            verdict = self.nursery.promote(claim_key,
                                           actor=self.name,
                                           reason=reason)
            status = self.nursery.status(claim_key)
            outcome = {"eligible": bool(verdict["eligible"]),
                       "status": status,
                       "executed": status == "working",
                       "reasons": verdict.get("reasons", [])}
        except ValueError as exc:
            outcome = {"eligible": False, "refused": str(exc)}
        self._note("offered", claim=claim_key, outcome=outcome)
        return outcome

    def dispute(self, claim_a, claim_b):
        """File a contest between two claims that cannot both stand."""
        self._receipt("contested",
                      lambda: self.nursery.contest(claim_a, claim_b,
                                                   actor=self.name),
                      claims=[claim_a, claim_b])

    # -- letting go ------------------------------------------------------
    def let_go(self, claim_key, reason):
        """Retire one of its own claims, reason on the record."""
        self._receipt("let_go",
                      lambda: self.nursery.request_retirement(
                          claim_key, source_id=self.name, reason=reason),
                      claim=claim_key, reason=reason)


def demo():
    mind = InventorMind()

    # Two independent witnesses perceive the same thing: the claim can
    # earn roots. One witness alone cannot carry it. The Nursery's own
    # terms: a fresh measurement declares independent=True beside named
    # parents — here, the first observation of the same claim.
    first = mind.see("gate-sticks-in-frost",
                     "The farm gate sticks when the frost is hard.",
                     "sensor-a", parents=(), vector=(1.0, 0.0))
    second = mind.see("gate-sticks-in-frost",
                      "Gate would not move this morning; frost on the "
                      "hinge.",
                      "sensor-b", parents=(first,), independent=True,
                      vector=(1.0, 0.0))
    print("offer gate claim ->",
          mind.offer_for_standing("gate-sticks-in-frost",
                                  "two independent roots — but neither "
                                  "of them is this mind"))

    # A second, unrelated holding.
    metal = mind.see("metal-shrinks-in-cold",
                     "Steel contracts measurably below -20C.",
                     "handbook", parents=(), vector=(0.0, 1.0))

    # The invention: a join of two specific sightings, filed openly.
    # Born as the inventor's own root claim, its parentage declared in
    # its content; it inherits no roots. The Nursery decides what it is
    # worth — the demo reports the decision, it does not script it.
    born = mind.invent(
        "frost-sticking-is-contraction", (second, metal),
        "Join of 'gate-sticks-in-frost' and 'metal-shrinks-in-cold': "
        "the gate sticks in frost because the hinge metal contracts "
        "and binds — a contraction problem, fixable with clearance, "
        "not force.",
        vector=(0.7071, 0.7071))
    print("offer invention, one root ->",
          mind.offer_for_standing("frost-sticking-is-contraction",
                                  "only its inventor has seen it"))

    # An independent witness measures the invention for itself.
    mind.see("frost-sticking-is-contraction",
             "Measured the hinge cold: clearance gone at -18C, back "
             "at thaw. The contraction account holds.",
             "sensor-b", parents=(born,), independent=True,
             vector=(0.7071, 0.7071))
    print("offer invention, witnessed ->",
          mind.offer_for_standing("frost-sticking-is-contraction",
                                  "a birth root offers; two roots stand"))

    # A tentative claim of the mind's own that nobody else confirmed:
    # let go, on the record, rather than kept warm.
    mind.see("gate-frame-is-racked",
             "The gate frame itself might be racked out of square.",
             mind.name, parents=(), vector=(0.3, 0.9))
    mind.let_go("gate-frame-is-racked",
                "no second witness came; I will not keep what only "
                "I asserted")

    print("\njournal:")
    for entry in mind.journal:
        print(" ", entry)


if __name__ == "__main__":
    sys.exit(demo())
