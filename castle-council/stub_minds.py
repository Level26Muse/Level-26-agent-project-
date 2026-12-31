# Stub minds for the Castle Council — deterministic, no network.
#
# Three local stand-ins, one per seat, each with its persona's manner
# reduced to simple rules, so the council's whole loop (council.py)
# runs anywhere: on a laptop, in CI, in a test. A stub answers by
# looking at what it was sent — the raw question in round 1, the
# second-round prompt in round 2, the synthesis prompt in round 3 —
# and its rules are fixed, so every run of the same question gives
# the same sitting, word for word.
#
# Every stub remembers what it received (`received`: a list of the
# message lists, in order). Tests read that to prove the coat arrived
# as the system message. Nothing here pretends to be a model; the
# stubs exercise the protocol, not the thinking.

import copy

from council import COATS, Mind


def _round_of(messages):
    """Which round a message list belongs to, by its user text."""
    user = next((m["content"] for m in messages if m["role"] == "user"), "")
    if "Write the council's single reply" in user:
        return "R3", user
    if "Your own first answer was:" in user:
        return "R2", user
    return "R1", user


class StubMind:
    """A callable seat. `received` accumulates deep copies of every
    message list it is handed."""

    def __init__(self, name, coat, handler):
        self.name = name
        self.coat = coat
        self._handler = handler
        self.received = []

    def __call__(self, messages):
        self.received.append(copy.deepcopy(messages))
        return self._handler(messages)


# ---------------------------------------------------------------- Riemann

def _riemann(messages):
    rnd, user = _round_of(messages)
    if rnd == "R1":
        return ("Structure first. The question separates into what is "
                "given and what is merely assumed. On the givens alone: "
                "the answer holds, provided each step is checked as it "
                "is taken.")
    if rnd == "R2":
        return ("HOLD — the others' answers name no step that fails. "
                "I stand by the checked structure.")
    return ("Proceed step by step, checking each step as it is taken; "
            "where a step cannot be checked, mark it and stop there.")


# ---------------------------------------------------------------- Faraday/Tesla

def _faraday_tesla(messages):
    rnd, user = _round_of(messages)
    if rnd == "R1":
        return ("Buildable. With what is at hand it takes an afternoon "
                "and ordinary materials; the first step is to lay out "
                "the parts and try the smallest version today.")
    if rnd == "R2":
        return ("REVISE — Riemann's structure is sound, and it changes "
                "my costing: add an hour to check the load-bearing step "
                "before the small trial, not after.")
    return ("Build the smallest version today, check the load-bearing "
            "step first, and let the trial say what the next size is.")


# ---------------------------------------------------------------- Viktor/Soddy

def _viktor_soddy(messages):
    rnd, user = _round_of(messages)
    if rnd == "R1":
        return ("Read whole, one thing stands out that the question "
                "walks past: it assumes the cost falls where it always "
                "has. Counted properly, it falls on whoever is not in "
                "the room.")
    if rnd == "R2":
        if "everyone agrees" in user:
            return ("DISSENT — the agreement is one claim repeated, "
                    "not three claims witnessed. I do not join it; "
                    "the uncounted cost stands.")
        return ("HOLD — the others' answers are real as far as they "
                "go. The uncounted cost stays on the record beside "
                "them.")
    return ("Do the thing, and count the cost where it actually "
            "falls — including on whoever is not in the room.")


_HANDLERS = {
    "Riemann": _riemann,
    "Faraday/Tesla": _faraday_tesla,
    "Viktor/Soddy": _viktor_soddy,
}


def stub_minds():
    """The three stub seats, fresh (empty `received` lists)."""
    return [StubMind(name, COATS[name], _HANDLERS[name])
            for name in ("Riemann", "Faraday/Tesla", "Viktor/Soddy")]


def stub_council(synthesizer=None):
    """A Council wired to the stubs. Reach the stub objects (and
    their `received` lists) via council.minds[i].callable."""
    from council import Council
    minds = [Mind(s.name, s.coat, callable=s) for s in stub_minds()]
    return Council(minds, synthesizer=synthesizer)


def broken_mind(name="Riemann"):
    """A seat that always fails — for proving the council records an
    abstention and answers anyway, in nobody else's name."""
    def _broken(messages):
        raise RuntimeError("stub failure, on purpose")
    return Mind(name, COATS[name], callable=_broken)
