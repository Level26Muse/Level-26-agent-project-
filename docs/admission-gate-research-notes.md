# Admission gate — research notes, Dec 17, 2026

House record first (Librarian, Dec 17, 2026): "admission gate /
gatherers propose" — not found across 140,784 passages; the joint is
new today, born from Claude's critique and the red-team 9/9. Castle
framing confirmed from record (learn not train, Dec 16, 2026).
Web research in two legs; sources accessed Dec 17, 2026.

## Leg 1 — ledgers, hashes, separation, independence, injection

1. **Transparency ledgers (Trillian / Rekor).** Admission criteria
   are checked before append, because admitted data cannot be
   removed without destroying the log: machine-checkable structure
   plus authentication of the submitter. Two hashes: a leaf hash
   committing the entry, and an identity hash detecting semantic
   duplicates. Inclusion/consistency proofs show presence and
   extension — never truth. A log is an observatory, not a police
   officer. Borrowed: check-before-append, identity hash for
   duplicates (our claim_key), separate refusal log (rejected
   material does not enter the ledger to record its rejection),
   previous-entry hash link. Limit: without an externally witnessed
   head, a local chain can be rebuilt wholesale by whoever holds
   the file. Grade: proven for tamper-evidence under a witnessed
   head; refused as evidence of truth.
   - https://google.github.io/trillian/docs/TransparentLogging.html
   - https://raw.githubusercontent.com/sigstore/rekor/main/pkg/verify/verify.go
2. **Hash recomputation + canonicalization.** Never trust an
   asserted hash; recompute from supplied content under a named,
   versioned rule. RFC 8785 (JCS) for JSON; UAX #15 for Unicode
   (NFC; compatibility forms change meaning, never apply blindly).
   Do not collapse internal whitespace in a verbatim quote check —
   that makes it fuzzy. Borrowed: strict canonical_quote (NFC,
   line endings unified, ends trimmed, internal space preserved),
   canon_version stored with the hash. Grok's sorted-keys JSON is a
   house canonicalization, not JCS — labelled as such.
   - https://ftp.funet.fi/rfc/rfc8785.html
   - https://www.unicode.org/reports/tr15/tr15-58.html
3. **Separation of duties.** GitHub: authors cannot approve their
   own pull requests, mechanically. in-toto/SLSA: layout names
   authorized functionaries per step; attestations bind envelope
   (who), statement (subject digest), predicate (what is claimed).
   Borrowed: proposer ≠ grader enforced in code, grader allow-list,
   support verdict bound to the recomputed quote hash
   (graded_quote_hash must match — a grade binds to a hash, not a
   mutable row). Limit: identity strings are only as strong as
   their authentication; two names can be one mind. Grade:
   working-but-certified for process integrity; refused as proof
   of correct grading.
   - https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews
   - https://raw.githubusercontent.com/in-toto/in-toto/develop/README.md
4. **Independence counting.** Count origins, not reports: ten
   articles from one press release are one origin. Syndication,
   shared ownership/funding, citation chains collapse multiplicity.
   Sybil: without a certifying authority or cost per identity,
   counting identities cannot be made robust (Douceur 2002).
   Borrowed: registrable-source key, duplicate claim+source
   refused, distinct_sources recorded. Not yet: declared
   origin/derived_from chains — named as next joint. Grade:
   working-but-certified for dedup by declared origin; disputed
   that any count settles truth.
   - https://commonslibrary.parliament.uk/research-briefings/cbp-10820
   - https://academy.bit2me.com/en/que-es-un-ataque-sybil/
5. **Instruction-shaped text.** OWASP LLM01: models do not
   segregate instruction from data; no foolproof in-model
   prevention. Pattern screening catches the obvious and gives
   telemetry; paraphrase/encoding bypass it; legitimate quotes
   about instructions false-positive. Decisive control is
   architectural: deterministic gate code decides admission and
   grading; model output authorizes nothing; stored text stays in
   a data field, never promoted to an instruction field.
   Borrowed: pattern refusal at admission with matched fragment
   recorded. Not yet: retrieval-side envelope + re-screening old
   entries — named as next joint. Grade: proven that filters are
   bypassable; refused for "injection-free memory."
   - https://owasp.github.io/www-project-top-10-for-large-language-model-applications/Archive/1_0_vulns/LLM01_PromptInjection

Cross-cutting: each check proves a narrow thing — form, byte
identity, non-duplication, process separation, tamper-evidence.
None, singly or together, proves the claim true. Keep the drawers
separate in the verdict vocabulary.

## Leg 2 — entailment, schemas, queue pressure, staleness

(appended when the leg returns)

### Leg 2 findings (appended)

1. **Entailment vs fidelity (FEVER pattern).** Retrieval, evidence
   selection, and verdict are three jobs. Fidelity = these words
   exist; support = these words entail. FEVER baseline 31.87% with
   evidence required vs 50.91% ignoring it; human κ = 0.6841.
   NLI shortcuts: hypothesis-only ~67% SNLI. Borrowed: separate
   quote_fidelity and support verdicts, enum incl. conflicting
   (AVeriTeC), justification required, grader+rubric attributed.
   The ledger records "grader X under rubric Y judged support" —
   working-but-certified at best, never "verified true."
   - https://arxiv.org/html/1803.05355
   - https://ar5iv.labs.arxiv.org/html/1803.02324
2. **Schemas.** ClaimReview claim-maker/checker split; FEVER
   evidence bundle; AVeriTeC justification + conflicting label
   (κ = 0.619); nanopublications assertion/provenance/publication
   split; PROV-O vocabulary (wasQuotedFrom, wasAttributedTo).
   Borrow field separations, refuse RDF machinery.
   - https://schema.org/ClaimReview
   - https://arxiv.org/html/2305.13117v3
   - https://nanopub.net/docs/guidelines/
3. **Queue pressure.** Bounded queue, backpressure, fail-closed:
   pending = not admitted; no timeout-to-approve ever; metrics
   alarm, never actuate; prioritization allowed, standard-lowering
   refused; criteria changes are versioned policy, prospective.
   Borrowed: gate takes no queue input at all; refusals logged
   outside the ledger. Bounded intake queue itself = next joint.
4. **Staleness.** Valid time vs observed time vs last-verified;
   HTTP revalidation; Wikidata deprecate-with-reason, never delete;
   supersession chains. Grok's clock already carries decay;
   re-check job + supersedes wiring = next joint. Past TTL means
   stale-unknown, not false.
   - https://www.wikidata.org/wiki/Help:Deprecation
