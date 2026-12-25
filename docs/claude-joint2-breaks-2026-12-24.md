# Joint 2 (retirement), breaks first: Claude's note, Dec 24, 2026

## Check-driven amendments, Dec 24, 2026

The design checks landed the same day: rulings and pins from Vesper Lumen
(design checker of record) and Glimmer (reader), from the house seat's reading
of the gap review below, and from Grok's breaks-first review. **This section
replaces anything further down that it contradicts.** The original note is kept
under it as first filed. Still tests only.

| File | Cases | Checks once built | Today |
|---|---|---|---|
| `python/test_nursery_retire_breaks.py` | 42 (was 23) | 219 | exit 1, feature absent |
| `python/test_grade_ledger_retract_breaks.py` | 17 (was 7) | 101 | exit 1, feature absent |
| `python/test_joint2_service_breaks.py` | 3 (new) | 7 | exit 1, feature absent |

`python/frozen/nursery_17f4ec8.py` is new: main's own `nursery.py`, byte for
byte, kept so a real pre-joint validator can meet a post-joint snapshot. It is a
test fixture; nothing else imports it.

I extended the throwaway stand-in to the amended rules, again in scratch and not
on this branch. All three files pass against it. I then broke it 72 ways, one
rule at a time: 68 were caught. Two of the other four removed a check that
another check repeats, one changed nothing a caller can see, and the last is
open point 9.

### Pins that changed because a ruling changed the design

| Was | Now | Why |
|---|---|---|
| any one root retires a claim | the keeper, or all roots together; one of several only withdraws | checker's ruling |
| a second retire is always refused | same actor and reason returns the original receipt; anything else is a conflict | checker's ruling |
| a rival is refused only until it observes the claim | refused after observing it too | Grok: two-call assassination |
| corroboration unchanged by a retraction | the retracted row stops counting; its survivors still do | Q2 and Grok |
| a retraction is a `relation="retracts"` append | its own `retract()`, naming entry_hash and claim | Q2 and Grok |
| a version 8 snapshot loads directly | it is refused directly and loads through migration | the build raises the version |
| a disputed claim's doubts stay "standing" | they stay readable and read as moot by retirement | checker's ruling |

Gaps 1, 3, 4, 10, 11 and 12 of the original note are closed by these rulings.
Gap 2 is closed for exact copies only (point 6 below).

### Which case pins which ruling

| Ruling or pin | Cases |
|---|---|
| Q1: ordinary reads exclude, the audit path flags | `ordinary_reads_never_serve_it` |
| excluded retired items are counted | `an_empty_result_is_not_a_clean_slate` |
| retired content re-proposed gives `retired_hits` | `re_proposing_retired_content_is_not_silent` |
| one of many roots withdraws; keeper or all retire | `one_root_of_many_only_withdraws`, `all_roots_together_retire` |
| two-call assassination | `attaching_as_a_root_buys_nothing`, `rival_cannot_clear_a_margin` |
| two-hop caller | `authority_needs_a_direct_key` |
| idempotent retry, conflict refused | `a_retry_is_idempotent_and_a_conflict_is_refused`, `a_retired_claim_round_trips` |
| working claim retirable, dependents flagged and listed | `retiring_a_working_claim_flags_its_dependents` |
| dependents standing but not re-promotable | `a_dependent_cannot_be_re_promoted` |
| own contradictions moot | `retirement_moots_its_own_doubts` |
| another claim's contradiction not cleared | `retirement_clears_no_other_claims_doubt` |
| retire-and-rekey | `a_new_name_does_not_launder_it`, `replay_refuses_a_laundered_name` |
| margins rechecked, immediate snapshot replays | `retire_leaves_no_margin_stale` |
| `consolidate` and `decay_edges` | `no_edge_reaches_a_retired_claim` |
| `canonical_head` | `no_chain_ends_in_a_retired_claim` |
| race with promotion: **retirement wins** | `retirement_wins_a_race_with_promotion` |
| blank or over-long reason | `reason_is_mandatory` |
| empty reason unconstructible, migration included | `a_retired_claim_without_a_reason_cannot_exist` |
| old validator refuses a new snapshot | `an_old_validator_refuses_a_new_snapshot` |
| event-kind registry | `every_event_kind_is_handled_everywhere` |
| Q2: names the entry and its claim | `it_must_name_a_row_of_that_claim` |
| Q2: partial retraction | `a_claim_stands_on_its_survivors` |
| only the target row falls, not its family | `its_family_survives_it` |
| duplicate retraction | `a_retry_is_idempotent_and_a_conflict_is_refused` (ledger) |
| retracting a retraction | `a_retraction_cannot_be_retracted` |
| `append(relation="retracts")` | `append_is_not_a_way_in` |
| original grader can, past the echo rule | `the_original_grader_may_retract` |
| forged direct-SQL rows | `a_forged_retraction_is_honoured_by_nothing`, `a_forged_second_retraction_changes_nothing` |
| rotated grader: **keeper only** | `a_rotated_grader_needs_the_keeper` |
| Nursery and ledger disagree | all of `test_joint2_service_breaks.py` |

