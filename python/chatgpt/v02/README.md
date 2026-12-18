# Community protocol harness v0.2

Run tests (Python 3.9+):

```bash
python -m unittest -v test_community.py
```

Optional demo:

```bash
export COMMUNITY_KEEPER_TOKEN='long-random-keeper-secret'
export COMMUNITY_WORKER_TOKEN='different-worker-secret'
python community.py
```

Workers may create claims and record evidence. Only the keeper capability may
change Audit Charter drawers or record investigation receipts. The actor is
authenticated by a secret capability token, not by a caller-supplied name.

Evidence with parent IDs inherits source ancestry from its parents. A chain
of paraphrases from one original source is one evidence family. Distinct
source roots are separate families. This is an ancestry heuristic, not proof
of real-world independence.

Security boundary: this is a local, single-process prototype. Anyone who can
modify the process, read its secrets, or write directly to SQLite can bypass
these checks. Production requires a trusted service boundary, authenticated
identities, append-only audit events, DB access controls, and independent
snapshot/hash verification. The receipt currently validates event structure
and keeper authority; it does not yet prove event IDs came from a trusted
execution service.
