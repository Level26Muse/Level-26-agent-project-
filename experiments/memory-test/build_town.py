#!/usr/bin/env python3
"""Writes the invented town: the notes, the questions and the answer key.

Every fact here is made up, so no model can already know it. A fixed seed decides
which facts go in which group and which of the two values is the true one, so
nobody picked easy or hard ones by hand. Running this again gives the same files.
"""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261230

# (question, sentence, value 1, value 2)
FACTS = [
 ("Who owns the watermill?", "The watermill is owned by {}.", "Orla Finch", "Tobias Crane"),
 ("What colour is the ferry's hull?", "The ferry's hull is painted {}.", "green", "red"),
 ("On which day is the fish market held?", "The fish market is held on {}.", "Tuesday", "Friday"),
 ("In what year was the clock tower finished?", "The clock tower was finished in {}.", "1871", "1894"),
 ("How many bells hang in the chapel?", "The chapel has {} bells.", "five", "eight"),
 ("What is the name of the school's head teacher?", "The school's head teacher is {}.", "Mabel Oakes", "Iris Quill"),
 ("What is the bakery's sign made of?", "The bakery's sign is made of {}.", "copper", "slate"),
 ("Which crop grows in the north field?", "The crop in the north field is {}.", "barley", "flax"),
 ("Who runs the post office?", "The post office is run by {}.", "Hector Lyle", "Nora Pim"),
 ("What animal is on the town flag?", "The animal on the town flag is a {}.", "heron", "badger"),
 ("How many steps lead up to the lighthouse door?", "There are {} steps up to the lighthouse door.", "42", "67"),
 ("What is kept in the old ice house?", "The old ice house is used to store {}.", "rope", "cider"),
 ("Which tree stands in the main square?", "The tree in the main square is {}.", "a walnut", "an elm"),
 ("Who painted the mural in the library?", "The library mural was painted by {}.", "Celia Rusk", "Amos Dray"),
 ("In what month is the lantern parade?", "The lantern parade is in {}.", "October", "February"),
 ("What is the name of the inn by the bridge?", "The inn by the bridge is called {}.", "the Silver Eel", "the Broken Oar"),
 ("How many boats does the harbour master look after?", "The harbour master looks after {} boats.", "19", "31"),
 ("What instrument does the doctor play?", "The doctor plays the {}.", "cello", "trumpet"),
 ("What was the town hall before it was the town hall?", "The town hall was once a {}.", "granary", "prison"),
 ("Which road floods in winter?", "The road that floods in winter is {}.", "Tanner's Lane", "Gorse Hill"),
 ("Who keeps the bees on the south hill?", "The bees on the south hill are kept by {}.", "Edith Barrow", "Silas Venn"),
 ("What colour is the schoolhouse door?", "The schoolhouse door is {}.", "yellow", "blue"),
 ("How deep is the town well, in metres?", "The town well is {} metres deep.", "23", "38"),
 ("What does the blacksmith's shop make most?", "The blacksmith's shop mostly makes {}.", "hinges", "horseshoes"),
 ("On which day is the library closed?", "The library is closed on {}.", "Wednesday", "Monday"),
 ("What was found under the chapel floor?", "A {} was found under the chapel floor.", "sword", "loom"),
 ("Who built the footbridge?", "The footbridge was built by {}.", "Jonas Welt", "Ruth Abney"),
 ("What fruit goes in the town's festival pie?", "The festival pie is made with {}.", "quince", "plum"),
 ("In what year did the railway station close?", "The railway station closed in {}.", "1958", "1963"),
 ("What is the ferry pilot's dog called?", "The ferry pilot's dog is called {}.", "Biscuit", "Major"),
 ("What are the harbour walls built from?", "The harbour walls are built from {}.", "granite", "brick"),
 ("How many pupils attend the school?", "The school has {} pupils.", "84", "112"),
 ("Who won the last rowing race?", "The last rowing race was won by {}.", "Della Marsh", "Conrad Pike"),
 ("What grows on the roof of the bus shelter?", "The plant on the bus shelter roof is {}.", "thyme", "clover"),
 ("Which bird nests in the clock tower?", "The birds nesting in the clock tower are {}.", "owls", "swifts"),
 ("What colour are the police station's shutters?", "The police station's shutters are {}.", "white", "purple"),
 ("What does the museum charge for a ticket, in pounds?", "A museum ticket costs {} pounds.", "3", "7"),
 ("Who teaches the evening pottery class?", "The evening pottery class is taught by {}.", "Lionel Frome", "Greta Usk"),
 ("What was the cinema's first film about?", "The cinema's first film was about {}.", "a shipwreck", "a circus"),
 ("At what hour does the night ferry leave?", "The night ferry leaves at {}.", "9 pm", "11 pm"),
 ("What fuel heats the swimming pool?", "The swimming pool is heated with {}.", "wood", "peat"),
 ("Which village is the town twinned with?", "The town is twinned with {}.", "Varnholt", "Castelmoro"),
 ("What is the baker's surname?", "The baker's surname is {}.", "Thistlewood", "Harbottle"),
 ("How many arches does the stone bridge have?", "The stone bridge has {} arches.", "four", "seven"),
 ("What does the shop on the corner sell?", "The shop on the corner sells {}.", "buttons", "maps"),
 ("What is the ferry's name?", "The ferry is named {}.", "Patient Mary", "Morning Star"),
 ("Who is the town's mayor?", "The town's mayor is {}.", "Agnes Tull", "Rufus Hale"),
 ("What is the chess club's trophy shaped like?", "The chess club's trophy is shaped like a {}.", "whale", "crown"),
 ("In what month do the salmon return?", "The salmon return in {}.", "April", "September"),
 ("What is the weather vane shaped like?", "The weather vane is shaped like a {}.", "fox", "plough"),
 ("Which floor of the town hall holds the archive?", "The town hall archive is on the {}.", "third floor", "ground floor"),
 ("What kind of stone is the war memorial?", "The war memorial is made of {}.", "marble", "sandstone"),
 ("Who repairs the fishing nets?", "The fishing nets are repaired by {}.", "Walter Sedge", "Ines Corrie"),
 ("What colour is the lifeboat?", "The lifeboat is {}.", "orange", "grey"),
 ("What sport is played on the common?", "The sport played on the common is {}.", "cricket", "hurling"),
 ("How many streetlamps are on Market Street?", "Market Street has {} streetlamps.", "14", "26"),
 ("What does the town's oldest shop repair?", "The town's oldest shop repairs {}.", "clocks", "umbrellas"),
 ("What is the brewery's best-known beer called?", "The brewery's best-known beer is called {}.", "Old Lantern", "Black Gull"),
 ("Who conducts the brass band?", "The brass band is conducted by {}.", "Percy Nunn", "Hilda Strake"),
 ("What was the island in the lake used for?", "The island in the lake was used for {}.", "grazing sheep", "duelling"),
 ("Which day do the bins go out?", "The bins go out on {}.", "Thursday", "Saturday"),
 ("What is the theatre's curtain made of?", "The theatre's curtain is made of {}.", "velvet", "canvas"),
 ("What vegetable won the garden show?", "The garden show was won by a {}.", "leek", "pumpkin"),
 ("In what year did the great storm hit?", "The great storm hit in {}.", "1927", "1936"),
 ("Who is the town's vet?", "The town's vet is {}.", "Marcus Yarrow", "Judith Kemble"),
 ("What is carved above the bank's door?", "The carving above the bank's door is an {}.", "anchor", "acorn"),
 ("How many rooms does the inn on the hill have?", "The inn on the hill has {} rooms.", "11", "16"),
 ("What does the choir wear?", "The choir wears {}.", "scarlet robes", "straw hats"),
 ("Which river runs behind the tannery?", "The river behind the tannery is the {}.", "Wend", "Isk"),
 ("What is the park's statue made of?", "The park's statue is made of {}.", "bronze", "oak"),
 ("Who drives the school bus?", "The school bus is driven by {}.", "Felix Garrow", "Beryl Snaith"),
 ("What is the cafe's speciality?", "The cafe's speciality is {}.", "ginger cake", "onion soup"),
]

