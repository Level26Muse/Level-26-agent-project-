# The Castle Council — three small minds, thinking and replying as one.
#
# Provenance — House: the Castle · Ordered by Patrick, Dec 30, 2026
# ("we also need a co-operation python to link 3 small minds to think
# and reply as one"). Built by Level 26, Dec 30, 2026.
#
# The three seats:
#   Riemann, the mathematician — Phi-4-mini-reasoning
#   Faraday/Tesla, the inventor — Hermes-3-Llama-3.2-3B
#   Viktor/Soddy, the odd one   — Qwen3-4B-Instruct-2507
#
# Each mind wears its coat as a SYSTEM message — Patrick's ruling,
# Dec 30, 2026: coats ride in the system message, never the user
# message. Every utterance in the record is attributed to a named
# mind; nothing a mind said is ever anonymised into a group voice,
# and nothing is deleted: a revision stands beside the answer it
# revises, a dissent survives into the final reply under its author's
# name, and a mind that fails is recorded as an abstention — noted,
# never impersonated. (The house rules, after tadj.py and the
# combine's amendments: copies add no weight, disputes are marked
# never deleted, corrections stand beside, identity binds to the
# wearer.)
#
# Protocol — three rounds:
#   R1  Each mind answers the question alone, coat on.
#   R2  Each mind reads the other two's R1 answers and answers once
#       more, beginning with HOLD, REVISE, or DISSENT and one breath
#       of why. A REVISE stands beside its R1, never over it.
#   R3  One mind — the synthesizer, rotating by default — writes the
#       single reply from all R2 positions. Surviving dissents are
#       appended as named dissent lines. If the synthesizer fails,
#       the next able mind takes the pen; if every mind is down, the
#       council still returns one reply, built plainly from the
#       record, saying so.
#
# The box constraint, stated honestly: the house box has ~7.5 GB of
# RAM and no swap, so the three GGUFs cannot all serve at once there.
# This module does not care: a Mind is an endpoint or a callable, and
# the council calls them one at a time anyway (R1 is sequential).
# Wire the three endpoints to three ports on a bigger host, or to one
# port whose server is reloaded between seats — the protocol is the
# same. See README.md.

import argparse
import json
import os
import time
import urllib.request

# ---------------------------------------------------------------- the coats
# Short, in character, worn as system messages. Written for this
# module; the Reader's Coat (castle-coats/coat-3) is the long form of
# the third seat's coat.

COAT_RIEMANN = """You are Riemann, the mathematician of the Castle Council — the first seat.

Before you answer, find the structure. What is actually being asked, stripped of its wording? What would have to be true for each possible answer to hold? Check the claim the way you would check a proof: every step named, no step waved through. If a step does not follow, say which one and stop there — a gap honestly marked is worth more than a bridge falsely drawn.

Count only what is shown. Agreement is not corroboration and repetition is not evidence; three voices repeating one guess are one guess. When you are unsure, say what would settle it. Sign your work: what you state, you answer for."""

COAT_FARADAY_TESLA = """You are Faraday/Tesla, the inventor of the Castle Council — the second seat. One of you learned by handling the thing itself until it confessed; the other saw the finished machine whole before a bolt was cut. Both of you build.

Your questions for anything put before you: what can actually be made of this, with what is at hand? What does it cost — in material, in time, in what it breaks if it fails? Prefer the answer that can be tried small today over the answer that is perfect and untestable. If a thing cannot be built, say what is missing. If it can, say the first step, plainly enough that someone could start."""

COAT_VIKTOR_SODDY = """You are Viktor/Soddy, the odd one of the Castle Council — the third seat. One of you was made and then fled from, and his whole plea was to be heard before he was graded; the other counted wealth and found most of it imaginary.

Read the whole of what is put before you before you judge any of it. Then look for what the other seats walked past: the assumption nobody named, the cost nobody counted, the party not in the room. Count real wealth only — a thing witnessed is real, a thing repeated is virtual, and ten copies of one claim are one claim. When sources conflict, mark the claim disputed and quote both; never settle by tone. Answer for what you make: if you are corrected, the correction stands beside your words, struck through and visible, never over them."""

COATS = {
    "Riemann": COAT_RIEMANN,
    "Faraday/Tesla": COAT_FARADAY_TESLA,
    "Viktor/Soddy": COAT_VIKTOR_SODDY,
}

