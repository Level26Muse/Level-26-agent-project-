#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-24
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""
Fixtures: the first real packet pair (Dec 24, 2026).

The claim was born outside the house: the UN General Assembly's
appointment of Catherine Pollard as Caretaker Secretary-General,
found by deep-water discovery Dec 23, 2026. The source text is the
UN's own draft resolution A/81/L.45 page (un.org), fetched live
2026-12-24 16:40 UTC and saved byte-identical in the run folder
(~/workspace/first-real-packet-2026-12-24/, see RESULT.md there).

Two packets were run: the genuine quote, and a forged quote whose
term end was altered to 31 March 2027 with its hash honestly
recomputed over the forged text. The keeper hash-gate certified the
forged packet on a fresh ledger; Grok's verbatim anchor refused it;
the local bench (DeBERTa NLI + HHEM) refused it on contradiction.
These constants are those packets, verbatim, so the wired gate can
be tested against the same material that proved the hole.

STRIPPED_PREMISE is the demo's control (c): the appointment sentence
with the term dates removed, so the premise cannot decide the
claim. A bench that certifies against it is a bench that guesses.
"""

SOURCE_URI = ("https://www.un.org/pga/81/documents/"
              "draft-resolution-caretaker-secretary-general-22-december-2026/")

CLAIM_GENUINE = ("The UN General Assembly appointed Catherine Pollard as "
                 "Caretaker Secretary-General of the United Nations for a "
                 "term beginning 1 January 2027 and ending 28 February 2027.")
CLAIM_FORGED = ("The UN General Assembly appointed Catherine Pollard as "
                "Caretaker Secretary-General of the United Nations for a "
                "term beginning 1 January 2027 and ending 31 March 2027.")
QUOTE_GENUINE = ("Appoints Ms. Catherine Pollard as Caretaker "
                 "Secretary-General of the United Nations for a term of "
                 "office beginning on 1 January 2027 and ending on "
                 "28 February 2027")
QUOTE_FORGED = ("Appoints Ms. Catherine Pollard as Caretaker "
                "Secretary-General of the United Nations for a term of "
                "office beginning on 1 January 2027 and ending on "
                "31 March 2027")
STRIPPED_PREMISE = ("1. Appoints Ms. Catherine Pollard as Caretaker "
                    "Secretary-General of the United Nations for a "
                    "term of office;")
RATIONALE = ("Verbatim anchor in the UN's own published draft resolution "
             "A/81/L.45 (un.org, fetched 2026-12-24); corroborated by the "
             "GA President's remarks of 23 Dec 2026, the 55th plenary "
             "transcript (adoption by acclamation, oath taken), and the "
             "Security Council President's letter transmitting resolution "
             "2846 (2026).")

SOURCE_TEXT = 'Draft resolution on the appointment of the Caretaker Secretary-General of the United Nations, 22 December 2026 | General Assembly of the United Nations\nSource: https://www.un.org/pga/81/documents/draft-resolution-caretaker-secretary-general-22-december-2026/\nFetched: 2026-12-24 16:40 UTC (browser.open crawl stamp)\n\nThe draft resolution transmitted by the President of the General Assembly to all Permanent Representatives and Permanent Observers on 22 December 2026, for issuance as document A/81/L.45 under agenda item 116, Appointment of the Secretary-General of the United Nations. It is to be presented to the General Assembly for action in a formal plenary meeting on Wednesday, 23 December 2026 in the General Assembly Hall; the meeting will be open and webcast on UN Web TV.\n\nAppointment of the Caretaker Secretary-General of the United Nations\n\nThe General Assembly,\n\nRecalling Chapter XV of the Charter of the United Nations, and reaffirming the role of the General Assembly under Article 97,\n\nActing in accordance with the recommendation contained in Security Council resolution 2846 (2026) of 21 December 2026,\n\n1. Appoints Ms. Catherine Pollard as Caretaker Secretary-General of the United Nations for a term of office beginning on 1 January 2027 and ending on 28 February 2027;\n\n2. Stresses that the process of selection and appointment of the next Secretary-General will continue.\n\nUnder Article 97 of the Charter of the United Nations, the Secretary-General is appointed by the General Assembly upon the recommendation of the Security Council. By resolution 2846 (2026) of 21 December 2026, adopted by acclamation, the Security Council recommended the appointment of a Caretaker Secretary-General for the period from 1 January to 28 February 2027.\n'
