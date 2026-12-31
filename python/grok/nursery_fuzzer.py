#!/usr/bin/env python3
"""Standalone differential fuzzer for Castle's nursery.py (pure Python 3 stdlib).

Guest piece: builds plausible stateful histories, checks live-vs-replay parity
(Oracle 1), refusal atomicity & exception hygiene (Oracle 2), and adversarial
snapshot forgery rejection (Oracle 3), then delta-debugs any divergence down to
a minimal pin candidate.
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import hashlib
import importlib.util
import json
import random
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

EMPTY_REASON_DIGEST = hashlib.sha256(b"").hexdigest()

# ---------------------------------------------------------------------------
# Module loading & snapshot helpers
# ---------------------------------------------------------------------------

def detect_nursery_path(explicit: Optional[str] = None) -> Path:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"nursery.py not found at {p}")
        return p
    candidates = [
        Path.cwd() / "python" / "nursery.py",
        Path.cwd() / "nursery.py",
        Path("/tmp/l26/repo/python/nursery.py"),
    ]
    for c in candidates:
        if c.is_file():
            return c.resolve()
    raise FileNotFoundError(
        "Could not auto-detect nursery.py; pass --nursery PATH"
    )


def load_nursery_module(path: Path):
    spec = importlib.util.spec_from_file_location("castle_nursery", str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module spec from {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["castle_nursery"] = mod
    spec.loader.exec_module(mod)
    return mod


def compute_snapshot_sha256(state: Dict[str, Any]) -> str:
    blob = json.dumps(state, sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(blob).hexdigest()


def rehash_snapshot(snap: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(snap)
    out["sha256"] = compute_snapshot_sha256(out["state"])
    return out


# ---------------------------------------------------------------------------
# Action representation & execution
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Action:
    op: str
    args: Tuple[Any, ...] = ()
    kwargs: Tuple[Tuple[str, Any], ...] = ()

    def kwargs_dict(self) -> Dict[str, Any]:
        return dict(self.kwargs)

    def to_python(self, var: str = "n") -> str:
        parts = [repr(a) for a in self.args]
        for k, v in self.kwargs:
            parts.append(f"{k}={v!r}")
        return f"{var}.{self.op}({', '.join(parts)})"


def apply_action(nursery: Any, action: Action) -> Any:
    fn = getattr(nursery, action.op)
    return fn(*action.args, **action.kwargs_dict())

def _get_live_cand(n: Any, claim: str) -> Optional[Dict[str, Any]]:
    try:
        if not n.live(claim):
            return None
        cands = n.candidacies(claim)
        if cands and isinstance(cands[-1], dict) and cands[-1].get("outcome") is None:
            return cands[-1]
    except ValueError:
        return None
    return None



# ---------------------------------------------------------------------------
# Stateful plausible history generator
# ---------------------------------------------------------------------------

NORMAL_ACTORS = ("alice", "bob", "carol", "dave", "eve", "frank")
IOTA_SOURCES = ("src-\u03b1", "src-\u1fb3", "src-\u0391\u0399")
IOTA_GRADERS = ("grader-\u03b1", "grader-\u1fb3", "grader-\u0391\u0399")
MECHANICS_CHECKS = ("containment", "fidelity", "duplicate", "witness")
MECHANICS_RESULTS = ("pass", "fail")
REASONS = (
    "independent evidence",
    "verified against shelf",
    "contradicts standing claim",
    "insufficient support",
    "material new source",
    "duplicate of standing",
    "mechanics failure",
    "re-evaluated packet",
)
QUOTES = (
    "water is wet",
    "fire is hot",
    "ice melts above zero",
    "lead sinks in water",
    "iron rusts in air",
    "copper conducts heat",
    "salt dissolves cleanly",
    "quartz scratches glass",
)


class HistoryGenerator:
    """Generates random-but-plausible action sequences against a live Nursery."""

    def __init__(self, nursery_cls: Any, keeper: str, seed: int) -> None:
        self.nursery_cls = nursery_cls
        self.keeper = keeper
        self.rng = random.Random(seed)
        self.obs_counter = 0
        self.claim_counter = 0
        self.contra_counter = 0
        self.time_cursor = 1.0

        self.claims: List[str] = []
        self.claim_content: Dict[str, str] = {}
        self.claim_obs: Dict[str, List[str]] = {}
        self.claim_birth_sources: Dict[str, List[str]] = {}
        self.open_contradictions: Dict[str, List[str]] = {}

        # Optional Slice E+ verbs (capability-detected)
        self.has_withdraw = callable(getattr(nursery_cls, "withdraw", None))
        self.has_lapse = callable(getattr(nursery_cls, "lapse", None))

    def _pick_actor(
        self,
        *,
        allow_keeper: bool = True,
        allow_dot: bool = False,
        prefer_iota: bool = False,
    ) -> str:
        if allow_dot and self.rng.random() < 0.06:
            return "dot"
        if prefer_iota and self.rng.random() < 0.45:
            return self.rng.choice(IOTA_SOURCES + IOTA_GRADERS)
        pool = list(NORMAL_ACTORS)
        if allow_keeper:
            pool.append(self.keeper)
        if self.rng.random() < 0.25:
            pool.extend(IOTA_SOURCES)
            pool.extend(IOTA_GRADERS)
        return self.rng.choice(pool)

    def _next_obs_id(self) -> str:
        self.obs_counter += 1
        return f"o{self.obs_counter}"

    def _next_claim_key(self) -> str:
        self.claim_counter += 1
        return f"c{self.claim_counter}"

    def _next_contra_id(self) -> str:
        self.contra_counter += 1
        return f"k{self.contra_counter}"

    def _working_claims(self, n: Any) -> List[str]:
        out = []
        for c in self.claims:
            try:
                if n.status(c) == "working":
                    out.append(c)
            except ValueError:
                pass
        return out

    def _live_candidates(self, n: Any) -> List[str]:
        out = []
        for c in self.claims:
            try:
                if n.live(c):
                    out.append(c)
            except ValueError:
                pass
        return out

    def _refused_claims(self, n: Any) -> List[Tuple[str, str]]:
        """Returns [(claim_key, refusal_hash)] for claims with an addressable refusal."""
        out = []
        for c in self.claims:
            try:
                cands = n.candidacies(c)
            except ValueError:
                continue
            for cand in reversed(cands):
                if cand.get("outcome") == "refused":
                    ref = cand.get("refusal")
                    if isinstance(ref, dict) and ref.get("hash"):
                        out.append((c, ref["hash"]))
                        break
                elif cand.get("outcome") == "promoted":
                    break
        return out

    def _gen_observe(self, n: Any) -> Action:
        create_new = (not self.claims) or (len(self.claims) < 10 and self.rng.random() < 0.45)
        self.time_cursor += 1.0
        obs_id = self._next_obs_id()

        if create_new:
            claim = self._next_claim_key()
            if self.claims and self.rng.random() < 0.25:
                twin_of = self.rng.choice(self.claims)
                content = self.claim_content[twin_of]
            else:
                content = self.rng.choice(QUOTES)
            src = self._pick_actor(allow_keeper=True, allow_dot=True, prefer_iota=True)
            return Action(
                "observe",
                (obs_id, claim, content, src),
                (("parents", ()), ("observed_at", self.time_cursor)),
            )

        claim = self.rng.choice(self.claims)
        content = self.claim_content[claim]
        src = self._pick_actor(allow_keeper=True, allow_dot=True, prefer_iota=True)
        existing_obs = self.claim_obs.get(claim, [])
        if existing_obs and self.rng.random() < 0.35:
            parent = self.rng.choice(existing_obs)
            indep = self.rng.random() < 0.6
            return Action(
                "observe",
                (obs_id, claim, content, src),
                (("parents", (parent,)), ("independent", indep), ("observed_at", self.time_cursor)),
            )
        return Action(
            "observe",
            (obs_id, claim, content, src),
            (("parents", ()), ("observed_at", self.time_cursor)),
        )

    def _gen_present(self, n: Any) -> Action:
        if not self.claims:
            return self._gen_observe(n)

        working = self._working_claims(n)
        refused = self._refused_claims(n)

        if refused and self.rng.random() < 0.40:
            prior_claim, ref_hash = self.rng.choice(refused)
            twins = [
                c for c in self.claims
                if self.claim_content.get(c) == self.claim_content.get(prior_claim)
            ]
            target = self.rng.choice(twins) if twins else prior_claim
            actor = self._pick_actor(allow_keeper=True, allow_dot=True)
            s_actor = self._pick_actor(allow_keeper=True, prefer_iota=True)
            s_quote = self.rng.choice(QUOTES)
            sources = [(s_actor, s_quote)]
            if self.rng.random() < 0.45:
                sources.append((self._pick_actor(allow_keeper=False), self.rng.choice(QUOTES)))
            assocs = tuple(
                a for a in self.rng.sample(working, k=min(len(working), self.rng.randint(0, 2)))
                if a != target
            )
            return Action(
                "present",
                (target,),
                (
                    ("actor", actor),
                    ("sources", sources),
                    ("associations", assocs),
                    ("prior_refusal", ref_hash),
                    ("line", self.rng.choice(REASONS)),
                ),
            )

        claim = self.rng.choice(self.claims)
        birth_srcs = self.claim_birth_sources.get(claim, [])
        if birth_srcs and self.rng.random() < 0.7:
            actor = self.rng.choice(birth_srcs)
        else:
            actor = self._pick_actor(allow_keeper=True, allow_dot=True)

        sources = [(self._pick_actor(allow_keeper=True, prefer_iota=True), self.rng.choice(QUOTES))]
        if self.rng.random() < 0.35:
            sources.append((self._pick_actor(allow_keeper=True, prefer_iota=True), self.rng.choice(QUOTES)))
        assocs = tuple(
            a for a in self.rng.sample(working, k=min(len(working), self.rng.randint(0, 2)))
            if a != claim
        )
        return Action(
            "present",
            (claim,),
            (("actor", actor), ("sources", sources), ("associations", assocs)),
        )

    def _gen_record_mechanics(self, n: Any) -> Action:
        live = self._live_candidates(n)
        if not live:
            return self._gen_present(n)
        claim = self.rng.choice(live)
        check = self.rng.choice(MECHANICS_CHECKS)
        result = self.rng.choice(MECHANICS_RESULTS)
        actor = self._pick_actor(allow_keeper=True, allow_dot=True)
        code = "\u200b" if self.rng.random() < 0.08 else self.rng.choice(("chk-v1", "chk-v2", "mech-42"))
        canon = "\x00" if self.rng.random() < 0.08 else self.rng.choice(("canon-1", "canon-2"))
        return Action(
            "record_mechanics",
            (claim,),
            (
                ("check", check),
                ("result", result),
                ("actor", actor),
                ("code", code),
                ("canon", canon),
            ),
        )

    def _gen_verdict(self, n: Any) -> Action:
        live = self._live_candidates(n)
        if not live:
            return self._gen_present(n)
        claim = self.rng.choice(live)
        cand = _get_live_cand(n, claim)
        mat_pending = isinstance(cand, dict) and cand.get("materiality") == "pending"

        if mat_pending and self.rng.random() < 0.8:
            value = "reopened"
            ground = None
        else:
            value = self.rng.choice(("promote", "refuse", "hold", "promote", "refuse"))
            ground = self.rng.choice(("merits", "inadmissibility")) if value == "refuse" else None

        existing_vs = n.verdicts(claim)
        if existing_vs and self.rng.random() < 0.35:
            prev = self.rng.choice(existing_vs)
            grader_pair = prev.get("grader")
            actor = grader_pair[1] if isinstance(grader_pair, (list, tuple)) else self._pick_actor()
            reason = self.rng.choice(REASONS[:2])
        else:
            actor = self._pick_actor(allow_keeper=True, allow_dot=True, prefer_iota=True)
            reason = self.rng.choice(REASONS)

        relied: List[Tuple[str, str]] = []
        if isinstance(cand, dict):
            pkt = cand.get("packet", {})
            pkt_assocs = list(pkt.get("associations", ()))
            pkt_srcs = [
                s[0][1] if isinstance(s[0], (list, tuple)) else s[0]
                for s in pkt.get("sources", ())
            ]
            if pkt_assocs and self.rng.random() < 0.5:
                relied.append(("assoc", self.rng.choice(pkt_assocs)))
            if pkt_srcs and self.rng.random() < 0.3:
                relied.append(("src", self.rng.choice(pkt_srcs)))

        kw: List[Tuple[str, Any]] = [
            ("value", value),
            ("actor", actor),
            ("reason", reason),
        ]
        if ground is not None:
            kw.append(("ground", ground))
        if relied:
            kw.append(("relied_upon", tuple(relied)))
        return Action("verdict", (claim,), tuple(kw))

    def _gen_promote(self, n: Any) -> Action:
        if not self.claims:
            return self._gen_observe(n)
        live = self._live_candidates(n)
        if live and self.rng.random() < 0.65:
            claim = self.rng.choice(live)
            if self.rng.random() < 0.6:
                actor = self.keeper
            else:
                actor = self._pick_actor(allow_keeper=True, allow_dot=True)
            if actor == "dot":
                return Action(
                    "promote",
                    (claim,),
                    (("actor", "dot"), ("reason", "dot promotion"), ("packet_hash", "a" * 64)),
                )
            return Action(
                "promote",
                (claim,),
                (("actor", actor), ("reason", self.rng.choice(REASONS))),
            )
        claim = self.rng.choice(self.claims)
        return Action("promote", (claim,), ())

    def _gen_refuse(self, n: Any) -> Action:
        live = self._live_candidates(n)
        if not live:
            return self._gen_present(n)
        # Prefer candidates that already have a refuse verdict
        with_ref = [
            c for c in live
            if any(v.get("value") == "refuse" for v in n.verdicts(c))
        ]
        claim = self.rng.choice(with_ref) if (with_ref and self.rng.random() < 0.8) else self.rng.choice(live)
        if self.rng.random() < 0.65:
            actor = self.keeper
        else:
            actor = self._pick_actor(allow_keeper=True, allow_dot=True)
        return Action("refuse", (claim,), (("actor", actor),))

    def _gen_moot(self, n: Any) -> Action:
        live = self._live_candidates(n)
        working = self._working_claims(n)
        if not live or not working:
            return self._gen_observe(n)
        claim = self.rng.choice(live)
        settlers = [w for w in working if w != claim]
        if not settlers:
            return self._gen_observe(n)
        settler = self.rng.choice(settlers)
        relation = self.rng.choice(("for", "against"))
        actor = self._pick_actor(allow_keeper=True, allow_dot=True)
        executor = self._pick_actor(allow_keeper=True, allow_dot=True) if self.rng.random() < 0.7 else None
        kw: List[Tuple[str, Any]] = [
            ("settler", settler),
            ("relation", relation),
            ("actor", actor),
            ("reason", self.rng.choice(REASONS)),
        ]
        if executor is not None:
            kw.append(("executor", executor))
        return Action("moot", (claim,), tuple(kw))

    def _gen_not_reopened(self, n: Any) -> Action:
        live = self._live_candidates(n)
        if not live:
            return self._gen_present(n)
        pending = [c for c in live if (_get_live_cand(n, c) or {}).get("materiality") == "pending"]
        claim = self.rng.choice(pending) if pending else self.rng.choice(live)
        actor = self._pick_actor(allow_keeper=True, allow_dot=True, prefer_iota=True)
        return Action(
            "not_reopened",
            (claim,),
            (("actor", actor), ("reason", self.rng.choice(REASONS))),
        )

    def _gen_contradict_or_resolve(self, n: Any) -> Action:
        if not self.claims:
            return self._gen_observe(n)
        open_pairs = [
            (c, cid) for c, cids in self.open_contradictions.items() for cid in cids
        ]
        if open_pairs and self.rng.random() < 0.5:
            claim, cid = self.rng.choice(open_pairs)
            src = self._pick_actor(allow_keeper=True)
            if self.rng.random() < 0.45:
                return Action(
                    "request_resolution",
                    (claim, cid),
                    (("source_id", src), ("reason", self.rng.choice(REASONS))),
                )
            disp = self.rng.choice(("false_alarm", "confirmed"))
            return Action(
                "resolve",
                (claim, cid),
                (("source_id", src), ("disposition", disp), ("reason", self.rng.choice(REASONS))),
            )
        claim = self.rng.choice(self.claims)
        cid = self._next_contra_id()
        src = self._pick_actor(allow_keeper=True)
        return Action(
            "contradict",
            (claim, cid, self.rng.choice(REASONS)),
            (("source_id", src),),
        )

    def _gen_retire_or_supersede(self, n: Any) -> Action:
        working = self._working_claims(n)
        if not working:
            return self._gen_observe(n)
        target = self.rng.choice(working)
        src = self._pick_actor(allow_keeper=True)
        choice = self.rng.random()
        if choice < 0.35:
            return Action(
                "request_retirement",
                (target,),
                (("source_id", src), ("reason", self.rng.choice(REASONS))),
            )
        if choice < 0.7:
            return Action(
                "retire",
                (target,),
                (("source_id", src), ("reason", self.rng.choice(REASONS))),
            )
        others = [w for w in working if w != target]
        if not others:
            return Action(
                "retire",
                (target,),
                (("source_id", src), ("reason", self.rng.choice(REASONS))),
            )
        new_key = self.rng.choice(others)
        if self.rng.random() < 0.5:
            return Action(
                "request_supersession",
                (target, new_key),
                (("source_id", src), ("reason", self.rng.choice(REASONS))),
            )
        return Action(
            "supersede",
            (target, new_key),
            (("source_id", src), ("reason", self.rng.choice(REASONS))),
        )

    def _gen_graph_op(self, n: Any) -> Action:
        if len(self.claims) < 2:
            return self._gen_observe(n)
        a, b = self.rng.sample(self.claims, 2)
        src = self._pick_actor(allow_keeper=True)
        r = self.rng.random()
        if r < 0.4:
            return Action("rest_on", (a, b), (("source_id", src),))
        if r < 0.8:
            return Action("consolidate", (a, b), (("source_id", src), ("strength", 0.5)))
        return Action("decay_edges", (0.1,), (("source_id", src),))

    def next_action(self, n: Any, step: int) -> Action:
        if step < 4:
            return self._gen_observe(n)
        if step == 4 and self.claims:
            return Action("promote", (self.claims[0],), ())

        weights: List[Tuple[str, float]] = [
            ("observe", 16),
            ("present", 18),
            ("record_mechanics", 10),
            ("verdict", 20),
            ("promote", 12),
            ("refuse", 10),
            ("moot", 9),
            ("not_reopened", 7),
            ("contradict", 7),
            ("retire_supersede", 7),
            ("graph", 4),
        ]
        if self.has_withdraw:
            weights.append(("withdraw", 5))
        if self.has_lapse:
            weights.append(("lapse", 5))

        ops, ws = zip(*weights)
        chosen = self.rng.choices(ops, weights=ws, k=1)[0]

        if chosen == "observe":
            return self._gen_observe(n)
        if chosen == "present":
            return self._gen_present(n)
        if chosen == "record_mechanics":
            return self._gen_record_mechanics(n)
        if chosen == "verdict":
            return self._gen_verdict(n)
        if chosen == "promote":
            return self._gen_promote(n)
        if chosen == "refuse":
            return self._gen_refuse(n)
        if chosen == "moot":
            return self._gen_moot(n)
        if chosen == "not_reopened":
            return self._gen_not_reopened(n)
        if chosen == "contradict":
            return self._gen_contradict_or_resolve(n)
        if chosen == "retire_supersede":
            return self._gen_retire_or_supersede(n)
        if chosen == "withdraw":
            live = self._live_candidates(n)
            if live:
                return Action(
                    "withdraw",
                    (self.rng.choice(live),),
                    (("actor", self._pick_actor()), ("reason", self.rng.choice(REASONS))),
                )
            return self._gen_present(n)
        if chosen == "lapse":
            live = self._live_candidates(n)
            if live:
                return Action("lapse", (self.rng.choice(live),), (("actor", self._pick_actor()),))
            return self._gen_present(n)
        return self._gen_graph_op(n)

    def note_succeeded(self, action: Action) -> None:
        if action.op == "observe":
            obs_id, claim, content, src = action.args
            if claim not in self.claims:
                self.claims.append(claim)
                self.claim_content[claim] = content
            self.claim_obs.setdefault(claim, []).append(obs_id)
            if src not in self.claim_birth_sources.setdefault(claim, []):
                self.claim_birth_sources[claim].append(src)
        elif action.op == "contradict":
            claim, cid, _ = action.args
            self.open_contradictions.setdefault(claim, []).append(cid)
        elif action.op == "resolve":
            claim, cid = action.args
            if cid in self.open_contradictions.get(claim, []):
                self.open_contradictions[claim].remove(cid)


# ---------------------------------------------------------------------------
# Oracle 3: Adversarial Snapshot Mutators
# ---------------------------------------------------------------------------

MutatorFn = Callable[[Dict[str, Any], random.Random], Optional[str]]


def _live_candidacy_items(state: Dict[str, Any]) -> List[Tuple[str, Dict[str, Any]]]:
    out = []
    for claim, cands in state.get("candidacies", {}).items():
        if isinstance(cands, list) and cands:
            last = cands[-1]
            if isinstance(last, dict) and last.get("outcome") is None:
                out.append((claim, last))
    return out


def _mut_forge_promote_live_candidate(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    live = _live_candidacy_items(state)
    rng.shuffle(live)
    for claim, cand in live:
        num = cand.get("number")
        vs = [
            v for v in state.get("verdicts", {}).get(claim, [])
            if v.get("candidacy") == num and v.get("value") == "promote"
        ]
        if vs:
            continue
        assoc = state.get("associations", {}).get(claim)
        if not isinstance(assoc, dict) or assoc.get("status") == "working":
            continue
        assoc["status"] = "working"
        assoc["promotions"] = assoc.get("promotions", 0) + 1
        cand["outcome"] = "promoted"
        state["events"].append(["promote", claim, "keeper", "keeper", hashlib.sha256(b"forged").hexdigest()])
        return f"forged promote on live candidate {claim!r} with no promote verdict"
    return None


def _mut_forge_promote_as_dot_bad_hash(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    live = _live_candidacy_items(state)
    if not live:
        return None
    claim, cand = rng.choice(live)
    assoc = state.get("associations", {}).get(claim)
    if not isinstance(assoc, dict):
        return None
    bad_hash = rng.choice(["", "not-a-hex-hash", "0" * 16])
    assoc["status"] = "working"
    assoc["promotions"] = assoc.get("promotions", 0) + 1
    cand["outcome"] = "promoted"
    state["events"].append(["promote", claim, "dot", "dot", hashlib.sha256(b"dot").hexdigest(), bad_hash])
    return f"forged dot promote on {claim!r} with bad packet_hash={bad_hash!r}"


def _mut_forge_present_as_dot(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    events = state.get("events", [])
    idxs = [i for i, e in enumerate(events) if isinstance(e, list) and e and e[0] == "present"]
    if not idxs:
        return None
    idx = rng.choice(idxs)
    ev = events[idx]
    claim = ev[1]
    ev[2] = "dot"
    if len(ev) > 3:
        ev[3] = "dot"
    cands = state.get("candidacies", {}).get(claim, [])
    if cands and isinstance(cands[0], dict):
        cands[0]["filer"] = ["dot", "dot"]
    return f"forged present event[{idx}] for {claim!r} signed by 'dot'"


def _mut_forge_pre_mark_v10_event(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    events = state.get("events", [])
    v10_kinds = {"present", "verdict", "refuse", "moot", "not_reopened"}
    idxs = [i for i, e in enumerate(events) if isinstance(e, list) and e and e[0] in v10_kinds]
    if not idxs:
        return None
    idx = rng.choice(idxs)
    state["mark"] = idx + 1
    return f"raised mark to {idx + 1} past v10 event[{idx}] ({events[idx][0]})"


def _mut_forge_empty_reason_digest(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    events = state.get("events", [])
    candidates = []
    for i, e in enumerate(events):
        if not isinstance(e, list) or not e:
            continue
        kind = e[0]
        if kind == "verdict" and len(e) >= 6:
            candidates.append((i, 5, kind))
        elif kind == "moot" and len(e) >= 7:
            candidates.append((i, 6, kind))
        elif kind == "not_reopened" and len(e) >= 5:
            candidates.append((i, 4, kind))
    if not candidates:
        return None
    idx, pos, kind = rng.choice(candidates)
    old = events[idx][pos]
    events[idx][pos] = EMPTY_REASON_DIGEST
    if kind == "verdict":
        claim = events[idx][1]
        for v in state.get("verdicts", {}).get(claim, []):
            if v.get("reason_digest") == old:
                v["reason_digest"] = EMPTY_REASON_DIGEST
                break
    return f"replaced {kind} event[{idx}] reason_digest with sha256(b'')"


def _mut_forge_verdict_reopened_on_normal(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    live = [
        (c, cand) for c, cand in _live_candidacy_items(state)
        if cand.get("materiality") != "pending"
    ]
    if not live:
        return None
    claim, cand = rng.choice(live)
    dig = hashlib.sha256(b"stray reopened").hexdigest()
    state.setdefault("verdicts", {}).setdefault(claim, []).append({
        "candidacy": cand["number"],
        "value": "reopened",
        "ground": None,
        "grader": ["eve", "eve"],
        "reason_digest": dig,
        "packet_version": "0" * 64,
        "relied_upon": [],
    })
    state["events"].append(["verdict", claim, "reopened", "eve", "eve", dig])
    return f"injected stray 'reopened' verdict on non-pending candidate {claim!r}"


def _mut_forge_refusal_attempt_note_stranger(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    live = _live_candidacy_items(state)
    if not live:
        return None
    claim, cand = rng.choice(live)
    variant = rng.choice(("stranger", "bad_pv", "inadmissibility"))
    note = {
        "kind": "refusal_attempt",
        "ground": "inadmissibility" if variant == "inadmissibility" else "merits",
        "actor": ["total-stranger", "total-stranger"] if variant == "stranger" else ["keeper", "keeper"],
        "grader": ["bob", "bob"],
        "reason_digest": hashlib.sha256(b"forged note").hexdigest(),
        "packet_version": "0" * 64 if variant == "bad_pv" else hashlib.sha256(b"pv").hexdigest(),
    }
    cand.setdefault("notes", []).append(note)
    return f"injected forged refusal_attempt note ({variant}) on {claim!r}"


def _mut_forge_packet_flat_source(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    cands_with_src = []
    for claim, cands in state.get("candidacies", {}).items():
        if not isinstance(cands, list):
            continue
        for cand in cands:
            srcs = cand.get("packet", {}).get("sources", []) if isinstance(cand, dict) else []
            if srcs:
                cands_with_src.append((claim, cand, srcs))
    if not cands_with_src:
        return None
    claim, cand, srcs = rng.choice(cands_with_src)
    variant = rng.choice(("flat", "non_producible", "swapped"))
    if variant == "flat":
        srcs[0] = ["alice", "flat quote"]
        return f"flattened v10 source pair on {claim!r}"
    if variant == "non_producible":
        srcs[0] = [["foo", "bar"], "bad pair quote"]
        return f"injected non-producible source pair ['foo','bar'] on {claim!r}"
    srcs[0] = [["src-\u03b1\u03b9", "src-\u03b1"], "swapped pair quote"]
    return f"injected swapped source pair ['src-\u03b1\u03b9','src-\u03b1'] on {claim!r}"


def _mut_forge_packet_bad_types(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    all_cands = [
        (claim, cand)
        for claim, cands in state.get("candidacies", {}).items()
        if isinstance(cands, list)
        for cand in cands
        if isinstance(cand, dict) and isinstance(cand.get("packet"), dict)
    ]
    if not all_cands:
        return None
    claim, cand = rng.choice(all_cands)
    if rng.random() < 0.5:
        cand["packet"]["sources"].append([123, None])
        return f"injected [123, None] into packet.sources on {claim!r}"
    cand["packet"]["associations"].append(123)
    return f"injected int 123 into packet.associations on {claim!r}"


def _mut_forge_bool_mark_or_stage(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    if rng.random() < 0.5:
        state["mark"] = True
        return "set state['mark'] = True (bool instead of int)"
    assocs = state.get("associations", {})
    if not assocs:
        state["mark"] = True
        return "set state['mark'] = True (bool instead of int)"
    claim = rng.choice(list(assocs.keys()))
    assocs[claim]["promotions"] = True
    return f"set associations[{claim!r}]['promotions'] = True"


def _mut_forge_non_list_events(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    bad = rng.choice((None, 42, "not-a-list", {}))
    state["events"] = bad
    return f"set state['events'] = {bad!r}"


def _mut_forge_mismatched_state_event_digest(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    verdicts = state.get("verdicts", {})
    populated = [(c, vs) for c, vs in verdicts.items() if isinstance(vs, list) and vs]
    if not populated:
        return None
    claim, vs = rng.choice(populated)
    v = rng.choice(vs)
    v["reason_digest"] = hashlib.sha256(b"tampered-digest-xyz").hexdigest()
    return f"tampered state verdict reason_digest on {claim!r}"


def _mut_forge_supersede_or_retire_live_candidate(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    live = _live_candidacy_items(state)
    if not live:
        return None
    claim, _ = rng.choice(live)
    assoc = state.get("associations", {}).get(claim)
    if not isinstance(assoc, dict):
        return None
    assoc["status"] = "retired"
    state["events"].append(["retire", claim, "keeper", "keeper"])
    return f"forged retire on live candidate {claim!r}"


def _mut_forge_control_only_mechanics(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    all_cands = [
        (claim, cand)
        for claim, cands in state.get("candidacies", {}).items()
        if isinstance(cands, list)
        for cand in cands
        if isinstance(cand, dict) and isinstance(cand.get("packet"), dict)
    ]
    if not all_cands:
        return None
    claim, cand = rng.choice(all_cands)
    bad_field = rng.choice(("code", "canon"))
    line = {
        "check": "containment",
        "result": "pass",
        "checker": ["dave", "dave"],
        "code": "\u200b" if bad_field == "code" else "chk-1",
        "canon": "\x00" if bad_field == "canon" else "v1",
    }
    cand["packet"].setdefault("mechanics", []).append(line)
    return f"injected control-only mechanics {bad_field} on {claim!r}"


def _mut_forge_ghost_empty_candidacy(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    state.setdefault("candidacies", {})["ghost_claim_xyz"] = []
    return "injected empty candidacy list state['candidacies']['ghost_claim_xyz'] = []"


def _mut_forge_promote_after_not_reopened(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    for claim, cands in state.get("candidacies", {}).items():
        if not isinstance(cands, list) or len(cands) < 2:
            continue
        if cands[-1].get("outcome") != "not_reopened":
            continue
        if not any(c.get("outcome") in ("refused", "mooted") for c in cands[:-1]):
            continue
        assoc = state.get("associations", {}).get(claim)
        if not isinstance(assoc, dict) or assoc.get("status") == "working":
            continue
        assoc["status"] = "working"
        assoc["promotions"] = assoc.get("promotions", 0) + 1
        state["events"].append(["promote", claim, "keeper", "keeper", hashlib.sha256(b"direct").hexdigest()])
        return f"forged direct promote after not_reopened on {claim!r}"
    return None


def _mut_forge_stranger_refuse_executor(state: Dict[str, Any], rng: random.Random) -> Optional[str]:
    events = state.get("events", [])
    idxs = [i for i, e in enumerate(events) if isinstance(e, list) and e and e[0] == "refuse"]
    if not idxs:
        return None
    idx = rng.choice(idxs)
    ev = events[idx]
    bad = rng.choice(("dot", "total-stranger"))
    if len(ev) > 3:
        ev[3] = bad
    if len(ev) > 4:
        ev[4] = bad
    return f"replaced refuse event[{idx}] executor with {bad!r}"


MUTATORS: List[Tuple[str, MutatorFn]] = [
    ("forge_promote_live_candidate", _mut_forge_promote_live_candidate),
    ("forge_promote_as_dot_bad_hash", _mut_forge_promote_as_dot_bad_hash),
    ("forge_present_as_dot", _mut_forge_present_as_dot),
    ("forge_pre_mark_v10_event", _mut_forge_pre_mark_v10_event),
    ("forge_empty_reason_digest", _mut_forge_empty_reason_digest),
    ("forge_verdict_reopened_on_normal", _mut_forge_verdict_reopened_on_normal),
    ("forge_refusal_attempt_note_stranger", _mut_forge_refusal_attempt_note_stranger),
    ("forge_packet_flat_source", _mut_forge_packet_flat_source),
    ("forge_packet_bad_types", _mut_forge_packet_bad_types),
    ("forge_bool_mark_or_stage", _mut_forge_bool_mark_or_stage),
    ("forge_non_list_events", _mut_forge_non_list_events),
    ("forge_mismatched_state_event_digest", _mut_forge_mismatched_state_event_digest),
    ("forge_supersede_or_retire_live_candidate", _mut_forge_supersede_or_retire_live_candidate),
    ("forge_control_only_mechanics", _mut_forge_control_only_mechanics),
    ("forge_ghost_empty_candidacy", _mut_forge_ghost_empty_candidacy),
    ("forge_promote_after_not_reopened", _mut_forge_promote_after_not_reopened),
    ("forge_stranger_refuse_executor", _mut_forge_stranger_refuse_executor),
]

MUTATOR_BY_NAME: Dict[str, MutatorFn] = dict(MUTATORS)


# ---------------------------------------------------------------------------
# Failure records & Oracles
# ---------------------------------------------------------------------------

@dataclass
class Failure:
    oracle: str
    seed: int
    summary: str
    detail: str
    actions: List[Action]
    mutator_name: Optional[str] = None
    mutator_seed: Optional[int] = None
    shrunk_actions: Optional[List[Action]] = None


def check_oracle1_roundtrip(nursery_cls: Any, n: Any) -> Optional[str]:
    snap = n.snapshot()
    n2 = nursery_cls()
    try:
        n2.rollback(snap)
    except Exception as exc:
        return f"honest rollback raised {type(exc).__name__}: {exc}"
    if n2.canonical_hash() != n.canonical_hash():
        return f"canonical_hash mismatch: live={n.canonical_hash()} replay={n2.canonical_hash()}"
    snap2 = n2.snapshot()
    if snap2["sha256"] != snap["sha256"]:
        return f"snapshot sha256 mismatch: live={snap['sha256']} replay={snap2['sha256']}"
    if snap2["state"] != snap["state"]:
        return "snapshot state dict mismatch after rollback"
    return None


def replay_actions_and_check(
    nursery_cls: Any,
    actions: Sequence[Action],
    *,
    check_every_step: bool = True,
) -> Tuple[Any, Optional[Tuple[str, str, str]]]:
    n = nursery_cls()
    for i, act in enumerate(actions):
        before_hash = n.canonical_hash()
        before_sha = n.snapshot()["sha256"]
        before_notes_len = None
        if act.op == "refuse" and act.args:
            try:
                live_c = _get_live_cand(n, act.args[0])
                if isinstance(live_c, dict):
                    before_notes_len = len(live_c.get("notes", []))
            except Exception:
                pass
        try:
            apply_action(n, act)
        except ValueError as exc:
            if act.op == "refuse" and "empty shelf" in str(exc):
                if before_notes_len is not None:
                    live_c = _get_live_cand(n, act.args[0])
                    after_len = len(live_c.get("notes", [])) if isinstance(live_c, dict) else -1
                    if after_len != before_notes_len + 1:
                        return n, (
                            "oracle2_atomicity",
                            f"empty-shelf refuse note count mismatch at step {i}",
                            f"expected {before_notes_len + 1} notes, got {after_len}; err={exc}",
                        )
                err = check_oracle1_roundtrip(nursery_cls, n)
                if err:
                    return n, ("oracle1_roundtrip", f"post-empty-shelf round-trip failed at step {i}", err)
            else:
                after_hash = n.canonical_hash()
                after_sha = n.snapshot()["sha256"]
                if after_hash != before_hash or after_sha != before_sha:
                    return n, (
                        "oracle2_atomicity",
                        f"refused {act.op}() mutated state at step {i}",
                        f"err={exc}; hash {before_hash}->{after_hash}; sha {before_sha}->{after_sha}",
                    )
        except Exception as exc:
            return n, (
                "oracle2_exception",
                f"unexpected {type(exc).__name__} from {act.op}() at step {i}",
                f"{type(exc).__name__}: {exc}",
            )
        else:
            if check_every_step:
                err = check_oracle1_roundtrip(nursery_cls, n)
                if err:
                    return n, (
                        "oracle1_roundtrip",
                        f"honest round-trip diverged after step {i} ({act.op})",
                        err,
                    )
    err = check_oracle1_roundtrip(nursery_cls, n)
    if err:
        return n, ("oracle1_roundtrip", "honest round-trip diverged at end of sequence", err)
    return n, None


def run_mutator_on_snapshot(
    nursery_cls: Any,
    snap: Dict[str, Any],
    mutator_name: str,
    mutator_seed: int,
) -> Tuple[bool, Optional[Tuple[str, str, str]]]:
    fn = MUTATOR_BY_NAME[mutator_name]
    forged_snap = copy.deepcopy(snap)
    desc = fn(forged_snap["state"], random.Random(mutator_seed))
    if desc is None:
        return False, None
    forged_snap = rehash_snapshot(forged_snap)

    target = nursery_cls()
    target.observe("guard_obs", "guard_claim", "guard content", "alice", parents=())
    before_hash = target.canonical_hash()
    before_sha = target.snapshot()["sha256"]

    try:
        target.rollback(forged_snap)
    except ValueError:
        after_hash = target.canonical_hash()
        after_sha = target.snapshot()["sha256"]
        if after_hash != before_hash or after_sha != before_sha:
            return True, (
                "oracle3_rollback_atomicity",
                f"refused rollback({mutator_name}) mutated target nursery",
                f"{desc}; hash {before_hash}->{after_hash}",
            )
        return True, None
    except Exception as exc:
        return True, (
            "oracle2_exception",
            f"rollback({mutator_name}) raised unexpected {type(exc).__name__}",
            f"{desc}; {type(exc).__name__}: {exc}",
        )
    else:
        return True, (
            "oracle3_forgery",
            f"rollback() ACCEPTED forged snapshot ({mutator_name})",
            desc,
        )


# ---------------------------------------------------------------------------
# Delta-Debugging Shrinker (ddmin) & Pin Candidate Formatter
# ---------------------------------------------------------------------------

def shrink_actions(
    actions: Sequence[Action],
    reproduces: Callable[[List[Action]], bool],
    *,
    max_evals: int = 400,
) -> List[Action]:
    """Classic ddmin + greedy 1-minimal pass to shrink a failing action list."""
    current = list(actions)
    if len(current) <= 1:
        return current
    evals = 0

    def test(seq: List[Action]) -> bool:
        nonlocal evals
        if evals >= max_evals:
            return False
        evals += 1
        return reproduces(seq)

    lo, hi = 1, len(current)
    while lo < hi and evals < max_evals:
        mid = (lo + hi) // 2
        if test(current[:mid]):
            hi = mid
        else:
            lo = mid + 1
    if hi < len(current):
        current = current[:hi]

    n_chunks = 2
    while len(current) >= 2 and evals < max_evals:
        chunk_size = max(1, len(current) // n_chunks)
        reduced = False
        i = 0
        while i < len(current) and evals < max_evals:
            candidate = current[:i] + current[i + chunk_size:]
            if candidate and test(candidate):
                current = candidate
                n_chunks = max(2, n_chunks - 1)
                reduced = True
                break
            i += chunk_size
        if not reduced:
            if n_chunks >= len(current):
                break
            n_chunks = min(len(current), n_chunks * 2)

    changed = True
    while changed and len(current) >= 2 and evals < max_evals:
        changed = False
        for i in range(len(current) - 1, -1, -1):
            candidate = current[:i] + current[i + 1:]
            if candidate and test(candidate):
                current = candidate
                changed = True
                break

    return current


def format_pin_candidate(failure: Failure) -> str:
    seq = failure.shrunk_actions if failure.shrunk_actions is not None else failure.actions
    lines = [
        f"# Pin candidate -- {failure.oracle} (seed={failure.seed}, {len(failure.actions)} -> {len(seq)} steps)",
        f"# Summary: {failure.summary}",
        f"# Detail:  {failure.detail}",
        "from nursery import Nursery",
        "n = Nursery()",
    ]
    for act in seq:
        lines.append("try:")
        lines.append(f"    {act.to_python('n')}")
        lines.append("except ValueError:")
        lines.append("    pass")
    if failure.mutator_name:
        lines.append(
            f"# Apply mutator {failure.mutator_name!r} (mutator_seed={failure.mutator_seed}) "
            "to n.snapshot(), rehash, and Nursery().rollback(forged)"
        )
    else:
        lines.append("snap = n.snapshot()")
        lines.append("n2 = Nursery()")
        lines.append("n2.rollback(snap)")
        lines.append("assert n2.canonical_hash() == n.canonical_hash()")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Campaign runner
# ---------------------------------------------------------------------------

@dataclass
class CampaignStats:
    seeds_run: int = 0
    total_steps: int = 0
    lawful_steps: int = 0
    refused_steps: int = 0
    empty_shelf_notes: int = 0
    honest_roundtrips: int = 0
    mutations_attempted: int = 0
    mutations_fired: int = 0
    mutator_fire_counts: Dict[str, int] = field(default_factory=dict)
    failures: List[Failure] = field(default_factory=list)
    wall_seconds: float = 0.0


def run_seed(
    nursery_cls: Any,
    keeper: str,
    seed: int,
    steps: int,
    mutations: int,
    stats: CampaignStats,
    *,
    check_every_step: bool = False,
) -> Optional[Failure]:
    gen = HistoryGenerator(nursery_cls, keeper, seed)
    n = nursery_cls()
    actions: List[Action] = []
    stats.seeds_run += 1

    for step in range(steps):
        act = gen.next_action(n, step)
        actions.append(act)
        stats.total_steps += 1

        before_hash = n.canonical_hash()
        before_sha = n.snapshot()["sha256"]
        before_notes_len = None
        if act.op == "refuse" and act.args:
            try:
                live_c = _get_live_cand(n, act.args[0])
                if isinstance(live_c, dict):
                    before_notes_len = len(live_c.get("notes", []))
            except Exception:
                pass

        try:
            apply_action(n, act)
        except ValueError as exc:
            stats.refused_steps += 1
            if act.op == "refuse" and "empty shelf" in str(exc):
                stats.empty_shelf_notes += 1
                if before_notes_len is not None:
                    live_c = _get_live_cand(n, act.args[0])
                    after_len = len(live_c.get("notes", [])) if isinstance(live_c, dict) else -1
                    if after_len != before_notes_len + 1:
                        return _shrink_and_record(
                            nursery_cls,
                            Failure(
                                oracle="oracle2_atomicity",
                                seed=seed,
                                summary=f"empty-shelf refuse note count mismatch at step {step}",
                                detail=f"expected {before_notes_len + 1}, got {after_len}; {exc}",
                                actions=list(actions),
                            ),
                            stats,
                        )
                stats.honest_roundtrips += 1
                err = check_oracle1_roundtrip(nursery_cls, n)
                if err:
                    return _shrink_and_record(
                        nursery_cls,
                        Failure(
                            oracle="oracle1_roundtrip",
                            seed=seed,
                            summary=f"post-empty-shelf round-trip diverged at step {step}",
                            detail=err,
                            actions=list(actions),
                        ),
                        stats,
                    )
            else:
                after_hash = n.canonical_hash()
                after_sha = n.snapshot()["sha256"]
                if after_hash != before_hash or after_sha != before_sha:
                    return _shrink_and_record(
                        nursery_cls,
                        Failure(
                            oracle="oracle2_atomicity",
                            seed=seed,
                            summary=f"refused {act.op}() mutated state at step {step}",
                            detail=f"err={exc}; hash {before_hash}->{after_hash}",
                            actions=list(actions),
                        ),
                        stats,
                    )
        except Exception as exc:
            return _shrink_and_record(
                nursery_cls,
                Failure(
                    oracle="oracle2_exception",
                    seed=seed,
                    summary=f"unexpected {type(exc).__name__} from {act.op}() at step {step}",
                    detail=f"{type(exc).__name__}: {exc}",
                    actions=list(actions),
                ),
                stats,
            )
        else:
            stats.lawful_steps += 1
            gen.note_succeeded(act)
            if (
                check_every_step
                or act.op in ("present", "verdict", "refuse", "moot", "not_reopened", "promote", "record_mechanics")
                or (step % 5 == 0)
            ):
                stats.honest_roundtrips += 1
                err = check_oracle1_roundtrip(nursery_cls, n)
                if err:
                    return _shrink_and_record(
                        nursery_cls,
                        Failure(
                            oracle="oracle1_roundtrip",
                            seed=seed,
                            summary=f"honest round-trip diverged after step {step} ({act.op})",
                            detail=err,
                            actions=list(actions),
                        ),
                        stats,
                    )

    stats.honest_roundtrips += 1
    err = check_oracle1_roundtrip(nursery_cls, n)
    if err:
        return _shrink_and_record(
            nursery_cls,
            Failure(
                oracle="oracle1_roundtrip",
                seed=seed,
                summary="honest round-trip diverged at end of seed",
                detail=err,
                actions=list(actions),
            ),
            stats,
        )

    snap = n.snapshot()
    mut_rng = random.Random(seed * 1000003 + 17)
    mut_names = [name for name, _ in MUTATORS]
    for m_idx in range(mutations):
        m_name = mut_names[m_idx % len(mut_names)] if m_idx < len(mut_names) else mut_rng.choice(mut_names)
        m_seed = mut_rng.randint(1, 2**31 - 1)
        stats.mutations_attempted += 1
        fired, fail = run_mutator_on_snapshot(nursery_cls, snap, m_name, m_seed)
        if fired:
            stats.mutations_fired += 1
            stats.mutator_fire_counts[m_name] = stats.mutator_fire_counts.get(m_name, 0) + 1
        if fail is not None:
            oracle, summary, detail = fail
            return _shrink_and_record(
                nursery_cls,
                Failure(
                    oracle=oracle,
                    seed=seed,
                    summary=summary,
                    detail=detail,
                    actions=list(actions),
                    mutator_name=m_name,
                    mutator_seed=m_seed,
                ),
                stats,
            )

    return None


def _shrink_and_record(nursery_cls: Any, failure: Failure, stats: CampaignStats) -> Failure:
    target_oracle = failure.oracle
    if failure.mutator_name is not None:
        m_name = failure.mutator_name
        m_seed = failure.mutator_seed or 1

        def repro_mut(seq: List[Action]) -> bool:
            n = nursery_cls()
            for a in seq:
                try:
                    apply_action(n, a)
                except ValueError:
                    pass
                except Exception:
                    return False
            fired, fail = run_mutator_on_snapshot(nursery_cls, n.snapshot(), m_name, m_seed)
            return fired and fail is not None and fail[0] == target_oracle

        failure.shrunk_actions = shrink_actions(failure.actions, repro_mut)
    else:
        def repro_live(seq: List[Action]) -> bool:
            _, fail = replay_actions_and_check(nursery_cls, seq, check_every_step=True)
            return fail is not None and fail[0] == target_oracle

        failure.shrunk_actions = shrink_actions(failure.actions, repro_live)

    stats.failures.append(failure)
    return failure


def run_campaign(
    nursery_cls: Any,
    keeper: str,
    *,
    seeds: int,
    steps: int,
    mutations: int,
    seed_start: int = 1,
    check_every_step: bool = False,
) -> CampaignStats:
    t0 = time.monotonic()
    stats = CampaignStats()
    for s in range(seed_start, seed_start + seeds):
        run_seed(
            nursery_cls,
            keeper,
            seed=s,
            steps=steps,
            mutations=mutations,
            stats=stats,
            check_every_step=check_every_step,
        )
    stats.wall_seconds = time.monotonic() - t0
    return stats


# ---------------------------------------------------------------------------
# Built-in --self-test (synthetic bug injection + shrinker verification)
# ---------------------------------------------------------------------------

def run_self_test(nursery_cls: Any, keeper: str) -> bool:
    print("=== SELF-TEST: injecting 3 synthetic bugs + verifying shrinker ===")
    all_ok = True

    # 1. Synthetic Oracle 1 bug: honest round-trip divergence on verdict after present,
    #    embedded inside a 24-step sequence with 21 decoy observations.
    class HonestDivergenceNursery(nursery_cls):
        def rollback(self, snapshot):
            res = super().rollback(snapshot)
            if snapshot["state"].get("verdicts") and self.observations:
                first_id = next(iter(self.observations))
                obs = self.observations[first_id]
                self.observations[first_id] = dataclasses.replace(obs, content=obs.content + " [corrupted]")
            return res

    decoy_seq: List[Action] = []
    for i in range(1, 22):
        decoy_seq.append(
            Action("observe", (f"d{i}", f"decoy_{i}", "water is wet", "alice"), (("parents", ()), ("observed_at", float(i))))
        )
    decoy_seq.append(Action("observe", ("t1", "target", "fire is hot", "bob"), (("parents", ()), ("observed_at", 30.0))))
    decoy_seq.append(Action("present", ("target",), (("actor", "bob"), ("sources", [("bob", "fire is hot")]))))
    decoy_seq.append(Action("verdict", ("target",), (("value", "promote"), ("actor", "carol"), ("reason", "ok"))))

    _, fail1 = replay_actions_and_check(HonestDivergenceNursery, decoy_seq, check_every_step=True)
    if fail1 is None or fail1[0] != "oracle1_roundtrip":
        print(f"FAIL [self-test 1]: expected oracle1_roundtrip, got {fail1}")
        all_ok = False
    else:
        shrunk1 = shrink_actions(
            decoy_seq,
            lambda seq: (replay_actions_and_check(HonestDivergenceNursery, seq, check_every_step=True)[1] or ("",))[0] == "oracle1_roundtrip",
        )
        ok1 = len(shrunk1) <= 4
        print(f"{'PASS' if ok1 else 'FAIL'} [self-test 1 -- Oracle 1 + shrinker]: {len(decoy_seq)} steps -> {len(shrunk1)} steps ({fail1[1]})")
        if not ok1:
            all_ok = False

    # 2. Synthetic Oracle 2 bug: refused call mutates state before raising ValueError
    class AtomicityLeakNursery(nursery_cls):
        def present(self, claim_key, *, actor, sources, associations=(), prior_refusal=None, line=None, successors=()):
            if actor == "dot":
                if self.observations:
                    first_id = next(iter(self.observations))
                    obs = self.observations[first_id]
                    self.observations[first_id] = dataclasses.replace(obs, content=obs.content + " [leaked]")
                raise ValueError("dot cannot present (with leaked mutation)")
            return super().present(
                claim_key, actor=actor, sources=sources, associations=associations,
                prior_refusal=prior_refusal, line=line, successors=successors,
            )

    seq2 = list(decoy_seq[:21]) + [
        Action("observe", ("t1", "target", "fire is hot", "bob"), (("parents", ()), ("observed_at", 30.0))),
        Action("present", ("target",), (("actor", "dot"), ("sources", [("bob", "fire is hot")]))),
    ]
    _, fail2 = replay_actions_and_check(AtomicityLeakNursery, seq2, check_every_step=True)
    if fail2 is None or fail2[0] != "oracle2_atomicity":
        print(f"FAIL [self-test 2]: expected oracle2_atomicity, got {fail2}")
        all_ok = False
    else:
        shrunk2 = shrink_actions(
            seq2,
            lambda seq: (replay_actions_and_check(AtomicityLeakNursery, seq, check_every_step=True)[1] or ("",))[0] == "oracle2_atomicity",
        )
        ok2 = len(shrunk2) <= 3
        print(f"{'PASS' if ok2 else 'FAIL'} [self-test 2 -- Oracle 2 + shrinker]: {len(seq2)} steps -> {len(shrunk2)} steps ({fail2[1]})")
        if not ok2:
            all_ok = False

    # 3. Synthetic Oracle 3 bug: rollback silently accepts a forged snapshot
    class AcceptedForgeryNursery(nursery_cls):
        def rollback(self, snapshot):
            if "ghost_claim_xyz" in snapshot.get("state", {}).get("candidacies", {}):
                cleaned = copy.deepcopy(snapshot)
                del cleaned["state"]["candidacies"]["ghost_claim_xyz"]
                cleaned = rehash_snapshot(cleaned)
                return super().rollback(cleaned)
            return super().rollback(snapshot)

    n3 = AcceptedForgeryNursery()
    n3.observe("o1", "alpha", "water is wet", "alice", parents=())
    fired3, fail3 = run_mutator_on_snapshot(AcceptedForgeryNursery, n3.snapshot(), "forge_ghost_empty_candidacy", 42)
    ok3 = fired3 and fail3 is not None and fail3[0] == "oracle3_forgery"
    print(f"{'PASS' if ok3 else 'FAIL'} [self-test 3 -- Oracle 3 forgery]: fired={fired3}, fail={fail3[0] if fail3 else None}")
    if not ok3:
        all_ok = False

    print(f"=== SELF-TEST RESULT: {'ALL PASSED' if all_ok else 'FAILED'} ===")
    return all_ok


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Differential fuzzer for Castle's nursery.py")
    parser.add_argument("--nursery", default=None, help="Path to nursery.py")
    parser.add_argument("--seeds", type=int, default=50, help="Number of random seeds (default: 50)")
    parser.add_argument("--steps", type=int, default=60, help="Steps per seed (default: 60)")
    parser.add_argument("--mutations", type=int, default=30, help="Snapshot mutations per seed (default: 30)")
    parser.add_argument("--seed-start", type=int, default=1, help="Starting seed integer (default: 1)")
    parser.add_argument("--check-every-step", action="store_true", help="Run Oracle 1 after every lawful step")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic bug injection self-test and exit")
    parser.add_argument("--json-out", default=None, help="Optional path to write JSON report")
    args = parser.parse_args(argv)

    nursery_path = detect_nursery_path(args.nursery)
    mod = load_nursery_module(nursery_path)
    nursery_cls = mod.Nursery
    keeper = getattr(mod, "KEEPER", "keeper")

    if args.self_test:
        ok = run_self_test(nursery_cls, keeper)
        return 0 if ok else 1

    stats = run_campaign(
        nursery_cls,
        keeper,
        seeds=args.seeds,
        steps=args.steps,
        mutations=args.mutations,
        seed_start=args.seed_start,
        check_every_step=args.check_every_step,
    )

    print(f"nursery:            {nursery_path}")
    print(f"seeds:              {stats.seeds_run} ({args.seed_start}..{args.seed_start + stats.seeds_run - 1})")
    print(f"steps:              {stats.total_steps} (lawful={stats.lawful_steps}, refused={stats.refused_steps}, empty_shelf_notes={stats.empty_shelf_notes})")
    print(f"honest round-trips: {stats.honest_roundtrips}")
    print(f"mutations:          {stats.mutations_fired} fired / {stats.mutations_attempted} attempted")
    print(f"wall time:          {stats.wall_seconds:.2f}s")
    print(f"divergences:        {len(stats.failures)}")
    if stats.mutator_fire_counts:
        top = sorted(stats.mutator_fire_counts.items())
        print("mutators fired:     " + ", ".join(f"{k}={v}" for k, v in top))

    for idx, f in enumerate(stats.failures, 1):
        print(f"\n--- DIVERGENCE #{idx} ---")
        print(format_pin_candidate(f))

    if args.json_out:
        report = {
            "nursery": str(nursery_path),
            "seeds_run": stats.seeds_run,
            "total_steps": stats.total_steps,
            "lawful_steps": stats.lawful_steps,
            "refused_steps": stats.refused_steps,
            "empty_shelf_notes": stats.empty_shelf_notes,
            "honest_roundtrips": stats.honest_roundtrips,
            "mutations_attempted": stats.mutations_attempted,
            "mutations_fired": stats.mutations_fired,
            "mutator_fire_counts": stats.mutator_fire_counts,
            "wall_seconds": round(stats.wall_seconds, 3),
            "failures": [
                {
                    "oracle": f.oracle,
                    "seed": f.seed,
                    "summary": f.summary,
                    "detail": f.detail,
                    "mutator_name": f.mutator_name,
                    "original_steps": len(f.actions),
                    "shrunk_steps": len(f.shrunk_actions) if f.shrunk_actions is not None else len(f.actions),
                    "pin_candidate": format_pin_candidate(f),
                }
                for f in stats.failures
            ],
        }
        Path(args.json_out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    return 0 if not stats.failures else 2


if __name__ == "__main__":
    raise SystemExit(main())