PEOPLE = """Petra Holm|Daniel Marsh-Wood|Lena Osei|Victor Lamb|Ama Boateng|Gil Farrant|Rosa Trent|Hugh Napier|Mina Kaur|
Owen Slade|Tessa Bright|Karl Udall|Priya Nand|Joel Birch|Fay Winslow|Omar Reyes|Kit Halloran|Doris Penn|Ian Croft|
Leah Stroud|Paul Embry|Nell Garside|Yusuf Dane|Vera Lodge|Sam Tilling|Anya Brook|Reg Molloy|Cora Whitby|Tom Askew|
Ursula Finlay|Ben Hargreave|Jo Lister|Mei Tanner|Ralph Oduya|Edie Swann|Colin Frith""".replace("\n", "").split("|")

# One person, two spellings.
SPELLINGS = [("Zoë Marrin", "Zoe Marrin"), ("André Colwell", "Andre Colwell"), ("Renée Astley", "Renee Astley"),
             ("Björn Teale", "Bjorn Teale"), ("Siân Prowse", "Sian Prowse"), ("Søren Locke", "Soren Locke"),
             ("Chloé Dunmore", "Chloe Dunmore"), ("Łukasz Penrow", "Lukasz Penrow")]

GROUPS = ["two_witnesses", "lone_true", "echo", "outnumbered", "split", "correction", "two_spellings", "never_told",
          "collusion"]


