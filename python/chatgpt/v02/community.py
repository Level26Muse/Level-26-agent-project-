"""Community protocol harness v0.2.
Local prototype only; not a security boundary against direct DB/process access.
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

class AuthorizationError(PermissionError):
    pass

class Community:
    def __init__(self, db_path="community.db", keeper_token=None, worker_tokens=None):
        keeper_token = keeper_token or os.environ.get("COMMUNITY_KEEPER_TOKEN")
        if not keeper_token:
            raise ValueError("Provide keeper_token or COMMUNITY_KEEPER_TOKEN")
        self.keeper_hash = digest(keeper_token)
        self.worker_hashes = {digest(t) for t in (worker_tokens or [])}
        self.db = sqlite3.connect(db_path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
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
        """)
        self.db.commit()

    def _role(self, token):
        if not isinstance(token, str) or not token:
            return None
        value = digest(token)
        if hmac.compare_digest(value, self.keeper_hash):
            return "keeper"
        if any(hmac.compare_digest(value, x) for x in self.worker_hashes):
            return "worker"
        return None

    def _authorize(self, token, roles):
        role = self._role(token)
        if role not in roles:
            raise AuthorizationError(f"Required role: {', '.join(sorted(roles))}")
        return role

    def create_claim(self, proposition, actor_token):
        self._authorize(actor_token, {"keeper", "worker"})
        claim_id, stamp = uid("claim"), now()
        self.db.execute("INSERT INTO claims VALUES(?,?,?,?,?)",
                        (claim_id, proposition, "disputed", stamp, stamp))
        self.db.commit()
        return claim_id

    def record_evidence(self, claim_id, worker, content, actor_token,
                        source_id=None, parent_ids=None):
        self._authorize(actor_token, {"keeper", "worker"})
        parents = parent_ids or []
        for parent in parents:
            row = self.db.execute(
                "SELECT claim_id FROM evidence WHERE id=?", (parent,)
            ).fetchone()
            if row is None or row["claim_id"] != claim_id:
                raise ValueError(f"Invalid parent evidence: {parent}")
        evidence_id = uid("ev")
        self.db.execute("INSERT INTO evidence VALUES(?,?,?,?,?,?,?)",
                        (evidence_id, claim_id, worker, content, source_id,
                         json.dumps(parents), now()))
        self.db.commit()
        return evidence_id

    def update_claim_drawer(self, claim_id, drawer, actor_token):
        self._authorize(actor_token, {"keeper"})
        if drawer not in DRAWERS:
            raise ValueError(f"Invalid Audit Charter drawer: {drawer}")
        cur = self.db.execute(
            "UPDATE claims SET drawer=?, updated=? WHERE id=?",
            (drawer, now(), claim_id))
        if cur.rowcount != 1:
            self.db.rollback()
            raise KeyError(f"Unknown claim: {claim_id}")
        self.db.commit()

    def record_investigation(self, claim_id, question, events, result, actor_token):
        self._authorize(actor_token, {"keeper"})
        if not events:
            raise ValueError("No execution events: investigation unverified")
        ids = []
        for event in events:
            if not isinstance(event, dict) or not event.get("event_id"):
                raise ValueError("Each event needs an event_id")
            ids.append(event["event_id"])
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate execution event IDs")
        if self.db.execute("SELECT 1 FROM claims WHERE id=?", (claim_id,)).fetchone() is None:
            raise KeyError(f"Unknown claim: {claim_id}")
        inv = uid("inv")
        self.db.execute("INSERT INTO investigations VALUES(?,?,?,?,?,?)",
                        (inv, claim_id, question, json.dumps(events), result, now()))
        self.db.commit()
        return inv

    def _roots(self, evidence_id, visiting=None, memo=None):
        visiting, memo = visiting or set(), memo or {}
        if evidence_id in memo:
            return set(memo[evidence_id])
        if evidence_id in visiting:
            raise ValueError("Evidence ancestry cycle detected")
        row = self.db.execute(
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
        row = self.db.execute("SELECT * FROM claims WHERE id=?", (claim_id,)).fetchone()
        return dict(row) if row else None

    def close(self):
        self.db.close()

if __name__ == "__main__":
    keeper = os.environ["COMMUNITY_KEEPER_TOKEN"]
    worker = os.environ["COMMUNITY_WORKER_TOKEN"]
    app = Community("community.db", keeper, [worker])
    claim = app.create_claim("Example proposition", worker)
    e1 = app.record_evidence(claim, "researcher", "Original", worker,
                             source_id="source-A")
    e2 = app.record_evidence(claim, "worker-B", "Paraphrase", worker,
                             parent_ids=[e1])
    e3 = app.record_evidence(claim, "worker-C", "Paraphrase again", worker,
                             parent_ids=[e2])
    print("Claim:", claim, app.claim(claim)["drawer"])
    print("Families:", app.evidence_families([e1, e2, e3]))
    app.close()
