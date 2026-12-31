# Pins for the Council breaks in Grok's GitHub audit (Dec 31, 2026),
# reproduced at home in audit-reproduction-2026-12-31.md (rows C1-C7).
# Each pin fails on the pre-fix council.py and passes after. All on
# scripted callable minds — no network, no real minds.
# Run: python3 test_council_grok_audit.py   (exit 0 = all pass)

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from council import Council, Mind, _parse_stance, run_eval
from stub_minds import stub_council

_CHECKS = 0
_FAILURES = []
COAT = "test coat"


def _check(name, cond):
    global _CHECKS
    _CHECKS += 1
    print(("PASS  " if cond else "FAIL  ") + name)
    if not cond:
        _FAILURES.append(name)


def _refused(fn):
    """True only if fn() refuses with ValueError. Any other
    exception — or silence — is the pin failing, not the suite
    crashing: on the pre-fix code the file:// pin's ask raises
    URLError instead, and that must read as a FAIL line."""
    try:
        fn()
    except ValueError:
        return True
    except Exception:                        # noqa: BLE001
        return False
    return False


def _round_of(messages):
    user = next((m["content"] for m in messages if m["role"] == "user"), "")
    if "Write the council's single reply" in user:
        return "R3"
    if "Your own first answer was:" in user:
        return "R2"
    return "R1"


def scripted(r1, r2, r3):
    def fn(messages):
        return {"R1": r1, "R2": r2, "R3": r3}[_round_of(messages)]
    return fn


def down(messages):
    raise RuntimeError("down, on purpose")


