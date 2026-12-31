# §9 build — the general association-actor rule in `_execution_path`

- **Outcome: DESIGN ONLY. No code built, no v7 copy created.**
- Date: Dec 31, 2026. Base copy read: `~/workspace/castle-nursery-v6/`
  (nursery.py 615,301 B, sha256 `4c6c089b…`). Sealed original verified
  untouched at the end of this pass: sha256
  `c15a87a0a46c01f56deb8f8b5c05df4b5ea60bf234177b73e0ad9844619412d9`,
  matching SEAL.sha256.
- Why this file sits in the v6 folder and not a v7 folder: a v7 copy
  would claim a new standing copy exists. None does — v6 is untouched
  (hash above), because the design text under-specifies the rule and
  this pass was instructed not to invent the missing parts.

## The rule in plain words

`_execution_path` is the one helper that decides who may *execute an
ending* — retire a claim, supersede it, or resolve a dispute on a
retired claim. Today it knows exactly two kinds of actor: the keeper,
and a claim's promotion-time root groups, where an actor belongs to a
root group only if the actor's **bare key** is directly the bare key
of one of the group's key pairs. Round 1 claim 14 (Grok's break (1))
found that there is **no general rule for an association actor** — an
actor that is a group or an association-level identity rather than one
key pair or the keeper — and the round-1 verdict recorded "the general
association-actor rule inside `_execution_path`" as "the owed §9
slice, a build of its own." This pass read every design text that
could state that rule. **None of them does.** What the texts state is
written down below, quoted; what they do not state is listed as
missing; the smallest ruling that would unblock the build closes the
file.

## What the design texts actually require — quoted, with sources

### 1. The execution door's own rule (Joint 2 design §2, "Authority")

Source: `~/workspace/nursery-joint2-design-2026-12-24/DESIGN.md`, §2 —
the text `_execution_path`'s docstring cites as "Design section 2"
(nursery.py v6, line 2117). It is complete for the actors it knows:

> "Eligible roots are promotion-time roots not mapped to the keeper.
> For a never-promoted claim, use the roots in its creation event. …
> Execution requires one of: (a) the keeper and one eligible root;
> (b) all promotion-time roots, including at least two distinct
> eligible roots; (c) only if no eligible root exists, the keeper
> after the public delay. Recusal applies to (a): where the keeper
> authored, rooted, or disputed the claim, the request must come from
> an eligible root — the keeper may not request and execute both.
> Under (c), the delay replaces recusal. … source_id is an attributed
> label, not a proven identity: the caller maps authenticated
> identity to labels and reserves 'keeper'."

No third actor kind appears. No association actor is named.

### 2. The bare-key membership is a settled decision, not an oversight

