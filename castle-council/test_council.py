# Tests for the Castle Council — all on the stub minds, no network.
# Run: python3 test_council.py   (exit 0 = all pass)

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from council import COATS, Council, Mind, run_eval, sequential_council
from stub_minds import broken_mind, stub_council, stub_minds

_CHECKS = 0
_FAILURES = []


def _check(name, cond):
    global _CHECKS
    _CHECKS += 1
    print(("PASS  " if cond else "FAIL  ") + name)
    if not cond:
        _FAILURES.append(name)


def main():
    # --- the loop completes and returns exactly one reply ---
    council = stub_council()
    result = council.ask("Should we mend the bridge before winter?")
    _check("loop completes, one reply (a single string)",
           isinstance(result.reply, str) and len(result.reply) > 0
           and result.record.reply == result.reply)
    _check("synthesis was written by a named mind",
           result.record.synthesizer in
           ("Riemann", "Faraday/Tesla", "Viktor/Soddy"))

    # --- all three R1s are recorded, attributed ---
    _check("all three R1 answers recorded",
           set(result.record.round1) ==
           {"Riemann", "Faraday/Tesla", "Viktor/Soddy"})
    _check("all three R2 positions recorded",
           set(result.record.round2) ==
           {"Riemann", "Faraday/Tesla", "Viktor/Soddy"})
    _check("Faraday/Tesla revised, and the revision stands beside "
           "the R1 (R1 unchanged on the record)",
           result.record.round2["Faraday/Tesla"]["stance"] == "REVISE"
           and "Buildable." in result.record.round1["Faraday/Tesla"])

    # --- the record saves and reloads whole ---
    with tempfile.NamedTemporaryFile("r", suffix=".json",
                                     delete=False) as f:
        path = result.record.save_json(f.name)
    with open(path, encoding="utf-8") as f:
        saved = json.load(f)
    _check("record saves as JSON with every round in it",
           saved["round1"] == result.record.round1
           and saved["reply"] == result.record.reply)
    os.unlink(path)

    # --- a dissent survives into the final reply, named ---
    council = stub_council()
    result = council.ask("The cost is settled — everyone agrees, "
                         "so should we proceed?")
    _check("dissent survives as a named line in the final reply",
           "Dissent — Viktor/Soddy:" in result.reply
           and result.record.dissents
           and result.record.dissents[0]["mind"] == "Viktor/Soddy")

    # --- a mind that raises becomes an abstention; council answers ---
    stubs = stub_minds()
    minds = [broken_mind("Riemann"),
             Mind(stubs[1].name, stubs[1].coat, callable=stubs[1]),
             Mind(stubs[2].name, stubs[2].coat, callable=stubs[2])]
    council = Council(minds)
    result = council.ask("Should we mend the bridge before winter?")
    _check("a raising mind becomes an abstention, not a crash",
           any(a["mind"] == "Riemann" and a["round"] == "R1"
               for a in result.record.abstentions))
    _check("the council still answers, and names the abstention",
           len(result.reply) > 0 and "Riemann" in result.reply
           and "Abstained" in result.reply)
    _check("the abstained mind is never impersonated "
           "(no R1 stands in its name)",
           "Riemann" not in result.record.round1)

    # --- coats are sent as system messages ---
    stubs = stub_minds()
    council = Council([Mind(s.name, s.coat, callable=s) for s in stubs])
    council.ask("Should we mend the bridge before winter?")
    ok = True
    for s in stubs:
        for messages in s.received:
            if not messages or messages[0].get("role") != "system" \
                    or messages[0].get("content") != COATS[s.name]:
                ok = False
    _check("every ask carried the mind's coat as the system message",
           ok and all(len(s.received) >= 2 for s in stubs))

    # --- the synthesizer sees the R1s, not only the R2s ---
    stubs = stub_minds()
    council = Council([Mind(s.name, s.coat, callable=s) for s in stubs],
                      synthesizer="Riemann")
    council.ask("Should we mend the bridge before winter?")
    r3_prompts = [m["content"] for s in stubs if s.name == "Riemann"
                  for msgs in s.received for m in msgs
                  if m["role"] == "user"
                  and "Write the council's single reply" in m["content"]]
    _check("synthesis prompt carries the first answers alongside "
           "the second-round positions",
           bool(r3_prompts)
           and "before seeing the others" in r3_prompts[0]
           and "Buildable." in r3_prompts[0])

    # --- the sequential (one-server) wiring is a real configuration ---
    seq = sequential_council("http://127.0.0.1:9999")
    _check("sequential council: three seats, one endpoint, "
           "each naming its own model",
           len(seq.minds) == 3
           and all(m.endpoint == "http://127.0.0.1:9999"
                   for m in seq.minds)
           and len({m.model_id for m in seq.minds}) == 3
           and all(m.model_id.endswith(".gguf") for m in seq.minds))

    # --- the eval harness runs on stubs and scores all three lines ---
    questions = [{"question": "Should we mend the bridge before "
                              "winter, step by step?",
                  "answer": "step"}]
    rows, totals = run_eval(stub_council(), questions)
    _check("eval scores council, best single, and majority R1",
           totals["n"] == 1
           and rows[0]["council"] is True
           and rows[0]["best_single"] is True
           and rows[0]["majority_r1"] is True)

    print(f"council tests: {_CHECKS - len(_FAILURES)}/{_CHECKS} PASS")
    if _FAILURES:
        print("FAILURES:", "; ".join(_FAILURES))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
