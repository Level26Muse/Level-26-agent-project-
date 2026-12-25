# Joint 2 build notes — retirement + ledger retraction (Dec 24, 2026)

The build of Nursery joint 2 on branch `house/joint2-retirement`,
against the settled design (`nursery-joint2-design-2026-12-24`,
sections 0–8 govern) and Claude's breaks-first harness (42 + 17 + 3
cases). This file is the record the brief requires: every test
amended and why, every place the code forced a design
interpretation, and what was left unbuilt.

## Result

- `test_nursery_retire_breaks.py`: 42 cases, **222 checks, ALL PASS**
  (her count was 219; the amendments below add checks, none remove).
- `test_grade_ledger_retract_breaks.py`: 17 cases, **101 checks,
  ALL PASS, unamended**.
- `test_joint2_service_breaks.py`: 3 cases, **7 checks, ALL PASS**,
  two call sites amended (below).
- `test_nursery.py`: **430 checks, ALL PASS**; amendments are the
  snapshot-version pins only (below).
- `test_joint2_build_pins.py` (new, the fourth pin set): **22
  checks, ALL PASS**.

## Test amendments — nursery harness

Her harness was written against the rulings as they stood at her
build time; the design was then amended in the two places the brief
names. Where a call encoded the superseded rule — *the keeper
retires alone* — the call now executes the settled way, through a
helper added to the file:

```python
def retire_as_keeper(n, claim, root, reason=WHY):
    n.request_retirement(claim, source_id=root, reason=reason)
    return n.retire(claim, source_id="keeper", reason=reason)
```

That is design section 2, path (a): an eligible root's standing
request, then the keeper's act. The helper (or an explicit
request-then-retire pair) replaces the keeper-alone call in:
reason_is_mandatory (its 10000-char success call), stranger_is_
refused, a_retry_is_idempotent_and_a_conflict_is_refused,
attaching_as_a_root_buys_nothing (final act, all three shapes),
promotion_is_closed, observation_is_closed, contradiction_is_
closed, resolution_is_closed, supersession_is_closed_on_both_
sides, margins_never_demote_it, margins_never_restore_it,
nothing_is_deleted, spent_roots_stay_spent, the_act_is_one_event_
and_a_stored_reason, retired_nursery() (and with it the round-trip,
forgery and revival cases), replay_refuses_a_revival,
replay_refuses_life_after_retirement, a_pre_joint_snapshot_still_
loads, ordinary_reads_never_serve_it, an_empty_result_is_not_a_
clean_slate (beta via root-b, alpha via root-a), re_proposing_
retired_content_is_not_silent, a_new_name_does_not_launder_it
(both retire sites), replay_refuses_a_laundered_name,
retiring_a_working_claim_flags_its_dependents,
a_dependent_cannot_be_re_promoted, retirement_moots_its_own_doubts,
retire_leaves_no_margin_stale, no_edge_reaches_a_retired_claim,
no_chain_ends_in_a_retired_claim, a_retired_claim_without_a_
reason_cannot_exist. No assertion in these cases changed; only the
act that reaches the retirement follows the settled authority.

Four cases needed more than the helper:

- **authority_needs_a_direct_key**, part 1: ᾳ's call no longer
  retires the claim outright. It files the root group's request
  under the group's identity (the event carries full key αι, bare
  key α), and the keeper then executes on it (path a). The pin's
  substance — bare-key identity, one hop speaks for the group, two
  hops (ΑΙ) speaks for nobody — is unchanged and still asserted;
  part 2 is unamended.
- **all_roots_together_retire**, the sole-root tail: section 2(b)
  executes only with at least two distinct eligible roots, so a
  sole root's act files its request and the keeper executes on it
  (path a). The case now asserts exactly that. The main flow
  (root-a's act, rollback, root-z's act retiring under (b)) is
  unamended.
- **retirement_clears_no_other_claims_doubt**, the resolve tail:
  resolving beta's dispute that names the retired alpha now runs
  under section 4 — root-b files request_resolution, the keeper
  resolves with a reason that answers the dispute's substance and
  differs from the retirement reason. The case's pins (beta stays
  disputed until resolved; resolving is what lifts it) are
  unchanged.
- **retirement_wins_a_race_with_promotion**: root-a's request is
  filed before the slow gate is installed, so the retirement that
  lands inside the gate is the keeper executing under path (a);
  the log check now expects `["retire_request", "retire"]` for the
  claim instead of `["retire"]`. The race pins (gate said yes,
  claim ends retired, nothing spent, no promote event) are
  unchanged.
- **the_transition_log_signs_it**: the request is filed first and
  the version is measured from the request entry; the retire entry
  still takes the claim's next version, still exactly one retire
  entry, actor folded, reason carried.

