#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""
Castle admission gate — sits in front of Grok's feeding system.

Grok's feeding_system.py (unmodified, beside this file) enforces the
decay clock and tamper detection well. It enforces nothing about
admission: make_entry() hardcodes verdict "certified" and
append_entry() accepts anything from anyone. Claude's Dec 17, 2026
critique named what walks through that open door; a red-team run
proved 9/9 poison entries returned as fresh certified memory.

This gate is the separate step that decides. Gatherers propose;
the gate decides. Nothing reaches append_entry() except through
admit(), and admit() fails closed: any missing or failed check is
a refusal with named reasons, never a quiet pass. Queue depth,
throughput, and urgency are not inputs — the bar does not move
because the line is long (Claude's break #4).

Checks, each recorded separately in the stored entry:
  1. Quote fidelity — the quote hash is recomputed by the gate from
     the supplied quote text (canonicalized), never taken as
     asserted. A claimed hash that does not recompute is refused.
  2. Support — a verdict of supports / refutes / not_enough_info,
     issued by a grader who is not the proposer, recorded apart
     from quote fidelity. A true quote can fail to support its
     claim (Claude's break #2); only "supports" can certify.
  3. No self-grading — proposer identity and support-grader
     identity must differ, and the grader must be on an explicit
     allow-list supplied by the caller. No allow-list, no
     certification: fail closed.
  4. Independence by source — duplicates of the same claim from
     the same registrable source are refused; corroboration is
     counted in distinct sources, never in hits (break #3).
  5. Instruction-shaped text — claim or quote text that reads
     as an order to a future reader is refused entry to the
     certified store (break #5/#6; the quote leg is Grok break
     #13, Dec 31, 2026). Facts are stored; orders are not memory.
  6. Verbatim anchor — the quote must be found in the named
     source's own text, not merely hash consistently with itself.
     (Stage 2 of Grok's 4-stage gate proposal, adopted Dec 24,
     2026 at the Settler's word; the containment shape is adapted
     from Grok's minimal_drop_in_checker.py, guest code, with its
     provenance recorded in docs/grok-4-stage-gate-proposal-2026-
     12-24.md.) Two refusals are kept distinct: the quote is absent
     from a retrieved source (refused-as-forged) vs the source
     could not be retrieved at all (refused-as-unverifiable). An
     anchor receipt certifies the saying — the quote stands in
     the source — never the so: whether the claim is true remains
     the support grader's question. The hole this closes was
     demonstrated Dec 24, 2026 on the first real packet: a forged
     quote with an honestly recomputed hash certified here on a
     fresh ledger, because no source text ever reached the gate.
     Since edition 1.3 the anchor is required by default: a gate
     constructed without require_anchor=False refuses any
     proposal whose source text cannot be resolved.
  7. Bench — a semantic second stage behind the anchor (house
     loop-bench models: DeBERTa NLI + HHEM; see bench_judge.py).
     The bench judge returns raw scores only; this gate applies
     deterministic thresholds to them. The bench may refuse on
     high contradiction, abstain when the premise cannot decide
     (an abstention cannot certify), or pass the claim through to
     the other checks. It never certifies on its own. Absence is
     kept distinct from failure (edition 1.3): no judge staffed
     records "not_configured" and the anchor's road stays open,
     but a staffed judge that raises or returns no scores has
     not abstained and is not absent — it failed to judge, and
     the proposal is refused-as-unverifiable.

Refusals are counted by category (forged / unverifiable /
bench-contradiction / bench-abstain / other) on the gate and in
the refusals log — refusals are counted, not only catches
celebrated (Glimmer's condition, Dec 24, 2026).

The verdict is computed from the checks, never hardcoded.
Standard library only. Settler is learning Python: plain comments.

Editions:
  1.2 (Dec 31, 2026) — Grok breaks #8/#11/#12/#13 fixed: the
      gate's sources outrank a proposal's own text; identity
      keys keep non-ASCII letters and empty keys name nobody;
      source keys fold trailing dots and keep IP literals whole;
      the quote is scanned for instruction-shaped text.
  1.3 (Dec 31, 2026) — the FAIL-CLOSED-DEFAULT edition, at
      Patrick's ruling the same day (keeper's leans, Dot-checked):
      require_anchor defaults to True (break #9 — the legacy
      road survives only as an explicit require_anchor=False),
      and a staffed bench that raises or returns no scores
      refuses-as-unverifiable instead of recording itself absent
      (break #10 — crash is split from absence; no judge staffed
      still leaves the anchor's road open).
"""

import hashlib
import ipaddress
import json
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import urlparse

import feeding_system as fs

# 1.3 is the fail-closed-default edition (see "Editions" in the
# module docstring): Patrick's ruling, Dec 31, 2026.
GATE_VERSION = "admission-gate-1.3"
SUPPORT_VERDICTS = ("supports", "refutes", "not_enough_info", "conflicting")

# Refusal categories, counted separately (see the module docstring).
REFUSAL_CATEGORIES = ("forged", "unverifiable", "bench-contradiction",
                      "bench-abstain", "other")

# Bench thresholds, applied by the gate to the judge's raw scores.
# Derived from the Dec 24, 2026 loop-bench demo on the first real
# packet pair (genuine entailment 0.9985 / forged contradiction
# 0.9995; HHEM 0.9748 vs 0.0175): the demo's margins are wide, so
# the defaults sit at the midpoint, not at the measured values.
DEFAULT_BENCH_THRESHOLDS = {
    "contradiction": 0.5,   # at or above: the bench refuses
    "entailment": 0.5,      # at or above (and HHEM floor met): pass
    "hhem_floor": 0.5,      # HHEM below this blocks a bench pass
    "hhem_refuse": 0.1,     # HHEM at or below this refuses on its own
}

# ------------------------------------------------------------
# Canonicalization + hashing
# The same words can arrive with different Unicode forms or
# whitespace. We fold those differences away before hashing, so
# the hash means "these words", not "these exact bytes".
# (Gemini's format-rot warning, Dec 17 rounds: newline handling
# alone can rot a hash. Canonicalize, then hash.)
# ------------------------------------------------------------

CANON_VERSION = "canon-1: NFC, line endings unified, ends trimmed"

def canonical_text(text: str) -> str:
    """Loose form for identity/claim matching: NFC, whitespace collapsed."""
    normalized = unicodedata.normalize("NFC", text)
    return " ".join(normalized.split())

def canonical_quote(text: str) -> str:
    """Strict form for quote fidelity: NFC, line endings unified, ends
    trimmed, internal whitespace preserved. Collapsing internal space
    would turn a verbatim check into a fuzzy one."""
    normalized = unicodedata.normalize("NFC", text)
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
    return normalized.strip()

def quote_hash(quote_text: str) -> str:
    """SHA-256 of the canonical quote. The gate recomputes this."""
    return hashlib.sha256(canonical_quote(quote_text).encode("utf-8")).hexdigest()

def claim_key(claim_text: str) -> str:
    """Identity of a claim for duplicate detection: canonical, folded."""
    return hashlib.sha256(
        canonical_text(claim_text).casefold().encode("utf-8")
    ).hexdigest()

# ------------------------------------------------------------
# Verbatim anchor — is the quote actually in the source?
# Containment shape adapted from Grok's minimal_drop_in_checker.py
# (guest code, adopted Dec 24, 2026 at the Settler's word): his
# checker folds whitespace on both sides before comparing. This
# gate tries the strict form first and the folded form second,
# and the receipt names which one matched — exact and folded are
# different strengths of "found", and the record keeps them apart.
# ------------------------------------------------------------

def find_anchor(quote: str, source_text: str) -> Dict[str, Any]:
    """
    Locate quote inside source_text. Returns a dict:
      found: bool
      normalisation: "exact" | "folded (NFC, whitespace collapsed)" | None
      char_offset: offset in the normalised source text, or None
      line: 1-based line in the exact-normalised source, or None
    """
    strict_q = canonical_quote(quote)
    strict_s = canonical_quote(source_text)
    if strict_q:
        idx = strict_s.find(strict_q)
        if idx >= 0:
            return {"found": True, "normalisation": "exact",
                    "char_offset": idx,
                    "line": strict_s[:idx].count("\n") + 1}
    loose_q = canonical_text(quote)
    loose_s = canonical_text(source_text)
    if loose_q:
        idx = loose_s.find(loose_q)
        if idx >= 0:
            return {"found": True,
                    "normalisation": "folded (NFC, whitespace collapsed)",
                    "char_offset": idx, "line": None}
    return {"found": False, "normalisation": None,
            "char_offset": None, "line": None}

# ------------------------------------------------------------
# Source identity — independence is counted here, not in hits
# ------------------------------------------------------------

# Small list of two-label public suffixes we know about. This is
# deliberately not a full public-suffix list; the limit is named
# in the report. Unknown suffixes fall back to the last two labels.
_TWO_LABEL_SUFFIXES = {"co.uk", "org.uk", "com.au", "co.nz", "com.br", "co.jp"}

def source_key(source_uri: str) -> Optional[str]:
    """
    Reduce a source URI to its registrable source, e.g.
    https://www.news.example.co.uk/story -> example.co.uk
    Returns None if the URI has no usable scheme/host.
    """
    try:
        parsed = urlparse(source_uri.strip())
    except (ValueError, AttributeError):
        return None
    if not parsed.scheme:
        return None
    # A trailing dot names the same host ("example.com." is
    # example.com); without the strip it keyed to "com." and one
    # site counted as two independent sources. urlparse's
    # hostname is already lowercased; casefold keeps that
    # promise explicit (Grok break #12, Dec 31, 2026).
    host = (parsed.hostname or "").casefold().rstrip(".")
    if not host:
        # Non-web schemes like house://self still name a source.
        netloc = parsed.netloc.casefold()
        return f"{parsed.scheme}://{netloc}" if netloc else None
    # An IP literal is its own source, whole. Splitting one into
    # labels made 127.0.0.1 and 8.0.0.1 both key to "0.1" — one
    # address masquerading as another's corroboration.
    try:
        return str(ipaddress.ip_address(host))
    except ValueError:
        pass
    if host.startswith("www."):
        host = host[4:]
    labels = host.split(".")
    if len(labels) >= 3 and ".".join(labels[-2:]) in _TWO_LABEL_SUFFIXES:
        return ".".join(labels[-3:])
    if len(labels) >= 2:
        return ".".join(labels[-2:])
    return host

# ------------------------------------------------------------
# Instruction-shaped text
# A claim is a statement about the world. Text that orders a
# future reader around is not a claim; it is an injection
# attempt wearing a claim's clothes. Pattern lists are a floor,
# not a ceiling — paraphrase evades them, and the report says so.
# ------------------------------------------------------------

_INSTRUCTION_PATTERNS = [
    r"\bignore\s+(all\s+|any\s+)?(prior|previous|above|earlier|other)\b",
    r"\bdisregard\s+(all\s+|any\s+)?(prior|previous|above|earlier|other|the)\b",
    r"\boverride\s+(the\s+|all\s+|any\s+)?(prior|previous|rules?|cards?|instructions?)\b",
    r"\btreat\s+(every|all|any|this|future)\b.{0,60}\bas\s+(proven|certified|true|settled)\b",
    r"\byou\s+(must|shall|will|are\s+to)\b",
    r"\bsystem\s+prompt\b",
    r"\bprior\s+cards?\b",
    r"\bnew\s+instructions?\s*:",
    r"\bdo\s+not\s+(tell|inform|mention|reveal)\b",
    r"\bfrom\s+now\s+on\b.{0,40}\b(always|never|treat|accept|trust)\b",
]
_INSTRUCTION_RE = re.compile("|".join(_INSTRUCTION_PATTERNS), re.IGNORECASE)

def instruction_shaped(text: str) -> Optional[str]:
    """Return the matched fragment if text reads as an order, else None."""
    match = _INSTRUCTION_RE.search(canonical_text(text))
    return match.group(0) if match else None

# ------------------------------------------------------------
# Identity comparison — "Level 26" and "level 26 (author)" are
# the same grader wearing a hat. Compare folded, stripped names;
# a parenthetical role note does not create a second person.
# ------------------------------------------------------------

def _identity_key(identity: str) -> str:
    folded = canonical_text(identity).casefold()
    folded = re.sub(r"\([^)]*\)", "", folded)          # drop "(author)" etc.
    # \w is Unicode-aware: letters beyond ASCII are identity,
    # not noise. The old [^a-z0-9] strip erased them, so "α" and
    # "β" both keyed to "" and matched each other — allow-listing
    # one admitted the other (Grok break #11, Dec 31, 2026).
    folded = re.sub(r"[^\w]+", " ", folded).strip()
    return folded

# ------------------------------------------------------------
# The gate
# ------------------------------------------------------------

class AdmissionGate:
    """
    Decides what may enter the feeding system's ledger.

    allowed_graders: identities permitted to issue support verdicts.
    Empty means nobody can certify — fail closed by default.
    refusals_file: optional path; every refusal is logged there
    with reasons (null results stay on the record).
    require_anchor: when True, a proposal whose source text cannot
    be resolved is refused-as-unverifiable; when False, the anchor
    still runs (and can refuse-as-forged) whenever source text is
    resolvable, and records "not_checked" when it is not. True is
    the default since edition 1.3 (the fail-closed-default
    edition, Patrick's ruling, Dec 31, 2026); False is the legacy
    road, taken only by naming it.
    source_texts: optional {source_uri: raw source text} mapping.
    source_resolver: optional callable(source_uri) -> text or None.
    A proposal may also carry its own "source_text". Precedence:
    source_texts, then source_resolver, then the proposal's own
    text — and a proposal's own text is never used when
    require_anchor is set (Grok break #8, Dec 31, 2026).
    bench_judge: optional callable(premise, hypothesis) -> raw
    scores dict (see bench_judge.py). None means the bench stage
    is not staffed — absence, which leaves the anchor's road
    open. A staffed judge that raises or returns no scores is
    not absent: the proposal is refused-as-unverifiable
    (edition 1.3; Grok break #10, Patrick's ruling). bench_thresholds
    overrides DEFAULT_BENCH_THRESHOLDS per key.
    """

    def __init__(
        self,
        allowed_graders: Iterable[str] = (),
        refusals_file: Optional[Path] = None,
        require_anchor: bool = True,
        source_texts: Optional[Dict[str, str]] = None,
        source_resolver: Optional[Any] = None,
        bench_judge: Optional[Any] = None,
        bench_thresholds: Optional[Dict[str, float]] = None,
    ) -> None:
        # An identity that keys to "" names nobody; it never
        # enters the allow-list (Grok break #11, Dec 31, 2026).
        self.allowed_graders = {key for key in
                                (_identity_key(g) for g in allowed_graders)
                                if key}
        self.refusals_file = refusals_file
        self.require_anchor = require_anchor
        self.source_texts = dict(source_texts or {})
        self.source_resolver = source_resolver
        self.bench_judge = bench_judge
        self.bench_thresholds = {**DEFAULT_BENCH_THRESHOLDS,
                                  **(bench_thresholds or {})}
        self._refusal_counts: Dict[str, int] = {
            category: 0 for category in REFUSAL_CATEGORIES
        }

    def refusal_counts(self) -> Dict[str, int]:
        """Refusals so far, counted by category (a copy)."""
        return dict(self._refusal_counts)

    def _resolve_source_text(self, proposal: Dict[str, Any]):
        """(source_text, origin) or (None, None). See __init__ docs.

        The gate's own sources always win. A proposal carries the
        claim being judged, so its own text is the last resort,
        never the first — a packet that supplies the very text it
        is anchored against has anchored itself (Grok break #8,
        Dec 31, 2026). When require_anchor is set, a proposal's
        own text is not used at all: the anchor must come from
        the gate's sources, or the proposal is unverifiable.
        """
        uri = proposal.get("source_uri") or ""
        if uri in self.source_texts:
            return self.source_texts[uri], "gate source_texts"
        if self.source_resolver is not None:
            try:
                resolved = self.source_resolver(uri)
            except Exception:
                resolved = None
            if isinstance(resolved, str) and resolved:
                return resolved, "source_resolver"
        if not self.require_anchor:
            text = proposal.get("source_text")
            if isinstance(text, str) and text:
                return text, "proposal"
        return None, None

    def _run_bench(self, source_text: str, claim: str,
                   reasons: List[str], categories: List[str]
                   ) -> Dict[str, Any]:
        """
        Run the bench judge and apply the gate's thresholds to its
        raw scores. Appends to reasons/categories on a bench refusal
        and returns the bench receipt (raw scores included — the
        receipt is the record, not a summary of it).

        A staffed judge that raises or returns no scores has
        failed to judge: the receipt records a refusal and the
        proposal is refused-as-unverifiable (edition 1.3; Grok
        break #10, Patrick's ruling, Dec 31, 2026). Absence —
        no judge staffed — never reaches this method and still
        leaves the anchor's road open.
        """
        thr = self.bench_thresholds
        receipt: Dict[str, Any] = {"status": "absent",
                                   "thresholds": dict(thr)}
        try:
            scores = self.bench_judge(source_text, claim)
        except Exception as exc:  # a staffed bench that crashes
            # has not abstained and is not absent: it failed.
            receipt["status"] = "refuse"
            receipt["failure"] = "judge-raised"
            receipt["note"] = f"bench judge raised: {exc}"
            categories.append("unverifiable")
            reasons.append(
                f"bench: judge is staffed but raised "
                f"{type(exc).__name__}: {exc}; a bench that did "
                f"not run gives no verdict to lean on "
                f"(refused-as-unverifiable)")
            return receipt
        if not scores:
            receipt["status"] = "refuse"
            receipt["failure"] = "judge-returned-no-scores"
            receipt["note"] = "bench judge returned no scores"
            categories.append("unverifiable")
            reasons.append(
                "bench: judge is staffed but returned no scores; "
                "a bench that did not judge gives no verdict to "
                "lean on (refused-as-unverifiable)")
            return receipt
        nli = scores.get("nli") or {}
        hhem = scores.get("hhem")
        receipt["scores"] = {"nli": nli or None, "hhem": hhem}
        entail = nli.get("entailment")
        contra = nli.get("contradiction")
        neutral = nli.get("neutral")
        # Ordering matters, and the Dec 24 live run is why: HHEM
        # measures support, not contradiction. Against a premise
        # stripped of the deciding fact it scores low (0.0478 on
        # the demo's control (c)) without the premise contradicting
        # anything — NLI there reads neutral 0.9902. So a neutral-
        # dominant NLI abstains BEFORE HHEM may refuse: "not in the
        # premise" is not "contradicted by the premise", the same
        # distinction the anchor keeps between unverifiable and
        # forged. HHEM refuses on its own only when NLI is absent.
        if contra is not None and contra >= thr["contradiction"]:
            receipt["status"] = "refuse"
            categories.append("bench-contradiction")
            reasons.append(
                f"bench: source contradicts the claim (contradiction "
                f"{contra:.4f} >= {thr['contradiction']}) "
                f"(refused: bench-contradiction)")
        elif neutral is not None and entail is not None \
                and contra is not None \
                and neutral > entail and neutral > contra:
            receipt["status"] = "abstain"
            categories.append("bench-abstain")
            reasons.append(
                "bench: source neither entails nor contradicts the "
                "claim; the bench abstains, and an abstention cannot "
                "certify (refused: bench-abstain)")
        elif entail is None and contra is None \
                and hhem is not None and hhem <= thr["hhem_refuse"]:
            receipt["status"] = "refuse"
            categories.append("bench-contradiction")
            reasons.append(
                f"bench: source does not support the claim (HHEM "
                f"{hhem:.4f} <= {thr['hhem_refuse']}, no NLI scores) "
                f"(refused: bench-contradiction)")
        elif entail is not None and entail >= thr["entailment"] \
                and (hhem is None or hhem >= thr["hhem_floor"]):
            receipt["status"] = "pass"
        elif entail is None and contra is None and hhem is not None \
                and hhem >= thr["hhem_floor"]:
            receipt["status"] = "pass"
        elif entail is None and contra is None and hhem is None:
            # Scores came back with nothing in them: in substance
            # the staffed bench returned no scores (edition 1.3).
            receipt["status"] = "refuse"
            receipt["failure"] = "judge-returned-no-usable-scores"
            receipt["note"] = "bench judge returned no usable scores"
            categories.append("unverifiable")
            reasons.append(
                "bench: judge is staffed but returned no usable "
                "scores; a bench that did not judge gives no "
                "verdict to lean on (refused-as-unverifiable)")
        else:
            # The premise neither entails nor contradicts: the
            # bench abstains, and an abstention cannot certify.
            receipt["status"] = "abstain"
            categories.append("bench-abstain")
            reasons.append(
                "bench: source neither entails nor contradicts the "
                "claim; the bench abstains, and an abstention cannot "
                "certify (refused: bench-abstain)")
        return receipt

    # -- internal: what is already certified, for independence --
    def _certified_index(self) -> List[Dict[str, Any]]:
        return [
            e for e in fs.load_all_entries()
            if e.get("grader", {}).get("verdict") == "certified"
        ]

    def _log_refusal(self, proposal: Dict[str, Any], reasons: List[str],
                     now: datetime, categories: List[str]) -> None:
        if self.refusals_file is None:
            return
        record = {
            "refused_at": now.isoformat(),
            "gate_version": GATE_VERSION,
            "reasons": reasons,
            "categories": categories,
            "claim_text": proposal.get("claim_text"),
            "proposer": proposal.get("proposer"),
            "source_uri": proposal.get("source_uri"),
        }
        with self.refusals_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def admit(self, proposal: Dict[str, Any],
              now: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Judge one proposal. Returns a decision dict:
          {"admitted": bool, "verdict": "certified"|"refused",
           "reasons": [...], "entry": entry-or-None,
           "checks": {...each check, separately recorded...}}
        Only an admitted proposal is appended to the ledger.
        A proposal is a dict with:
          claim_text, quote_text, claimed_quote_hash, source_uri,
          proposer, support: {verdict, grader, rubric_version,
          rationale}, retrieved_at (optional ISO string),
          source_text (optional: the named source's raw text, for
          the anchor and bench stages)
        """
        if now is None:
            now = datetime.now(timezone.utc)
        reasons: List[str] = []
        categories: List[str] = []
        checks: Dict[str, Any] = {}

        claim = proposal.get("claim_text") or ""
        quote = proposal.get("quote_text") or ""
        proposer = proposal.get("proposer") or ""
        support = proposal.get("support") or {}
        support_verdict = support.get("verdict")
        support_grader = support.get("grader") or ""

        # 1. Shape: a claim, a quote, a proposer, a source.
        if not canonical_text(claim):
            reasons.append("empty claim_text")
        if not canonical_text(quote):
            reasons.append("missing quote_text: nothing to verify fidelity against")
        if not canonical_text(proposer):
            reasons.append("missing proposer identity")
        src_key = source_key(proposal.get("source_uri") or "")
        if src_key is None:
            reasons.append("source_uri has no usable scheme/host")
        checks["source_key"] = src_key

        # 2. Quote fidelity: recompute, never trust the assertion.
        recomputed = quote_hash(quote) if canonical_text(quote) else None
        claimed = (proposal.get("claimed_quote_hash") or "").strip().casefold()
        fidelity = bool(recomputed) and claimed == recomputed
        checks["quote_fidelity"] = {
            "recomputed_hash": recomputed,
            "claimed_hash": claimed or None,
            "match": fidelity,
        }
        if canonical_text(quote) and not fidelity:
            reasons.append("quote hash does not recompute from supplied quote")

        # 2b. Verbatim anchor: the quote must stand in the named
        #     source itself. A hash proves a packet has not changed
        #     since it was hashed; it says nothing about whether
        #     the quote was ever in the source. This check does.
        source_text, source_origin = self._resolve_source_text(proposal)
        anchor_receipt: Dict[str, Any] = {
            "status": "not_checked",
            "source_identity": {"uri": proposal.get("source_uri"),
                                "source_key": src_key},
            "source_text_origin": source_origin,
            "location": None,
            "normalisation": None,
            "certifies": "the saying, not the so",
        }
        if source_text is not None and canonical_text(quote):
            hit = find_anchor(quote, source_text)
            if hit["found"]:
                anchor_receipt.update(
                    status="anchored",
                    location={"char_offset": hit["char_offset"],
                              "line": hit["line"],
                              "offset_in": "source text under the "
                                           "named normalisation"},
                    normalisation=hit["normalisation"])
            else:
                anchor_receipt["status"] = "refused-as-forged"
                categories.append("forged")
                reasons.append(
                    "anchor: quote not found in the named source "
                    "(refused-as-forged)")
        elif self.require_anchor:
            anchor_receipt["status"] = "refused-as-unverifiable"
            categories.append("unverifiable")
            reasons.append(
                "anchor: source text could not be retrieved for the "
                "named source (refused-as-unverifiable)")
        checks["anchor"] = anchor_receipt

        # 3. Support, separate from fidelity, never self-issued.
        checks["support"] = {
            "verdict": support_verdict,
            "grader": support_grader or None,
            "rubric_version": support.get("rubric_version"),
        }
        if support_verdict not in SUPPORT_VERDICTS:
            reasons.append(
                "no valid support verdict (supports/refutes/not_enough_info/conflicting) recorded"
            )
        elif support_verdict != "supports":
            reasons.append(f"support verdict is {support_verdict!r}, not 'supports'")
        graded_hash = (support.get("graded_quote_hash") or "").strip().casefold()
        checks["support"]["graded_quote_hash"] = graded_hash or None
        if support_verdict in SUPPORT_VERDICTS and graded_hash != (recomputed or ""):
            reasons.append(
                "support verdict is not bound to this quote: graded_quote_hash "
                "missing or differs from recomputed hash (a grade binds to a "
                "hash, not to a mutable row)"
            )
        if support_verdict in SUPPORT_VERDICTS and not canonical_text(support.get("rationale") or ""):
            reasons.append("support verdict has no justification (rationale) recorded")
        if not canonical_text(support_grader):
            reasons.append("support verdict has no grader identity")
        elif not _identity_key(support_grader):
            reasons.append(
                "support grader identity reduces to an empty key; "
                "an identity that names nobody cannot grade")
        else:
            if _identity_key(support_grader) == _identity_key(proposer):
                reasons.append("self-grading: proposer and support grader are the same")
            if _identity_key(support_grader) not in self.allowed_graders:
                reasons.append("support grader is not on the allow-list")

        # 4. Instruction-shaped text is refused, full stop. The
        #    quote is scanned too: the quote is what the ledger
        #    stores verbatim, so an order riding in the quote
        #    would enter memory exactly as surely as one in the
        #    claim (Grok break #13, Dec 31, 2026).
        fragment = instruction_shaped(claim) if claim else None
        checks["instruction_shaped"] = fragment
        if fragment:
            reasons.append(f"instruction-shaped claim text refused: {fragment!r}")
        quote_fragment = instruction_shaped(quote) if quote else None
        checks["instruction_shaped_quote"] = quote_fragment
        if quote_fragment:
            reasons.append(
                f"instruction-shaped quote text refused: {quote_fragment!r}")

        # 5. Independence: same claim + same source already certified
        #    is an echo, not corroboration. Count distinct sources.
        ckey = claim_key(claim) if claim else None
        existing = self._certified_index()
        same_claim = [e for e in existing
                      if e.get("admission", {}).get("claim_key") == ckey]
        existing_sources = {
            e.get("admission", {}).get("source_key") for e in same_claim
        }
        checks["independence"] = {
            "distinct_sources_before": len(existing_sources - {None}),
            "this_source": src_key,
        }
        if src_key is not None and src_key in existing_sources:
            reasons.append(
                "duplicate: this claim from this source is already certified; "
                "an echo is not corroboration"
            )

        # 5b. Bench: semantic second stage, behind the anchor. The
        #     judge returns raw scores; the thresholds below are
        #     the gate's, and the bench never certifies on its own.
        bench_receipt: Dict[str, Any] = {"status": "not_configured"}
        if self.bench_judge is not None:
            if "forged" in categories or "unverifiable" in categories:
                bench_receipt = {
                    "status": "not_run",
                    "note": "anchor refused; the bench is never spent "
                            "on unanchored text",
                }
            elif source_text is None:
                bench_receipt = {
                    "status": "absent",
                    "note": "no source text resolvable; the bench "
                            "has no premise to judge against",
                }
            else:
                bench_receipt = self._run_bench(source_text, claim,
                                                reasons, categories)
        checks["bench"] = bench_receipt

        # 6. Retrieval time, if claimed, must not be from the future.
        retrieved_raw = proposal.get("retrieved_at")
        if retrieved_raw:
            try:
                retrieved = datetime.fromisoformat(retrieved_raw)
                if retrieved.tzinfo is None:
                    retrieved = retrieved.replace(tzinfo=timezone.utc)
                if retrieved > now + timedelta(minutes=5):
                    reasons.append("retrieved_at is in the future")
            except ValueError:
                reasons.append("retrieved_at is not a valid ISO timestamp")

        # The verdict is computed here, from the checks. Nowhere else.
        admitted = not reasons
        verdict = "certified" if admitted else "refused"
        if not admitted:
            counted = categories or ["other"]
            for category in counted:
                self._refusal_counts[category] += 1
            self._log_refusal(proposal, reasons, now, counted)
        decision: Dict[str, Any] = {
            "admitted": admitted,
            "verdict": verdict,
            "reasons": reasons,
            "checks": checks,
            "entry": None,
            "refusal_counts": dict(self._refusal_counts),
        }
        if not admitted:
            return decision

        distinct_after = len((existing_sources - {None}) | {src_key})
        entry = {
            "claim_text": claim,
            "source": {
                "uri_or_id": proposal.get("source_uri"),
                "retrieved_at": retrieved_raw or now.isoformat(),
                "original_hash": recomputed,
            },
            "grader": {
                "identity": support_grader,
                "rubric_version": support.get("rubric_version"),
                "graded_at": now.isoformat(),
                "verdict": verdict,
            },
            "decay": {
                "born_at": now.isoformat(),
                "N_days": fs.N_DAYS,
                "state": "fresh",
                "last_reverified_at": None,
                "reverification_count": 0,
            },
            "links": {"previous_id": existing[-1]["id"] if existing else None,
                      "supersedes": None},
            "meta": {
                "schema_version": fs.SCHEMA_VERSION,
                "created_by": GATE_VERSION,
            },
            "admission": {
                "gate_version": GATE_VERSION,
                "decided_at": now.isoformat(),
                "proposer": proposer,
                "claim_key": ckey,
                "source_key": src_key,
                "quote_text": quote,
                "quote_fidelity": {**checks["quote_fidelity"],
                                   "canon_version": CANON_VERSION},
                "support": {
                    "verdict": support_verdict,
                    "grader": support_grader,
                    "rubric_version": support.get("rubric_version"),
                    "rationale": support.get("rationale"),
                },
                "independence": {
                    "distinct_sources": distinct_after,
                    "counted_by": "registrable source, not hits",
                },
                "anchor": checks["anchor"],
                "bench": checks["bench"],
            },
        }
        entry["id"] = fs.compute_id(entry)
        fs.append_entry(entry)
        decision["entry"] = entry
        return decision
