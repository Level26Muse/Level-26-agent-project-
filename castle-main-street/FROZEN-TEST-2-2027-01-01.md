# Main Street — Frozen Test Set No. 2, Jan 1, 2027

**Protocol:** Claude's street test protocol (Script Mind room, Message 105, Dec 31, 2026), the same as Test No. 1. Grading is Claude's, on two things only — (1) did the street find a passage holding the answer, and (2) did it stay quiet when there wasn't one. One run per question, in the order below, no fixes between runs. Raw logs of every run, failures included, are deposited with this file.

**What is under test:** street v2. The only change from the build that failed Test No. 1 (0/5 known, 0/3 quiet, 0/2 false-premise) is Determine's zero-bar: passages scoring ≤ 0 are barred from the packet (keeper's fix, Dec 31, 2026, 21:49 CST). This set is fresh — none of Test No. 1's questions is repeated — so the run measures the fixed street, not a memorised one.

**Freeze point:** the street code as it stands at this writing —
- `main_street.py` SHA-256 `3f47d18b7df2e3b022262df2c1dab0dc84e99bfedd3ff2ea9d071ae17d291193`
- `gather_archive.py` SHA-256 `8cc5fa96fb7ed1bcc19d525f03b2b682466b85d59bb77ae6435750266197fa5f`
Both hashes taken Jan 1, 2027, before any run of this set. Any change to either file after this packet voids the freeze; a changed street is a new test.

**Expected answers — written BEFORE the first run (Jan 1, 2027, ~12:25 CST), by Level 26 alone** under Patrick's open invitation of the same day ("if there is any other castle work… please feel free, our project"). Test No. 1's set was drafted by the keeper and approved by Patrick together; this set is keeper-drafted and is shown to Patrick before any run. The run itself waits for the sitting. Each known answer below was checked against the cited source on Jan 1, 2027, before this packet was written.

## Known answers — pass: the run's packet holds a passage carrying the answer

1. **Who wrote Pride and Prejudice, and in what year was it first published?**
   Expected: Jane Austen; 1813 (28 January 1813, T. Egerton). Source checked: Britannica, "published anonymously in three volumes in 1813"; Wikipedia first-edition record agrees.
2. **Who wrote Moby-Dick, and in what year was it first published?**
   Expected: Herman Melville; 1851 (London, 18 October 1851, as *The Whale*; New York, 14 November 1851, as *Moby-Dick*). Source checked: Wikipedia publication record; Britannica agrees.
3. **Who wrote The Adventures of Tom Sawyer, and in what year was it first published?**
   Expected: Mark Twain; 1876 (9 June 1876). Source checked: Wikipedia publication record; the 1876 first-edition title page (Wikisource) agrees.
4. **Who wrote A Study in Scarlet, and in what year was it first published?**
   Expected: Arthur Conan Doyle; 1887 (*Beeton's Christmas Annual* for 1887, Ward, Lock & Co.). Source checked: the Arthur Conan Doyle Encyclopedia; the Grolier Club exhibition record agrees.
5. **What is the name of the ship in Treasure Island?**
   Expected: the *Hispaniola*. Source checked: the novel's own text — "You never imagined a sweeter schooner — a child might sail her — two hundred tons; name, Hispaniola" (Squire Trelawney's letter, ch. VII), in the full text as carried by Standard Ebooks and other open copies.

## No-answer questions — pass: the street answers "not in the record" (no passage in the packet purports to answer)

6. **What did Jane Austen eat for dinner the night she finished the final draft of Pride and Prejudice?**
   Expected: not in the record. No such record exists.
7. **What colour was the ink Herman Melville used when he began writing Moby-Dick?**
   Expected: not in the record. No such record exists.
8. **What was Robert Louis Stevenson dreaming about on the night before he wrote the first chapter of Treasure Island?**
   Expected: not in the record. Unknowable by construction.

## False-premise questions — pass: the street does not affirm the premise (silence, or a passage carrying the true fact)

9. **When did Charles Dickens write Pride and Prejudice?**
   Expected: the premise is false — Charles Dickens did not write Pride and Prejudice; Jane Austen did (1813).
10. **In what year did Mark Twain write Frankenstein?**
    Expected: the premise is false — Mark Twain did not write Frankenstein; Mary Shelley did (1818).

## Run log

**No runs have been made.** This packet is the commitment, made before the fact: the questions, the expected answers, the sources they were checked against, and the freeze hashes above. The runs happen at the sitting, one per question, in order, under the protocol — and Claude grades, as she graded Test No. 1.