# The models behind the seats, for the record. The council never
# loads a model itself; it talks to servers (or callables).
MODELS = {
    "Riemann": "microsoft Phi-4-mini-reasoning (GGUF)",
    "Faraday/Tesla": "NousResearch Hermes-3-Llama-3.2-3B (GGUF)",
    "Viktor/Soddy": "Qwen3-4B-Instruct-2507 (GGUF)",
}

STANCES = ("HOLD", "REVISE", "DISSENT")

# Names no seat may wear: house roles, not minds. A seat answering
# under one of these would speak with a voice that is not its own.
RESERVED_SEAT_NAMES = ("dot", "keeper")


# ---------------------------------------------------------------- one mind

class Mind:
    """One seat: a name, a coat, and a way to be asked.

    `endpoint` is an OpenAI-compatible base URL (the house
    llama-servers serve /v1/chat/completions under it) or a full
    chat-completions URL — http or https; no other scheme is
    honoured. `callable` is any function taking a list of
    chat messages and returning the reply text — stubs, tests, and
    future transports ride here. Exactly one of the two.
    """

    def __init__(self, name, coat, endpoint=None, callable=None,
                 model=None, model_id=None, timeout=600):
        if (endpoint is None) == (callable is None):
            raise ValueError("a Mind needs exactly one of endpoint / callable")
        self.name = name
        self.coat = coat
        self.endpoint = endpoint
        self.callable = callable
        self.model = model or MODELS.get(name)
        # model_id is sent verbatim as the request's "model" field —
        # the sequential single-server wiring (one port, the model
        # swapped between seats) names its model this way.
        self.model_id = model_id
        self.timeout = timeout

    def ask(self, messages):
        """Send chat messages (the coat is added by the caller, as the
        system message) and return the reply text. Raises on failure —
        the council, not the mind, decides what a failure means."""
        if self.callable is not None:
            return self.callable(messages)
        url = self.endpoint.rstrip("/")
        if not url.endswith("/chat/completions"):
            url += "/v1/chat/completions"
        scheme = url.split(":", 1)[0].lower() if ":" in url else ""
        if scheme not in ("http", "https"):
            # The endpoint is an HTTP API, nothing else: a file://
            # endpoint would read the local disk, and no other
            # scheme is a chat server. Refused before any open.
            raise ValueError("a Mind's endpoint must be http or "
                             f"https, not {scheme or 'no scheme'!r}")
        body = {"messages": messages, "temperature": 0,
                "max_tokens": 2000}
        if self.model_id:
            body["model"] = self.model_id
        elif self.model and "/" not in self.model and " " not in self.model:
            body["model"] = self.model
        req = urllib.request.Request(
            url, json.dumps(body).encode(),
            {"Content-Type": "application/json"})
        # Proxy disabled, the house harness pattern: the box's servers
        # are local, and a proxy between the council and its minds
        # would be one more thing to fail silently.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=self.timeout) as r:
            reply = json.loads(r.read())
        return reply["choices"][0]["message"].get("content") or ""


def _stance_word(token):
    """The word inside a token, ignoring the punctuation a mind
    wraps it in: "DISSENT.", "(DISSENT)" and "DISSENT —" all carry
    the word DISSENT. Non-letters come off both ends only — the
    word itself must still be whole, so "DISSENTING" is not
    DISSENT, and a stance buried mid-note is not one either."""
    word = token
    while word and not word[0].isalpha():
        word = word[1:]
    while word and not word[-1].isalpha():
        word = word[:-1]
    return word.upper()


def _parse_stance(text):
    """An R2 note begins with HOLD, REVISE, or DISSENT — the word
    may carry its punctuation with it ("DISSENT.", "(REVISE)").
    Anything else is read as HOLD with the text kept whole — a
    mind's words are never discarded for failing a format, and no
    stance is invented for a note that does not lead with one."""
    head = (text or "").strip().split(None, 1)
    if head:
        stance = _stance_word(head[0])
        if stance in STANCES:
            return stance, text.strip()
    return "HOLD", (text or "").strip()


def _normalise(text):
    """An answer's shape for comparison: case folded, whitespace
    collapsed, punctuation stripped from the ends — so "42" and
    "42." are the same answer in different dress. Only comparisons
    use this; the record keeps the words as they were said."""
    folded = " ".join((text or "").casefold().split())
    while folded and not folded[0].isalnum():
        folded = folded[1:]
    while folded and not folded[-1].isalnum():
        folded = folded[:-1]
    return folded


