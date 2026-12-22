# Glossary — Castle project terms

Plain meanings as the code uses them. A term here is a label for a
mechanism, never a stronger claim than the mechanism earns.

- **Castle** — the project shape: a community of small
  machines/programs/scripts with a community mind, taught not
  trained, no weights relied on heavily. Not yet built whole.
- **Bee** — a worker that proposes findings. A bee holds no writer
  token, no Nursery handle, and no selection power; it cannot admit
  its own finding however hot it ranks.
- **Bird** — one of three selectors (gather / sift / check) at the
  selection choke. Admission needs a quorum (2 of 3); the proposer
  cannot vote. Bird identity in code is a caller label, not
  authentication — a process split is the real boundary.
- **Dot** — the read-only ranking/reorder side. Dot ranks by
  salience with the decomposition visible (families, roots,
  activation, diffusion), mutates/promotes/demotes nothing, and
  keeps a dissent-floor slot so hot consensus cannot bury a
  disputed claim. Ranking is not truth.
- **Nursery (Memory Quarantine)** — where an admitted association
  is born quarantined. It graduates to `working` only on
  provenance: at least two independent lineage roots, no
  unresolved contradiction, and a separation margin against the
  nearest rival. Retrieval/ranking heat never promotes.
- **Lineage root** — the origin source reached by walking parent
  pointers. Copies of one report share one root and are one
  witness, however many times repeated. Roots are custody claims,
  not proof of independence.
- **Echo** — the same claim/source repeated, relabelled, or copied
  through parents. Echo is collapsed to one witness and never
  corroborates.
- **Guard** — the structural/lexical checks in
  `python/grade_ledger.py` deciding whether a quote asserts a
  claim or merely contains it (negation, attribution, hypothetical,
  question, truncation, content floor, role reversal). Lexical,
  not understanding.
- **Idiom negator** — a negator-shaped opener that asserts rather
  than negates: "no doubt", "not only", "no question", "no
  wonder", "not least", "no less", "not surprisingly", "not
  unexpectedly". Only the negator token is neutralised; a real
  negator beside an idiom ("No doubt the sky is not blue") still
  flags. Closed list: an idiom outside it false-rejects
  conservatively and never corroborates.
- **Double negation / parity** — negation flips once per negator
  in the governing chain, relative to the claim's own polarity.
  Even flips assert (`double-negation`, corroborating); odd flips
  flag (`semantic-negation`, support 0, never corroborates).
  "That is not false" and "The sky is not blue. That is false"
  assert; "not false that the sky is not blue" is three flips and
  flags. A neighbouring sentence repeating the claim with opposite
  polarity is a contradiction, not a double negation.
- **Abstain** — the guard flags and routes a row to
  disputed/investigation instead of deciding (role reversal,
  unmarked number, near-tie retrieval). Abstaining never
  corroborates.
- **Drawers (grades)** — proven / working-but-certified /
  disputed / refused. Every claim gets a drawer; behaviour and
  essence stay in separate drawers. One ladder everywhere
  (Dec 21, 2026): proven is not caller-mintable in
  grade_ledger, Dot, or no_hard_drive; a caller-requested
  proven row caps to working-but-certified on corroborating
  support, otherwise disputed.
- **Support** — a coverage/assertion score below 1.0. Support is
  refused as a truth measure; a quote proves what was said, not
  what is so.
- **Provenance gate** — the packet checker joint
  (`python/provenance_gate.py`, Dec 21, 2026): split claims, guard
  grades each quote, witnesses enter the Nursery quarantined, echo
  (same root identity or same normalised quote, however relabelled)
  is one witness, open contradiction disputes, malformed shape
  blocks. One ladder, earned as a floor: working-but-certified only
  at >=2 effective roots + Nursery working; one root / quarantine /
  guard-flagged earns developing, so a single witness claiming the
  ceiling blocks (Qwen withdrawal fix, Dec 21, 2026). Proven is not
  mintable by the gate. Receipt carries packet_sha256. Roots are
  declared by the packet author, not proven.
- **Manifest** — `MANIFEST.sha256`, the hash of every file in the
  public edition. Custody is proven by hash-matched bytes, never
  by a success report.
- **Sealed canary** — withheld test items/labels/keys. Public
  reproducibility of the canary is not claimed while sealed.

