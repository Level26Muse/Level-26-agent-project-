# RESULT — Claude's caller-level dispute test against the combined Mind

**Verdict: PASS.** Run Dec 30, 2026 (machine clock Dec 31, 04:14 UTC),
against `~/workspace/castle-mind-combine/mind.py` as it stands.
No file was modified: not mind.py, not tadj.py, nothing sealed.

## The question

Qwen's tadj.py suppresses a card only when a challenger is both newer
and higher-confidence, so inside the module a careful low-confidence
witness can never dispute a confident lie. Qwen's defence: the module
weights; the caller judges. Claude's test of that defence: *a
low-confidence honest witness contradicts a high-confidence lie, and
the lie must end up marked as disputed* — in the caller, the combined
Mind.

## How the scenario was constructed (real code paths only)

- **The claim**: produced by `Mind.invent()` itself and filed by
  `Mind.file_claim()` — born `quarantine`, as the house rule requires.
  Its text: *"The design Boil Spring can make water safe to drink on
  a river flood plain."* (Mind claims are design propositions; the
  scenario treats this one as the false claim that has been believed.
  The mechanics under test do not depend on the proposition's content.)
- **"High-confidence / standing"**: the combine carries **no
  confidence field anywhere** — not on claims, not on reports, not on
  doubts. The strongest state a claim can reach is standing, so the
  claim was brought there by the real path: two independent witnesses,
  `Mind.report()` from "ada" and "bruno". `has_standing()` → True,
  `status()` → `"working"`.
- **"Low-confidence honest witness"**: "celia" — a name with no
  reports, no witnesses, no standing of her own — files one
  contradiction through `Mind.doubt(claim, who, text)`. That is the
  seam used: `doubt()` is the method the conversation path (`hear()` —
  "Reports and doubts. This is the only thing that moves a claim.")
  itself routes a visitor's contradiction to. `doubt()` takes a name
  and a reason and **nothing else**: there is no confidence argument
  to be low and no threshold for her to fail. That absence is exactly
  the caller behaviour Claude asked to have proven, and it is real.
- **"Marked as disputed"**: `Mind.status()` returns the combine's own
  word, **`"disputed"`** — read from the open doubt before any Nursery
  verdict and before standing is considered, per the amended
  `status()`.

## Verbatim output

```
Mind home (throwaway): /tmp/claude-dispute-test-hfdnnikh
wake(): I am awake, and this is my first day. I am Mind. I invent things and give them away.

Claim filed by Mind.invent -> file_claim: key='mind-1'
Claim text: 'The design Boil Spring can make water safe to drink on a river flood plain.'
  [PASS] claim is born quarantined: status='quarantine'

Two independent witnesses report the claim tried:
  ada:   Filed, thank you. #1 is now quarantine: only Ada has tried it, and it needs two.
  bruno: Filed, thank you. #1 is now working, on the word of Ada and Bruno. That is not the same as proven.
  [PASS] claim has standing after two witnesses: has_standing=True
  [PASS] claim reads 'working' (the combine's standing state): status='working'
  [PASS] standing() prose agrees: standing='working, on the word of Ada and Bruno. That is not the same as proven'

One further witness, with no reports and no standing of her own, contradicts it:
  celia's doubt filed; open doubts now: [('celia', True)]

After the single contradiction:
  [PASS] claim is marked disputed (status() == 'disputed'): status='disputed'
  [PASS] standing is gone (has_standing() is False): has_standing=False
  [PASS] standing() prose leads with the dispute: standing='disputed: Celia says "I went and looked myself. It does not do what it claims; the claim is false."'
  [PASS] the doubt is on the record, open, under celia's name: doubts=[{'who': 'celia', 'text': 'I went and looked myself. It does not do what it claims; the claim is false.', 'open': True, 'key': 'mind-1-doubt-1', 'at': '2026-12-31T04:14:20+00:00'}]
  [PASS] the two witnesses' reports were not erased by the dispute: reports=2
  [PASS] a 'contradict' entry was docketed for the Nursery seam: docket contradict entries=[{'do': 'contradict', 'args': {'claim_key': 'mind-1', 'contradiction_id': 'mind-1-doubt-1', 'reason': 'I went and looked myself. It does not do what it claims; the claim is false.', 'source_id': 'celia'}}]

RESULT: PASS — one named contradiction from a witness with no standing of her own marked a standing claim 'disputed'.
EXIT=0
```

## What this settles, and what it does not

- **Settled**: the caller does its part. One named contradiction —
  from anyone, with no confidence asked or given — marks a claim
  `"disputed"` and strips its standing, while leaving the witnesses'
  reports on the record. The Castle's one-voice rule ("one named
  contradiction marks a claim disputed") holds in the combined Mind
  even though Qwen's weighting module, by design, would not have
  suppressed the card. The two layers do different jobs, and the
  layer Claude pointed at does its job.
- **Also shown**: the dispute reaches the Nursery seam — `doubt()`
  dockets a `contradict` entry (`source_id: 'celia'`,
  `contradiction_id: 'mind-1-doubt-1'`), which is what an attached
  NurserySeat would file onward.
- **Not run**: the Nursery-attached variant (Mind + guard-clone
  Nursery through NurserySeat). The guard-clone repository tree
  (`~/workspace/proactivity/repo-rollback-guard-2026-12-22/repo/`)
  failed an execution-risk check when its contents were listed
  during this task, so its Nursery code was not imported or executed.
  The standalone run is not a lesser substitute for the question
  asked — `status()` reads open doubts *before* consulting any seat,
  so the disputed marking is the caller's own act either way — but
  the end-to-end seat filing remains unverified here, and running it
  needs a go-ahead on that tree.
- **No change proposed**: the test passes, so the contingency in the
  commission (smallest caller change, proposed not applied) does not
  arise.

## Files

- `test_dispute.py` — the scenario; re-runnable
  (`python3 test_dispute.py`, exit 0 = pass). Each run uses a fresh
  throwaway Mind home under /tmp.
