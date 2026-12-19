# Community protocol harness v0.2

Run tests (Python 3.9+):

```bash
python -m unittest -v test_community.py
```

Optional demo:

```bash
export COMMUNITY_KEEPER_TOKEN='long-random-keeper-secret'
export COMMUNITY_WORKER_TOKEN='different-worker-secret'
export COMMUNITY_EXECUTION_TOKEN='separate-execution-secret'
python community.py
```

Workers may create claims and record evidence. Only the keeper capability may
change Audit Charter drawers or record investigation receipts. Drawer
authority is a keeper-signed transition chain (`drawer_transitions`), not the
mutable `claims.drawer` cache: `claim()` verifies the chain and reports
`raw_drawer`/`drawer_tampered`, so direct-SQL `UPDATE claims SET
drawer='proven'`, a forged claim row, or a forged transition cannot promote a
claim. Deleting transition rows can only roll the effective drawer back
toward `disputed`. Rotating the keeper token makes old transitions
unverifiable and therefore `disputed` (fail-closed); re-issue transitions
under the new keeper capability deliberately. Only the
separate execution capability may mint execution events. The actor is
authenticated by a secret capability token, not by a caller-supplied name.

An investigation receipt binds only authentic execution events: each event
must already exist in the registry, belong to the same claim, match its
registered kind/detail/time/content hash/signature exactly, and not have been
bound to an earlier investigation. Invented, cross-claim, altered, duplicate,
and replayed events are rejected. The stored receipt uses the registry's
canonical event payloads, not caller-supplied JSON. Receipts are also
keeper-signed at recording: `investigation(id)` re-verifies the exact
claim/question/events/result/time, every event signature, and every event's
binding back to that receipt. A direct-SQL forged receipt, a tampered result,
or an unbound event reads `verified: False`, never as a genuine receipt.

Evidence recorded through the authorized API is signed over its exact
claim, worker label, content, source, parents, time, and actor role.
`evidence(id)` returns only rows whose signature verifies;
`evidence_families()` fails closed on unsigned, forged, or tampered evidence
or ancestry, and forged evidence cannot become a parent. Evidence with
parent IDs inherits source ancestry from its parents. A chain of paraphrases
from one original source is one evidence family. Distinct source roots are
separate families. This is an ancestry heuristic, not proof of real-world
independence, and a signature proves authorized recording inside this
registry, not that the evidence content is true.

Security boundary: this is a local, single-process prototype. Direct SQLite
writes can no longer promote a drawer or mint verifying evidence/receipts
without the keeper capability, but anyone who can modify the process or read
its secrets can extract that capability, and direct DB writes can still
delete/roll back rows or deny service. Legacy unsigned evidence/receipts do
not verify. Production requires a trusted service boundary, authenticated
identities, append-only audit events, DB access controls, and independent
snapshot/hash verification. Event binding proves an event was issued by the
holder of the execution capability and was not altered or replayed inside
this registry; it does not prove the external search/fetch/computation the
event describes truly happened. That requires the execution capability to
live in a trusted service that mints events only from observed executions.