- **Swarm math** (`python/swarm_math.py`, Dec 21, 2026): bee quorum
  sensing + stop signals (dissent holds commitment, never deleted)
  and bird many-wrongs (fidelity-weighted aggregation, half-weight
  cap, ballast reported). Heading/salience, refused as truth.

- **Anchored root** — a lineage root in the keeper registry; declared roots alone cap at developing (registry absent included); >=2 anchored roots can earn the ceiling. Root identity folds ø/æ/œ/ß/đ/ł/þ/ð.
- **Lineage undeclared** — parents omitted/absent or None/null in Dot, Nursery, provenance packets, and resident files: held pending, mints no root; only explicit parents=()/[] declares an origin root, named parents declare a copy. (Dot Finding with parents omitted (None): held pending, mints no root; explicit parents=() declares an origin root, named parents declare a copy. Stop signals need bird quorum like admission; disputed rank quorum is held-by-stop. Many-wrongs estimates beyond 1e6 are refused unless a larger bound is declared.

- **Process-split resident** — gate/bee/bird subprocess with own input/output files and a validated receipt (role/name/pid/input hash); coordinator mints no votes. Separation of state/authority, not authentication (same host/user/code).
- **Measured fidelity** — route fidelity from estimate/outcome history, error capped at scale and shrunk by sample count; overrides any declared fidelity. Empty history is prior-only/declared, never measured. An aggregate blending bases is labelled mixed:<bases> with fidelity_basis_detail, never plain measured. History provenance is still declared.
- **Nursery parents** — omitted/None undeclared (roots empty), () declared origin, named parents derived copy, named+independent=True fresh measurement root. Snapshot v6 carries parents null; v5 refused.
- **Parents audit** — provenance receipt audit of every packet source's lineage declaration, guard-flagged included: parents_audit/parents_held per claim, parents_all_explicit/parents_held_count per packet. Explicit parents=[] origin, named parents copy, absent/null held undeclared.
- **Nursery decay (Gemini, Dec 21 2026)** — negative consolidate strength decays an edge toward zero (old * (1 + eta * strength)), never below; positive strength grows toward edge_cap. Edge weights are nonnegative everywhere: consolidate, supersede migration, replay, and snapshot validation ([0, edge_cap], negative refused even rehashed). Negative strength does not veto a shared-cue link.
- **Supersede-laundering rollback bound (Gemini Invariant 3, Dec 21 2026)** — rollback refuses a snapshot whose consumed_roots for any claim shrink below the transitive union of its superseded ancestors' consumed roots; the bound is structural and order-independent, so reordering supersede events cannot launder spent roots back to spendable.
- **Retrieve threshold point-of-use bound (Gemini Invariant 4, Dec 21 2026)** — retrieve() validates the effective margin_threshold (argument or stored) as finite in [0, 2] at the point of use; NaN/inf/out-of-range/non-number refused, so the blend abstention cannot be silently disabled by a bad threshold.
- **Disjoint-root supersede justification (Dec 21 2026)** — rollback justifies a claim's consumed roots by its own observations or by the recursive supersedes union (ancestors' observation roots and consumed roots); a root justified by neither is refused.
- **Tombstone resolve refusal (Gemini Invariant 2a, Dec 21 2026)** — resolve() on a superseded claim raises ValueError naming the canonical head, live and in rollback replay; a rehashed snapshot whose events resolve on a tombstone is refused, so a tombstone's retained dispute record cannot be cleared by forged history.
- **Working gate (Gemini Invariant 7e, Dec 21 2026)** — rollback refuses a working claim whose promotions are not exactly an int >= 1 (bool/float/str lookalikes are not counts) or whose Hopfield margin to an active rival is below the snapshot's threshold, stated as one gate at the working status; the final margin check and replay's promote gate remain as second and third layers. Close-rival caveat: honest low-margin states are quarantine/margin_demoted, never working; tombstones are not rivals; margin 0.0 at threshold 0.0 is not below it, and margin exactly at threshold passes.
- **Active-only fan (Invariant 2b, Dec 21 2026)** — the ACT-R fan counts claims through _active() only, the list every ranking path shares: a superseded tombstone's cue links dilute nobody's fan, and a successor counts once, only for cues its own observations carry.
- **Finite age gate (Dec 21 2026)** — NoHardDrive's max_age_days must be a finite number >= 0 or None; NaN, inf, negatives, bools and non-numbers are refused at construction, because a NaN age silently disables a staleness gate (every comparison False) and an infinite one never trips it.
- **Live-semantics rollback gate (Dec 21 2026)** — rollback's working-margin arm is the live _margin_veto run on the loaded state in a scratch Nursery, not a snapshot-geometry recomputation: one margin implementation for live code and rollback alike, so an honest post-promotion close-rival state (demoted live, quarantine in the snapshot) round-trips and a forged working-inside-margin state is refused by the same function that demotes live. Roots are pinned by the lineage recompute; named parents of rootless ancestors honestly yield empty roots.
- **Legacy snapshot migration (Dec 21 2026)** — migrate_legacy_snapshot() is the one explicit opt-in repair path for snapshots written by pre-fix code; rollback never calls it and stays reject-all. Six repairs only, each logged: clamp a negative edge weight to 0.0; demote a working status its own terms do not support (disputed if contradictions are carried, else quarantine; never an upgrade); drop tombstone edges and their edge_sources; dedup duplicate edge entries keeping the minimum weight; re-sort an edge list out of canonical order; re-fold stored labels through the current _label (fold unification, Dec 22 2026: each changed label logged as "refold_label"; a refold merging two distinct claim keys, observation ids or contradiction ids refuses, and a label already canonical -- including an "α" the old fold produced from a ᾳ spelling -- is left alone and logs nothing; a list the relabel puts out of order is put back, and a list already out of order or duplicated is refused, not tidied). The repaired snapshot must prove itself by rolling back into a scratch Nursery built from its own config; a hash mismatch, a version with no repair path, or any unrepairable residue refuses the migration whole, and the input snapshot is never mutated. The re-sort is logged as "resort_edges" (foldfix, Dec 21 2026) and counts as a repair because rollback refuses the unsorted list and accepts the sorted one; an empty action list means the migration changed nothing. Every refusal, malformed shapes included, is a ValueError starting "migration refused: " (seamfix, Dec 22 2026).
- **Canonical source/family identity (Dec 21 2026)** — NoHardDrive counts independence on the house fold (NFKD, Cf/Mn removed, ø/æ/œ/ß/đ/ł/þ/ð fold, casefold, whitespace collapsed), the Nursery's _label shape: "a", "a " and "A" are one source, and an empty or whitespace-only family label is no family — recorded, never a supporting witness, and it consumes neither quote nor id. The frozen instance refuses deletion as well as assignment (__delattr__ alongside __setattr__). Foldfix (Dec 21 2026): the fold also maps ħ→h and ŧ→t (the Nursery's _label does not yet). Seamfix (Dec 22 2026): each label carries two keys, one with the Greek iota subscript (U+0345) dropped and one with it written out as a full iota, and sharing either key is the same source: ᾳ matches both α and ΑΙ. Labels are grouped before counting, so α and ΑΙ are two sources alone and one when ᾳ is also present, in any search order. A label that is only an iota mark is empty. Fold unification (Dec 22 2026): the Nursery's _label now runs the same fold, as do Dot's _identity, the provenance gate's _identity/_norm_quote and swarm's _root_id -- every module's canonical string for a label is NoHardDrive's full key, byte-for-byte. A label that folds to nothing, a bare iota mark included, is empty: Nursery, Dot, the gate and swarm refuse it, and NoHardDrive never counts it as a family. The dual-key grouping stays a NoHardDrive counting policy on top of that shared naming: a stored Nursery label is a single string (the full key), so a plain-α source beside a ᾳ source is two roots in Nursery where NoHardDrive counts one witness group.
- **Dual-key counting (Dec 22 2026)** — every label has a bare key (iota subscript dropped) and a full key (written out). Roots, witnesses, birds, bees, families, edge sources and quotes are one if they share either key, linked spellings included; names use the full key alone. Authority (superseding, withdrawing a contradiction) needs a directly shared key. A merge can lower a claim and never raise one, whether it arrives by observation or supersession.
- **Order-independent margin arithmetic (Dec 21 2026)** — the Nursery's centroid and Hopfield-margin sums (in _centroids, hopfield_margin, and rollback's replay margin_veto) use math.fsum, which is exactly rounded: the margin a claim is promoted on live is the margin rollback recomputes, whatever order the observations were inserted in. Under naive left-to-right summation the two orders can differ in the last bits and straddle a threshold; fsum closes that class by construction.