**one_root_of_many_only_withdraws passes unamended.** Under the
settled reading, a root's non-executing retire() files its request;
the case's assertions (no retirement, one signed explained entry on
the record, claim still served, repeated asks change nothing) are
exactly what the request semantics produce. The name says
"withdraws"; the record it pins is the filed request.

## Test amendments — service harness

Two call sites, both the same superseded rule: the keeper-alone
retire of "sky" (case 1) and of "sea" (case 3) now file the root's
standing request first (plant-a for sky, buoy-c for sea), then the
keeper executes. No assertion changed.

## Test amendments — test_nursery.py

Version pins only, each a literal the joint itself moved:
`retrievals snapshot v8` → v9 (name and value); the dual-key
snapshot check `== 8` → `== 9`; the four `("migrate_version", 6, 8)`
tuples → `(6, 9)`; the one `("migrate_version", 7, 8)` → `(7, 9)`.
No behavioural assertion changed.

## Design interpretations the code forced

1. **Root identity is the bare key, everywhere in the authority
   machinery.** A root's pair is (bare, full); ᾳ's pair is
   ("α", "αι") while α's own pair is ("α", "α") — pair membership
   would refuse the house's own direct-key rule. Group membership,
   request attribution and the root test all match on the bare
   key; ΑΙ (bare αι) shares only a full key through a bridge and
   holds no power. (Her direct-key case caught the first build of
   this; it is also why retire() hands request_retirement the
   caller's original label, not the folded full key.)
2. **The public delay is the event count.** Nursery events carry
   no timestamps, so section 2(c)'s delay is 200 events not
   attributed to the keeper, counted from the keeper's earliest
   standing request — the form replay can prove, pinned at its
   exact boundary (199 refuses, 200 executes) in the build pins.
3. **Dependents ride in the retire event as a JSON string.**
   Events are lists of strings in this nursery and rollback's
   validator requires it; the sorted dependent list is encoded
   with json.dumps and decoded by the validator and replay, which
   recompute the set independently and compare.
4. **Promotion blocking follows declared rests only.** The retire
   event lists supersession descendants, live-edge neighbours,
   root-group sharers and rest dependents; promotion_check blocks
   only on rests (transitively, read at the canonical head).
   Sharers and neighbours are listed, never blocking — blockage
   follows support, not adjacency (design section 1).
5. **Inheritance carries no demotion count.** A claim that
   inherits a retired claim's disputes becomes disputed without
   incrementing demotions: rollback's demote-capacity parity
   counts demotions from sustained resolutions and supersessions,
   and inheritance is neither.
6. **resolve() on a retired claim refuses outright** (the brief's
   terminal semantics); the retired claim's own disputes are read
   as moot-by-retirement on the audit path only. Resolution of a
   dispute *on a surviving claim* that names a retired claim runs
   the section-2 discipline over the surviving claim's
   promotion-time roots, with the answering reason carried on the
   transition log (audit, not replayed state); replay recomputes
   the authority from the resolve_request events.
7. **canonical_head raises ValueError when the chain's head is
   retired** — it never returns a retired head as live, and there
   is no live head to return.
8. **The ledger's retraction fields.** No column was added (her
   measurement stands: a new hashed column breaks every existing
   row). The retraction row carries the target in `source_uri`
   and in the `guard_fired` mark `{"reason": ..., "retracts":
   ...}`, `guard_kind` "retraction", verdict "retracted", the
   target's claim text, source hash, family and rubric; support
   and relatedness are 0. A retraction is honoured only when it
   verifies, names its target in both places, matches the claim,
   comes from the target's grader or the keeper, and is the first
   valid one for its target.
9. **Migration accepts an empty rests list on an old snapshot**
   (the rest-free shape every version agrees on) and refuses a
   non-empty one as a shape that version never wrote; the house's
   own v6/v7 fixture builders construct old snapshots by deletion
   from current ones and carry the empty list.

## Left unbuilt — the named open door

**Design section 8, supersede fence alignment, was stopped, not
built.** Evidence: test_nursery.py holds 37 supersede call sites,
some 30 of them keeper-alone on claims with eligible non-keeper
roots, and they pin settled behaviour the joint may not casually
break (successor inheritance, tombstone geometry, the freeze-frame
and Invariant 7e suites). Alignment would fail them wholesale —
and unlike retirement, the design settles no request mechanism for
supersede: there is no request event kind and no filing verb to
amend the tests toward, so proceeding would mean inventing one,
which is past the design. Supersede keeps its standing fence
(keeper, or a source whose bare key is a root of the old claim,
the direct-key rule), pinned as it stands in
test_joint2_build_pins.py pin 4. What would close the door: a
settled request mechanism for supersession, or a ruling that
supersede's fence is its own.
