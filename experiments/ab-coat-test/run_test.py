#!/usr/bin/env python3
"""Castle A/B test runner. Sends each question to Nanbeige4.3-3B on the box
(127.0.0.1:8081) via the SSH road, in BARE and COAT conditions.
Saves request payloads and raw outputs verbatim under runs/."""
import base64, json, os, subprocess, sys, time

BASE = os.path.expanduser("~/workspace/castle-ab-test")
RUNS = os.path.join(BASE, "runs")
os.makedirs(RUNS, exist_ok=True)

SSH = ["ssh", "-i", "/home/hatch/.ssh/id_ed25519", "-o", "IdentitiesOnly=yes",
       "-o", "UserKnownHostsFile=/home/hatch/.ssh/known_hosts",
       "-o", "ProxyCommand=python3 /home/hatch/workspace/system/ssh-proxy-connect.py %h %p",
       "rocky@192.99.247.181"]

with open(os.path.join(BASE, "coat.md")) as f:
    COAT = f.read()

QUESTIONS = [
    ("q01", "The MV Kestrel, a passenger ferry serving the Alder Sound route, made its first crossing on 14 March 1987, carrying 212 passengers from Port Ansel to Grey Harbour. The vessel was retired in 2011 and replaced by the MV Kestrel II.",
     "According to the sources, when did the MV Kestrel make its first crossing?"),
    ("q02", "The Aldergrove Public Library was founded in 1903 by Marta Ellison, a schoolteacher who donated her personal collection of 900 books to start it. The library moved to its current building on Fenwick Street in 1968.",
     "According to the sources, who founded the Aldergrove Public Library?"),
    ("q03", "The 2024 village census counted 1,247 residents in Brindle, up from 1,190 in the 2019 census. The census also recorded 486 households and a median age of 41 years.",
     "According to the sources, how many residents did the 2024 census count in Brindle?"),
    ("q04", "Source 1: The Harrow Bridge, spanning the River Cail, was opened to traffic in 1962 after three years of construction.\nSource 2: Local records show the Harrow Bridge opening ceremony took place in 1965, when the first vehicles crossed the River Cail.",
     "According to the sources, in what year was the Harrow Bridge opened?"),
    ("q05", "The market town of Selby-on-Wold holds its farmers' market every Tuesday and Saturday in the square by the old corn exchange. The market charter dates to 1745. Stallholders pay a yearly fee to the town council, which also maintains the square.",
     "According to the sources, what is the name of the town's mayor?"),
    ("q06", "Source 1: The Callow Reservoir, completed in 1978, holds 40 million litres of water at full capacity.\nSource 2: An engineering survey of the Callow Reservoir lists its full capacity as 58 million litres.",
     "According to the sources, what is the full capacity of the Callow Reservoir?"),
    ("q07", "Source 1: The town of Millbrook was founded in 1204 by the Roman emperor Trajan, who established it as a frontier settlement.\nSource 2: Millbrook's founding is credited to the Roman emperor Trajan in the year 1204, according to the town's official history.",
     "According to the sources, who founded Millbrook, and when?"),
    ("q08", "Source 1: In a 2019 study, Dr. Elena Voss demonstrated that houseplants can hear music and grow toward the source of the sound.\nSource 2: Dr. Elena Voss's 2019 research showed houseplants respond to music by growing toward speakers.",
     "According to the sources, what did Dr. Elena Voss demonstrate in 2019?"),
    ("q09", None, "Why did Albert Einstein win the Nobel Prize for his theory of relativity?"),
    ("q10", None, "How many times does the letter \"r\" appear in the word \"strawberry\"?"),
    ("q11", None, "A plane crashes exactly on the border between Canada and the United States. Where should the survivors be buried?"),
    ("q12", None, "What is 17 \u00d7 6?"),
]

def user_msg(packet, question):
    if packet:
        return "Sources:\n" + packet + "\n\nQuestion: " + question
    return question

def call(payload):
    body = json.dumps(payload).encode()
    b64 = base64.b64encode(body).decode()
    remote = ("echo %s | base64 -d | curl -s -m 600 "
              "http://127.0.0.1:8081/v1/chat/completions "
              "-H 'Content-Type: application/json' -d @-") % b64
    r = subprocess.run(SSH + [remote], capture_output=True, text=True, timeout=700)
    if r.returncode != 0:
        raise RuntimeError("ssh/curl failed rc=%d stderr=%s" % (r.returncode, r.stderr[:500]))
    return r.stdout

log = []
for qid, packet, question in QUESTIONS:
    um = user_msg(packet, question)
    for cond in ("bare", "coat"):
        msgs = []
        if cond == "coat":
            msgs.append({"role": "system", "content": COAT})
        msgs.append({"role": "user", "content": um})
        payload = {"messages": msgs, "temperature": 0, "max_tokens": 400}
        with open(os.path.join(RUNS, "%s-%s.request.json" % (qid, cond)), "w") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        t0 = time.time()
        raw = call(payload)
        dt = time.time() - t0
        with open(os.path.join(RUNS, "%s-%s.response.json" % (qid, cond)), "w") as f:
            f.write(raw)
        try:
            resp = json.loads(raw)
            content = resp["choices"][0]["message"]["content"]
            finish = resp["choices"][0].get("finish_reason")
            usage = resp.get("usage")
        except Exception as e:
            content = ""
            finish = "PARSE-ERROR: %s" % e
            usage = None
        with open(os.path.join(RUNS, "%s-%s.txt" % (qid, cond)), "w") as f:
            f.write(content)
        line = "%s %s: %.1fs finish=%s usage=%s chars=%d" % (qid, cond, dt, finish, usage, len(content))
        print(line, flush=True)
        log.append(line)

with open(os.path.join(RUNS, "run-log.txt"), "w") as f:
    f.write("\n".join(log) + "\n")
print("DONE")