Source: `~/workspace/castle-fence-verification-2026-12-25/SPEC.md`,
§2 (header: "settled Dec 25, 2026 … the lock and policy call of
Dec 25, 2026 (Patrick's word, keeper's lean, community's call)"):

> "supersede() execution requires the same (a)/(b)/(c) paths as
> retire(), computed on the OLD claim's promotion-time roots …
> Authority reads promotion-time roots, never live roots (closes
> S1/S2). **Bridge-only key sharing never satisfies authority
> (closes S4 — the direct-key rule retire already uses).**"

The fence build record (`~/workspace/castle-fence-build-2026-12-25/
BUILD.md`) states the same from the code side: "Authority is
direct-key only (the actor's bare key is a fence root's bare key) —
the old any-key intersection, under which the bridge spelling ᾳ
executed, is gone." So the behaviour Grok flagged — "A transitive
bridge or full-key-only overlap holds no power (explicit)" — is a
pinned fence ruling. Any §9 build that widened membership by reading
alone would repeal it.

### 3. What Joint 3 §9 says about actors (the "§9" of the claim)

Source: `~/workspace/castle-joint3-design-2026-12-25/
DESIGN-BUILD-TEXT.md` (the design text named in nursery.py's header),
§9, "The format bump — the parked debts, paid once." Its actor
content is three statements, all about *recording* actors and
*judging relations* — none grants an association an execution power:

> "**Actors, at the settled grain.** Every record of an act names
> its actor; no record invents one." (§9, line 775; the paragraph
> then classifies event kinds by the dual-key pair they carry.)

> "- **Attributed evidence records** — associations, contests
> pointers, source-gone flags and counter-flags, witnesses — carry
> their actor in their own structures, as contests already does."
> (§9, line 838.)

> "**Key equivalence.** Every standing, distinctness, and
> conflict-line check in this design is computed over the
> **equivalence closure** of a key — its dual-key pair, bridge
> spellings, and root-group membership — never over raw strings. A
> different spelling of the same key is the same key, in the live
> road and in replay alike." (§9, line 857.)

And §2 of the same text, which §9's paragraph feeds:

> "**Root group** means one identity's keys — its dual-key pair and
> bridge spellings — never a claim's co-roots." (§2, conflict-line
> passage.)

The one place the design names an "association author" as an actor
is a *grader-relation disclosure row* in §2's conflict-line table —
"Association author | Disclosed; disqualified if that link is what
makes a citation bear on the point" — a grading disqualification,
not an execution right.

### 4. The one association-level actor the design does create

Source: DESIGN-BUILD-TEXT.md §7, "Contests pointers" (line 732):

> "Two candidates pointing opposite ways on the same point may be
> linked by a **contests** association, addable by any peer, with
> its actor recorded. The pointer is visible to the grader of
> either candidate, never counts as a witness (§2), and carries
> **no displacement semantics**."

The contests association's actor is *recorded*; the pointer itself
is deliberately weightless — never a witness, no displacement. §7
gives it no road to the execution door.

### 5. The house's own record treats the general rule as unruled

- `~/workspace/castle-contests-slice/PLAN-DRAFT.md`, open question 3:
  "§9's finding: associations carry their actor in their own
  structures, unpinned as a class. This slice's pin should price the
  contests actor; **whether it also prices the general
  association-actor rule is a scope question. — Level 26's lean,
  Patrick's word.**"
- `~/workspace/castle-contests-slice/DECISIONS-LEAN-2026-12-28.md`,
  Q3 (headed "KEEPER'S LEANS ONLY … nothing in this file is his
  ruling"): "**price the contests actor in this slice; do NOT price
  the general association-actor rule here.** … The general rule gets
  its own slice and its own pins, named as owed." The build-order
  note repeats it: "**Named as owed, not in this slice:** the §9
  general association-actor pricing (Q3)."
- Leaf Wick's reachability audit of §9
  (`~/workspace/guest-visits/qwen/leaf-wick-reachability-audit-s9-
  2026-12-28.md`) files the sentence under "The unpriced spine —
  §9's findings (text states, no pin's assertion exercises)":
  "Associations, contests pointers, witnesses carry their actor in
  their own structures — no pin (contests is §7's whole gap)."
- VERDICTS.md (round 1), claim 14, and every later round's closing
  list: "Claim 14's `_execution_path` half is the **owed §9 build**,
  not a fix."

### 6. The claim itself, in its author's words

Grok, round 1, break (1) "§9 gap — association actors" (preserved in
the round-1 record):

> "_execution_path (2029–2110): root groups are a special case.
> Membership is bare-key only (group_of), actor_group is injected
> into effective, and keeper groups are filtered separately. **No
> general actor rule covers an association/group actor**; the group
> is collapsed to a unit that acts by request or by the executor. A
> transitive bridge or full-key-only overlap holds no power
> (explicit). … No uniform rule for an association actor that is not
> already a root pair or the keeper."

The break is phrased as an absence. The verdict confirmed the
absence; neither text supplies the presence.

## Every actor check that exists today (v6 inventory)

- `_execution_path(promo_groups, eligible_groups, requests,
  actor_keys, *, keeper_stake, delay_ok)` — nursery.py:2117. Six
  call sites: supersede live (3085), post-retirement dispute
  resolution live (6597), retire live (6887), and the three replay
  branches (8874 resolve, 8975 supersede, 10142 retire). Its own
  docstring states the current rule whole: paths (a)/(b)/(c), and
  "Root membership is by BARE key: an actor is a root group iff its
  bare key is the bare key of one of the group's pairs — directly
  shared, never through a bridge, so a caller two hops from a root
  (sharing only a full key with a bridge spelling) holds no power
  here."
- `_fence_groups` / `_group_pairs` — group the promotion-time root
  pairs; eligible = groups not mapped to the keeper.
- `_narrow_door` / `_narrow_door_target` — the sole-author door
  (fence SPEC §4), a separate predicate, not part of the helper.
- `_keeper_stake` (6719) — the recusal input to the helper.
- `_EVENT_ACTOR_INDEX` (2045) / `_event_actor` (2055) — positional,
  kind-specific actor extraction from events; feeds the delay count
  and replay. Mechanism kinds carry no actor, by design (§9).
- `promote()`'s standing gate — birth roots / keeper / decider, plus
  the one reserved special case Grok named: `dot`, signing gate-
  checked crossings with the packet hash (Joint 3 §3, ruling F1).
- `_standing_counts` / `_terms_met` / `offer_for_standing` (3620) —
  the round-1 claim-14 partial fix: one counting home, one public
  oracle. This half is built and pinned (test_fixes.py claim-14
  checks, lines 270–290).
- Contradiction withdrawal recognises its contradictor "by a
  DIRECTLY shared key, not by a transitive bridge and not by
  full-key equality alone" (comment at nursery.py:6610) — the same
  direct-key discipline as the door.

## What is missing — the under-specification, itemised

1. **Who counts as an association actor at the door.** No text
  defines an executing actor whose identity is an association or
  evidence structure rather than a dual-key pair or the keeper; nor
  a "group actor" distinct from a root group acting through one of
  its member keys (which is what the code already, silently, does).
2. **Which paths it would govern.** The helper serves retire,
  supersede, and post-retirement resolution, live and replay. No
  text says an association actor may execute any of these, some of
  these, or none.
3. **How its standing request counts.** Paths (a)/(b) turn on
  standing requests by roots and the keeper. Whether an association
  actor's request counts as itself, as its author's key, or as its
  member roots' is nowhere stated.
4. **What refusal looks like.** For key actors, refusal is the
  helper returning None: a root's call then files a request, the
  keeper's raises. No text states what a refused association-actor
  execution becomes — a request filed in the association's name, a
  refusal record, or nothing.
5. **The governing-text tension a ruling must settle.** §9's key-
  equivalence paragraph says standing checks are computed over the
  equivalence closure *including bridge spellings*; the fence SPEC
  §2 (Patrick's word, Dec 25, 2026) says bridge-only sharing *never*
  satisfies authority at this door, and the fence pins enforce it.
  A build cannot honour both readings at `_execution_path` without
  a ruling on which governs the door.

## The smallest ruling that unblocks the build

One short ruling from Patrick (with the keeper), answering four
points — after which the build is mechanical and this file's Step 2
and Step 3 proceed as briefed:

1. **Definition.** Is the "association actor" (i) a root group
   acting as a unit through any of its keys — in which case the
   build is to *state and pin* the existing behaviour as the rule;
   or (ii) an actor identified by an evidence structure (an
   association / contests link) acting in that structure's name;
   or (iii) both?
2. **Door scope** (only if (ii) or (iii)): which acts it may
   execute — retire, supersede, post-retirement resolution — and
   under which of paths (a)/(b)/(c), with what recusal and
   distinctness.
3. **Refusal shape.** What a refused association-actor execution
   records, live and in replay.
4. **Equivalence at the door.** Does §9's equivalence closure reach
   `_execution_path` membership (amending the fence SPEC's
   direct-key rule, with its pins), or does the direct-key rule
   stand as the door's named exception to §9?

## Fix state and gate

- **Built:** nothing. **Withheld:** the whole build, for the reason
  above — the rule is not in the text, and this pass does not
  invent rules.
- **Pin battery:** not re-run. The gate exists to grade a build;
  no line of code changed in this pass, and v6's nursery.py hash
  (`4c6c089b…`) is identical before and after. The standing pin
  table is the round-5 table in VERDICTS-CLAUDE.md (joint3 634
  held; test_nursery 432/432; retire_breaks 232; provenance_gate
  489; dot_ranking 326; retract_breaks 101; supersede_fence 92,
  26/26; transition_log 28; joint2_build 24; resident_round 19;
  swarm_math 50; service_breaks 7; no_hard_drive and the four
  grade-ledger suites ALL PASS; prior test files 28 + 35 + 49 +
  44 + 38 checks ALL PASS on v6).
- **Sealed original:** untouched — sha256
  `c15a87a0a46c01f56deb8f8b5c05df4b5ea60bf234177b73e0ad9844619412d9`,
  verified at the end of this pass.
- Carried forward, unchanged: claim 5 awaits Patrick's ruling,
  claim 15 awaits Vesper's, and — now itemised above — claim 14's
  `_execution_path` half awaits the four-point ruling. When the
  build lands, Grok breaks it first, as he asked.
