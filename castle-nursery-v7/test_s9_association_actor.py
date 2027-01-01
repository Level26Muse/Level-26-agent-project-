#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-31
# Hands: Level 26
# Design: pins for the Castle line; see the build record
"""Section 9 pins — the association actor at the execution door.

Patrick's ruling, Dec 31, 2026 (rulings-recorded-2026-12-31.md),
on the keeper's leans in castle-nursery-v6/S9-BUILD.md. The ruling
states and pins the EXISTING behaviour of _execution_path in the
v7 standing copy; no new power is created. These pins are the
definite target for Grok's break, as he asked.

The four points:
  (i)   the association actor is a root group acting as a unit
        through its own keys only;
  (ii)  no execution power for evidence structures — associations
        hold and speak, they never execute an ending;
  (iii) nothing widens — paths (a)/(b)/(c) and recusal stand;
  (iv)  a refusal files in the member's own name; no request
        record is created in an association's name, live or in
        replay;
  and the direct-key rule stands as section 9's named exception
  to equivalence closure: a bridge spelling is the same key for
  standing and conflict checks, never for ending a claim.

Exit 0: every pin holds.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nursery import KEEPER, Nursery, _execution_path

PASS = 0


def check(name, condition):
    global PASS
    assert condition, name
    PASS += 1
    print(f"PASS {name}")


GA = frozenset({("root-a", "root-a")})
GB = frozenset({("root-b", "root-b")})
# A bridged root group: the pair ("root-c", "rootci") bridges the
# pairs ("root-c", "root-c") and ("rootci", "rootci") into one
# group (see _group_pairs). Every pair here is the group's OWN.
GC = frozenset({("root-c", "root-c"), ("rootci", "rootci"),
                ("root-c", "rootci")})
ASSOC = ("the-contest-association", "the-contest-association")
A = ("root-a", "root-a")
B = ("root-b", "root-b")
KP = (KEEPER, KEEPER)


def path(groups, requests, actor, *, stake=False, delay=False):
    return _execution_path(groups, list(groups), requests, actor,
                           keeper_stake=stake, delay_ok=delay)


# ------------------------------------------------------------ (i)
# A root group acts as a unit: the executor's own act, under any
# of the group's own keys, counts as the group's act.
check("s9 (i): group acts as a unit — one root requested, the "
      "other root's own act completes path (b)",
      path([GA, GB], [A], B) == "b")
check("s9 (i): a bridged group acts through any of its own "
      "pairs' bare keys — a request under one spelling, the "
      "sister root's act, completes path (b)",
      path([GC, GA], [("rootci", "rootci")], A) == "b")
check("s9 (i): a bridged group executes through its bridge "
      "pair's own bare key",
      path([GC, GA], [A], ("root-c", "rootci")) == "b")

# ----------------------------------------------------------- (ii)
# An association name holds no power at the door: its act
# completes no path, and its request counts for no group.
check("s9 (ii): an association-named actor completes no path "
      "on one root's request",
      path([GA, GB], [A], ASSOC) is None)
check("s9 (ii): an association-named request counts for no "
      "group — the keeper still has no eligible root for (a)",
      path([GA, GB], [ASSOC], KP) is None)
check("s9 (ii): an association-named request does not move "
      "path (b) for a root executor either",
      path([GA, GB], [ASSOC], B) is None)

# ---------------------------------------------------------- (iii)
# Nothing widens: the paths and the recusal stand as they were.
check("s9 (iii): path (b) still needs at least two eligible "
      "roots — a lone root cannot widen it",
      path([GA], [], A) is None)
check("s9 (iii): recusal stands — with the keeper's stake, a "
      "root may not execute on the keeper's request under (a)",
      path([GA, GB], [KP], A, stake=True) is None)
check("s9 (iii): the same call without the keeper's stake is "
      "path (a), unchanged",
      path([GA, GB], [KP], A, stake=False) == "a")
check("s9 (iii): path (c) still belongs to the keeper alone, "
      "after the delay, where no eligible root exists — a "
      "root actor cannot take it",
      _execution_path([GA], [], [KP], KP, keeper_stake=False,
                      delay_ok=True) == "c"
      and _execution_path([GA], [], [KP], A,
                          keeper_stake=False,
                          delay_ok=True) is None)

# --------------------------------------------- (iv) + exception
# The direct-key rule is section 9's named exception to
# equivalence closure: sharing only a full key with a bridge
# spelling is two hops from the root and holds no power, even
# with every other hand in place.
check("s9 exception: a caller sharing only a full key with a "
      "bridge spelling holds no power, though the bridged "
      "root and the keeper have both requested",
      path([GC, GA], [("root-c", "root-c"), KP],
           ("stranger", "rootci")) is None)
check("s9 exception: the same two-hop caller cannot take "
      "path (a) as the bridged root on the keeper's request",
      path([GC, GA], [KP], ("stranger", "rootci")) is None)


# ------------------------------------------------- the live road
def born_two_roots():
    n = Nursery()
    n.observe("o1", "alpha", "the sky is blue", "root-a",
              parents=(), observed_at=1.0)
    n.observe("o2", "alpha", "the sky is blue", "root-b",
              parents=(), observed_at=2.0)
    n.promote("alpha", actor="root-a")
    return n


# (iv) A root whose call completes no path files its request in
# its OWN name; the claim stands.
n = born_two_roots()
ev = n.retire("alpha", source_id="root-a", reason="done")
check("s9 (iv) live: a refused root files in its own name — "
      "the retire_request event names root-a, and the claim "
      "is not retired",
      ev == ("retire_request", "alpha", "root-a", "root-a",
             "done") and n.status("alpha") == "working")

# (ii)+(iv) An association-named call is refused outright and
# leaves no record of any kind in the association's name.
n = born_two_roots()
before = len(n.events)
try:
    n.retire("alpha", source_id="the-contest-association",
             reason="done")
    refused = False
except ValueError:
    refused = True
check("s9 (ii) live: an association-named retirement call is "
      "refused, the claim stands, and no event is recorded "
      "in the association's name",
      refused and n.status("alpha") == "working"
      and len(n.events) == before
      and not any("the-contest-association" in str(e)
                  for e in n.events))

# (ii) The ending, where it fires, is the roots' act alone:
# with BOTH roots' requests standing in their own names, the
# door is already complete — an association-named call adds no
# authority (its identical call above, one request short, was
# refused), and still no REQUEST record bears its name. The
# executor's hand is not an authorisation; Grok's round-1 words
# name this surface: the group "acts by request or by the
# executor".
n = born_two_roots()
n.request_retirement("alpha", source_id="root-a", reason="done")
n.request_retirement("alpha", source_id="root-b", reason="done")
n.retire("alpha", source_id="the-contest-association",
         reason="done")
check("s9 (ii) live: on both roots' standing requests the "
      "ending fires on the roots' authority — and every "
      "retire_request on the log names a root, none names "
      "the association",
      n.status("alpha") == "retired"
      and all(e[2] in ("root-a", "root-b")
              for e in n.events if e[0] == "retire_request"))

print(f"\n{PASS} s9 pins held")
