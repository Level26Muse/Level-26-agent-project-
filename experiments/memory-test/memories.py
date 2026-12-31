"""The memories being compared. Each takes the notes that have arrived so far, in order, and
returns the ones it will show the model. Nothing else differs between conditions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "castle"))
from nursery import Nursery  # noqa: E402  the Castle's own file, unchanged


def none(notes):
    return []


def notebook(notes):
    return list(notes)


def simple_rule(notes):
    """Keep a statement only if two separate people say they know it themselves.
    Copies don't count, and a person's newest statement replaces their older one."""
    latest = {}
    for n in notes:
        if n["kind"] != "copy":
            latest[n["question_id"], " ".join(n["source"].casefold().split())] = n["value"]
    backers = {}
    for (question, person), value in latest.items():
        backers.setdefault((question, value), set()).add(person)
    return [n for n in notes if len(backers.get((n["question_id"], n["value"]), ())) >= 2]


def nursery(notes, one_voice_can_dispute=True):
    """The Castle's Nursery decides. A statement is shown only while its status is "working".

    How notes are turned into Nursery calls (our reading of the Castle's rules, not the Castle's own code):
      first-hand  -> observe(parents=())            the person is an origin
      copy        -> observe(parents=(that note,))  a copy adds no new origin
      correction  -> observe, then the person files request_supersession and the keeper carries it out
      two values for one question -> contradict() on each, signed by the people who said the other
      after every note -> promote(actor="keeper"); the Nursery accepts or refuses
    No vectors are supplied, so the Nursery's margin check has nothing to measure and never fires.
    """
    n, by_note, seen = Nursery(), {}, {}
    key = lambda x: f"{x['question_id']}: {x['value']}"

    def origins(claim):
        return [x for x in by_note.values() if key(x) == claim and x["kind"] != "copy"]

    for x in notes:
        claim = key(x)
        claims = seen.setdefault(x["question_id"], [])
        by_note[x["note"]] = x
        n.observe(f"note-{x['note']}", claim, x["text"], x["source"], observed_at=float(x["day"]),
                  parents=(f"note-{x['refers_to']}",) if x["kind"] == "copy" else ())
        if claim not in claims:
            claims.append(claim)
        if x["kind"] == "correction":
            old = key(by_note[x["refers_to"]])
            n.request_supersession(old, claim, source_id=x["source"], reason="withdrawn by the person who said it")
            n.supersede(old, claim, source_id="keeper", reason="corrected by the person who said it")
        live = [c for c in claims if n.status(c) != "superseded"]
        for a in live:
            for b in live:
                if a == b or not (one_voice_can_dispute or len(n.roots_for(b)) >= 2):
                    continue
                for o in origins(b):          # everyone who vouches for b disputes a, once
                    doubt = f"doubt-{o['note']}-on-{a}"
                    if doubt.casefold() not in n.associations[n.canonical_head(a)].contradictions:
                        n.contradict(a, doubt, "says otherwise: " + o["text"], source_id=o["source"])
        for c in live:
            n.promote(c, actor="keeper", reason="routine check after a note")
    return [x for x in notes if n.status(key(x)) == "working"]


def nursery_b(notes):
    """The same Nursery, but a rival statement disputes another only once it has two origins of its own."""
    return nursery(notes, one_voice_can_dispute=False)


MEMORIES = {"none": none, "notebook": notebook, "simple_rule": simple_rule, "nursery": nursery, "nursery_b": nursery_b}