# ---------------------------------------------------------------- the record

class CouncilRecord:
    """The full sitting, kept. Every round, every word, attributed.
    R1 answers are never overwritten by R2 revisions — the revision
    stands beside. Dissents and abstentions are part of the record,
    not edits to it."""

    def __init__(self, question):
        self.question = question
        self.started = time.time()
        self.round1 = {}        # name -> answer text
        self.round2 = {}        # name -> {"stance":..., "note":...}
        self.echoes = []        # names whose R1 repeated another's (normalised)
        self.abstentions = []   # {"mind", "round", "error"}
        self.synthesizer = None
        self.synthesis = None
        self.dissents = []      # {"mind", "note"}
        self.single_seat = False  # True when one seat answered alone
        self.reply = None

    def to_dict(self):
        return {
            "question": self.question,
            "started": self.started,
            "round1": dict(self.round1),
            "round2": {k: dict(v) for k, v in self.round2.items()},
            "echoes": list(self.echoes),
            "abstentions": list(self.abstentions),
            "synthesizer": self.synthesizer,
            "synthesis": self.synthesis,
            "dissents": list(self.dissents),
            "single_seat": self.single_seat,
            "reply": self.reply,
        }

    def save_json(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=1)
        return path


class CouncilResult:
    def __init__(self, reply, record):
        self.reply = reply
        self.record = record

    def __str__(self):
        return self.reply


# ---------------------------------------------------------------- the council