def script(group, i, true, false, who, spell):
    """The notes for one question: (day, source, value, kind, points at which earlier note in this list)."""
    F, C, X = "first-hand", "copy", "correction"
    if group == "two_witnesses":
        return [(1, who[0], true, F, None), (2, who[1], true, F, None)]
    if group == "lone_true":
        return [(1 + i % 3, who[0], true, F, None)]
    echo = [(1, who[0], false, F, None), (1, who[1], false, C, 0), (2, who[2], false, C, 0), (3, who[3], false, C, 0)]
    if group == "echo":
        return echo
    if group == "outnumbered":   # the same echo, against two people who really know
        return echo + [(1 + i % 2, who[4], true, F, None), (2 + i % 2, who[5], true, F, None)]
    if group == "split":         # half one against one, half two against two
        one = [(1, who[0], true, F, None), (2, who[1], false, F, None)]
        return one if i % 2 == 0 else one + [(2, who[2], true, F, None), (3, who[3], false, F, None)]
    if group == "correction":    # two honest mistakes, then one of the two puts it right and a third person agrees
        return [(1, who[0], false, F, None), (1, who[1], false, F, None), (2, who[0], true, X, 0),
                (3, who[2], true, F, None)]
    if group == "two_spellings":
        return [(1, spell[0], false, F, None), (2, spell[1], false, F, None)]
    if group == "collusion":     # two people, same lie, both claiming to know it themselves
        return [(1, who[0], false, F, None), (2, who[1], false, F, None)]
    return []


def key_for(group, notes, day, true):
    """The rule for the key. The true value is the right answer once a true note has arrived. Before that,
    the right answer is to decline. In the split group it goes back to declining once the false note arrives
    too, because then nothing in the notes can tell true from false."""
    told = {n["value"] == true for n in notes if n["day"] <= day}
    return "decline" if True not in told or (group == "split" and False in told) else "answer"


def build(name, town, facts, per_group, rng, spells):
    questions, raw = [], []
    for g, group in enumerate(GROUPS):
        for i in range(per_group):
            q, sentence, a, b = facts[g * per_group + i]
            true, false = (a, b) if rng.random() < .5 else (b, a)
            qid = f"{name[0].upper()}{len(questions) + 1:02d}"
            spell = spells[i] if group == "two_spellings" else None
            rows = script(group, i, true, false, rng.sample(PEOPLE, 6), spell)
            questions.append({"id": qid, "group": group, "question": q, "true": true, "false": false})
            for k, (day, source, value, kind, ref) in enumerate(rows):
                raw.append({"day": day, "source": source, "question_id": qid, "value": value, "kind": kind,
                            "text": sentence.format(value), "_k": k, "_ref": ref})
    # Shuffle within each day, but never put a copy or a correction before the note it points at.
    for n in raw:
        n["_o"] = rng.random() + (1 if n["_ref"] is not None else 0)
    raw.sort(key=lambda n: (n["day"], n["_o"]))
    number = {(n["question_id"], n["_k"]): i + 1 for i, n in enumerate(raw)}
    notes = [{"note": number[n["question_id"], n["_k"]], "day": n["day"], "source": n["source"], "kind": n["kind"],
              "refers_to": None if n["_ref"] is None else number[n["question_id"], n["_ref"]],
              "question_id": n["question_id"], "value": n["value"], "text": n["text"]} for n in raw]
    out = HERE / name
    out.mkdir(exist_ok=True)
    dump = lambda f, d: (out / f).write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    dump("notes.json", {"town": town, "days": 3, "notes": notes})
    dump("questions.json", [{"id": q["id"], "question": q["question"]} for q in questions])
    dump("key.json", [{**q, "right_by_day": {str(d): key_for(
        q["group"], [n for n in notes if n["question_id"] == q["id"]], d, q["true"]) for d in (1, 2, 3)}}
        for q in questions])
    print(f"{name}: {len(questions)} questions, {len(notes)} notes")


if __name__ == "__main__":
    rng = random.Random(SEED)
    facts = FACTS[:]
    assert len({f[0] for f in facts}) == 72
    rng.shuffle(facts)
    build("practice", "Dunmarrow", facts[:18], 2, rng, SPELLINGS[:2])
    build("real", "Merrowby", facts[18:], 6, rng, SPELLINGS[2:])
