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
change Audit Charter drawers or record investigation receipts. Only the
separate execution capability may mint execution events. The actor is
authenticated by a secret capability token, not by a caller-supplied name.

An investigation receipt binds only authentic execution events: each event
must already exist in the registry, belong to the same claim, match its
registered kind/detail/time/content hash/signature exactly, and not have been
bound to an earlier investigation. Invented, cross-claim, altered, duplicate,
and replayed events are rejected. The stored receipt uses the registry's
canonical event payloads, not caller-supplied JSON.

Evidence with parent IDs inherits source ancestry from its parents. A chain
of paraphrases from one original source is one evidence family. Distinct
source roots are separate families. This is an ancestry heuristic, not proof
of real-world independence.

Security boundary: this is a local, single-process prototype. Anyone who can
modify the process, read its secrets, or write directly to SQLite can bypass
these checks. Production requires a trusted service boundary, authenticated
identities, append-only audit events, DB access controls, and independent
snapshot/hash verification. Event binding proves an event was issued by the
holder of the execution capability and was not altered or replayed inside
this registry; it does not prove the external search/fetch/computation the
event describes truly happened. That requires the execution capability to
live in a trusted service that mints events only from observed executions.
