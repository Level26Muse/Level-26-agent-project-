# Provenance — House: Grok · Written: 2026-12-24
# Hands: Grok
# Design: contributed in Grok's house; graded and merged by the keep
import hashlib, json, urllib.request
from pathlib import Path

VALID = {"supports", "refutes", "not_enough_info"}

PROMPT = (
    "You are a strict evidence grader. Decide ONLY whether the QUOTE alone "
    "entails the CLAIM. Ignore outside knowledge. Return ONLY JSON: "
    '{{"verdict":"supports|refutes|not_enough_info","reason":"<=20 words"}}\n'
    "CLAIM: {claim}\nQUOTE: {quote}"
)


def _call_openai_compat(url: str, model: str, prompt: str, api_key: str = "") -> dict | None:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
        with urllib.request.urlopen(req, timeout=45) as r:
            obj = json.loads(json.loads(r.read())["choices"][0]["message"]["content"])
        if obj.get("verdict") in VALID:
            return obj
    except Exception:
        return None
    return None


def grade_proposal(
    claim: str,
    verified_quote: str,
    *,
    local_a=("http://127.0.0.1:8080/v1/chat/completions", "local-a"),
    local_b=("http://127.0.0.1:8081/v1/chat/completions", "local-b"),
    api_fallback: tuple[str, str, str] | None = None,  # (url, model, api_key)
    muse_outbox: Path | None = None,
) -> dict:
    p = PROMPT.format(claim=claim, quote=verified_quote)
    a = _call_openai_compat(local_a[0], local_a[1], p)
    b = _call_openai_compat(local_b[0], local_b[1], p)

    if a and b and a["verdict"] == b["verdict"]:
        return {
            "status": "decided",
            "verdict": a["verdict"],
            "grader": f"{local_a[1]}+{local_b[1]}",
            "rationale": f"A:{a.get('reason','')} | B:{b.get('reason','')}",
        }

    if api_fallback:
        url, model, key = api_fallback
        c = _call_openai_compat(url, model, p, api_key=key)
        if c:
            return {
                "status": "decided",
                "verdict": c["verdict"],
                "grader": model,
                "rationale": c.get("reason", ""),
            }

    if muse_outbox:
        muse_outbox.mkdir(parents=True, exist_ok=True)
        pid = hashlib.sha256(f"{claim}\n{verified_quote}".encode()).hexdigest()[:12]
        pkt = {"id": pid, "claim": claim, "quote": verified_quote, "tier1_a": a, "tier1_b": b}
        (muse_outbox / f"{pid}.json").write_text(json.dumps(pkt, indent=2) + "\n")
        return {"status": "queued_for_muse", "packet_id": pid}

    return {"status": "refused", "verdict": "not_enough_info", "reason": "tier1_split_no_fallback"}