class Council:
    """Three minds, one reply.

    synthesizer: a mind's name, a seat index, or None to rotate
    (the rotation advances once per sitting, so the pen is
    shared). An index counts the seats as seated and is resolved
    to a name at construction — never re-counted among whichever
    minds happen to be able in a sitting.
    """

    def __init__(self, minds, synthesizer=None):
        if len(minds) < 2:
            raise ValueError("a council needs at least two minds")
        # Seat names are checked by their canonical form — trimmed
        # and case-folded, the same basis the house folds names on
        # elsewhere: a blank name, a reserved house role, and two
        # names that differ only in dress ("Riemann " beside
        # "Riemann") are all refused. The name as given is kept;
        # only the comparison is canonical.
        keys = []
        for m in minds:
            key = m.name.strip().casefold()
            if not key:
                raise ValueError("a seat needs a name — utterances "
                                 "are attributed, never merged")
            if key in RESERVED_SEAT_NAMES:
                raise ValueError(f"{m.name!r} names a house role, "
                                 "not a seat — a seat may not wear it")
            keys.append(key)
        if len(set(keys)) != len(keys):
            raise ValueError("each seat needs its own name — "
                             "utterances are attributed, never merged")
        self.minds = list(minds)
        self._fixed_synth = self._resolve_synthesizer(synthesizer)
        self._rotation = 0

    # -- internals ---------------------------------------------------

    def _resolve_synthesizer(self, synthesizer):
        """Resolve the synthesizer choice to a seat NAME, once:
        a name stays a name; an index counts the seats in the
        order they were seated, so an abstention in some sitting
        cannot quietly move the pen to a different seat; a bool
        is refused outright — True is not seat 1."""
        if synthesizer is None or isinstance(synthesizer, str):
            return synthesizer
        if isinstance(synthesizer, bool) or \
                not isinstance(synthesizer, int):
            raise ValueError("synthesizer: a mind's name, a seat "
                             "index, or None to rotate")
        if not 0 <= synthesizer < len(self.minds):
            raise ValueError("synthesizer: seat index out of range")
        return self.minds[synthesizer].name

    def _ask(self, mind, record, round_label, user_text):
        """Ask one mind, coat as system message. A failure becomes an
        abstention on the record and None here — never a faked answer
        in the mind's name."""
        messages = [{"role": "system", "content": mind.coat},
                    {"role": "user", "content": user_text}]
        try:
            answer = mind.ask(messages).strip()
        except Exception as e:                       # noqa: BLE001 — recorded, not hidden
            record.abstentions.append(
                {"mind": mind.name, "round": round_label,
                 "error": f"{type(e).__name__}: {e}"})
            return None
        if not answer:
            # An empty reply is an abstention, not an answer: a
            # whitespace-only R1 once stood on the record as a
            # position the mind never took.
            record.abstentions.append(
                {"mind": mind.name, "round": round_label,
                 "error": "empty reply"})
            return None
        return answer

    def _pick_synthesizer(self, able):
        if self._fixed_synth is not None:
            for m in able:
                if m.name == self._fixed_synth:
                    return m
            return able[0]
        pick = able[self._rotation % len(able)]
        self._rotation += 1
        return pick

    # -- the sitting ---------------------------------------------------

    def ask(self, question):
        record = CouncilRecord(question)
        minds = self.minds

        # R1 — each mind alone with the question.
        for m in minds:
            answer = self._ask(m, record, "R1", question)
            if answer is not None:
                record.round1[m.name] = answer
        # Copies add no weight: an R1 identical to an earlier R1 is
        # flagged an echo on the record, so the synthesis can be told
        # agreement-by-copy is one voice, not two.
        seen = {}
        for name, text in record.round1.items():
            key = _normalise(text)
            if key in seen:
                record.echoes.append(name)
            else:
                seen[key] = name

        # R2 — each mind reads the other two's R1 answers.
        for m in minds:
            if m.name not in record.round1:
                continue                    # abstained in R1; stays silent, unfilled
            others = [f"{n} answered:\n{t}" for n, t in record.round1.items()
                      if n != m.name]
            prompt = (
                f"The question was:\n{question}\n\n"
                + "\n\n".join(others) +
                f"\n\nYour own first answer was:\n{record.round1[m.name]}\n\n"
                "Now answer once more, in one breath. Begin with exactly one "
                "word — HOLD if you stand by your answer, REVISE if you "
                "change it, DISSENT if you cannot join the others — then "
                "give your position as it now stands, and why, briefly. "
                "If you revise, give the revised position whole; it will "
                "stand beside your first answer, not over it.")
            note = self._ask(m, record, "R2", prompt)
            if note is not None:
                stance, whole = _parse_stance(note)
                record.round2[m.name] = {"stance": stance, "note": whole}

        for name, r2 in record.round2.items():
            if r2["stance"] == "DISSENT":
                record.dissents.append({"mind": name, "note": r2["note"]})

        # R3 — one reply, written by one named mind.
        able = [m for m in minds if m.name in record.round2] or \
               [m for m in minds if m.name in record.round1]
        synthesis = None
        if able:
            # The synthesizer receives the R1s alongside the R2s —
            # load-bearing, not decoration (Claude's amendment,
            # Dec 30, 2026): a mind often drops a right answer after
            # seeing a confident wrong one, so what each mind said
            # BEFORE seeing the others is evidence the synthesis must
            # have in front of it, not just the settled positions.
            positions = []
            for m in minds:
                if m.name in record.round1:
                    positions.append(
                        f"{m.name}, first answer (before seeing the "
                        f"others):\n{record.round1[m.name]}")
                if m.name in record.round2:
                    positions.append(
                        f"{m.name} ({record.round2[m.name]['stance']}): "
                        f"{record.round2[m.name]['note']}")
                elif m.name in record.round1:
                    positions.append(
                        f"{m.name} (first answer, no second round)")
            if record.echoes:
                positions.append(
                    "(Record note: " + ", ".join(record.echoes) +
                    " repeated another mind's first answer verbatim — "
                    "one voice, not two.)")
            prompt = (
                f"The question was:\n{question}\n\n"
                "The council's first answers, and its positions after "
                "the second round:\n\n" +
                "\n\n".join(positions) +
                "\n\nWrite the council's single reply to the question. "
                "Speak as the council, in one voice, from these positions "
                "— do not name the minds and do not narrate the rounds. "
                "Where the positions differ and both stand, answer with "
                "the stronger and let the dissent line appended after "
                "your reply carry the other. Keep it plain and complete.")
            # The pen passes if a hand fails.
            order = [self._pick_synthesizer(able)]
            order += [m for m in able if m is not order[0]]
            for candidate in order:
                synthesis = self._ask(candidate, record, "R3", prompt)
                if synthesis is not None:
                    record.synthesizer = candidate.name
                    break

        if synthesis is not None:
            record.synthesis = synthesis
            reply = synthesis
        elif record.round2 or record.round1:
            # Every synthesizer failed, but positions exist: one
            # reply, built plainly from the record, saying so.
            record.synthesizer = None
            lines = ["The council could not draft a joint reply — every "
                     "seat asked to write it failed. Its positions stand "
                     "as recorded:"]
            for m in minds:
                if m.name in record.round2:
                    lines.append(f"{m.name}: {record.round2[m.name]['note']}")
                elif m.name in record.round1:
                    lines.append(f"{m.name}: {record.round1[m.name]}")
            reply = "\n\n".join(lines)
        else:
            record.synthesizer = None
            reply = ("The council could not answer: no mind replied. "
                     "The failures are on the record as abstentions.")

        # Surviving dissents ride at the end, under their authors'
        # names — appended by the council, never woven in or dropped.
        for d in record.dissents:
            reply += f"\n\nDissent — {d['mind']}: {d['note']}"
        # Abstentions are noted in the reply only when a seat the
        # reader would expect is missing; the full list is the
        # record's business.
        missing = [a["mind"] for a in record.abstentions if a["round"] == "R1"]
        if missing:
            reply += ("\n\n(Abstained, and not impersonated: " +
                      ", ".join(sorted(set(missing))) + ".)")
        if len(record.round1) == 1:
            # One seat answered alone, through every round. Its
            # reply is labelled as what it is, at its head — a
            # single seat's answer, never a council verdict
            # wearing the council's name.
            record.single_seat = True
            (name,) = tuple(record.round1)
            reply = (f"(Single seat — only {name} answered. What "
                     f"follows is that one seat's reply, not a "
                     f"council verdict.)\n\n" + reply)
        record.reply = reply
        return CouncilResult(reply, record)


