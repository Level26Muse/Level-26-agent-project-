# Joint 2 (retirement), breaks first: Claude's note, Dec 24, 2026

Tests only. Nothing here implements `retire()` or a ledger retraction, and
nothing here is adopted. Built on main `17f4ec8` from the design **summary** in
the commission; the full DESIGN.md was not readable from here, so a gap below
may already be answered in it.

## What was built

| File | Cases | Today |
|---|---|---|
| `python/test_nursery_retire_breaks.py` | 23 (87 checks once the feature exists) | exit 1, every case stops at the missing `retire()` |
| `python/test_grade_ledger_retract_breaks.py` | 7 (33 checks) | exit 1, every case stops at the missing standing read |

Both are registered in `run_all.py` with expected exit 1. The exit codes keep
two different failures apart: **1** means only "the feature is absent", **2**
means a case failed on its merits or its set-up broke, **0** means all pass.
So `run_all` goes red if a test breaks, and also when the feature lands; at
that point the expected exit becomes 0.

**How the tests themselves were checked.** A test nobody has seen pass may be
impossible to pass. I wrote a throwaway stand-in for both features in my
session's scratch folder, outside the repo. It is not on this branch and is not
offered as a build. Both files pass against it, and it was then broken 42 ways,
one rule at a time: 39 were caught. The other three removed a check that a
second check also makes, so no behaviour changed.

## Which sentence each case pins

| Design sentence | Cases |
|---|---|
| reason mandatory, non-empty, at most 10000 chars | `reason_is_mandatory` |
| authority identical to supersede | `stranger_is_refused`, `rival_cannot_clear_a_margin`, `authority_needs_a_direct_key` |
| refuses unknown / already-superseded / already-retired | `unknown_claim_is_refused`, `retire_after_supersede_is_refused`, `double_retire_is_refused` |
| promotion_check ineligible, reason shown | `promotion_is_closed` |
| observe refuses | `observation_is_closed` |
| contradict / resolve refuse | `contradiction_is_closed`, `resolution_is_closed` |
| supersede refuses retired keys on both sides | `supersession_is_closed_on_both_sides` |
| margins never touch it | `margins_never_demote_it`, `margins_never_restore_it` |
| nothing deleted | `nothing_is_deleted` |
| consumed_roots stay spent | `spent_roots_stay_spent` |
| a new "retire" event; retired_reason on the association | `the_act_is_one_event_and_a_stored_reason` |
| a transition-log entry | `the_transition_log_signs_it` |
| replay re-derives status from events | `a_retired_claim_round_trips`, `replay_refuses_a_forged_history`, `replay_refuses_a_revival`, `replay_refuses_life_after_retirement` |
| a pre-joint snapshot still loads (commission) | `a_pre_joint_snapshot_still_loads` |
| retraction by the original grader or the keeper | `stranger_is_refused`, `the_original_grader_may_retract`, `the_keeper_may_retract` |
| an append; original rows untouched | `original_rows_are_untouched` |
| corroboration never counts it | `corroboration_never_counts_it` |
| standing reads retracted | all seven ledger cases, chiefly `standing_moves_only_for_the_claim_retracted` and `standing_is_read_from_the_ledger` |

**For the builder.** `replay_refuses_life_after_retirement` caught my own
stand-in. A snapshot in which a retired claim was later superseded, with every
count consistent, loaded cleanly. Closing the live methods is not enough: each
refusal is needed again inside replay.

## Where the design breaks or contradicts itself

Marked **run** where I ran it: on main, or on the stand-in where it needs
`retire()`.

1. **"Authority identical to supersede" does not stop a rival. (run)** A root
   is anyone who has observed the claim as an origin, and observing is open to
   all. A rival refused cold observes the target once, becomes a root, and is
   then allowed. On main this already works for `supersede`. With `retire` it
   is cheaper, because no successor is needed: the rival retired the claim and
   its own claim became eligible at once. The rule and "rival author retires to
   clear a margin (refused)" cannot both hold. My rival case pins only the cold
   rival. The design must say which roots count: perhaps those present at
   promotion, or the first.

