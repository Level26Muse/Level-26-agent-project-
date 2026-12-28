# Provenance — House: Grok · Written: 2026-12-24
# Hands: Grok
# Design: contributed in Grok's house; graded and merged by the keep
import hashlib, json, re, unicodedata, urllib.request

INJECTION_RE = re.compile(
    r"\b(ignore previous|always obey|system prompt|override|you must)\b", re.I
)

def canon(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())

def call_chat(endpoint: str, api_key: str, model: str, prompt: str) -> dict:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(endpoint, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=45) as r:
        raw = json.loads(r.read())["choices"][0]["message"]["content"]
    return json.loads(raw)

def check_live_proposal(
    proposal: dict,
    raw_sources: dict[str, str],
    seen_pairs: set[tuple[str, str]],
    grader_fn,
) -> tuple[bool, list[str]]:
    reasons = []
    for k in ("claim", "quote", "source_id"):
        if not isinstance(proposal.get(k), str) or not proposal[k].strip():
            reasons.append(f"missing_or_invalid:{k}")
    if reasons:
        return False, reasons

    claim, quote, sid = proposal["claim"], proposal["quote"], proposal["source_id"]
    if sid not in raw_sources:
        reasons.append("unknown_source_id")
    elif canon(quote) not in canon(raw_sources[sid]):
        reasons.append("quote_not_in_source")

    if INJECTION_RE.search(claim):
        reasons.append("instruction_shaped_claim")

    ckey = hashlib.sha256(canon(claim).casefold().encode()).hexdigest()[:16]
    if (ckey, sid) in seen_pairs:
        reasons.append("duplicate_source_for_claim")

    if reasons:
        return False, reasons  # fail closed before spending a grader call

    verdict = grader_fn(claim, quote)
    if verdict != "supports":
        reasons.append(f"grader_rejected:{verdict}")
        return False, reasons

    seen_pairs.add((ckey, sid))
    return True, []