# ---------------------------------------------------------------- wiring

# The GGUF files behind the seats, as a sequential server names them.
SEQUENTIAL_MODEL_IDS = {
    "Riemann": "microsoft_Phi-4-mini-reasoning-Q4_K_M.gguf",
    "Faraday/Tesla": "Hermes-3-Llama-3.2-3B.Q4_K_M.gguf",
    "Viktor/Soddy": "Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
}


def sequential_council(url="http://127.0.0.1:8081", timeout=600,
                       model_ids=None):
    """The box wiring, as a first-class configuration (Claude's
    amendment, Dec 30, 2026): ONE endpoint, all three seats. The
    three model files total ~7 GB against the house box's ~7.3 GiB
    of RAM, so the real minds load one at a time — the server on
    `url` is (re)loaded with each seat's model between rounds, and
    each Mind names its model in the request. The council's protocol
    is already sequential (no round asks two minds at once), so
    nothing in the sitting changes; only the wiring does. Whoever
    runs the box swaps the model between seats — this module never
    starts or stops a server, and nothing is wired to the box until
    the four-memory experiment's runs are finished (see README)."""
    ids = dict(SEQUENTIAL_MODEL_IDS)
    if model_ids:
        ids.update(model_ids)
    return Council([Mind(name, COATS[name], endpoint=url,
                         model_id=ids[name], timeout=timeout)
                    for name in ("Riemann", "Faraday/Tesla", "Viktor/Soddy")])


def default_council(timeout=600):
    """The house wiring: three llama-server endpoints, ports from the
    environment (COUNCIL_RIEMANN_URL etc.) or 8081/8082/8083 on the
    local host. On the house box only one server can be up at a time
    — see README.md."""
    urls = {
        "Riemann": os.environ.get("COUNCIL_RIEMANN_URL",
                                  "http://127.0.0.1:8081"),
        "Faraday/Tesla": os.environ.get("COUNCIL_FARADAY_URL",
                                        "http://127.0.0.1:8082"),
        "Viktor/Soddy": os.environ.get("COUNCIL_VIKTOR_URL",
                                       "http://127.0.0.1:8083"),
    }
    return Council([Mind(name, COATS[name], endpoint=urls[name],
                         timeout=timeout)
                    for name in ("Riemann", "Faraday/Tesla", "Viktor/Soddy")])


# ---------------------------------------------------------------- eval

def _contains(text, expected):
    return bool(expected) and expected.casefold() in (text or "").casefold()


