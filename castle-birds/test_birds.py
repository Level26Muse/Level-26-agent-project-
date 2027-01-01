"""Pins for the Determine and Reply birds. Run: python3 test_birds.py"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import determine_bird
import reply_bird

checks = 0
fails = []


def check(name, cond):
    global checks
    checks += 1
    if not cond:
        fails.append(name)
        print(f"FAIL {name}")


# --- Determine: the street's real Frankenstein catch, taught terms ---
FRANK_HITS = [
    {"identifier": "1915-weekly-jeffersonian",
     "title": "1915 09 02 Weekly Jeffersonian By Tom Watson Volume 12",
     "creator": "", "date": "1915"},
    {"identifier": "monsterstoryofyo0000arno",
     "title": "Monster : the story of young Mary Shelley",
     "creator": "Arnold, M. R. (Mark R.)", "date": "2017-01-01"},
    {"identifier": "movies_20191031", "title": "Movies 2019 10 31",
     "creator": "", "date": "2019"},
]
TAUGHT = {"question": "Who wrote Frankenstein, and in what year was it "
                      "first published?",
          "terms": ["wrote", "frankenstein", "year", "first", "published",
                    "mary shelley", "1818"],
          "names": [], "phrases": [], "years": []}
r = determine_bird.rank_hits(TAUGHT, FRANK_HITS, record=False)
check("shelley biography ranked first",
      r[0]["hit"]["identifier"] == "monsterstoryofyo0000arno")
check("newspaper not first",
      r[-1]["hit"]["identifier"] != "monsterstoryofyo0000arno"
      and r[0]["hit"]["identifier"] != "1915-weekly-jeffersonian")
check("every determination shows its reasons",
      all(x["reasons"] for x in r))
check("taught term named in the reasons",
      any("mary shelley" in reason for reason in r[0]["reasons"]))

# --- Determine: a name in the title beats a bare catch ---
JANSKY_HITS = [
    {"identifier": "arxiv-1209", "title": "Precise Identifications of "
     "Submillimeter Galaxies", "creator": "", "date": "2012"},
    {"identifier": "jansky-bio", "title": "Karl Jansky and the discovery "
     "of cosmic radio waves", "creator": "", "date": "1986"},
]
SORTED_J = {"question": "What did Karl Jansky discover in 1931?",
            "terms": ["karl", "jansky", "discover", "1931"],
            "names": ["Karl Jansky"], "phrases": [], "years": ["1931"]}
r = determine_bird.rank_hits(SORTED_J, JANSKY_HITS, record=False)
check("name-titled hit first", r[0]["hit"]["identifier"] == "jansky-bio")

# --- Determine: a list-valued creator must not crash the ranking ---
r = determine_bird.rank_hits(
    TAUGHT,
    [{"identifier": "multi", "title": "Frankenstein",
      "creator": ["Shelley, Mary", "Other, A."], "date": "1831"}],
    record=False)
check("list creator ranked without crashing", len(r) == 1)

# --- Determine: a lesson demotes ---
with tempfile.TemporaryDirectory() as td:
    lp = Path(td) / "lessons.json"
    lp.write_text(json.dumps(
        {"demote_patterns": ["weekly jeffersonian"]}))
    old = determine_bird.LESSONS_PATH
    determine_bird.LESSONS_PATH = lp
    try:
        r = determine_bird.rank_hits(TAUGHT, FRANK_HITS, record=False)
    finally:
        determine_bird.LESSONS_PATH = old
news = [x for x in r if x["hit"]["identifier"] == "1915-weekly-jeffersonian"][0]
check("demotion lesson bites", any("demotion" in x for x in news["reasons"]))

# --- Reply: passage finding ---
TEXT = ("The mill stood by the river for a hundred years and ground "
        "corn for three parishes. " * 3
        + "Karl Jansky, an engineer at Bell Laboratories, discovered "
          "that the static hiss in his antenna came from the centre of "
          "the Milky Way, keeping sidereal time. "
        + "The miller kept his books in a hand like copperplate. " * 3)
p = reply_bird.find_passage(TEXT, ["karl", "jansky", "discover", "1931"])
check("passage found", p is not None and "Jansky" in p
      and "Milky Way" in p)
check("no terms, no passage",
      reply_bird.find_passage(TEXT, ["zzzz", "qqqq"]) is None)

# --- Reply: quote verification strikes invention ---
PACKET = "The packet says: Karl Jansky discovered radio waves from space."
DRAFT = ('The debate holds: "Karl Jansky discovered radio waves from '
         'space" and also "Jansky won the Nobel Prize in 1936".')
carried, struck = reply_bird.verify_quotes(DRAFT, PACKET)
check("true quote carried", len(carried) == 1)
check("invented quote struck", len(struck) == 1
      and "Nobel" in struck[0])

# --- Reply: composition ---
a = reply_bird.compose("What did Karl Jansky discover in 1931?",
                       SORTED_J, PACKET, fetched_text=TEXT,
                       source_label="test text", council_reply=DRAFT,
                       record=False)
check("answer quotes the passage", "Milky Way" in a)
check("answer names the struck quote", "Nobel" in a and "Struck" in a)
a2 = reply_bird.compose("An unanswerable question?", {"terms": ["zzzz"]},
                        "", fetched_text=None, record=False)
check("empty record answered plainly", "Not in the record" in a2)

print(f"test_birds: {checks} checks, "
      f"{'ALL PASS' if not fails else f'{len(fails)} FAILED: {fails}'}")
sys.exit(1 if fails else 0)