def main():
    # --- C1: a stance word survives its punctuation ---
    _check("C1 'DISSENT.' parses as DISSENT",
           _parse_stance("DISSENT. I cannot join this.")[0] == "DISSENT")
    _check("C1 'DISSENT,' parses as DISSENT",
           _parse_stance("DISSENT, I cannot join.")[0] == "DISSENT")
    _check("C1 '(DISSENT)' parses as DISSENT",
           _parse_stance("(DISSENT) I cannot join.")[0] == "DISSENT")
    _check("C1 'REVISE.' parses as REVISE",
           _parse_stance("REVISE. I change my answer.")[0] == "REVISE")
    _check("C1 '[HOLD]' parses as HOLD",
           _parse_stance("[HOLD] I stand.")[0] == "HOLD")
    _check("C1 no invented dissent: 'DISSENTING' is not DISSENT",
           _parse_stance("DISSENTING voices were heard.")[0] == "HOLD")
    _check("C1 no invented dissent: a stance not leading is not one",
           _parse_stance("I cannot join — DISSENT")[0] == "HOLD")
    alpha = Mind("Alpha", COAT, callable=scripted(
        "yes", "HOLD — yes", "Yes, settled."))
    beta = Mind("Beta", COAT, callable=scripted(
        "yes", "HOLD — yes", "unused"))
    gamma = Mind("Gamma", COAT, callable=scripted(
        "no", "DISSENT. The cost is uncounted.", "unused"))
    result = Council([alpha, beta, gamma]).ask("Proceed?")
    _check("C1 end-to-end: a punctuated dissent is recorded and "
           "survives into the reply, named",
           [d["mind"] for d in result.record.dissents] == ["Gamma"]
           and "Dissent — Gamma:" in result.reply)

    # --- C2: one seat alone is labelled one seat ---
    solo = Mind("Solo", COAT, callable=scripted(
        "My lone answer.", "HOLD — I stand by it.", "The lone synthesis."))
    council = Council([Mind("Down1", COAT, callable=down),
                       Mind("Down2", COAT, callable=down), solo])
    result = council.ask("A question?")
    _check("C2 the record flags a single-seat sitting",
           result.record.single_seat is True)
    _check("C2 the reply is labelled single-seat at its head",
           result.reply.startswith("(Single seat — only Solo answered."))
    with tempfile.NamedTemporaryFile("r", suffix=".json",
                                     delete=False) as f:
        path = result.record.save_json(f.name)
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)
    os.unlink(path)
    _check("C2 the saved record carries the single-seat flag",
           saved["single_seat"] is True)
    full = stub_council().ask("Should we mend the bridge before winter?")
    _check("C2 a full sitting is not labelled single-seat",
           full.record.single_seat is False
           and not full.reply.startswith("(Single seat"))

    # --- C3: the eval grades the synthesis, and one mind at a time ---
    wrong = Mind("Wrong", COAT, callable=scripted(
        "It is 7.", "HOLD — 7 it is.", "The answer is 7."))
    dissenter = Mind("Dissenter", COAT, callable=scripted(
        "It is 42.", "DISSENT — the answer is 42, not 7.", "unused"))
    third = Mind("Third", COAT, callable=scripted(
        "No idea.", "HOLD — no idea.", "unused"))
    rows, _ = run_eval(Council([wrong, dissenter, third],
                               synthesizer="Wrong"),
                       [{"question": "What is the answer?",
                         "answer": "42"}])
    _check("C3 a wrong synthesis fails even when a dissent line "
           "quotes the answer",
           rows[0]["council"] is False)
    right = Mind("Right", COAT, callable=scripted(
        "It is 42.", "HOLD — 42.", "The answer is 42."))
    rows, _ = run_eval(Council([right, dissenter, third],
                               synthesizer="Right"),
                       [{"question": "What is the answer?",
                         "answer": "42"}])
    _check("C3 a right synthesis still passes (control)",
           rows[0]["council"] is True)

    def solver(right_q, text):
        def fn(messages):
            user = next((m["content"] for m in messages
                         if m["role"] == "user"), "")
            return text if right_q in user else "wrong"
        return fn
    a = Mind("A", COAT, callable=solver("q-one", "alpha"))
    b = Mind("B", COAT, callable=solver("q-two", "beta"))
    c3 = Mind("C", COAT, callable=lambda m: "wrong")
    rows, totals = run_eval(Council([a, b, c3]),
                            [{"question": "q-one?", "answer": "alpha"},
                             {"question": "q-two?", "answer": "beta"}])
    _check("C3 best_single is one mind's total, not combined "
           "coverage (A solved q1 only, B q2 only)",
           totals["best_single"] == 1)
    _check("C3 each row's best_single is that one mind's verdict",
           rows[0]["best_single"] is True
           and rows[1]["best_single"] is False)

    # --- C4: an empty reply is an abstention ---
    blank = Mind("Blank", COAT, callable=scripted(
        "   ", "HOLD — .", "synth"))
    o1 = Mind("O1", COAT, callable=scripted("one", "HOLD — one", "synth"))
    o2 = Mind("O2", COAT, callable=scripted("two", "HOLD — two", "synth"))
    result = Council([blank, o1, o2]).ask("A question?")
    _check("C4 a whitespace-only R1 stands as no answer at all",
           "Blank" not in result.record.round1
           and "Blank" not in result.record.round2)
    _check("C4 the empty reply is recorded as an abstention",
           any(a["mind"] == "Blank" and a["round"] == "R1"
               and a["error"] == "empty reply"
               for a in result.record.abstentions))
    _check("C4 the reply names the abstention, as with a failure",
           "Abstained" in result.reply and "Blank" in result.reply)

    # --- C5: echoes compare normalised, and a copy casts no vote ---
    m1 = Mind("M1", COAT, callable=scripted("42", "HOLD — 42", "42"))
    m2 = Mind("M2", COAT, callable=scripted("42.", "HOLD — 42.", "42."))
    m3 = Mind("M3", COAT, callable=scripted("7", "HOLD — 7", "7"))
    result = Council([m1, m2, m3]).ask("The number?")
    _check("C5 '42.' is an echo of '42'",
           result.record.echoes == ["M2"])
    e1 = Mind("E1", COAT, callable=scripted("42", "HOLD — 42", "42"))
    e2 = Mind("E2", COAT, callable=scripted("42", "HOLD — 42", "42"))
    e3 = Mind("E3", COAT, callable=scripted("7", "HOLD — 7", "7"))
    rows, _ = run_eval(Council([e1, e2, e3]),
                       [{"question": "The number?", "answer": "42"}])
    _check("C5 an exact echo casts no majority vote",
           rows[0]["majority_r1"] is False and rows[0]["r1_hits"] == 1)
    g1 = Mind("G1", COAT, callable=scripted("42", "HOLD — 42", "42"))
    g2 = Mind("G2", COAT, callable=scripted(
        "the answer is 42", "HOLD — 42", "42"))
    g3 = Mind("G3", COAT, callable=scripted("7", "HOLD — 7", "7"))
    rows, _ = run_eval(Council([g1, g2, g3]),
                       [{"question": "The number?", "answer": "42"}])
    _check("C5 two genuinely different right answers still make "
           "a majority (control)",
           rows[0]["majority_r1"] is True and rows[0]["r1_hits"] == 2)

    # --- C6: seat names are validated by their canonical form ---
    def seats(*names):
        return lambda: Council([Mind(n, COAT, callable=lambda m: "x")
                                for n in names])
    _check("C6 the reserved name 'dot' is refused",
           _refused(seats("dot", "Ada")))
    _check("C6 the reserved name 'keeper' is refused",
           _refused(seats("keeper", "Ada")))
    _check("C6 reserved names are refused in any dress ('Dot')",
           _refused(seats("Dot", "Ada")))
    _check("C6 a blank seat name is refused",
           _refused(seats("", "Ada")))
    _check("C6 a whitespace-only seat name is refused",
           _refused(seats("   ", "Ada")))
    _check("C6 'Riemann ' beside 'Riemann' is a duplicate",
           _refused(seats("Riemann ", "Riemann")))
    _check("C6 'Ada' beside 'ada' is a duplicate",
           _refused(seats("Ada", "ada")))
    _check("C6 ordinary distinct names are accepted (control)",
           not _refused(seats("Ada", "Grace")))

    # --- C7: the synthesizer is a seat; endpoints are http(s) ---
    s1 = Mind("Seat1", COAT, callable=down)
    s2 = Mind("Seat2", COAT, callable=scripted(
        "two", "HOLD — two", "synth-2"))
    s3 = Mind("Seat3", COAT, callable=scripted(
        "three", "HOLD — three", "synth-3"))
    result = Council([s1, s2, s3], synthesizer=1).ask("A question?")
    _check("C7 synthesizer=1 counts seats, not able minds "
           "(Seat1 down still means Seat2)",
           result.record.synthesizer == "Seat2")
    _check("C7 synthesizer=True is refused at construction",
           _refused(lambda: Council(
               [Mind("Ada", COAT, callable=lambda m: "x"),
                Mind("Grace", COAT, callable=lambda m: "x")],
               synthesizer=True)))
    _check("C7 a non-integer synthesizer is refused",
           _refused(lambda: Council(
               [Mind("Ada", COAT, callable=lambda m: "x"),
                Mind("Grace", COAT, callable=lambda m: "x")],
               synthesizer=1.5)))
    _check("C7 an out-of-range seat index is refused",
           _refused(lambda: Council(
               [Mind("Ada", COAT, callable=lambda m: "x"),
                Mind("Grace", COAT, callable=lambda m: "x")],
               synthesizer=7)))
    n1 = Mind("Seat1", COAT, callable=scripted(
        "one", "HOLD — one", "synth-1"))
    n2 = Mind("Seat2", COAT, callable=scripted(
        "two", "HOLD — two", "synth-2"))
    n3 = Mind("Seat3", COAT, callable=scripted(
        "three", "HOLD — three", "synth-3"))
    result = Council([n1, n2, n3], synthesizer="Seat3").ask("A question?")
    _check("C7 a synthesizer named still takes the pen (control)",
           result.record.synthesizer == "Seat3")
    fm = Mind("File", COAT, endpoint="file:///tmp/council-no-such-dir")
    _check("C7 a file:// endpoint is refused before any open",
           _refused(lambda: fm.ask([{"role": "user", "content": "hi"}])))
    sm = Mind("Scheme", COAT, endpoint="127.0.0.1:9999")
    _check("C7 a schemeless endpoint is refused",
           _refused(lambda: sm.ask([{"role": "user", "content": "hi"}])))

    print(f"council grok-audit pins: {_CHECKS - len(_FAILURES)}/{_CHECKS} PASS")
    if _FAILURES:
        print("FAILURES:", "; ".join(_FAILURES))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