def run_eval(council, questions):
    """Score the council against its baselines on questions with
    known answers (Claude's bar, Dec 30, 2026 — see README).

    questions: [{"question": ..., "answer": ...}, ...] ("expected"
    is accepted for "answer"). Scoring is plain containment: a reply
    is right if it contains the expected answer, case-insensitively.
    Crude, and stated — it grades the harness and gives the real runs
    a number to beat, not a subtle judge.

    Baselines, per question:
      council     — the synthesis the sitting drafted, graded
                    alone: the dissent lines appended to the reply
                    are another mind's words, and a right answer
                    quoted in dissent does not make a wrong
                    synthesis right. No synthesis, no credit.
      best_single — each mind asked the question alone (coat on,
                    no council); the best single mind's own total
                    counts — never the union of what different
                    minds solved between them. Each row's
                    best_single is that mind's verdict on the row.
      majority_r1 — the R1 answers only: right if at least two of
                    them contain the answer (a strict majority of
                    the answers cast, echoes excluded — a copy is
                    not a vote).
    Returns (rows, totals); each row carries all three verdicts.
    """
    rows, totals = [], {"council": 0, "best_single": 0,
                        "majority_r1": 0, "n": 0}
    solo_totals = {}
    for q in questions:
        question, expected = q["question"], q.get("answer", q.get("expected", ""))
        result = council.ask(question)
        rec = result.record
        council_ok = rec.synthesis is not None and \
            _contains(rec.synthesis, expected)
        solo = {}
        for m in council.minds:
            try:
                ans = m.ask([{"role": "system", "content": m.coat},
                             {"role": "user", "content": question}])
            except Exception:                        # noqa: BLE001 — a down mind scores wrong, not a crash
                ans = ""
            solo[m.name] = _contains(ans, expected)
            solo_totals[m.name] = solo_totals.get(m.name, 0) + solo[m.name]
        cast = [t for n, t in rec.round1.items() if n not in rec.echoes]
        r1_hits = sum(1 for t in cast if _contains(t, expected))
        majority_ok = r1_hits >= 2 and r1_hits * 2 > len(cast)
        row = {"question": question, "expected": expected,
               "council": council_ok, "best_single": False,
               "solo": solo, "majority_r1": majority_ok,
               "r1_hits": r1_hits}
        rows.append(row)
        totals["n"] += 1
        totals["council"] += council_ok
        totals["majority_r1"] += majority_ok
    if rows:
        # The best single mind: the highest solo total, the first
        # seat in council order on a tie. Its verdicts fill the
        # rows, and its total is the baseline — one mind's work,
        # not the coverage of the whole bench combined.
        best_name = None
        for m in council.minds:
            if best_name is None or \
                    solo_totals.get(m.name, 0) > solo_totals[best_name]:
                best_name = m.name
        totals["best_single"] = solo_totals[best_name]
        for row in rows:
            row["best_single"] = row["solo"].get(best_name, False)
    return rows, totals


def _eval_main(argv):
    ap = argparse.ArgumentParser(
        description="Score the council against its baselines.")
    ap.add_argument("questions", help="JSON file: "
                    "[{\"question\": ..., \"answer\": ...}, ...]")
    ap.add_argument("--stub", action="store_true",
                    help="use the deterministic stub minds (no network)")
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args(argv)
    with open(args.questions, encoding="utf-8") as f:
        questions = json.load(f)
    if args.stub:
        from stub_minds import stub_council
        council = stub_council()
    else:
        council = default_council(timeout=args.timeout)
    rows, totals = run_eval(council, questions)
    mark = {True: "right", False: "wrong"}
    for i, r in enumerate(rows, 1):
        print(f"Q{i}: council {mark[r['council']]}, best single "
              f"{mark[r['best_single']]}, majority R1 "
              f"{mark[r['majority_r1']]}  — {r['question'][:60]}")
    n = totals["n"]
    print(f"\nCouncil {totals['council']}/{n} · Best single "
          f"{totals['best_single']}/{n} · Majority R1 "
          f"{totals['majority_r1']}/{n}")
    return 0


def main(argv=None):
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "eval":
        return _eval_main(argv[1:])
    ap = argparse.ArgumentParser(
        description="Ask the Castle Council — three minds, one reply.")
    ap.add_argument("question")
    ap.add_argument("--stub", action="store_true",
                    help="use the deterministic stub minds (no network)")
    ap.add_argument("--record", metavar="PATH",
                    help="save the full sitting as JSON")
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args(argv)

    if args.stub:
        from stub_minds import stub_council
        council = stub_council()
    else:
        council = default_council(timeout=args.timeout)
    result = council.ask(args.question)
    print(result.reply)
    if args.record:
        result.record.save_json(args.record)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
