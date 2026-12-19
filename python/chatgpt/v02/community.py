"""Community protocol harness v0.2.

Drawer authority is a keeper-signed transition chain, not the mutable
claims.drawer cache: direct-SQL promotion is ignored (fail-closed).
Still a local prototype: direct DB/process/secret access can delete or
roll back transitions, forge other tables, or extract capabilities.
"""
import hashlib, hmac, json, os, sqlite3, uuid
from datetime import datetime, timezone

DRAWERS = {"proven", "working-but-certified", "disputed", "refused"}

def now():
    return datetime.now(timezone.utc).isoformat()

def uid(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)

class AuthorizationError(PermissionError):
    pass

class Community:
    def __init__(self, db_path="community.db", keeper_token=None,
                 worker_tokens=None, execution_token=None):
        keeper_token = keeper_token or os.environ.get("COMMUNITY_KEEPER_TOKEN")
        if not keeper_token:
            raise ValueError("Provide keeper_token or COMMUNITY_KEEPER_TOKEN")
        execution_token = (execution_token or
                           os.environ.get("COMMUNITY_EXECUTION_TOKEN"))
        self.keeper_hash = digest(keeper_token)
        self._drawer_key = hashlib.sha256(
            ("drawer-transition:" + keeper_token).encode()).digest()
        self.db_path = db_path
        self.worker_hashes = {digest(t) for t in (worker_tokens or [])}
        # Separate capability: only the execution service may mint events.
        # Without it, issuance is disabled and no receipt can verify.
        self.execution_hash = digest(execution_token) if execution_token else None
        self._execution_key = (hashlib.sha256(
            ("execution-event:" + execution_token).encode()).digest()
            if execution_token else None)
        self._db = sqlite3.connect(db_path)
        self._db.row_factory = sqlite3.Row
        self._db.executescript("""
        CREATE TABLE IF NOT EXISTS claims(
          id TEXT PRIMARY KEY, proposition TEXT NOT NULL,
          drawer TEXT NOT NULL, created TEXT NOT NULL, updated TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS evidence(
          id TEXT PRIMARY KEY, claim_id TEXT NOT NULL, worker TEXT NOT NULL,
          content TEXT NOT NULL, source_id TEXT, parent_ids TEXT NOT NULL,
          created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS investigations(
          id TEXT PRIMARY KEY, claim_id TEXT NOT NULL, question TEXT NOT NULL,
          events TEXT NOT NULL, result TEXT NOT NULL, created TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS drawer_transitions(
          id TEXT PRIMARY KEY, claim_id TEXT NOT NULL, drawer TEXT NOT NULL,
          created TEXT NOT NULL, prev_signature TEXT NOT NULL,
          signature TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS execution_events(
          id TEXT PRIMARY KEY, claim_id TEXT NOT NULL, kind TEXT NOT NULL,
          detail TEXT NOT NULL, created TEXT NOT NULL,
          content_hash TEXT NOT NULL, signature TEXT NOT NULL,
          investigation_id TEXT UNIQUE);
        """)
        self._db.commit()

    def _role(self, token):
        if not isinstance(token, str) or not token:
            return None
        value = digest(token)
        if hmac.compare_digest(value, self.keeper_hash):
            return "keeper"
        if any(hmac.compare_digest(value, x) for x in self.worker_hashes):
            return "worker"
        if self.execution_hash and hmac.compare_digest(value, self.execution_hash):
            return "execution"
        return None

    def _authorize(self, token, roles):
        role = self._role(token)
        if role not in roles:
            raise AuthorizationError(f"Required role: {', '.join(sorted(roles))}")
        return role

    def _sign_transition(self, payload):
        return hmac.new(self._drawer_key, canonical(payload).encode(),
                        hashlib.sha256).hexdigest()

    def _verified_drawer(self, claim_id):
        """Return (drawer, last_signature, saw_invalid).

        Only a keeper-signed chain counts. The claims.drawer column is a
        cache for display/legacy readers and is never authoritative, so
        UPDATE claims SET drawer='proven' cannot promote a claim. Forged
        transition rows are skipped; deleting rows can only roll the
        effective drawer back toward 'disputed', never promote it.
        """
        drawer, prev, invalid = "disputed", "", False
        for row in self._db.execute(
                "SELECT * FROM drawer_transitions WHERE claim_id=? "
                "ORDER BY rowid", (claim_id,)):
            payload = {"id": row["id"], "claim_id": row["claim_id"],
                       "drawer": row["drawer"], "created": row["created"],
                       "prev_signature": row["prev_signature"]}
            if (row["drawer"] not in DRAWERS
                    or row["prev_signature"] != prev
                    or not hmac.compare_digest(
                        row["signature"], self._sign_transition(payload))):
                invalid = True
                continue
            drawer, prev = row["drawer"], row["signature"]
        return drawer, prev, invalid

    def _append_transition(self, claim_id, drawer, stamp):
        _, prev, _ = self._verified_drawer(claim_id)
        payload = {"id": uid("drawer"), "claim_id": claim_id,
                   "drawer": drawer, "created": stamp,
                   "prev_signature": prev}
        signature = self._sign_transition(payload)
        self._db.execute(
            "INSERT INTO drawer_transitions VALUES(?,?,?,?,?,?)",
            (payload["id"], claim_id, drawer, stamp, prev, signature))
        return signature

    def create_claim(self, proposition, actor_token):
        self._authorize(actor_token, {"keeper", "worker"})
        claim_id, stamp = uid("claim"), now()
        try:
            self._db.execute("INSERT INTO claims VALUES(?,?,?,?,?)",
                            (claim_id, proposition, "disputed", stamp, stamp))
            self._append_transition(claim_id, "disputed", stamp)
        except Exception:
            self._db.rollback()
            raise
        self._db.commit()
        return claim_id

    def record_evidence(self, claim_id, worker, content, actor_token,
                        source_id=None, parent_ids=None):
        self._authorize(actor_token, {"keeper", "worker"})
        parents = parent_ids or []
        for parent in parents:
            row = self._db.execute(
                "SELECT claim_id FROM evidence WHERE id=?", (parent,)
            ).fetchone()
            if row is None or row["claim_id"] != claim_id:
                raise ValueError(f"Invalid parent evidence: {parent}")
        evidence_id = uid("ev")
        self._db.execute("INSERT INTO evidence VALUES(?,?,?,?,?,?,?)",
                        (evidence_id, claim_id, worker, content, source_id,
                         json.dumps(parents), now()))
        self._db.commit()
        return evidence_id

    def update_claim_drawer(self, claim_id, drawer, actor_token):
        """Keeper-only drawer change, recorded as a signed transition.

        The claims.drawer cache is updated in the same transaction, but
        authority is the transition chain verified by claim().
        """
        self._authorize(actor_token, {"keeper"})
        if drawer not in DRAWERS:
            raise ValueError(f"Invalid Audit Charter drawer: {drawer}")
        if self._db.execute("SELECT 1 FROM claims WHERE id=?",
                            (claim_id,)).fetchone() is None:
            raise KeyError(f"Unknown claim: {claim_id}")
        stamp = now()
        try:
            self._append_transition(claim_id, drawer, stamp)
            self._db.execute(
                "UPDATE claims SET drawer=?, updated=? WHERE id=?",
                (drawer, stamp, claim_id))
        except Exception:
            self._db.rollback()
            raise
        self._db.commit()

    def _event_payload(self, row):
        return {
            "event_id": row["id"],
            "claim_id": row["claim_id"],
            "kind": row["kind"],
            "detail": json.loads(row["detail"]),
            "created": row["created"],
            "content_hash": row["content_hash"],
            "signature": row["signature"],
        }

    def _sign_event(self, unsigned):
        return hmac.new(self._execution_key, canonical(unsigned).encode(),
                        hashlib.sha256).hexdigest()

    def record_execution_event(self, claim_id, kind, detail, actor_token):
        """Mint an authentic execution event.

        Only the separate execution capability may call this. The returned
        payload is claim-bound, content-hashed and HMAC-signed; a receipt
        later accepts that exact payload once. This proves issuance by the
        execution capability, not that an external act truly happened.
        """
        self._authorize(actor_token, {"execution"})
        if not isinstance(kind, str) or not kind.strip():
            raise ValueError("Execution event kind is required")
        try:
            detail_json = canonical(detail)
        except (TypeError, ValueError) as exc:
            raise ValueError("Execution event detail must be JSON data") from exc
        if self._db.execute("SELECT 1 FROM claims WHERE id=?",
                           (claim_id,)).fetchone() is None:
            raise KeyError(f"Unknown claim: {claim_id}")
        unsigned = {
            "event_id": uid("event"),
            "claim_id": claim_id,
            "kind": kind,
            "detail": json.loads(detail_json),
            "created": now(),
        }
        unsigned["content_hash"] = hashlib.sha256(
            canonical(unsigned).encode()).hexdigest()
        event = dict(unsigned, signature=self._sign_event(unsigned))
        self._db.execute(
            "INSERT INTO execution_events VALUES(?,?,?,?,?,?,?,NULL)",
            (event["event_id"], claim_id, kind, detail_json,
             event["created"], event["content_hash"], event["signature"]))
        self._db.commit()
        return event

    def record_investigation(self, claim_id, question, events, result, actor_token):
        self._authorize(actor_token, {"keeper"})
        if not events:
            raise ValueError("No execution events: investigation unverified")
        if self._db.execute("SELECT 1 FROM claims WHERE id=?",
                           (claim_id,)).fetchone() is None:
            raise KeyError(f"Unknown claim: {claim_id}")
        supplied_ids = [event.get("event_id") if isinstance(event, dict)
                        else None for event in events]
        if len(supplied_ids) != len(set(supplied_ids)):
            raise ValueError("Duplicate execution event IDs")
        ids, canonical_events = [], []
        for event in events:
            if not isinstance(event, dict) or not event.get("event_id"):
                raise ValueError("Each event needs an event_id")
            event_id = event["event_id"]
            ids.append(event_id)
            row = self._db.execute(
                "SELECT * FROM execution_events WHERE id=?",
                (event_id,)).fetchone()
            if row is None:
                raise ValueError(f"Invented execution event: {event_id}")
            if row["claim_id"] != claim_id:
                raise ValueError(
                    f"Cross-claim execution event: {event_id}")
            if row["investigation_id"] is not None:
                raise ValueError(
                    f"Execution event already bound: {event_id}")
            registered = self._event_payload(row)
            unsigned = {k: registered[k] for k in
                        ("event_id", "claim_id", "kind", "detail",
                         "created", "content_hash")}
            if (not self._execution_key or
                    not hmac.compare_digest(
                        registered["signature"], self._sign_event(unsigned))):
                raise ValueError(
                    f"Unauthentic execution event: {event_id}")
            if event != registered:
                raise ValueError(f"Altered execution event: {event_id}")
            canonical_events.append(registered)
        inv = uid("inv")
        try:
            self._db.execute("INSERT INTO investigations VALUES(?,?,?,?,?,?)",
                            (inv, claim_id, question,
                             canonical(canonical_events), result, now()))
            for event_id in ids:
                cur = self._db.execute(
                    "UPDATE execution_events SET investigation_id=? "
                    "WHERE id=? AND investigation_id IS NULL",
                    (inv, event_id))
                if cur.rowcount != 1:
                    raise ValueError(
                        f"Execution event already bound: {event_id}")
        except Exception:
            self._db.rollback()
            raise
        self._db.commit()
        return inv

    def _roots(self, evidence_id, visiting=None, memo=None):
        visiting, memo = visiting or set(), memo or {}
        if evidence_id in memo:
            return set(memo[evidence_id])
        if evidence_id in visiting:
            raise ValueError("Evidence ancestry cycle detected")
        row = self._db.execute(
            "SELECT source_id,parent_ids FROM evidence WHERE id=?",
            (evidence_id,)).fetchone()
        if row is None:
            raise ValueError(f"Unknown evidence: {evidence_id}")
        visiting.add(evidence_id)
        parents = json.loads(row["parent_ids"])
        roots = set()
        if parents:
            for parent in parents:
                roots.update(self._roots(parent, visiting, memo))
        elif row["source_id"]:
            roots.add(row["source_id"])
        else:
            roots.add(f"unrooted:{evidence_id}")
        visiting.remove(evidence_id)
        memo[evidence_id] = sorted(roots)
        return roots

    def evidence_families(self, evidence_ids):
        groups = {}
        for eid in evidence_ids:
            signature = tuple(sorted(self._roots(eid)))
            groups.setdefault(signature, []).append(eid)
        return [{"source_roots": list(k), "evidence_ids": v}
                for k, v in sorted(groups.items())]

    def claim(self, claim_id):
        row = self._db.execute("SELECT * FROM claims WHERE id=?", (claim_id,)).fetchone()
        if row is None:
            return None
        result = dict(row)
        drawer, _, invalid = self._verified_drawer(claim_id)
        result["raw_drawer"] = result["drawer"]
        result["drawer"] = drawer
        result["drawer_tampered"] = invalid or result["raw_drawer"] != drawer
        return result

    def close(self):
        self._db.close()

if __name__ == "__main__":
    keeper = os.environ["COMMUNITY_KEEPER_TOKEN"]
    worker = os.environ["COMMUNITY_WORKER_TOKEN"]
    execution = os.environ["COMMUNITY_EXECUTION_TOKEN"]
    app = Community("community.db", keeper, [worker], execution)
    claim = app.create_claim("Example proposition", worker)
    e1 = app.record_evidence(claim, "researcher", "Original", worker,
                             source_id="source-A")
    e2 = app.record_evidence(claim, "worker-B", "Paraphrase", worker,
                             parent_ids=[e1])
    e3 = app.record_evidence(claim, "worker-C", "Paraphrase again", worker,
                             parent_ids=[e2])
    event = app.record_execution_event(
        claim, "search", {"query": "example proposition"}, execution)
    inv = app.record_investigation(
        claim, "Was it searched?", [event], "unresolved", keeper)
    print("Claim:", claim, app.claim(claim)["drawer"])
    print("Families:", app.evidence_families([e1, e2, e3]))
    print("Investigation:", inv, "bound event:", event["event_id"])
    app.close()