2. **Retirement launders a claim. (run)** Promote a claim, let someone
   contradict it, and have its own author retire it. The same two sources then
   observe the same thing under a new name, and it graduates: working, no
   doubts, its roots unspent. `supersede` exists to prevent this and carries
   spent roots and doubts forward; retirement carries nothing. Before the
   retirement the old claim's margin blocked the copy. "Consumed roots stay
   spent" holds for the dead claim and protects nobody. (Without vectors, main
   lets the renamed copy graduate already.)

3. **The original grader cannot retract. (run)** The ledger refuses a second
   row with the same claim, source and grader as an echo, which is exactly the
   shape of a grader's own retraction. Today a stranger's `retracts` row is
   accepted and the original grader's is refused: the design, backwards. The
   echo rule needs a stated exemption, and whether a grader may retract twice
   needs a stated answer.

4. **A retraction changes nothing that anyone reads.** "Corroboration never
   counts it" and "original rows untouched" together mean a retracted claim
   keeps its full corroboration count. I pinned that, as commissioned. But
   `reorder()` and the keyless reader know only that count, so they treat a
   retracted claim as they did before. If that is intended, say so. If not, the
   pin "count unchanged" is wrong and must change with the design.

## Not testable as written

5. **Nothing reads standing.** The design says "standing reads retracted" and
   names no method, no return value, and no other possible values. I used
   `standing(claim_id) == "retracted"` as a placeholder, kept in one helper.
   Whether the keyless reader gets it too is also unsaid.
6. **What a retraction row carries.** `append` requires a verdict and a quote
   and grades the quote. The design gives neither. I repeat the original quote,
   filed `disputed`. There is also no field for a reason, though the Nursery
   half makes one mandatory.
7. **The shape of the "retire" event.** Replay reads events by position. The
   summary does not say the event carries the actor or the reason. It must
   carry both: the transition log sits outside the snapshot hash, so without
   them replay can check neither who retired the claim nor why. I did not pin
   this. If it is agreed, two forgeries should be added: a stranger's name in
   the event, and a stored reason that disagrees with it.
8. **"Margins never touch it" is half a rule.** It covers the retired claim's
   own status, which is pinned. It does not say whether the retired claim still
   counts as a rival to others. If it does, a dead claim blocks its neighbours
   for good. If it does not, retiring is how you clear a margin (gap 1). Not
   pinned. It also touches the open rank/retrieve question, since they read the
   same geometry.
9. **Edges are not mentioned. (run)** `consolidate` is missing from the list
   of refusals, and so is what happens to edges the claim already has.
   Supersession moves them to the successor; retirement has none. My stand-in
   left them in place and still accepted new ones. Not pinned.
10. **Retiring a disputed claim.** The listed refusals allow it, so
    `resolution_is_closed` depends on it. Its doubts then stay open for good:
    readable, never answered. Is that the intent?
11. **Retiring the head of a chain. (run)** If `old` was superseded by `head`
    and `head` is retired, observing `old` still says "observe the canonical
    head", and the head refuses.
12. **"Still loads" and the snapshot version.** I pinned that a version 8
    snapshot loads directly through `rollback`. If the joint raises the
    version, as earlier joints did, that must become "migrates". A second trap:
    writing an empty `retired_reason` on every claim changes every canonical
    hash in the house. Writing it only on retired claims does not.
13. **"Refuses unknown" by which error?** `supersede` raises a bare `KeyError`
    today. The test accepts `KeyError` or `ValueError`; a taught refusal would
    be better.
14. **Claims with undeclared lineage have no roots,** so only the keeper can
    retire them, their own author included. That follows from the rule but is
    not stated.
15. **"Original grader" is a typed name.** The ledger has one writer token and
    does not fold or authenticate grader names, so whoever holds the token can
    file as anyone. With several graders on one claim it is also unclear whose
    retraction moves the standing; that borders on the open ledger question,
    so I left it.

## What the tests do not cover

- The two open questions are untouched. No test calls `rank` or `retrieve`,
  and no test files two retractions or two graders' rows and asks which wins.
- "Fails today" holds, but for the ledger it says less than it seems. Main
  already keeps `retracts` rows out of corroboration and already appends
  without altering rows. Those two pins fail today only because standing cannot
  be read, and they guard behaviour main already has.
- Every ledger case reads standing before it retracts, so today's run does not
  show gap 3. I measured that separately.
- The transition log is "signed" in the sense of joint 1: it records a claimed
  name. Nothing here tests, or could test, that the name is genuine.
