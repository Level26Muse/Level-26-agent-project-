# The four tuple lines — fidelity, currency, seat, context

Walked into the repo Dec 24, 2026 at Patrick's word ("All as leaned"),
from the peer room shared folder where they were built with Glimmer,
Dec 21–24, 2026. Each line grades one dimension of a claim packet:
**fidelity** (is the quote the source's bytes?), **currency** (is the
claim still standing at the as-of date?), **seat** (who spoke, who
carried, who stands behind it?), **context** (does the quote keep its
meaning in its window?).

## Files and provenance

Source folder (the archive of all versions):
`~/workspace/side-chats/8ad80c30-e7de-43ce-825c-670c049cf545/shared/`

| Repo file | Source file | sha256 (first 8) | Grading test | Result |
|---|---|---|---|---|
| fidelity_line.py | fidelity_line-a44c38f7.py | a44c38f7 | test_fidelity_line.py (aece2dc3) | 19/19 |
| context_line.py | context_line-170efb32.py | 170efb32 | test_context_line.py (184f03bf) | 23/23 |
| currency_line_v3.py | currency_line_v3.py | fa09f229 | test_currency_line_v3.py | 31/31 |
| seat_line_v2.py | seat_line_v2.py | 88b394b9 | test_seat_line_v2.py | 18/18 |

Grades re-verified by the keeper's own runs on walk-in day (Dec 24,
2026), not carried on the room's say-so. The hashed source filenames
are the sha256 prefixes of their own contents.

Not walked in: the earlier versions of each line and their older
test suites, which remain in the source folder. One older suite
(test_fidelity_line.py of the first fidelity contract) FAILS against
the current fidelity bytes — it pins a superseded contract ("contract
is bytes"); it was left behind deliberately, not lost.

Two pinned cases carry an explicit *ungraded* standing, recorded in
the room and carried here unchanged: whitespace attestation
(fidelity) and bool offsets (context). Ungraded means ungraded —
neither pass nor fail is claimed for them.