Three cases were not asked for: `a_co_grader_may_not_retract_anothers_row`,
`a_retraction_moves_the_ranking`, and `a_pre_joint_ledger_still_verifies`. The
last guards a trap I measured. `entry_hash` covers every column, so adding a
"target" column to the table took an honest claim from 1 corroboration to 0 and
broke the chain, without touching a row.

### Where the rulings disagree, and what I pinned

1. **Three authority rules were offered:** keeper or all roots (checker),
   keeper only, or a supermajority of the roots at promotion time (Grok). I
   pinned the checker's. The other two would fail these tests.
2. **"Duplicate retraction is idempotent" and "retracting an already-retracted
   entry is refused"** are the same act. I read them as: same actor and reason
   returns the receipt, anything else is refused.
3. **An attached root is "refused" (Grok) and "records its withdrawal"
   (checker).** I accept either and pin the result: the claim keeps its status
   and is still served.
4. **Working claims** were left to the amended design, which I have not seen. I
   pinned "retirable, with propagation", because the pins about dependents
   assume it.

### Still open, or not testable as written

5. **Nothing in the Nursery can say one claim rests on another. (run)**
   `observe()` refuses a parent from another claim: "lineage cannot be laundered
   across claims". So "dependent" has no meaning on main, and three rulings lean
   on it. I invented `rest_on(dependent, base, source_id=...)` to state the pins.
   Someone must decide what a dependent is, who may declare one, and whether a
   dependent of a dependent is flagged. This is new design, not a detail.
6. **The rekey pin stops exact copies only. (run)** Against the stand-in, one
   full stop added to the content was enough to graduate the renamed copy. No
   ruling says what counts as "the same content". Until one does, laundering is
   harder, not closed.
7. **"All roots" gives anyone a veto. (run)** A stranger who observes a claim
   becomes a root, and its true sole author can then no longer retire it. Only
   the keeper can. Counting the roots present before some fixed moment would
   close this; which moment is not ruled.
8. **What a withdrawal does is not ruled.** In the stand-in, a working claim
   on two roots loses one and stays working and eligible. I pin only that it is
   recorded, signed and not a retirement. Does a withdrawn root still count as a
   witness? Can it be taken back?
9. **A stored reason that disagrees with its own event is not pinned.** The
   retry rule makes this matter more: after a rollback the build must still
   know the original actor and reason, and the transition log is outside the
   hash. The event should carry both, and replay should compare them. Say so
   and I will pin it.
10. **Whether a retired claim's geometry still weighs on its neighbours is not
    ruled.** I pin only that `retire()` leaves no margin stale. "The dead
    contradiction stays counted where it was blocking" may mean geometry too. I
    pinned contradictions recorded on the other claim, and the rekey path.
11. **`decay_edges()` takes no claim key, so it cannot refuse one.** I pinned
    the nearest thing: decay moves no edge of a retired claim. Whether those
    edges are kept or dropped is open, and either passes.
12. **I find three event-kind sites, not four:** `rollback`, `_replay_events`
    and the label table in `_migrate_legacy_snapshot`. The test reads the kinds
    from the source and checks those three. It proves each site names the kind,
    not that it treats it correctly. If there is a fourth, name it.
13. **Rotation.** The ledger keeps no key per grader, only a typed name, so no
    proof of continuity is possible and keeper only is all that can be pinned.
    A rotated ledger HMAC key is a separate question: earlier rows would stop
    verifying, retractions among them.
14. **A well-formed forgery in an unkeyed ledger is honoured.** Anyone who can
    write the file can sign as the keeper there. The control in the forged-row
    case shows it. Only a keyed ledger refuses.
15. **Dot does not read the ledger when it ranks,** so "stops service" needs a
    new read there. The pin covers `DotRanker.rank()` only. `Nursery.rank()` and
    the keyless ledger reader each see one half and cannot detect a
    disagreement. Dot also files its grader as `gather,sift`, so which bird is
    "the original grader" is unclear.
16. **`rank()` returns a bare list,** with nowhere to put a count of excluded
    items. The count is pinned on `retrieve()`, which returns a dict.
17. **The race is one interleaving, not threads.** `retire()` lands between
    `promote()`'s gate and its write. A build that takes a non-reentrant lock
    would hang on this test rather than fail it.

**Invented names,** each in one helper: `rest_on`, `audit`, `excluded_retired`,
`moot-by-retirement`, `standing`, and the arguments of `retract()`.
`retired_hits` and `retract` are Grok's names; where `retired_hits` appears is
my guess.

**For the builder:** raising the snapshot version will also break
`test_nursery.py`, which pins version 8 in its text. That is expected and has to
be amended with the build.

---

## The original note, as first filed

Tests only. Nothing here implements `retire()` or a ledger retraction, and
nothing here is adopted. Built on main `17f4ec8` from the design **summary** in
the commission; the full DESIGN.md was not readable from here, so a gap below
may already be answered in it.

### What was built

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

### Which sentence each case pins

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

### Where the design breaks or contradicts itself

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

### Not testable as written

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

### What the tests do not cover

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
