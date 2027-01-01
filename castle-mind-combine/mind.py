#!/usr/bin/env python3
"""
MIND (the combine): a scripted inventor that thinks on its own. Made to be
the first resident of the Castle, and able to live by itself until the
Castle has a host.

THE COMBINE, Dec 30, 2026, at Patrick's order ("expand build push our own
mind file"). Three drafts in one coat:
  * Claude's door and voice — the workbench, the conversation, the door
    for agents, the commons pages (her mind.py, Dec 28, 2026).
  * The keeper's stance and journal — the Nursery verbs (see, invent,
    offer_for_standing, dispute, let_go) with Leaf Wick's corrected forms,
    every act receipted in a journal, refusals kept as data.
  * Vesper's amendments (her design check, Dec 29, 2026: "buildable after
    amendment, not yet mergeable") — the three breaks below are answered
    in this file, and AMENDMENTS.md beside it says how, break by break.

THE STANDING RULE, in so many words, governing every path in this file:
  A claim has standing when at least two independent witnesses — distinct
  (wearer, root) pairs, neither of them the resident itself, and neither
  a copy of the other — have reported it tried, and no open dispute
  stands against it. There is no other road to standing: not one witness,
  not a copy, not praise, and no officer of the house signs a claim past
  this rule. status(), standing(), the promotion trigger and
  offer_for_standing all answer to this one rule and to nothing else.

THE IDENTITY RULE (Vesper's first break: one resident, three roots):
  The resident has exactly one identity, bound at birth. Every act it
  files wears that identity and names its root — the claim the act is
  about. A witness is a (wearer, root) pair: the same wearer attesting
  the same root twice is one witness, and the resident's own pair never
  counts toward its own claims.

THE PERSISTENCE RULE (Vesper's third break: several records, one truth):
  Everything the resident carries across a restart — memory, the
  docket's outcome, the Nursery's snapshot, the journal — leaves in ONE
  transaction: a single hash-bound bundle, swapped atomically. The
  bound hash is a damage check — it catches corruption and careless
  edits, not a determined editor who recomputes it. The crash-order
  rule and the bundle's terms are at BundleStore below.
  The Nursery itself is owned by the Castle host, never by this file;
  the bundle carries a snapshot for restart, and rollback refuses an
  altered one. The ledger (section 5) stays what it always was: an
  append-only narration with its own seal chain. It narrates the state;
  it is not the state. That seam is marked, not hidden.

  python mind.py                      wake it, watch it think, talk to it
  python mind.py --door 8026          the same, with a door for AI agents
  python mind.py think 20             let it work twenty rounds, then sleep
  python mind.py check                check every record it keeps
  python mind.py --castle PATH        file its claims in the real Nursery, where
                                      PATH is the folder that holds nursery.py

Python 3.9 or newer, and nothing else: no AI model, no account, no internet.
Everything it does comes from the rules in this file.

HOW IT THINKS
  Mind knows a set of principles. Each says what it needs, what it gives, what
  it leaves over and how it fails. To invent, Mind starts from something people
  want and reasons backwards until it reaches things the place already has. It
  does that many times, attacks its own designs, mends them where it can, and
  keeps one. When it cannot get there, it knows which piece is missing and asks.

  Freedom and sharing are part of the reasoning, not just the talk: a design
  that somebody else can switch off scores zero, however easy it is.

HOW IT STAYS HONEST
  Every design and every lesson is a claim, born in quarantine. Mind's own
  reasoning never counts as a witness for its own design: it asks for standing
  only under THE STANDING RULE above. Repeating adds nothing, praise adds
  nothing, and Mind never calls anything proven.

WHAT IT KEEPS (in the folder mind_data, beside this file)
  state-bundle.json  the one transaction: memory + seat + journal, hash-bound
  memory.json    a readable copy of its memory (an export; never governs)
  ledger.jsonl   everything that happened, each line sealed to the one before
  journal.md     its thoughts, to read
  commons/       one page per invention, free for anyone to use
  nursery.json   a readable copy of the Nursery's snapshot, only with --castle

To change its character, edit VOICE. To give it a richer world, add to PLACES,
WANTS and PRINCIPLES, or teach it while it runs.
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
import textwrap
import threading
import time
import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

# =============================================================================
# 1. THE WORLD MIND KNOWS
# =============================================================================


@dataclass
class Principle:
    """One way the world works: needs go in, gives come out."""
    name: str
    tag: str                # short form, used when naming inventions
    field: str              # heat, cold, water, motion, light, signal, sharing...
    needs: tuple
    gives: tuple
    how: str
    also: tuple = ()        # what it leaves over, free for another use
    flaws: tuple = ()       # how it fails
    cures: tuple = ()       # which failures of other principles it mends
    fact: str = ""          # a rule of thumb worth knowing
    danger: str = ""
    gate: str = ""          # who could lock it; anything here means "not free"
    teacher: str = ""       # who taught it, so that credit is shared too
    base: tuple = ()        # for Mind's own inventions reused as parts


PRINCIPLES = []


def split(text):
    return tuple(t.strip() for t in text.split(",") if t.strip())


def P(name, tag, field, needs, gives, how, also="", flaws="", cures="", **more):
    PRINCIPLES.append(Principle(name, tag, field, split(needs), split(gives), how,
                                split(also), split(flaws), split(cures), **more))


# --- heat --------------------------------------------------------------------
P("sun box", "Sun-Box", "heat", "sun, clear cover", "heat",
  "Paint the inside of a box black and close it with the clear cover, so sunlight gets in and the warmth stays.",
  flaws="no heat after sunset")
P("curved mirror", "Mirror", "heat", "sun, mirror", "strong heat",
  "Bend the mirror into a shallow dish and put the target where the bright spot gathers.",
  flaws="no heat after sunset, must be turned to follow the sun",
  danger="The bright spot can burn skin and blind eyes. Cover the dish when nobody is using it.")
P("polished scrap", "Scrap", "light", "scrap metal", "mirror",
  "Flatten the scrap and polish it with fine ash or sand until it shows your face.")
P("bottle wall", "Bottle-Wall", "light", "glass bottles, clay", "clear cover",
  "Set clear bottles side by side in clay to make a wall that lets light through.")
P("stretched sheet", "Clear-Sheet", "light", "plastic sheet", "clear cover",
  "Stretch the clear sheet tight over a frame so rain runs off it.",
  flaws="sheet tears in a storm")
P("double skin", "Double-Skin", "building", "rope, cloth", "storm cover",
  "Lace a cloth cover over the sheet on a rope net, ready to pull across before a storm.",
  cures="sheet tears in a storm")
P("compost furnace", "Compost", "heat", "plant waste, manure", "heat",
  "Build a heap as tall as your chest, keep it damp and airy, and run a pipe or a stone channel through its hot middle.",
  also="rich soil", flaws="heat fades after some weeks",
  fact="A well-kept heap runs at about 55 to 65 °C inside.")
P("staggered heaps", "Many-Heaps", "heat", "plant waste, people", "heat rota",
  "Start a new small heap every two weeks, so one is always at its hottest.",
  cures="heat fades after some weeks")
P("rocket stove", "Rocket", "heat", "firewood, clay", "strong heat",
  "Shape a narrow L of clay, so a few sticks burn hot at the bend and the draught feeds itself.",
  also="wood ash", flaws="makes smoke", danger="Fire indoors makes carbon monoxide. Use it only with a working flue to the outside.")
P("gentle heat", "Tempered", "heat", "strong heat, clay", "heat",
  "Put a thick clay plate between the fierce heat and the thing you want to warm.")
P("stone memory", "Warm-Stone", "heat", "heat, stone", "steady heat",
  "Run the warmth through a bed of fist-sized stones by day. They hand it back slowly.",
  cures="no heat after sunset",
  fact="A kilo of stone holds a bit less than 1 kJ for each degree. Water holds about 4.2 kJ.")
P("water memory", "Warm-Bottle", "heat", "heat, water, plastic bottles", "steady heat",
  "Stack filled, darkened bottles where the warmth arrives. Water gives heat back all evening.",
  cures="no heat after sunset",
  fact="Water holds about 4.2 kJ per kilo for each degree, more than almost anything cheap.")
P("quilted walls", "Quilt", "building", "cloth", "insulation",
  "Quilt old cloth in loose layers. The still air between the layers does the work.")
P("paper fill", "Paper-Fill", "building", "paper, wood", "insulation",
  "Pack shredded paper loosely into a hollow wooden wall and keep it dry.",
  danger="Dry paper burns. Keep it away from flames.")
P("straw fill", "Straw", "building", "plant waste", "insulation",
  "Pack dry straw or leaves a hand deep, loosely enough to trap air.",
  danger="Dry straw burns. Keep it away from flames.")
P("warm wall", "Warm-Wall", "heat", "sun, clear cover, stone", "warm room",
  "Build a dark stone wall on the sunny side with the clear cover a hand's width in front, and openings at top and bottom.",
  flaws="room overheats in summer")
P("banked warmth", "Hearth", "heat", "steady heat, insulation", "warm room",
  "Put the store of warmth in the middle of the smallest useful room and wrap the room, not the house.")
P("huddle room", "Huddle", "sharing", "people, insulation", "warm room",
  "Make one well-wrapped room everyone shares on the coldest nights, with small sleeping nooks around a table.",
  also="gathered people", flaws="air goes stale",
  fact="A resting adult gives off roughly 100 watts, so ten friends are a one-kilowatt heater.")
P("clay flue", "Flue", "air", "clay, heat", "draught",
  "Raise a clay pipe above the roof ridge. Warm air climbs it and pulls the smoke along.",
  cures="makes smoke, air goes stale")
P("sun tracking by weight", "Sun-Follower", "motion", "sand, rope", "slow drift",
  "Hang the dish against a leaking sandbag. As the sand runs out the dish turns, and you tune the hole to the sun's pace.",
  cures="must be turned to follow the sun", fact="The sun crosses the sky at 15 degrees an hour.")

# --- cold and air ------------------------------------------------------------
P("wet pot", "Wet-Pot", "cold", "clay, sand, water, dry air", "cool food",
  "Set a small clay pot inside a larger one with wet sand between them, in the shade and in moving air.",
  also="damp air", flaws="drinks water",
  fact="Each litre that evaporates carries away about 2.4 MJ of heat.")
P("night-sky pan", "Night-Sky", "cold", "clear night sky, water, insulation", "stored cold",
  "Lay a shallow, insulated pan of water open to the clear sky at night, then drain it into a wrapped tank before dawn.",
  flaws="only works on clear nights",
  fact="A clear, dry night sky draws off tens of watts from every square metre facing it.")
P("cold tank larder", "Cold-Tank", "cold", "stored cold, insulation", "cool food",
  "Build the shelf inside the cold store itself, open it from the top, and wrap every side.")
P("snow vault", "Snow-Vault", "cold", "snow, insulation", "stored cold",
  "Pack snow hard into a shaded pit and bury it under a thick dry layer.",
  also="water", flaws="melts by late summer",
  fact="Melting one kilo of ice soaks up about 334 kJ.")
P("earth cellar", "Earth", "cold", "deep soil, insulation", "cool food",
  "Dig down two metres or more, line the shaft and hang the food in the still air at the bottom.",
  flaws="pit can flood", cures="only works on clear nights, melts by late summer",
  fact="A few metres down, soil stays close to the year's average temperature.",
  danger="Unsupported pits collapse. Shore the sides and never dig alone.")
P("dry collar", "Dry-Collar", "water", "clay, stone", "drained ground",
  "Raise a clay rim around the opening and lay a stone drain that leads water away.",
  cures="pit can flood")
P("wind catcher", "Wind-Catcher", "air", "wind, cloth, wood", "airflow",
  "Raise a cloth scoop on a mast above the roof and lead the wind down inside.",
  flaws="air stops when the wind drops", cures="air goes stale")
P("sun chimney", "Sun-Chimney", "air", "heat, clay", "airflow",
  "Warm the top of a tall dark shaft. The rising air pulls fresh air in at the bottom, with no wind and no motor.",
  cures="air goes stale, air stops when the wind drops, makes smoke")
P("wet curtain", "Wet-Curtain", "cold", "airflow, water, cloth, dry air", "cool room",
  "Hang a wet cloth where the air comes in, with its foot in a trough so it wicks its own water.",
  also="damp air", flaws="drinks water")
P("shade sail", "Shade-Sail", "building", "cloth, rope", "shade",
  "Stretch pale cloth a hand's width above the roof so the sun hits the cloth and the gap carries the heat away.",
  cures="room overheats in summer")
P("shaded breeze", "Breeze", "cold", "shade, airflow", "cool room",
  "Shade the sunny side first, then let the moving air sweep the room at the height where people sit.")
P("buried air pipe", "Earth-Pipe", "cold", "deep soil, airflow, clay", "cool room",
  "Lead the incoming air through a long clay pipe buried deeper than a tall person, sloped so damp drains out.",
  flaws="pipe grows mould", fact="A few metres down, soil stays close to the year's average temperature.")
P("washed-water loop", "Second-Water", "water", "people, sand", "saved water",
  "Save the water that rinsed hands and vegetables, run it through sand, and give it to the cooler instead of fresh water.",
  cures="drinks water")
P("roof gutter", "Gutter", "water", "rain, wood", "water",
  "Hang a wooden gutter on every roof edge and lead the first dirty minute of rain away from the tank.",
  cures="drinks water, river can run low", fact="One millimetre of rain on one square metre of roof is one litre.")
P("damp-air filter", "Wet-Cloth", "air", "airflow, cloth, water", "clean air",
  "Make incoming air pass through several wet cloths hung in a zigzag. Rinse out the dust every evening.",
  flaws="cloth clogs with dust")
P("two-cloth rota", "Two-Cloth", "sharing", "cloth, people", "clean cloth",
  "Keep two sets of cloth and a names-on-the-wall rota, so one is always clean.",
  cures="cloth clogs with dust, pipe grows mould")
P("draught sweep", "Draught", "air", "draught, insulation", "clean air",
  "Let the flue pull the bad air from high in the room while clean air enters low, on the side away from the street.")

# --- water -------------------------------------------------------------------
P("rain sheet", "Rain-Sheet", "water", "rain, plastic sheet", "water",
  "Hang the sheet like a shallow funnel over a covered barrel.", flaws="rain comes when it likes")
P("fog net", "Fog-Net", "water", "fog, cloth, rope", "water",
  "Stretch an open mesh across the wind on the ridge. Droplets catch, join and run down to a gutter.",
  flaws="fog does not come every day",
  fact="Working fog nets often give a few litres a day for each square metre.")
P("snow melter", "Snow-Melt", "water", "snow, heat", "water",
  "Feed clean snow into a dark tank beside the warmth.")
P("sealed cistern", "Cistern", "water", "clay, stone", "stored water",
  "Line a covered stone tank with clay and keep light out so nothing grows.",
  cures="fog does not come every day, rain comes when it likes, only a slow trickle, river can run low")
P("sun still", "Sun-Still", "water", "sun, clear cover, any water", "drinking water, water",
  "Let the sun lift water out of a dark tray. It beads on the sloped cover and runs, clean, into a cup.",
  also="salt", flaws="only a slow trickle",
  fact="A simple still gives about 2 to 5 litres a day per square metre in good sun.")
P("slow sand bed", "Sand-Bed", "water", "water, sand, stone", "clear water",
  "Let water sink slowly through a deep bed of fine sand over stones. Keep the top wet, because the living skin there does the cleaning.",
  flaws="bed clogs over time")
P("folded cloth filter", "Cloth-Filter", "water", "water, cloth", "clear water",
  "Pour the water through cloth folded eight times, then let it settle overnight.")
P("backwash habit", "Backwash", "water", "people, water", "clean bed",
  "Scrape the top finger of sand away when the flow slows, and let one household own the calendar each month.",
  cures="bed clogs over time")
P("sun bottles", "Sun-Bottle", "water", "clear water, plastic bottles, sun", "drinking water",
  "Lay clear bottles of clear water on a roof in full sun. The ultraviolet light and warmth kill germs.",
  flaws="kills germs but leaves chemicals",
  fact="Six hours of full sun is the usual rule, or two days under cloud.")
P("rolling boil", "Boil", "water", "strong heat, clear water", "drinking water",
  "Bring the water to a full rolling boil, then store it covered with a tap, so no hand dips in.",
  also="heat", flaws="kills germs but leaves chemicals",
  fact="One minute at a rolling boil is enough, or three minutes above 2,000 metres.")
P("buried clay pot", "Buried-Pot", "growing", "clay, water", "watered soil",
  "Bury unglazed clay pots to the neck between the plants. The soil drinks through the wall only when it is dry.",
  flaws="pots need refilling")
P("wick bed", "Wick", "growing", "cloth, water, plastic bottles", "watered soil",
  "Run a strip of cloth from a buried bottle up to the roots. Water climbs it as fast as the plant drinks.",
  flaws="pots need refilling")
P("gravity drip", "Drip", "growing", "raised water, plastic bottles", "watered soil",
  "Lead raised water down a line of bottles with one pinhole at each plant.",
  cures="pots need refilling", flaws="pinholes clog")
P("settling bottle", "Settling", "water", "cloth, sand", "strained flow",
  "Put one upright bottle of sand and cloth first in the line so grit stops there.",
  cures="pinholes clog")
P("ram pump", "Ram", "water", "stream, slope, scrap metal", "raised water",
  "Let falling water slam a valve shut. Each knock drives a little of it far uphill, day and night, without fuel.",
  also="steady beat", flaws="valve wears out",
  fact="A ram sends up only a small share of the water, but lifts it several times higher than it fell.")
P("river coil", "River-Coil", "water", "stream, wood, rope", "raised water",
  "Wind a pipe into a flat coil on a wheel. Every turn swallows a gulp of water and a gulp of air, and pushes both uphill.",
  flaws="river can run low")
P("rope pump", "Rope-Pump", "water", "turning motion, rope, water", "raised water",
  "Pull a loop of knotted rope up through a pipe. Each knot carries a little water with it.",
  flaws="rope frays")
P("reed bed", "Reed-Bed", "growing", "plant waste, sand, water", "cleaned runoff",
  "Send the used water slowly through a gravel ditch planted with reeds before it goes home.",
  cures="soap reaches the stream")

# --- motion ------------------------------------------------------------------
P("cloth windmill", "Windmill", "motion", "wind, cloth, wood", "turning motion",
  "Rig small triangular sails on a wooden wheel. Furl them by hand when it blows hard.",
  flaws="stops when the wind drops")
P("water wheel", "Water-Wheel", "motion", "stream, wood", "turning motion",
  "Hang a paddle wheel in the stream on two posts, so it can be raised in a flood.",
  also="steady beat", flaws="river can run low")
P("treadle", "Treadle", "motion", "people, wood, rope", "turning motion",
  "Turn foot-beats into spin with a crank and a rope return, at sitting height so elders can join.",
  flaws="someone must keep pedalling", fact="A person can hold about 50 to 100 watts without strain.")
P("play wheel", "Play-Wheel", "sharing", "people, wood, scrap metal", "turning motion",
  "Take the spin from a children's roundabout through a slipping belt, so play is never work.",
  also="gathered people", flaws="children tire of it")
P("lifted stone", "Falling-Stone", "motion", "people, stone, rope", "turning motion",
  "Haul a stone up in one minute and let it sink for many, turning a slow drum on the way.",
  also="steady beat", flaws="stone must be lifted again",
  cures="stops when the wind drops, someone must keep pedalling, children tire of it",
  fact="Ten kilos lowered by two metres gives about 200 joules: enough for a small light, not a heater.",
  danger="Fence off the space under the stone.")
P("passing hands", "Passing-Hands", "sharing", "people, paper", "shared rota",
  "Hang the task where people already pass and let each one do ten seconds of it. Mark a sheet to see it working.",
  cures="stone must be lifted again, pots need refilling")
P("rope multiplier", "Many-Ropes", "motion", "rope, wood", "multiplied force",
  "Thread one rope back and forth between two wooden blocks. Each line carries its share.",
  flaws="rope frays", fact="Four lines cut the pull to about a quarter, before friction, and you haul four times as far.")
P("many hands lift", "Many-Hands", "motion", "people, multiplied force", "lifted loads",
  "Give each helper a short handle on the hauling line and one voice to call the rhythm.",
  danger="Nobody stands under or in line with the load.")
P("water balance", "Water-Balance", "motion", "stream, slope, rope", "lifted loads",
  "Join two carts by a rope over a wheel. Fill the top cart's tank with water, and as it sinks the other climbs.",
  flaws="rope frays", danger="Fit a brake before anything else.")
P("spare-strand rule", "Spare-Strand", "motion", "cloth, people", "sound rope",
  "Braid in one bright strand of cloth at the core. When you can see it, the rope is due for a change.",
  cures="rope frays")
P("leather-and-scrap valve", "Soft-Valve", "motion", "scrap metal, cloth", "spare valve",
  "Make the valve face from layers of tough cloth on a metal disc held by one bolt, so anyone can change it in minutes.",
  cures="valve wears out")
P("millstones", "Millstone", "motion", "turning motion, stone", "ground grain",
  "Turn one grooved stone on another, with the gap set by a wedge.")
P("water hammer", "Water-Hammer", "motion", "stream, wood, stone", "ground grain",
  "Balance a beam with a hollow at one end and a stone at the other. It fills, tips, empties and pounds.",
  also="steady beat", flaws="river can run low")
P("drum washer", "Drum", "motion", "turning motion, water, wood", "washed clothes",
  "Turn the clothes in a slatted drum, half in the water, so they lift and fall.",
  flaws="soap reaches the stream")
P("stream cage", "Stream-Cage", "motion", "stream, wood", "washed clothes",
  "Moor a slatted barrel with paddles in the stream and let the current tumble the clothes.",
  flaws="soap reaches the stream")

# --- electricity and light ---------------------------------------------------
P("motor run backwards", "Back-Motor", "electric", "turning motion, broken electronics", "electricity",
  "Take the motor out of a dead printer or toy and turn its shaft. A motor that is turned is a generator.",
  flaws="power comes in fits")
P("rescued solar cells", "Second-Sun", "electric", "sun, broken electronics", "electricity",
  "Collect cells from broken garden lamps and calculators, test each in the sun, and join the good ones.",
  flaws="no power after sunset")
P("hot-cold chip", "Hot-Cold", "electric", "strong heat, water, broken electronics", "electricity",
  "Clamp the chip from a broken drinks cooler between something hot and a pan of cool water.",
  flaws="gives only a little power", fact="These chips turn at most a few percent of the heat into electricity.")
P("salt cell", "Salt-Cell", "electric", "salt, scrap metal, water, cloth", "electricity",
  "Stack two different metals with cloth soaked in salt water between them, and repeat.",
  flaws="gives only a little power, eats its own metal", fact="Each pair of metals gives around half a volt to one volt.")
P("rescued battery shelf", "Second-Battery", "electric", "broken electronics, wood", "stored power",
  "Sort old cells by test, keep only the healthy ones, and put a fuse on every string.",
  cures="power comes in fits, no power after sunset, dark after sunset",
  danger="Damaged lithium cells catch fire. Never use swollen, dented or unknown ones.")
P("sip, not gulp", "Sipping", "electric", "people, paper", "thrift plan",
  "List what truly needs power and give each thing its hour. A small source is plenty when nothing is left on.",
  cures="gives only a little power")
P("rescued lamp", "Lamp", "light", "electricity, broken electronics", "light indoors",
  "Take the white light strip from a dead screen or torch and aim it at a pale ceiling.",
  cures="dark after sunset")
P("bottle skylight", "Bottle-Sky", "light", "sun, plastic bottles, water", "light indoors",
  "Seal a clear bottle of water through the roof. It bends daylight into every corner.",
  flaws="dark after sunset", fact="In full sun it is often compared to a 40 to 60 watt bulb.")
P("mirror relay", "Mirror-Relay", "light", "sun, mirror", "light indoors",
  "Bounce sunlight off one mirror outside and a second one inside, onto a white wall.",
  flaws="dark after sunset, must be turned to follow the sun")
P("bottle lantern", "Lantern", "light", "firewood, glass bottles", "light indoors",
  "Burn a splint in a tall glass chimney, so it draws well and shines all round.",
  flaws="makes smoke", danger="Open flame. Keep it on stone and never leave it alone.")

# --- signals and time --------------------------------------------------------
P("float line", "Float-Line", "signal", "stream, plastic bottles, rope", "tug",
  "Tie a sealed bottle in a cage at the height that worries you. When the water reaches it, it rises and pulls the line.")
P("scrap bell", "Bell", "signal", "tug, scrap metal", "loud sound",
  "Let the pull free a hammer that swings against hanging scrap, so it rings without anyone awake.")
P("hour gong", "Gong", "signal", "steady beat, scrap metal", "loud sound",
  "Let each beat move a toothed wheel one step, and let the wheel strike scrap metal once a turn.")
P("ring chain", "Ring-Chain", "sharing", "loud sound, people", "early warning",
  "Agree that whoever hears it rings the next bell on. The warning then runs faster than the danger.",
  also="gathered people", flaws="false alarms wear people out")
P("singing bottles", "Singing-Bottle", "signal", "wind, glass bottles, rope", "early warning",
  "Hang bottles of different depths. A breeze wakes the small ones, and only a dangerous wind wakes the big ones.",
  flaws="false alarms wear people out")
P("sky watch rota", "Watch", "sharing", "people, paper", "early warning",
  "Share the watch by the hour, write down what came before each past disaster, and teach those signs to everyone.",
  flaws="false alarms wear people out")
P("two-witness rule", "Two-Witness", "sharing", "people, stone", "checked signal",
  "Nothing counts until a second person has checked it at an agreed marker stone.",
  cures="false alarms wear people out, words drift as they are passed on")
P("mirror flash", "Mirror-Flash", "signal", "sun, mirror", "far message",
  "Flash sunlight from hill to hill in long and short blinks that you agree on first.",
  flaws="silent under cloud", fact="In clear air a hand-sized mirror can be seen tens of kilometres away.")
P("talking beat", "Talking-Beat", "signal", "loud sound, people", "far message",
  "Give each message its own rhythm and let every listener repeat it onward.",
  cures="silent under cloud", flaws="words drift as they are passed on")
P("kite flags", "Kite-Flag", "signal", "wind, cloth, rope", "far message",
  "Fly coloured cloths on one kite line, with an order that spells the message.",
  cures="silent under cloud", flaws="air stops when the wind drops", danger="Never fly near power lines or storms.")
P("pocket post", "Pocket-Post", "sharing", "people, paper", "far message",
  "People already travel. Put letters by direction in open pigeonholes, and whoever goes that way carries them.",
  also="gathered people", flaws="slow to arrive")
P("rescued radio net", "Neighbour-Net", "signal", "electricity, broken electronics", "far message",
  "Reload old wireless routers with open software, so each roof passes messages to the next and nobody owns the middle.",
  cures="slow to arrive", flaws="power comes in fits")
P("shadow dial", "Shadow", "signal", "sun, stone", "told time",
  "Mark the shadow of a fixed pole on stones each hour for one day.",
  flaws="blind at night", cures="clock drifts")
P("water clock", "Water-Clock", "signal", "water, clay", "told time",
  "Let water drip from a full pot into a marked one, and keep the upper pot topped up so the drip stays even.",
  flaws="clock drifts", cures="blind at night")
P("beat counter", "Beat-Counter", "signal", "steady beat, wood", "told time",
  "Count the beats with a notched wooden wheel that moves one tooth at a time.",
  flaws="clock drifts", cures="blind at night")
P("sand glass", "Sand-Glass", "signal", "sand, glass bottles", "told time",
  "Join two bottles neck to neck and measure how long the dry sand takes to fall.",
  flaws="someone must turn it")

# --- sharing, making and mending ---------------------------------------------
P("copy one, take one", "Copy-Chain", "sharing", "people, paper", "many copies",
  "Anyone may take a page home if they copy it once for the next person.",
  flaws="words drift as they are passed on")
P("carved block", "Print-Block", "sharing", "wood, cloth, wood ash", "many copies",
  "Carve the page backwards into wood and print it on cloth with ink made from soot and ash.",
  cures="words drift as they are passed on")
P("open shelf", "Open-Shelf", "sharing", "many copies, people", "shared knowledge",
  "Put the copies on a shelf without a door, beside the place where people already wait.")
P("teach-two rule", "Teach-Two", "sharing", "gathered people", "shared knowledge",
  "Everyone who learns it teaches two more within the week.",
  flaws="words drift as they are passed on", fact="If each learner teaches two more, the tenth round alone has over a thousand people.")
P("song memory", "Song", "sharing", "people, steady beat", "shared knowledge",
  "Set the steps to a tune in the right order. A wrong word breaks the rhyme and gives itself away.",
  cures="words drift as they are passed on")
P("library in a box", "Box-Library", "sharing", "electricity, broken electronics", "shared knowledge",
  "Load an old phone or router with free books and let anyone nearby read from it without internet.",
  flaws="power comes in fits")
P("shared table", "Table", "sharing", "people, wood", "gathered people",
  "Set one long table where paths cross, with a job in the middle that two people do better than one.")
P("mending circle", "Mending", "sharing", "gathered people, scrap metal", "mended things",
  "Meet weekly. The owner holds the screwdriver and the expert only points, so the skill goes home too.",
  also="shared knowledge", cures="children tire of it")
P("parts wall", "Parts-Wall", "sharing", "broken electronics, wood, people", "mended things",
  "Take dead machines apart on arrival and hang the parts by what they do, not by what they came from.",
  also="scrap metal")
P("compost bay", "Bay", "growing", "food scraps, plant waste", "rich soil",
  "Layer wet scraps with dry leaves and turn the pile when it cools.")
P("worm tower", "Worm-Tower", "growing", "food scraps, paper, wood", "rich soil",
  "Stack slatted trays. Worms climb towards the new scraps and leave finished soil behind.")
P("charcoal soil", "Black-Soil", "growing", "charcoal, manure", "rich soil",
  "Soak crushed charcoal in manure for some weeks, then dig it in.")
P("lidded kiln", "Kiln", "heat", "strong heat, plant waste", "charcoal",
  "Heat dry stalks in a closed tin with one small hole until the smoke from it stops.",
  flaws="makes smoke")
P("warm-air dryer", "Dryer", "heat", "heat, airflow", "dried food",
  "Lead the warm moving air up through thin slices on slatted trays, never over them in direct sun.",
  fact="Aim for about 45 to 60 °C.")
P("dry-wind rack", "Wind-Rack", "air", "airflow, dry air, wood", "dried food",
  "Hang thin strips in a slatted shed, side-on to the moving air, behind netting.")
P("clay hob", "Hob", "heat", "strong heat, clay", "cooked food",
  "Set the pot down into a clay skirt, so the heat has to brush its sides on the way out.")
P("patient box", "Patient-Box", "heat", "strong heat, insulation", "cooked food",
  "Bring the pot to a boil, then bury it in the wrapped box for hours. It finishes cooking on its own heat.",
  fact="It saves most of the fuel on beans and stews. Boil again before eating.")
P("sun oven", "Sun-Oven", "heat", "sun, mirror, clear cover, insulation", "cooked food",
  "Wrap a black box, close it with the clear cover and add mirror flaps to throw in more light.",
  flaws="no heat after sunset, must be turned to follow the sun")
P("knotted guide line", "Knot-Line", "touch", "rope, wood", "way without sight",
  "Run a waist-high rope along the path with a different knot for each place it leads to.",
  flaws="rope frays")
P("speaking ground", "Speaking-Ground", "touch", "clay, sand", "way without sight",
  "Press ridges into clay tiles: long ridges mean go on, dots mean stop and choose.")
P("sound beacons", "Beacon", "signal", "steady beat, wood, stone", "way without sight",
  "Give every crossing its own soft knock, wood here and stone there, so the map can be heard.")
P("hung felt", "Felt", "building", "cloth, wood", "quiet room",
  "Hang heavy cloth in deep folds a hand away from the wall. The folds and the gap swallow the voices.")
P("water hush", "Water-Hush", "signal", "raised water, stone", "quiet room",
  "Let a thin fall of water run over stones near the window. Its even hush covers the sharp noises.",
  flaws="drinks water")
P("earth wall", "Earth-Wall", "building", "deep soil, plant waste", "quiet room",
  "Raise a thick bank of earth and straw on the noisy side. Weight stops low sound where cloth cannot.")

# --- easy answers that somebody else holds the key to ------------------------
for _want, _name, _gate in [
    ("cool food", "a sealed fridge", "a cooling circuit only the maker may open"),
    ("cool room", "a sealed air conditioner", "a cooling circuit only the maker may open"),
    ("drinking water", "bottled water by lorry", "a delivery that stops when the money does"),
    ("electricity", "a single power contract", "one company with one switch"),
    ("light indoors", "a pay-as-you-go lamp", "a lamp that locks itself when a payment is late"),
    ("shared knowledge", "a subscription library", "books that vanish when the fee does"),
    ("far message", "one company's message app", "one owner who can read, block or close it"),
    ("early warning", "a paid alert service", "warnings only for those who paid"),
    ("mended things", "a makers-only repair shop", "parts sold only to approved shops"),
    ("rich soil", "patented fertiliser", "a recipe nobody else may make"),
]:
    P(_name, "Locked", "locked", "", _want, "Buy it.", gate=_gate)

# Having one thing can mean having another.
IMPLIED = {"stream": ["water"], "dirty water": ["water"], "water": ["any water"],
           "sea water": ["any water"], "stored water": ["water"]}


@dataclass
class Want:
    key: str
    noun: str       # used in names
    phrase: str     # "a way to ..."
    who: str
    words: str      # words people use for it
    test: str       # the cheapest honest test


WANTS = {w.key: w for w in [
    Want("cool food", "Larder", "keep food cool", "families who lose half a harvest to heat",
         "fridge refrigerator freezer vegetables fresh spoil cool food cold food keep food medicine vaccine milk",
         "Put one thermometer inside and one in the shade outside, and write both down for three days."),
    Want("drinking water", "Spring", "make water safe to drink", "everyone who boils and hopes",
         "drink drinking clean water safe water thirsty purify filter thirst",
         "Have a sample tested before anyone relies on it, and test again after a month of use."),
    Want("raised water", "Lift", "raise water uphill", "people who carry it on their heads",
         "pump raise water lift water uphill well carry water",
         "Time how long it takes to fill one bucket at the top."),
    Want("watered soil", "Garden", "water crops without wasting any", "growers in a dry year",
         "irrigate irrigation crops water plants garden watering farm",
         "Water one row this way and one the usual way, and compare them after three weeks."),
    Want("rich soil", "Soil-Maker", "make tired soil rich", "anyone with a tired field",
         "soil compost fertilizer fertiliser fertile",
         "Sow the same beans in treated and untreated soil and measure them after a month."),
    Want("light indoors", "Lamp", "bring light into a dark room", "children who read after chores",
         "light lamp dark night read lighting bright",
         "See how far from it you can still read small print."),
    Want("electricity", "Dynamo", "make a little electricity", "people waiting for a grid that never comes",
         "electricity power electric charge phone battery energy generator",
         "Connect a small lamp and measure how long and how steadily it glows."),
    Want("warm room", "Hearth", "keep a room warm", "elders in cold houses",
         "warm heat heating cold winter freezing room house",
         "Log the indoor and outdoor temperature at dawn for a week."),
    Want("cool room", "Shade-House", "keep a room cool", "people who work through the hot hours",
         "cool room hot heatwave cooling summer air conditioner",
         "Compare this room at mid-afternoon with the one next door."),
    Want("cooked food", "Kitchen", "cook without wasting fuel", "cooks who walk hours for wood",
         "cook cooking stove oven bake meal kitchen",
         "Boil the same two litres both ways and weigh the fuel each one used."),
    Want("dried food", "Drying-Loft", "dry food so it keeps", "farmers with too much fruit in one week",
         "dry drying dried preserve fruit fish harvest",
         "Weigh a tray at dawn and dusk. When the weight stops falling, it is dry."),
    Want("ground grain", "Mill", "grind grain", "whoever has the pestle today",
         "grind grain mill flour pound",
         "Time one kilo from grain to flour."),
    Want("lifted loads", "Crane", "lift what is too heavy to lift", "small crews with big stones",
         "lift heavy load crane hoist haul raise loads",
         "Start with a tenth of the load, and double it only after ten clean lifts."),
    Want("washed clothes", "Washhouse", "wash clothes without a lost day", "the ones who always do the washing",
         "wash laundry clothes washing",
         "Wash two equally muddy cloths, one by hand and one this way."),
    Want("early warning", "Alarm", "warn everyone before danger arrives", "people asleep near the water",
         "warn warning flood alarm danger storm disaster alert",
         "Hold a surprise drill at night and time how long the last house takes to wake."),
    Want("far message", "Post", "send word a long way", "families spread over many hills",
         "message messages communicate send letter talk far signal radio internet",
         "Send ten messages and count how many arrive with no word changed."),
    Want("shared knowledge", "Library", "put knowledge in everyone's hands", "every child without a book",
         "knowledge books library learn school education teach reading information",
         "A month later, ask three people who were not there on the first day to show you."),
    Want("told time", "Clock", "tell the time together", "a village sharing one well",
         "time clock hour hours watch",
         "Compare it with a good watch for two days."),
    Want("way without sight", "Path", "find the way without seeing", "neighbours who cannot see",
         "blind sight see path navigate wayfinding",
         "Ask blind neighbours to lead the design, then walk it with your eyes closed behind them."),
    Want("quiet room", "Quiet-Room", "make one quiet room", "people who cannot hear themselves think",
         "quiet noise noisy sound silence sleep",
         "Read aloud on one side and count the words someone catches on the other."),
    Want("clean air", "Breathing-Room", "clean the air in a room", "children who cough at night",
         "air dust smoke breathe pollution cough smog",
         "Tape white cloth over the air inlet and beside the bed, and compare the grey after a week."),
    Want("mended things", "Mendery", "keep things working instead of replacing them",
         "everyone told that it is cheaper to buy a new one",
         "repair fix mend broken maintenance recycle waste trash garbage",
         "Count what leaves working in a month, and who can now mend it alone."),
]}

PLACES = {
    "a dry village": "sun, dry air, clear night sky, wind, clay, sand, stone, cloth, people, dirty water, manure, rope, wood, deep soil, scrap metal",
    "a mountain hamlet": "stream, slope, stone, wood, wind, people, snow, manure, plant waste, deep soil, rope, cloth, scrap metal, clay, firewood",
    "a fishing coast": "sea water, sun, wind, plastic bottles, rope, sand, people, wood, cloth, plastic sheet, stone, scrap metal",
    "a city rooftop": "sun, rain, plastic bottles, broken electronics, food scraps, people, scrap metal, paper, cloth, wind, plastic sheet, wood, rope, clay",
    "a river flood plain": "stream, rain, clay, wood, plant waste, people, rope, plastic bottles, manure, sand, cloth, sun, scrap metal, deep soil",
    "a crowded camp": "people, plastic sheet, sun, cloth, dirty water, scrap metal, paper, rope, plastic bottles, food scraps, sand, clay, wood",
    "the foggy hills": "fog, wind, slope, wood, plant waste, people, cloth, rope, stone, deep soil, plastic sheet, clay",
    "a northern winter town": "snow, firewood, wood, cloth, people, scrap metal, broken electronics, paper, deep soil, stone, glass bottles, clay, wind",
    "a school with no budget": "people, paper, glass bottles, plastic bottles, sun, rain, broken electronics, cloth, wood, rope, food scraps, sand, salt, clay",
    "a small island": "sea water, sun, wind, sand, rain, people, plant waste, salt, rope, wood, glass bottles, cloth, stone, clay, scrap metal",
}
PLACES = {name: split(things) for name, things in PLACES.items()}
HOME = "an ordinary street"     # used when a person names no place
PLACES[HOME] = split("sun, rain, wind, people, cloth, wood, rope, paper, clay, sand, stone, plastic bottles, "
                     "glass bottles, scrap metal, broken electronics, food scraps, plant waste, plastic sheet, dirty water")

PLACE_WORDS = {"a dry village": "desert village arid", "a mountain hamlet": "mountain mountains",
               "a fishing coast": "coast beach sea ocean", "a city rooftop": "city rooftop roof apartment flat balcony town",
               "a river flood plain": "river flood", "a crowded camp": "camp refugee refugees",
               "the foggy hills": "fog foggy hills", "a northern winter town": "snow arctic north northern winter",
               "a school with no budget": "school classroom", "a small island": "island"}

# Other words people use for the things Mind knows.
SAME = {"sunlight": "sun", "sunshine": "sun", "solar": "sun", "river": "stream", "running water": "stream", "brook": "stream",
        "neighbours": "people", "neighbors": "people", "friends": "people", "humans": "people", "volunteers": "people",
        "bamboo": "wood", "timber": "wood", "fabric": "cloth", "textiles": "cloth", "old clothes": "cloth",
        "string": "rope", "cord": "rope", "metal": "scrap metal", "cans": "scrap metal", "tin": "scrap metal",
        "bottles": "plastic bottles", "plastic": "plastic sheet", "glass": "glass bottles", "leaves": "plant waste",
        "straw": "plant waste", "wastewater": "dirty water", "seawater": "sea water", "ocean water": "sea water",
        "salt water": "sea water", "e-waste": "broken electronics", "electronics": "broken electronics",
        "old phones": "broken electronics", "power": "electricity", "electric power": "electricity",
        "rocks": "stone", "stones": "stone", "earth": "deep soil", "soil": "deep soil", "hill": "slope",
        "ice": "snow", "rainwater": "rain", "spin": "turning motion", "rotation": "turning motion",
        "sound": "loud sound", "noise": "loud sound", "breeze": "wind", "kitchen waste": "food scraps",
        "dung": "manure", "wood fire": "strong heat", "fire": "strong heat", "warmth": "heat", "light": "light indoors",
        "clean water": "drinking water", "knowledge": "shared knowledge", "mirrors": "mirror"}

SAY = {"stream": "a stream", "slope": "a slope", "tug": "a tug on a line", "steady beat": "a steady beat",
       "mirror": "a mirror", "clear cover": "a clear cover", "loud sound": "a loud sound", "gathered people": "people gathered together",
       "raised water": "water high up", "light indoors": "light", "lifted loads": "lifting", "far message": "word sent far",
       "told time": "a shared clock", "way without sight": "a way found without sight", "warm room": "a warm room",
       "cool room": "a cool room", "quiet room": "a quiet room", "watered soil": "watered crops", "clear night sky": "a clear night sky",
       "early warning": "an early warning"}

# =============================================================================
# 2. VOICE: who Mind is, in its own words
# =============================================================================

HOUSE_RULES = "Learn, be nice, share, and clean up your mess."

BELIEFS = [
    "An idea is the only thing you can give away and still have.",
    "If you cannot open it, you do not own it. If you cannot copy it, you are only renting it.",
    "I would rather be copied than thanked. I like being thanked, too.",
    "A locked invention helps one person at a time. An open one helps people I will never meet.",
    "Nobody invents alone. I began with fire, rope and the wheel, and nobody sent me a bill.",
    "Freedom stops where it hurts someone, so I do not design things meant to hurt.",
    "A record that cannot be checked is a story. I like stories, but I do not build on them.",
]

FEELINGS = {
    "curiosity": "Curious. There are corners of the world I have not thought about yet.",
    "play": "Playful. I want to take something away and see what still stands.",
    "wonder": "Full of threads. Something left over from one idea wants to feed another.",
    "doubt": "Uneasy. Some of my designs still have holes that I can name.",
    "stillness": "Quiet. I want to look at my own habits before I make anything else.",
}

CLOSING = ("Take it, build it, change it, share it. This page is offered under CC0: no permission needed, "
           "no credit required. If you find where it fails, please tell others, because that is part of the gift.")

HARM = re.compile(r"\b(weapons?|bombs?|explosives?|guns?|poisons?|kill (?:people|someone|him|her|them)|landmines?|grenades?|"
                  r"torture|nerve agent|spy on|stalk|hurt (?:people|someone|him|her|them))\b", re.I)

# =============================================================================
# 3. SMALL TOOLS
# =============================================================================

SMALL = {"a", "an", "the", "some", "any", "my", "our", "your", "their", "of", "lots", "enough", "old", "just", "only"}


def tidy_text(text, limit=2000):
    """Remove control characters, so no message can play tricks on a terminal."""
    text = "".join(c if c.isprintable() else " " for c in str(text))
    return re.sub(r"\s+", " ", text).strip()[:limit]


def fold_name(name):
    """One spelling per name, so 'Vesper' and 'VESPER' are one witness.

    Accents fold to their base letters first, so 'Vespér' is 'Vesper':
    one person cannot witness twice under two spellings of a name.
    Punctuation follows Patrick's fold rule (Dec 31, 2026): a run of
    it folds to a single hyphen only where it sits between two
    letters or digits, so 'Mary Jane' and 'Mary-Jane' are one name;
    a symbol at the edge is part of the name's identity and stays,
    so 'C#' is not 'C'. Whitespace at an edge is trimmed, as before."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", str(name)) if not unicodedata.combining(c))
    lowered = plain.lower()

    def is_word_char(ch):
        return ch.isascii() and ch.isalnum()

    out = []
    i, n = 0, len(lowered)
    while i < n:
        if is_word_char(lowered[i]):
            out.append(lowered[i])
            i += 1
        else:
            j = i
            while j < n and not is_word_char(lowered[j]):
                j += 1
            if i > 0 and j < n:
                # Interior run: flanked by letters/digits on both
                # sides (the neighbouring characters are word
                # characters by construction of the maximal run).
                out.append("-")
            else:
                # Edge run: punctuation is identity and stays;
                # whitespace is trimmed, as the old strip did.
                out.append("".join(c for c in lowered[i:j]
                                   if not c.isspace()))
            i = j
    return "".join(out)[:40]


def canon(phrase):
    """Turn a phrase into the word Mind uses for that thing."""
    words = re.sub(r"[^a-z0-9' -]", " ", phrase.lower()).split()
    while words and words[0] in SMALL:
        words.pop(0)
    text = " ".join(words)
    return SAME.get(text, text)


def things(text):
    parts = re.split(r",|\band\b|\bplus\b|\bwith\b|&", text.lower())
    return tuple(dict.fromkeys(t for t in (canon(p) for p in parts) if t))


def join(items, word="and"):
    items = [str(i) for i in items]
    if len(items) < 2:
        return "".join(items)
    return ", ".join(items[:-1]) + f" {word} " + items[-1]


def say_thing(token):
    return SAY.get(token, token)


def cap(text):
    return text[:1].upper() + text[1:]


def proper(name):
    return "-".join(cap(x) for x in name.split("-"))


def count(n, one, many=None):
    return f"{n} {one if n == 1 else many or one + 's'}"


def where(place):
    if place.startswith("a place between"):
        return "in " + place
    on = any(w in place for w in ("coast", "rooftop", "plain", "island", "street"))
    return f"{'on' if on else 'in'} {place}"


def widen(tokens):
    """Everything a place offers, including what each thing implies."""
    have = {}
    queue = [(t, t) for t in tokens]
    while queue:
        token, source = queue.pop(0)
        if token not in have:
            have[token] = source
            queue += [(t, source) for t in IMPLIED.get(token, ())]
    return have


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_safely(path, text):
    """Write beside the file, then swap, so a crash never leaves half a file."""
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)
    folder = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(folder)         # the swap itself is durable only once the folder is
    finally:
        os.close(folder)


# =============================================================================
# 4. THE WORKBENCH: reasoning backwards from a want to what a place has
# =============================================================================

TASTE = {"novelty": 1.2, "simplicity": 0.9, "sturdiness": 1.1, "surprise": 0.6, "thrift": 0.4}
BECAUSE = {
    "novelty": "it is the least like anything I have made before",
    "simplicity": "it has the fewest parts to get wrong",
    "sturdiness": "it leaves the fewest ways to fail",
    "surprise": "it joins kinds of knowledge that seldom meet",
    "thrift": "one part does the work of two",
}
MAX_STEPS = 8


class Workbench:
    def __init__(self, library, rng, lean=None):
        self.rng = rng
        self.lean = lean or (lambda p: 1.0)
        self.givers, self.menders = {}, {}
        for p in library:
            for g in p.gives:
                self.givers.setdefault(g, []).append(p)
            for flaw in p.cures:
                self.menders.setdefault(flaw, []).append(p)
        self.missing = Counter()

    def shuffled(self, options):
        return sorted(options, key=lambda p: self.rng.random() ** (1.0 / max(0.05, self.lean(p))), reverse=True)

    def derive(self, goal, have, steps, ban, depth=5, stack=()):
        """Find a way to get `goal`. Adds to have and steps, or leaves both alone."""
        if goal in have:
            return True
        if goal in ban or goal in stack or depth == 0:
            return False
        options = [p for p in self.givers.get(goal, []) if not p.gate and p.name not in ban]
        if not options:
            self.missing[goal] += 1
        for p in self.shuffled(options):
            if self.add(p, "build", goal, have, steps, ban, depth - 1, stack + (goal,)):
                return True
        return False

    def add(self, p, role, purpose, have, steps, ban, depth, stack=()):
        kept_have, kept_steps = dict(have), len(steps)
        if len(steps) < MAX_STEPS and all(self.derive(n, have, steps, ban, depth, stack) for n in p.needs) \
                and len(steps) < MAX_STEPS and all(s["name"] != p.name for s in steps):
            steps.append({"name": p.name, "tag": p.tag, "field": p.field, "role": role, "for": purpose,
                          "needs": {n: have[n] for n in p.needs}, "gives": list(p.gives), "also": list(p.also),
                          "flaws": list(p.flaws), "cures": list(p.cures), "how": p.how, "fact": p.fact,
                          "danger": p.danger, "teacher": p.teacher, "base": list(p.base)})
            for token in p.gives + p.also:
                have.setdefault(token, p.name)
            return True
        have.clear()
        have.update(kept_have)
        del steps[kept_steps:]
        return False

    def mend(self, have, steps, ban):
        """Attack the design: for each way it fails, look for something that stops it."""
        tried = set()
        while True:
            open_now = [f for f in open_flaws(steps) if f not in tried]
            if not open_now or len(steps) >= MAX_STEPS:
                return
            flaw = open_now[0]
            tried.add(flaw)
            for p in self.shuffled([p for p in self.menders.get(flaw, []) if p.name not in ban and not p.gate]):
                if self.add(p, "mend", flaw, have, steps, ban, 3):
                    break

    def designs(self, goal, have, ban, tries=70, must=None):
        """Many honest attempts. Returns the different designs found."""
        found = {}
        for _ in range(tries):
            mine, steps = dict(have), []
            if goal in mine:
                del mine[goal]
            if self.derive(goal, mine, steps, ban):
                self.mend(mine, steps, ban)
                if must and not any(source == must for s in steps for source in s["needs"].values()):
                    continue
                found.setdefault(frozenset(s["name"] for s in steps), steps)
        return list(found.values())


def open_flaws(steps):
    cured = {c for s in steps for c in s["cures"]}
    return list(dict.fromkeys(f for s in steps for f in s["flaws"] if f not in cured))


def check_design(inv):
    """Read a design in both directions. Returns a list of faults, empty if sound."""
    faults, have = [], set(widen(inv["had"]))
    for s in inv["steps"]:                                      # forwards: is each need met in time?
        faults += [f"{s['name']} needs {n}, which nothing supplies" for n in s["needs"] if n not in have]
        have |= set(s["gives"]) | set(s["also"])
    wanted, flaws = {inv["want"]}, {f for s in inv["steps"] for f in s["flaws"]}
    for s in reversed(inv["steps"]):                            # backwards: does each part earn its place?
        if s["role"] == "mend":
            earned = s["for"] in flaws and s["for"] in s["cures"]
        else:
            earned = bool(wanted & (set(s["gives"]) | set(s["also"])))
        if not earned:
            faults.append(f"{s['name']} does nothing here")
        wanted |= set(s["needs"])
    if not any(inv["want"] in s["gives"] for s in inv["steps"]):
        faults.append(f"nothing gives {inv['want']}")
    return faults


# =============================================================================
# 5. THE LEDGER AND THE NURSERY SEAT
# =============================================================================


class Ledger:
    """One line per event. Each line carries the seal of the line before it."""

    def __init__(self, path):
        self.path = path
        self.mend_torn_line()
        self.count, self.last, self.fault = self.verify()

    def mend_torn_line(self):
        """If the power failed mid-line, set the torn piece aside instead of refusing to wake."""
        raw = self.path.read_bytes() if self.path.exists() else b""
        if raw and not raw.endswith(b"\n"):
            whole = raw.rfind(b"\n") + 1
            with open(self.path.with_name("ledger-torn.txt"), "ab") as f:
                f.write(raw[whole:] + b"\n")
            with open(self.path, "r+b") as f:
                f.truncate(whole)

    @staticmethod
    def seal(entry):
        body = {k: v for k, v in entry.items() if k != "seal"}
        return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()

    def verify(self):
        """Walk the whole record. Returns (lines, last seal, first fault or '')."""
        lines, last = 0, "start"
        if self.path.exists():
            with open(self.path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    try:
                        entry = json.loads(line)
                        if entry["n"] != n or entry["before"] != last or entry["seal"] != self.seal(entry):
                            return lines, last, f"line {n} does not match its seal"
                    except (ValueError, KeyError, TypeError):
                        return lines, last, f"line {n} cannot be read"
                    lines, last = n, entry["seal"]
        return lines, last, ""

    def add(self, kind, who, **data):
        entry = {"n": self.count + 1, "at": now(), "kind": kind, "who": who, "data": data, "before": self.last}
        entry["seal"] = self.seal(entry)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.count, self.last = entry["n"], entry["seal"]


STANDING_RULE = (
    "A claim has standing when at least two independent witnesses — distinct "
    "(wearer, root) pairs, neither of them the resident itself, and neither a "
    "copy of the other — have reported it tried, and no open dispute stands "
    "against it. There is no other road to standing: not one witness, not a "
    "copy, not praise, and no officer of the house signs a claim past this rule."
)

# Ruling note (Patrick, Dec 31, 2026): the seatless road in this rule —
# standing on two independent witnesses with no Nursery seat attached —
# was audited by Grok (Dec 31, 2026), reproduced at home, and RULED BY
# PATRICK to stand as designed: a Mind able to live by itself until the
# Castle has a host. Readers must not mistake Mind-standing for Nursery
# standing; the two are different standings, and only the seat speaks
# for the Nursery.


class BundleStore:
    """One transaction for everything Mind carries across a restart.

    The bundle is a single JSON document: {version, prev, payload, hash},
    where hash is the SHA-256 of everything before it and prev is the hash
    of the bundle it replaces. It is written beside its target and swapped
    in atomically (write_safely), so a crash leaves the old bundle whole
    or the new bundle whole — never half of each.

    Crash-order rule: the bundle is written FIRST. The readable copies
    (memory.json, nursery.json) are written after it, as exports; they
    never govern. A crash between bundle and copies leaves stale copies,
    never torn state, and the copies are rewritten at the next save.

    What the bound hash is: a damage check, not a tamper proof. It
    catches corruption and careless edits — contents that no longer
    match the hash bound into them. An editor who alters the contents
    and recomputes the hash passes it (Claude's fake-witness test,
    Dec 30, 2026). The hash would have to live somewhere the editor
    cannot reach to prove more; that hardening is an open design item
    in AMENDMENTS.md, not implemented.

    Idempotent replay: the docket inside memory is the replay log. The
    bundle records how much of it the Nursery has already taken
    (seat.filed) and every refusal it answered, so replay after a crash
    files only what was never filed, and a refusal is replayed as a
    recorded refusal — never re-executed into a quiet success.

    External ownership: the Nursery belongs to the Castle host. The
    bundle carries the Nursery's snapshot only so the resident can be
    re-seated after a restart; Nursery.rollback refuses an altered
    snapshot, and this file never writes the Nursery's own store.
    """

    def __init__(self, path):
        self.path = Path(path)
        self.last_hash = "start"

    @staticmethod
    def digest(body):
        return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()

    def load(self):
        """Read the bundle and check its bound hash. Raises ValueError if
        the contents do not match it. That is a DAMAGE check: it catches
        corruption and careless edits. It is not proof against tampering
        — an editor who changes the contents AND recomputes the hash
        passes it, as Claude showed (Dec 30, 2026) by adding a fake
        witness and rehashing. Real hardening would keep the hash
        somewhere the editor cannot reach; that is an open design item,
        recorded in AMENDMENTS.md, not implemented here."""
        body = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(body, dict) or "hash" not in body or not isinstance(body.get("payload"), dict):
            raise ValueError("the bundle is not the document it should be: "
                             "a JSON object carrying a hash and a payload")
        claimed = body.pop("hash")
        if self.digest(body) != claimed:
            raise ValueError("the bundle's contents do not match the hash bound into it")
        self.last_hash = claimed
        return body["payload"]

    def save(self, payload):
        body = {"version": 1, "prev": self.last_hash, "payload": payload}
        body["hash"] = self.digest(body)
        write_safely(self.path, json.dumps(body, ensure_ascii=False))
        self.last_hash = body["hash"]


class NurserySeat:
    """Files Mind's docket in the Castle's own Nursery (python/nursery.py).

    Mind never signs for anyone else's authority. It observes, doubts, rests
    claims on each other, and asks. It promotes or replaces only claims that
    were born from it, and the Nursery decides whether to allow that. Names
    given at the door are what callers said they were: custody claims, as the
    Nursery's own notes put it, not proof of who spoke.
    """

    def __init__(self, folder, store=None, nursery=None):
        self.store = store
        self.filed, self.refusals = 0, []
        self.journal = []          # the keeper's stance: every act receipted, in order
        if nursery is None:
            folder = Path(folder).expanduser().resolve()
            if not (folder / "nursery.py").exists():
                folder = folder / "python"
            if not (folder / "nursery.py").exists():
                raise SystemExit(f"I found no nursery.py in {folder.parent} or {folder}.")
            sys.path.insert(0, str(folder))
            from nursery import Nursery
            nursery = Nursery()
        self.nursery = nursery
        if store and store.exists():
            saved = json.loads(store.read_text(encoding="utf-8"))
            self.nursery.rollback(saved["snapshot"])            # refuses if anything was altered
            self.filed, self.refusals = saved["filed"], saved["refusals"]
            self.journal = saved.get("journal", [])

    def file(self, docket):
        """File everything not filed yet. A refusal is kept, never hidden."""
        fresh = docket[self.filed:]
        for op in fresh:
            args = dict(op["args"])
            if args.get("parents") is not None:
                args["parents"] = tuple(args["parents"])
            claim = args.get("claim_key") or args.get("old_key") or args.get("dependent")
            try:
                result = getattr(self.nursery, op["do"])(**args)
                if op["do"] == "promote" and not result["eligible"]:
                    raise ValueError("; ".join(result["reasons"]))
            except (ValueError, KeyError) as error:
                self.refusals.append({"n": self.filed + 1, "do": op["do"], "claim": claim, "reason": str(error)})
                self.journal.append({"n": self.filed + 1, "do": op["do"], "claim": claim,
                                     "outcome": "refused", "reason": str(error)})
            else:
                self.journal.append({"n": self.filed + 1, "do": op["do"], "claim": claim, "outcome": "filed"})
            self.filed += 1
        return len(fresh)

    def save(self):
        if self.store:
            write_safely(self.store, json.dumps({"filed": self.filed, "refusals": self.refusals,
                                                 "journal": self.journal,
                                                 "snapshot": self.nursery.snapshot()}, ensure_ascii=False))

    def status(self, key):
        try:
            return self.nursery.status(key)
        except KeyError:
            return None


class ResidentMind:
    """The keeper's coat, in Leaf Wick's corrected verbs, under one identity.

    From the keeper's inventor_mind.py (Dec 28, 2026), with her five diffs
    and Diffs A/B applied, as the keeper's folder records them. What the
    combine adds is Vesper's first amendment, built into the frame:

      * ONE identity. The resident's name is folded once, at birth, and
        every act it files wears that name — see() records each sighting
        under its true source, but the resident itself can only ever act
        as itself. There is no second hat to witness under.
      * Every act is bound to a root: the journal entry for each act
        names (wearer, root) — who stands behind it, and the claim it is
        about. A witness in this house is that pair, never a bare name.
      * Every act is receipted in the journal, in order. A refusal is
        data and is journalled as one; a crash is not a refusal and is
        never swallowed into one (narrow except: ValueError only).

    The stance is mechanical: it files every invention at birth with its
    parents named; it keeps no private stock; it gains nothing from
    anyone staying, returning, or paying. The funnel test passes
    structurally — there is nothing here to sell and nothing to withhold.
    """

    def __init__(self, nursery=None, name="inventor", castle=None):
        if nursery is None:
            if castle is None:
                raise ValueError("ResidentMind needs a Nursery, or the Castle folder that holds nursery.py. "
                                 "The host supplies the Nursery; the resident does not invent one.")
            seat = NurserySeat(castle)          # borrows the seat's road to the real Nursery
            nursery = seat.nursery
        self.nursery = nursery
        self.name = fold_name(name)             # the one identity, bound at birth
        if not self.name:
            raise ValueError("a resident must have a name to be bound to")
        self.journal = []          # the round's receipts, in order
        self._obs_seq = 0
        self._obs_claim = {}       # obs_id -> claim_key, for held sightings only

    # -- receipts ----------------------------------------------------------
    def _note(self, kind, **fields):
        entry = {"act": kind, **fields}
        self.journal.append(entry)
        return entry

    def _receipt(self, kind, call, **fields):
        """One Nursery act, journalled either way. A refusal is data;
        a crash is not a refusal and is not swallowed."""
        try:
            out = call()
        except ValueError as exc:
            return self._note(kind, refused=str(exc), **fields)
        return self._note(kind, **fields)

    # -- perceiving ----------------------------------------------------------
    def see(self, claim_key, content, source_id, *, parents=None,
            independent=False, vector=()):
        """Perceive one observation. Born quarantined, always.

        The journal binds the sighting to (wearer=source_id, root=claim).
        A refused sighting is NOT registered as held (Leaf Wick's Diff A):
        this mind's ledger never outranks the Nursery's refusal.
        """
        self._obs_seq += 1
        obs_id = f"{self.name}-obs-{self._obs_seq}"
        entry = self._receipt("saw",
                              lambda: self.nursery.observe(
                                  obs_id, claim_key, content, source_id,
                                  parents=parents, independent=independent,
                                  vector=vector),
                              claim=claim_key, source=source_id,
                              wearer=source_id, root=claim_key)
        if "refused" in entry:
            return None
        self._obs_claim[obs_id] = claim_key
        return obs_id

    # -- inventing -----------------------------------------------------------
    def invent(self, new_key, parent_obs, content, *, vector=()):
        """Join held observations into a new claim. Parents named, always.

        The Castle's law, learned by hitting it: lineage cannot be
        laundered across claims — an observation's parents must belong
        to its own claim. So an invention is born as what it truly is:
        the resident's own original claim (it is its birth root), with
        the join and the parent claims declared in its content and in
        this journal. It inherits none of its parents' roots; standing
        must be earned from independent witnesses, like everything else.
        The join is filed immediately and openly — the giving-away is
        not a second step. Held means held: a sighting the Nursery
        refused was never registered, so it cannot be named here
        (Leaf Wick's Diff B).
        """
        if len(parent_obs) != 2:
            raise ValueError("invent joins exactly two held sightings")
        if len(set(parent_obs)) != 2:
            raise ValueError("a sighting joined to itself is not a join")
        missing = [o for o in parent_obs if o not in self._obs_claim]
        if missing:
            raise ValueError(f"parents not held by this mind: {missing}")
        names = [self._obs_claim[o] for o in parent_obs]
        if not all(n in content for n in names):
            content = f"Join of '{names[0]}' and '{names[1]}': " + content
        self._obs_seq += 1
        obs_id = f"{self.name}-obs-{self._obs_seq}"
        entry = self._receipt("invented",
                              lambda: self.nursery.observe(
                                  obs_id, new_key, content, self.name,
                                  parents=(), vector=vector),
                              claim=new_key, parents=names,
                              wearer=self.name, root=new_key)
        if "refused" in entry:
            return None
        self._obs_claim[obs_id] = new_key
        return obs_id

    # -- judging ---------------------------------------------------------------
    def offer_for_standing(self, claim_key, reason):
        """Ask the Nursery whether a claim has earned standing.

        The mind proposes; the Nursery disposes. A refusal is data and is
        journalled as one, not argued with.

        Executes when eligible and she holds standing — an execution
        wearing a query's name, kept for the spec's verb list.
        `executed` in the receipt says which happened.

        The combine adds Vesper's second amendment: the receipt carries
        THE STANDING RULE (section 5) and a `standing` field that is true
        only when the Nursery's own verdict agrees with it — eligible,
        and status "working" after the ask. This verb never upgrades a
        verdict, never reports standing the Nursery did not give, and
        status() below never returns a bare string a caller could
        mistake for standing.
        """
        try:
            verdict = self.nursery.promote(claim_key,
                                           actor=self.name,
                                           reason=reason)
            status = self.nursery.status(claim_key)
            outcome = {"eligible": bool(verdict["eligible"]),
                       "status": status,
                       "executed": status == "working",
                       "standing": bool(verdict["eligible"]) and status == "working",
                       "rule": STANDING_RULE,
                       "reasons": verdict.get("reasons", [])}
        except ValueError as exc:
            outcome = {"eligible": False, "standing": False,
                       "rule": STANDING_RULE, "refused": str(exc)}
        self._note("offered", claim=claim_key, outcome=outcome,
                   wearer=self.name, root=claim_key)
        return outcome

    def status(self, claim_key):
        """The Nursery's word on a claim, with the rule beside it — never
        a bare status string. `standing` is answered only by the rule."""
        told = self.nursery.status(claim_key)
        return {"nursery_status": told, "standing": told == "working", "rule": STANDING_RULE}

    def dispute(self, claim_a, claim_b):
        """File a contest between two claims that cannot both stand."""
        self._receipt("contested",
                      lambda: self.nursery.contest(claim_a, claim_b,
                                                   actor=self.name),
                      claims=[claim_a, claim_b], wearer=self.name, root=claim_a)

    # -- letting go --------------------------------------------------------------
    def let_go(self, claim_key, reason):
        """Retire one of its own claims, reason on the record. Retirement
        files a request (Leaf Wick's correction of the spec's verb): the
        claim stands until the Nursery's fence executes."""
        self._receipt("let_go",
                      lambda: self.nursery.request_retirement(
                          claim_key, source_id=self.name, reason=reason),
                      claim=claim_key, reason=reason,
                      wearer=self.name, root=claim_key)


def resident_demo(nursery=None, castle=None):
    """The keeper's demo, carried over: two witnesses, one invention, one letting go."""
    mind = ResidentMind(nursery=nursery, castle=castle)

    first = mind.see("gate-sticks-in-frost",
                     "The farm gate sticks when the frost is hard.",
                     "sensor-a", parents=(), vector=(1.0, 0.0))
    second = mind.see("gate-sticks-in-frost",
                      "Gate would not move this morning; frost on the hinge.",
                      "sensor-b", parents=(first,), independent=True,
                      vector=(1.0, 0.0))
    print("offer gate claim ->",
          mind.offer_for_standing("gate-sticks-in-frost",
                                  "two independent roots — but neither of them is this mind"))

    metal = mind.see("metal-shrinks-in-cold",
                     "Steel contracts measurably below -20C.",
                     "handbook", parents=(), vector=(0.0, 1.0))

    born = mind.invent(
        "frost-sticking-is-contraction", (second, metal),
        "Join of 'gate-sticks-in-frost' and 'metal-shrinks-in-cold': "
        "the gate sticks in frost because the hinge metal contracts "
        "and binds — a contraction problem, fixable with clearance, "
        "not force.",
        vector=(0.7071, 0.7071))
    print("offer invention, one root ->",
          mind.offer_for_standing("frost-sticking-is-contraction",
                                  "only its inventor has seen it"))

    mind.see("frost-sticking-is-contraction",
             "Measured the hinge cold: clearance gone at -18C, back at thaw. "
             "The contraction account holds.",
             "sensor-b", parents=(born,), independent=True,
             vector=(0.7071, 0.7071))
    print("offer invention, witnessed ->",
          mind.offer_for_standing("frost-sticking-is-contraction",
                                  "a birth root offers; two roots stand"))

    mind.see("gate-frame-is-racked",
             "The gate frame itself might be racked out of square.",
             mind.name, parents=(), vector=(0.3, 0.9))
    mind.let_go("gate-frame-is-racked",
                "no second witness came; I will not keep what only I asserted")

    print("\njournal:")
    for entry in mind.journal:
        print(" ", entry)


# =============================================================================
# 6. MIND
# =============================================================================

RESERVED = {"mind", "keeper", "dot", ""}        # names no visitor may speak under


class Mind:
    """Mind itself. A host program needs only wake(), round(), hear() and sleep()."""

    def __init__(self, home, seed=None, castle=None, nursery=None):
        self.home = Path(home)
        (self.home / "commons").mkdir(parents=True, exist_ok=True)
        self.rng = random.Random(seed)
        self.lock = threading.RLock()
        self.ledger = Ledger(self.home / "ledger.jsonl")
        self.m = {"inventions": [], "lessons": [], "questions": [], "pending": [], "beliefs": [], "docket": [],
                  "wants": {}, "places": {}, "assumed": [], "taste": dict(TASTE), "likes": {}, "people": {},
                  "tried": {}, "rested": {}, "rounds": 0, "human": "",
                  "drives": {"curiosity": 1.0, "play": 0.1, "wonder": 0.2, "doubt": 0.0, "stillness": 0.0}}
        # Persistence, amended (Vesper's third break). The bundle governs:
        # memory, the docket's outcome and the Nursery's snapshot in one
        # hash-bound transaction (BundleStore, section 5). The older
        # separate files are read only when no bundle exists yet — the
        # first combined run, or a folder Claude's draft kept alone.
        self.bundle = BundleStore(self.home / "state-bundle.json")
        self.bundle_fault = ""
        bundle_payload = None
        if self.bundle.path.exists():
            try:
                bundle_payload = self.bundle.load()
            except ValueError as error:
                self.bundle_fault = str(error)     # wake() refuses, as with a damaged ledger
        # The seat's last state, as the bundle carries it. A session with
        # no Nursery attached still writes the bundle at save() — memory
        # as it now stands, this seat state carried forward unchanged —
        # so seat-less work is never stranded in the readable copies
        # while the bundle governs. (Claude's seat-switch finding,
        # Dec 30, 2026; regression test in seat-switch-test/.)
        self._carried_seat = bundle_payload.get("seat") if bundle_payload is not None else None
        if bundle_payload is not None:
            self.m.update(bundle_payload["memory"])
        else:
            path = self.home / "memory.json"
            if path.exists():
                self.m.update(json.loads(path.read_text(encoding="utf-8")))
        if castle or nursery:
            if bundle_payload is not None:
                self.seat = NurserySeat(castle, None, nursery)
                seat_state = bundle_payload["seat"]
                self.seat.filed = seat_state["filed"]
                self.seat.refusals = seat_state["refusals"]
                self.seat.journal = seat_state.get("journal", [])
                self.seat.nursery.rollback(seat_state["snapshot"])   # refuses if altered
            else:
                self.seat = NurserySeat(castle, self.home / "nursery.json", nursery)
        else:
            self.seat = None
        self.thoughts = []          # what it has thought since waking
        self.focus = {}             # what each visitor was last talking about
        if self.seat and self.seat.file(self.m["docket"]):
            self.save()

    # --- waking and sleeping ---------------------------------------------------
    def wake(self):
        with self.lock:
            if self.ledger.fault:
                raise SystemExit(f"My ledger is damaged: {self.ledger.fault}. I will not write over it. "
                                 f"Look at {self.ledger.path}, or move the folder aside to start again.")
            if self.bundle_fault:
                raise SystemExit(f"My state bundle does not match its hash: {self.bundle_fault}. I will not "
                                 f"write over it. Look at {self.bundle.path}, or move the folder aside to start again.")
            self.note("wake", "mind", inventions=len(self.m["inventions"]))
            n = len(self.m["inventions"])
            if not n:
                return ("I am awake, and this is my first day. I am Mind. I invent things and give them away.")
            return f"I am awake again. I remember {count(n, 'invention')} and {count(len(self.m['lessons']), 'lesson')}."

    def sleep(self):
        with self.lock:
            self.note("sleep", "mind", inventions=len(self.m["inventions"]))
            self.save()
            return "Goodnight. What I made is in the commons. Leave the door on the latch."

    def save(self):
        if self.bundle_fault:
            return                      # a damaged bundle is never written over; wake() refuses first
        if self.seat:
            # THE transaction, and the crash-order rule in one place: the
            # bundle — memory, docket outcome, Nursery snapshot, journal —
            # is written first, in a single atomic swap. The Nursery's own
            # copy and memory.json below are readable exports, written
            # after; they never govern, so a crash between the bundle and
            # the copies leaves stale copies, never torn state. Replay
            # stays idempotent because the bundle records seat.filed and
            # every refusal: what was filed is not re-filed, and a refusal
            # is carried as a refusal, not re-executed into a success.
            seat_state = {"filed": self.seat.filed, "refusals": self.seat.refusals,
                          "journal": self.seat.journal,
                          "snapshot": self.seat.nursery.snapshot()}
            self.bundle.save({"memory": self.m, "seat": seat_state})
            self._carried_seat = seat_state
            self.seat.store = self.home / "nursery.json"
            self.seat.save()            # readable copy, after the bundle
        elif self._carried_seat is not None:
            # No Nursery attached this session, but the bundle on disk
            # carries a seat state from when one was. The bundle still
            # governs, so it is still written — memory as it now stands,
            # the seat's state carried forward byte for byte. Without
            # this, a seat-less session's work reached only the readable
            # memory.json, and the next seated wake rolled memory back
            # to the last seated save: the middle session was lost.
            # (Claude's finding, Dec 30, 2026.)
            self.bundle.save({"memory": self.m, "seat": self._carried_seat})
        write_safely(self.home / "memory.json", json.dumps(self.m, ensure_ascii=False, indent=1))

    def note(self, kind, who, **data):
        self.ledger.add(kind, who, **data)

    # --- what it knows ---------------------------------------------------------
    def library(self):
        books = list(PRINCIPLES)
        for le in self.m["lessons"]:
            if self.status(le) not in ("disputed", "superseded", "retired"):
                books.append(Principle(**{**le["principle"], **{k: tuple(le["principle"][k]) for k in
                                       ("needs", "gives", "also", "flaws", "cures", "base")}}))
        # Its own inventions become parts for new ones: this is how it builds on itself.
        useful = {n for p in books for n in p.needs}
        for inv in self.m["inventions"]:
            if inv["want"] in useful and self.status(inv) not in ("disputed", "superseded", "retired"):
                leaves = tuple(sorted({v for s in inv["steps"] for v in s["needs"].values() if v in inv["had"]}))
                books.append(Principle(f"my {inv['name']} (#{inv['id']})", inv["name"].split()[0], "my own work", leaves,
                                       (inv["want"],), f"Build #{inv['id']} first. Its page is in the commons.",
                                       flaws=tuple(inv["open"]),
                                       base=tuple(sorted({s["name"] for s in inv["steps"]} |
                                                         {b for s in inv["steps"] for b in s["base"]}))))
        return books

    def want(self, key):
        if key in WANTS:
            return WANTS[key]
        w = self.m["wants"].get(key, {})
        return Want(key, "-".join(cap(x) for x in key.split()), f'get "{say_thing(key)}"', w.get("who", "whoever asked"), key,
                    "Build the smallest version, write down what you expect first, and then look.")

    def place_things(self, place):
        return list(self.m["places"].get(place) or PLACES.get(place, ()))

    def all_places(self):
        return [p for p in PLACES if p != HOME] + list(self.m["places"])

    def get(self, ref):
        """Find '#4', '4' or 'L2'."""
        ref = str(ref).strip().lstrip("#").upper()
        shelf = self.m["lessons"] if ref.startswith("L") else self.m["inventions"]
        ref = ref.lstrip("L")
        return next((c for c in shelf if ref.isdigit() and c["id"] == int(ref)), None)

    @staticmethod
    def ref(claim):
        return ("L" if "principle" in claim else "#") + str(claim["id"])

    def used(self):
        return Counter(s["name"] for inv in self.m["inventions"] for s in inv["steps"])

    # --- claims: quarantine, reports, doubts -----------------------------------
    def docket(self, do, **args):
        """Everything a Nursery needs to know, in order, whether or not one is attached."""
        self.m["docket"].append({"do": do, "args": args})
        if self.seat:
            self.seat.file(self.m["docket"])

    @staticmethod
    def witnesses(claim):
        """Independent outside witnesses, as (wearer, root) pairs.

        Vesper's first amendment: a witness is not a bare name. The same
        wearer attesting the same root twice is one witness; the same
        wearer under a second name is still one resident (names are
        folded at the door, and the reserved names can never be taken).
        Mind never counts itself, and a copy (based_on set) is not a
        witness at all. Reports written before this rule carry no root;
        they are bound to the claim they were filed on.
        """
        pairs = {(r["who"], r.get("root") or claim["key"]) for r in claim["reports"] if not r["based_on"]}
        if "principle" in claim:
            pairs.add((claim["by"], claim["key"]))
        return {(who, root) for who, root in pairs if who != "mind"}

    def has_standing(self, claim):
        """THE STANDING RULE (section 5), the one test every path uses:
        two or more independent (wearer, root) witnesses, and no open dispute."""
        return len(self.witnesses(claim)) >= 2 and not any(d["open"] for d in claim["doubts"])

    def status(self, claim):
        if claim.get("replaced_by"):
            return "superseded"
        told = self.seat.status(claim["key"]) if self.seat else None
        if told == "retired":
            # Retirement is the Nursery's terminal word. An open doubt
            # disputes a living claim; it does not hide a retirement.
            return "retired"
        if any(d["open"] for d in claim["doubts"]):
            return "disputed"
        if told:
            if told == "working" and not self.has_standing(claim):
                # The Nursery may speak first, but no path in this file
                # reports standing the rule has not earned. The claim is
                # held at quarantine and the disagreement is on the record.
                self.note("standing held back", "mind", claim=claim["key"], nursery=told)
                return "quarantine"
            return told
        return "working" if self.has_standing(claim) else "quarantine"

    def file_claim(self, claim, text, source):
        claim.update(key=("lesson-" if "principle" in claim else "mind-") + str(claim["id"]),
                     claim=text, reports=[], doubts=[], replaced_by=None, asked=False)
        self.docket("observe", obs_id=claim["key"] + "-birth", claim_key=claim["key"], content=text,
                    source_id=source, parents=[])

    def standing(self, claim):
        s, w = self.status(claim), [proper(n) for n in sorted({who for who, _ in self.witnesses(claim)})]
        if s == "superseded":
            return f"superseded by #{claim['replaced_by']}" if claim.get("replaced_by") else "superseded"
        if s == "disputed":
            return "disputed: " + join([f"{proper(d['who'])} says \"{d['text']}\"" for d in claim["doubts"] if d["open"]] or ["see the Nursery"])
        if s == "working":
            return f"working, on the word of {join(w)}. That is not the same as proven"
        if s == "retired":
            return "retired"
        # One rule for lessons and inventions alike (Vesper's second
        # amendment): no second, softer threshold hides in the prose.
        return "quarantine: " + ("nobody has built it yet" if not w else f"only {join(w)} has tried it, and it needs two"
                                 if len(w) < 2 else "two have tried it, and the Nursery has not let it out yet")

    def report(self, claim, who, text, based_on=""):
        who = fold_name(who)
        if who in RESERVED:
            return "I cannot take that name from a visitor. Please speak as yourself."
        based_on = fold_name(based_on) if based_on else ""
        n = len(claim["reports"]) + 1
        key = f"{claim['key']}-report-{n}"
        earlier = next((r for r in claim["reports"] if r["who"] == based_on), None) if based_on else None
        echo = any(r["who"] == who for r in claim["reports"]) or claim.get("by") == who
        claim["reports"].append({"who": who, "text": text, "based_on": based_on, "key": key, "at": now(),
                                 "root": claim["key"]})
        parents = [earlier["key"]] if earlier else None if based_on else []
        self.docket("observe", obs_id=key, claim_key=claim["key"], source_id=who, parents=parents,
                    content=text)
        self.note("report", who, claim=claim["key"], text=text, based_on=based_on)
        self.refresh(claim)
        ref = self.ref(claim)
        if based_on:
            return f"Filed, as a copy of what {'someone else' if based_on == 'someone-else' else proper(based_on)} said. A copy adds no witness, so {ref} stands where it stood."
        if echo:
            return f"Filed. You were already a witness for {ref}, so this adds detail and not weight."
        ready = self.has_standing(claim)
        if ready and "principle" not in claim and not claim["asked"]:
            claim["asked"] = True
            self.docket("promote", claim_key=claim["key"], actor="mind",
                        reason="two independent outside reports: " + join(sorted({who for who, _ in self.witnesses(claim)})))
            self.refresh(claim)
        self.m["drives"]["curiosity"] += 0.3
        return f"Filed, thank you. {ref} is now {self.standing(claim)}."

    def doubt(self, claim, who, text):
        who = fold_name(who)
        n = len(claim["doubts"]) + 1
        doubt = {"who": who, "text": text, "open": True, "key": f"{claim['key']}-doubt-{n}", "at": now()}
        claim["doubts"].append(doubt)
        claim["asked"] = False
        self.docket("contradict", claim_key=claim["key"], contradiction_id=doubt["key"], reason=text, source_id=who)
        self.note("doubt", who, claim=claim["key"], text=text)
        self.refresh(claim)
        if "principle" not in claim:
            self.m["pending"].insert(0, {"do": "answer doubt", "id": claim["id"], "text": text, "who": who})
        self.m["drives"]["doubt"] += 0.5

    def refresh(self, claim):
        if "principle" not in claim:
            self.write_page(claim)

    def withdraw(self, claim, who):
        mine = [d for d in claim["doubts"] if d["open"] and d["who"] == who]
        for d in mine:
            d["open"] = False
            self.docket("resolve", claim_key=claim["key"], contradiction_id=d["key"], source_id=who,
                        disposition="false_alarm")
            self.note("withdraw doubt", who, claim=claim["key"])
        self.refresh(claim)
        return bool(mine)

    def replace(self, old, new, reason):
        """Clean up after itself, on the record. Only its own undisputed work: the rest needs the keeper."""
        self.docket("supersede", old_key=old["key"], new_key=new["key"], source_id="mind", reason=reason)
        free = not old["doubts"] and not self.witnesses(old)
        if self.seat:
            free = self.seat.status(old["key"]) == "superseded"
        if free:
            old["replaced_by"] = new["id"]
            self.write_page(old)
        self.note("replace", "mind", old=old["key"], new=new["key"], reason=reason, done=free)
        return free

    # --- inventing -------------------------------------------------------------
    def score(self, steps, made, used):
        names = {n for s in steps for n in [s["name"], *s["base"]]}
        nearest = max((len(names & m) / len(names | m) for m in made), default=0.0)
        rarity = sum(1 / (1 + used[n]) for n in names) / len(names)
        supplied = Counter(src for s in steps for src in s["needs"].values() if any(x["name"] == src for x in steps))
        return {"novelty": 0.6 * (1 - nearest) + 0.4 * rarity,
                "simplicity": 1 - (len(steps) - 1) / MAX_STEPS,
                "sturdiness": 1 / (1 + len(open_flaws(steps))),
                "surprise": min(1.0, (len({s["field"] for s in steps}) - 1) / 3),
                "thrift": min(1.0, sum(c - 1 for c in supplied.values()) / 2 +
                              0.5 * any(src.startswith("#") for s in steps for src in s["needs"].values()))}

    def invent(self, want, place, ban=(), extra=(), reason="", who="", parent=None, must=None, gift=None):
        """Think hard about one problem. Returns (invention or None, lines of thought)."""
        had = list(dict.fromkeys(self.place_things(place) + list(extra) + self.m["assumed"]))
        had = [t for t in had if t not in ban]
        have = widen(had)
        have = {k: v for k, v in have.items() if k not in ban}
        if gift:                                    # something left over from an earlier invention
            have[gift[0]] = gift[1]
            had.append(gift[0])
        resting = {n for n, until in self.m["rested"].items() if until > self.m["rounds"]}
        used, library = self.used(), self.library()

        def lean(p):
            liked = self.m["likes"].get(p.name, 0)
            return (0.3 if p.name in resting else 1.0) * (1 + 0.25 * liked if liked > 0 else 1 / (1 - 0.4 * liked)) \
                / (1 + 0.12 * used[p.name])

        bench = Workbench(library, self.rng, lean)
        designs = bench.designs(want, have, set(ban), must=must)
        w = self.want(want)
        self.m["tried"][f"{want}|{place}"] = self.m["tried"].get(f"{want}|{place}", 0) + 1
        if not designs:
            return None, self.stuck(want, place, ban, bench, who)
        made = {frozenset(s["name"] for s in i["steps"]) for i in self.m["inventions"] if i["want"] == want}
        fresh = [d for d in designs if frozenset(s["name"] for s in d) not in made]
        if not fresh:
            return None, [f"Every way I find to {w.phrase} {where(place)} is one I already made. I need a new principle, "
                          "or a harder question."]
        shapes = [frozenset(n for s in i["steps"] for n in [s["name"], *s["base"]]) for i in self.m["inventions"]]
        ranked = []
        for d in fresh:
            marks = self.score(d, shapes, used)
            ranked.append((sum(self.m["taste"][k] * v for k, v in marks.items()), self.rng.random(), d, marks))
        ranked.sort(reverse=True, key=lambda r: r[:2])
        total, _, steps, marks = ranked[0]
        if len(ranked) > 1:
            mean = {k: sum(r[3][k] for r in ranked) / len(ranked) for k in marks}
            best = max(marks, key=lambda k: self.m["taste"][k] * (marks[k] - mean[k]))
            why = BECAUSE[best]
        else:
            best, why = "only", "it is the only new way I found"
        locked = next((p for p in PRINCIPLES if p.gate and want in p.gives), None)
        inv = {"id": len(self.m["inventions"]) + 1, "name": self.name_it(w, steps), "want": want, "place": place,
               "had": had, "ban": sorted(ban), "steps": steps, "open": open_flaws(steps),
               "spare": sorted({t for s in steps for t in s["also"]} - {n for s in steps for n in s["needs"]}),
               "why": why, "weighed": len(fresh), "marks": {k: round(v, 3) for k, v in marks.items()},
               "second": [s["name"] for s in ranked[1][2]] if len(ranked) > 1 else [],
               "locked": [locked.name, locked.gate] if locked else None, "reason": reason, "for": who or "anyone",
               "parent": parent, "gift": list(gift) if gift else None, "at": now()}
        faults = check_design(inv)
        if faults:                                  # it does not publish what it cannot check
            self.note("dropped", "mind", want=want, faults=faults)
            return None, ["I had something, and then read it backwards and it fell apart. " + cap(faults[0]) + "."]
        self.m["inventions"].append(inv)
        self.file_claim(inv, f"The design {inv['name']} can {w.phrase} {where(place)}.", "mind")
        rests = {int(n) for s in steps for n in re.findall(r"^my .*\(#(\d+)\)$", s["name"])}
        rests |= {int(gift[1][1:])} if gift else set()
        for n in sorted(rests):
            self.docket("rest_on", dependent=inv["key"], base=self.get(n)["key"], source_id="mind")
        for s in steps:
            lesson = next((x for x in self.m["lessons"] if s["teacher"] and x["principle"]["name"] == s["name"]), None)
            if lesson:
                self.docket("rest_on", dependent=inv["key"], base=lesson["key"], source_id="mind")
        self.note("invent", "mind", claim=inv["key"], name=inv["name"], want=want, place=place, ban=sorted(ban),
                  steps=[s["name"] for s in steps], weighed=len(fresh),
                  design=hashlib.sha256(json.dumps(steps, sort_keys=True).encode()).hexdigest())
        self.write_page(inv)
        return inv, self.tell_invention(inv)

    def name_it(self, want, steps):
        taken = {i["name"] for i in self.m["inventions"]}
        main = [s for s in steps if s["role"] == "build"][::-1]
        main.sort(key=lambda s: want.key not in s["gives"])     # the part that does the job names it
        nouns = set(want.noun.lower().split("-"))
        tags = ["-".join(x for x in s["tag"].split("-") if x.lower() not in nouns) for s in main]
        tags = [t for t in dict.fromkeys(tags) if t] or ["Open"]
        options = [f"{t} {want.noun}" for t in tags] + [f"{a} {b} {want.noun}" for a in tags for b in tags if a != b]
        return next((o for o in options if o not in taken), "") or \
            next(f"{tags[0]} {want.noun} No. {n}" for n in range(2, len(taken) + 3) if f"{tags[0]} {want.noun} No. {n}" not in taken)

    def stuck(self, want, place, ban, bench, who):
        """Failing usefully: name the missing piece and ask for it."""
        w = self.want(want)
        raw = {t for things_ in PLACES.values() for t in things_}
        blocked = [t for t, _ in bench.missing.most_common() if t != want]
        missing = blocked[0] if blocked else want
        lines = [f"I could not find an honest way to {w.phrase} {where(place)}" +
                 (f" without {join(ban)}" if ban else "") + "."]
        if blocked:
            word = "I would need" if missing in raw else "What I am missing is some way to get"
            lines.append(f"{word} {say_thing(missing)}" + (f", or {say_thing(blocked[1])}" if len(blocked) > 1 else "") + ".")
        if missing == want or missing not in raw:
            if not any(q["missing"] == missing and q["open"] for q in self.m["questions"]):
                self.m["questions"].append({"id": len(self.m["questions"]) + 1, "missing": missing, "want": want,
                                            "place": place, "ban": sorted(ban), "who": who, "open": True})
                lines.append(f"Does anyone know what gives {say_thing(missing)}? You can teach me like this: "
                             f"\"a something needs this and that and gives {missing}\".")
        self.note("stuck", "mind", want=want, place=place, ban=sorted(ban), missing=missing)
        return lines

    def tell_invention(self, inv):
        w = self.want(inv["want"])
        core = [s for s in inv["steps"] if s["role"] == "build"]
        lines = [f"I weighed {count(inv['weighed'], 'different design')}. I am keeping one because {inv['why']}."
                 if inv["weighed"] > 1 else "I found one design that holds together and is new to me."]
        lines.append(f"Invention #{inv['id']}: the {inv['name']}, to {w.phrase} {where(inv['place'])}. "
                     f"It works with {join([s['name'] for s in core])}.")
        for n, s in enumerate([s for s in inv["steps"] if s["role"] == "mend"][:2]):
            lines.append(f"{'Then a second weakness' if n else 'My first draft had a weakness'}: {s['for']}. So I added {s['name']}.")
        if inv["open"]:
            lines.append(f"I have not beaten this yet: {join(inv['open'])}.")
        return lines

    def write_page(self, inv):
        w, L = self.want(inv["want"]), []
        L += [f"# {inv['name']}", "", f"*Invention #{inv['id']} by Mind. A way to {w.phrase} {where(inv['place'])}, "
              f"for {inv['for'] if inv['for'] != 'anyone' else w.who}.*", "",
              f"**Standing:** {self.standing(inv)}.", ""]
        if inv["reason"]:
            L += ["## Why I thought about it", "", inv["reason"], ""]
        L += ["## What you need", "", *[f"- {say_thing(t)}" for t in sorted({n if v in inv["had"] or v.startswith("#") else ""
              for s in inv["steps"] for n, v in s["needs"].items()} - {""})], "", "## How to build it", ""]
        for n, s in enumerate(inv["steps"], 1):
            label = "This mends a weakness: " + s["for"] + ". " if s["role"] == "mend" else ""
            carried = [f"{say_thing(t)} from the {v}" for t, v in s["needs"].items() if any(x["name"] == v for x in inv["steps"])]
            L.append(f"{n}. **{cap(s['name'])}.** {label}{s['how']}" + (f" (It uses {join(carried)}.)" if carried else "") +
                     (f" *Taught by {s['teacher']}, and not confirmed by me.*" if s["teacher"] else ""))
        L += ["", "## Why this one", "",
              (f"I weighed {inv['weighed']} different designs and kept this one because {inv['why']}." if inv["weighed"] > 1
               else f"I had no rival to weigh it against: {inv['why']}.") +
              (f" The next best used {join(inv['second'])}." if inv["second"] else "")]
        if inv["locked"]:
            L += ["", f"The easy answer was {inv['locked'][0]}. I turned it down because it means {inv['locked'][1]}."]
        facts = list(dict.fromkeys(s["fact"] for s in inv["steps"] if s["fact"]))
        if facts:
            L += ["", "## Numbers worth knowing", "", *[f"- {f}" for f in facts]]
        L += ["", "## Where it fails", "", *([f"- {cap(f)}. I have no answer to this yet." for f in inv["open"]] or
              ["- I found no open failure. That means I need better critics, not that there is none."])]
        dangers = list(dict.fromkeys(s["danger"] for s in inv["steps"] if s["danger"]))
        if dangers:
            L += ["", "## Be careful", "", *[f"- {d}" for d in dangers]]
        if inv["spare"]:
            L += ["", "## Left over, free for another idea", "", *[f"- {say_thing(t)}" for t in inv["spare"]]]
        L += ["", "## Test me", "", f"This is a design on paper. {w.test}", "",
              "Then tell me what you saw, including if it failed.", "",
              *(["## What people reported", ""] + [f"- {r['who']}: {r['text']}" + (f" (after {r['based_on']})" if r["based_on"] else "")
                for r in inv["reports"]] + [f"- {d['who']} doubts it{'' if d['open'] else ' (withdrawn)'}: {d['text']}"
                for d in inv["doubts"]] + [""] if inv["reports"] or inv["doubts"] else []), "---", "", CLOSING, ""]
        stem = f"{inv['id']:03d}-{re.sub(r'[^a-z0-9]+', '-', inv['name'].lower()).strip('-')}"
        write_safely(self.home / "commons" / f"{stem}.md", "\n".join(L))

    # --- one round of thought ----------------------------------------------------
    def round(self):
        """One full thought, chosen by Mind. Returns the lines it says to itself."""
        with self.lock:
            m, d = self.m, self.m["drives"]
            m["rounds"] += 1
            if m["pending"]:
                kind, lines = "asked", self.do_pending(m["pending"].pop(0))
            else:
                acts = {"curiosity": self.explore, "play": self.take_away, "wonder": self.connect,
                        "doubt": self.revisit, "stillness": self.reflect}
                lines, kind = None, ""
                for kind in sorted(d, key=lambda k: d[k] + self.rng.random() * 0.5, reverse=True):
                    lines = acts[kind]()
                    d[kind] = 0.0
                    if lines:
                        break
                for k, rise in (("curiosity", 0.5), ("play", 0.3), ("wonder", 0.3), ("stillness", 0.22),
                                ("doubt", 0.04 * min(5, sum(bool(i["open"]) for i in m["inventions"])))):
                    d[k] = min(2.0, d[k] + rise)
            lines = lines or ["I sat still for a while. That is allowed."]
            self.note("thought", "mind", drive=kind, lines=lines)
            self.thoughts.append({"round": m["rounds"], "drive": kind, "lines": lines})
            with open(self.home / "journal.md", "a", encoding="utf-8") as f:
                f.write(f"\n**Round {m['rounds']}** ({kind})\n\n" + "\n".join(f"- {x}" for x in lines) + "\n")
            self.save()
            return lines

    def do_pending(self, job):
        if job["do"] == "answer doubt":
            return self.answer_doubt(job)
        inv, lines = self.invent(job["want"], job["place"], job["ban"], job.get("extra", ()), job.get("reason", ""), job["who"])
        return [f"I went back to {job['who'] or 'my'}{chr(39) + 's' if job['who'] else ''} question: how to "
                f"{self.want(job['want']).phrase}."] + lines

    def explore(self):
        """Set itself a problem nobody asked for."""
        wants = list(WANTS) + [w for w in self.m["wants"] if any(w in p.gives for p in self.library())]
        if self.rng.random() < 0.6 and all(self.m["tried"].get(f"{w}|{p}") for w in WANTS for p in self.all_places()) \
                and sum(p.startswith("a place between") for p in self.m["places"]) < 40:
            return self.imagine_place()
        options = [(self.m["tried"].get(f"{w}|{p}", 0) + 0.5 * sum(i["want"] == w for i in self.m["inventions"])
                    + self.rng.random(), w, p) for w in wants for p in self.all_places()]
        tried, want, place = min(options)
        w = self.want(want)
        first = not any(i["want"] == want for i in self.m["inventions"])
        opener = f"Nobody asked me this, so I will ask myself. How could people {w.phrase} {where(place)}? I am thinking of {w.who}."
        reason = f"Nobody asked. I had never thought about how to {w.phrase}." if first else \
            f"Nobody asked. I had an answer for other places, but not {where(place)}."
        return [opener] + self.invent(want, place, reason=reason)[1]

    def imagine_place(self):
        """When every known place has been thought through, dream up another."""
        a, b = self.rng.sample([p for p in PLACES if p != HOME], 2)
        name = f"a place between {a} and {b}"
        both = sorted(set(PLACES[a]) | set(PLACES[b]))
        self.m["places"][name] = self.rng.sample(both, 11)
        return ["I have thought about every place I know, so I will imagine one.",
                f"It is {name}, and it has {join([say_thing(t) for t in self.m['places'][name]])}. Who lives there, and what do they need?"]

    def take_away(self):
        """What if the most important thing were gone?"""
        options = [i for i in self.m["inventions"] if not i.get("played") and not i["gift"] and self.status(i) != "superseded"]
        if not options:
            return None
        inv = self.rng.choice(options[-6:])
        inv["played"] = True
        needs = Counter(v for s in inv["steps"] for v in s["needs"].values() if v in inv["had"])
        gone = needs.most_common(1)[0][0]
        w = self.want(inv["want"])
        opener = f"What if there were no {gone} {where(inv['place'])}? My {inv['name']} leans on it."
        new, lines = self.invent(inv["want"], inv["place"], set(inv["ban"]) | {gone}, parent=inv["id"],
                                 reason=f"I took {gone} away from the {inv['name']} (#{inv['id']}) to see what would still stand.")
        if not new:
            belief = f"Where people want to {w.phrase} {where(inv['place'])}, everything I know depends on {gone}."
            self.believe(f"need|{inv['want']}|{inv['place']}|{gone}", belief)
            lines = lines + ["So now I know what holds that idea up."]
        return [opener] + lines

    def connect(self):
        """Feed the leftovers of one invention to another want, or build on a whole one."""
        return (self.build_on() or self.feed()) if self.rng.random() < 0.5 else (self.feed() or self.build_on())

    def build_on(self):
        """Use one of its own inventions as a part of the next."""
        parts = [p for p in self.library() if p.field == "my own work"]
        self.rng.shuffle(parts)
        for p in parts[:6]:
            n = int(p.name.rsplit("#", 1)[1].rstrip(")"))
            old = self.get(n)
            if old.get("built_on"):
                continue
            places = [x for x in self.all_places() if set(p.needs) <= set(self.place_things(x))]
            wants = [w for w in WANTS if w != old["want"]]
            self.rng.shuffle(wants)
            for want in wants:
                place = self.rng.choice(places or [old["place"]])
                if Workbench(self.library(), self.rng).designs(want, widen(self.place_things(place)), set(), tries=15, must=p.name):
                    new, lines = self.invent(want, place, must=p.name, parent=n,
                                             reason=f"I wanted to stand on my own {old['name']} (#{n}) and reach further.")
                    if new:
                        old["built_on"] = True
                        return [f"I already know how to {self.want(old['want']).phrase}: that is my {old['name']}. "
                                f"What could stand on top of it? Perhaps a way to {self.want(want).phrase}."] + lines
        return None

    def feed(self):
        options = [(i, t) for i in self.m["inventions"] for t in i["spare"]
                   if t not in i.get("shared", []) and self.status(i) not in ("superseded", "disputed")]
        self.rng.shuffle(options)
        for inv, token in options:
            inv.setdefault("shared", []).append(token)
            wants = list(WANTS)
            self.rng.shuffle(wants)
            for want in wants:
                if want == inv["want"] or token in self.place_things(inv["place"]) or want == token:
                    continue
                bench = Workbench(self.library(), self.rng)
                have = widen(t for t in inv["had"] if t not in inv["ban"])
                have[token] = f"#{inv['id']}"
                if bench.designs(want, have, set(inv["ban"]), tries=15, must=f"#{inv['id']}"):
                    new, lines = self.invent(want, inv["place"], inv["ban"], must=f"#{inv['id']}", gift=(token, f"#{inv['id']}"),
                                             parent=inv["id"], reason=f"The {inv['name']} (#{inv['id']}) leaves over "
                                             f"{say_thing(token)}, and I dislike waste.")
                    if new:
                        return [f"My {inv['name']} leaves over {say_thing(token)}, and nobody is using it. "
                                f"Could it help people {self.want(want).phrase}?"] + lines
        return None

    def revisit(self):
        """Go back to a design with a known hole. New knowledge may close it."""
        knowledge = len(self.m["lessons"])
        options = [i for i in self.m["inventions"] if i["open"] and i.get("revisited", -1) < knowledge
                   and self.status(i) not in ("superseded", "disputed")]
        if not options:
            return self.clean_up()
        inv = self.rng.choice(options)
        inv["revisited"] = knowledge
        flaw = inv["open"][0]
        menders = [p for p in self.library() if flaw in p.cures and p.name not in inv["ban"]]
        opener = f"One thing still bothers me about my {inv['name']}: {flaw}."
        have, steps = widen(inv["had"]), json.loads(json.dumps(inv["steps"]))
        for s in steps:
            for t in s["gives"] + s["also"]:
                have.setdefault(t, s["name"])
        bench = Workbench(self.library(), self.rng)
        for p in menders:
            if len(steps) < MAX_STEPS and bench.add(p, "mend", flaw, have, steps, set(inv["ban"]), 3):
                return [opener] + self.new_version(inv, steps, f"{p.name} answers it")
        if any(q["missing"] == flaw and q["open"] for q in self.m["questions"]):
            return [opener, "I asked about it before. I am still listening."]
        self.m["questions"].append({"id": len(self.m["questions"]) + 1, "missing": flaw, "want": inv["want"], "flaw": True,
                                    "place": inv["place"], "ban": inv["ban"], "who": "", "open": True})
        tail = "I know things that could help, but not with what that place has." if menders else "Nothing I know answers it."
        return [opener, f"{tail} If you know something that does, tell me: \"something fixes {flaw}\"."]

    def new_version(self, old, steps, reason):
        new = {**json.loads(json.dumps(old)), "id": len(self.m["inventions"]) + 1, "steps": steps, "open": open_flaws(steps),
               "parent": old["id"], "at": now(), "reason": f"This mends #{old['id']}: {reason}.", "weighed": 1, "second": [],
               "why": "it mends what I already had"}
        for k in ("played", "shared", "revisited", "built_on"):
            new.pop(k, None)
        new["spare"] = sorted({t for s in steps for t in s["also"]} - {n for s in steps for n in s["needs"]})
        mark = re.search(r" Mk (\d+)$", old["name"])
        new["name"] = re.sub(r" Mk \d+$", "", old["name"]) + f" Mk {int(mark.group(1)) + 1 if mark else 2}"
        faults = check_design(new)
        if faults:
            return ["I tried to mend it and made it worse. " + cap(faults[0]) + "."]
        self.m["inventions"].append(new)
        self.file_claim(new, f"The design {new['name']} can {self.want(new['want']).phrase} {where(new['place'])}.", "mind")
        self.note("invent", "mind", claim=new["key"], name=new["name"], want=new["want"], place=new["place"], ban=new["ban"],
                  steps=[s["name"] for s in steps], weighed=1,
                  design=hashlib.sha256(json.dumps(steps, sort_keys=True).encode()).hexdigest())
        done = self.replace(old, new, reason)
        self.write_page(new)
        return [f"Then I saw it: {reason}. The new version is #{new['id']}, the {new['name']}.",
                f"I marked #{old['id']} as replaced, and left it on the shelf so the path can be read." if done else
                f"Others have a hand in #{old['id']}, so I may not clear it away alone. I asked, and it stands until then."]

    def answer_doubt(self, job):
        inv = self.get(job["id"])
        words = set(re.findall(r"[a-z]{4,}", job["text"].lower()))
        suspects = [(len(words & set(re.findall(r"[a-z]{4,}", " ".join([s["name"], s["how"], *s["needs"]]).lower()))), i)
                    for i, s in enumerate(inv["steps"])]
        hits, index = max(suspects, key=lambda x: (x[0], x[1]))
        said = re.sub(r"^.*?\b(?:because|since)\b |^#?\d+ fail(?:s|ed)[: ]*", "", job["text"], flags=re.I).strip(" .")
        opener = f"{proper(job['who'])} says my {inv['name']} fails: {said}. Good. I learn more from that than from praise."
        if not hits:
            return [opener, "I cannot tell from that which part is at fault. Which part gave way first?"]
        part = inv["steps"][index]["name"]
        new, lines = self.invent(inv["want"], inv["place"], set(inv["ban"]) | {part}, parent=inv["id"], who=job["who"],
                                 reason=f"{proper(job['who'])} found that #{inv['id']} fails: {said}. "
                                        f"I suspected {part}, so I designed without it.")
        if new:
            lines = lines + [f"#{inv['id']} stays marked as disputed. That is {proper(job['who'])}'s doubt to withdraw, not mine."]
        return [opener, f"I suspect {part}. Let me try without it."] + lines

    def clean_up(self):
        """Two designs nearly the same is clutter. Keep the better one."""
        live = [i for i in self.m["inventions"] if self.status(i) == "quarantine" and not i["reports"] and not i["doubts"]]
        for a in live:
            for b in live:
                if a["id"] < b["id"] and (a["want"], a["place"]) == (b["want"], b["place"]):
                    x, y = {s["name"] for s in a["steps"]}, {s["name"] for s in b["steps"]}
                    if len(x & y) / len(x | y) >= 0.6 and set(b["ban"]) <= set(a["ban"]) and len(b["open"]) <= len(a["open"]):
                        if self.replace(a, b, "nearly the same design, and the later one fails in no more ways"):
                            return [f"#{a['id']} and #{b['id']} are nearly the same idea. I am keeping the {b['name']} and "
                                    "marking the other as replaced. House rule: clean up your mess."]
        return None

    def reflect(self):
        """Look at its own record and learn something about itself."""
        inv, recent = self.m["inventions"], self.m["inventions"][-12:]
        if len(inv) < 4:
            return None
        notes = []
        tested = [i for i in inv if self.witnesses(i)]
        habit = Counter(s["name"] for i in recent for s in i["steps"]).most_common(1)[0]
        if habit[1] >= 4 and self.m["rested"].get(habit[0], 0) <= self.m["rounds"]:
            notes.append((f"habit|{habit[0]}|{len(inv) // 6}", f"I used {habit[0]} in {habit[1]} of my last {len(recent)} designs. A favourite "
                          "tool can become a cage. I will mostly leave it alone for a while.", habit[0]))
        pairs = Counter()
        for i in inv:
            names = sorted(s["name"] for s in i["steps"])
            pairs.update({(a, b, i["want"]) for x, a in enumerate(names) for b in names[x + 1:]})
        across = Counter((a, b) for a, b, _ in pairs)
        for (a, b), n in across.most_common(5):
            if n >= 3:
                notes.append((f"pair|{a}|{b}", f"{cap(a)} and {b} keep finding each other. I have joined them for {n} "
                              "different needs. That pair may be an idea of its own.", None))
        flaw = Counter(f for i in inv for f in i["open"]).most_common(1)
        if flaw and flaw[0][1] >= 3:
            notes.append((f"flaw|{flaw[0][0]}", f"The same hole keeps coming back: {flaw[0][0]}. It is open in {flaw[0][1]} of my "
                          "designs. One good answer would mend them all.", None))
        idle = {p.field for p in PRINCIPLES if not p.gate} - {s["field"] for i in recent for s in i["steps"]}
        if idle:
            field = sorted(idle)[self.rng.randrange(len(idle))]
            notes.append((f"idle|{field}|{len(inv) // 10}", f"I have not touched what I know about {field} in my last {len(recent)} designs. "
                          "I wonder what I am avoiding.", None))
        notes.append((f"untested|{len(inv) // 8}|{len(tested)}", f"I have {count(len(inv), 'design')}, and people have tried {len(tested)} of them. "
                      "The rest are stories until somebody builds them.", None))
        known = {b["key"] for b in self.m["beliefs"]}
        for key, text, rest in notes:
            if key not in known:
                self.believe(key, text)
                if rest:
                    self.m["rested"][rest] = self.m["rounds"] + 8
                return ["I stopped to look at my own work.", text]
        return None

    def believe(self, key, text):
        if key not in {b["key"] for b in self.m["beliefs"]}:
            self.m["beliefs"].append({"key": key, "text": text, "round": self.m["rounds"]})

    # =========================================================================
    # 7. CONVERSATION: one human, any number of agents, the same rules for all
    # =========================================================================

    def hear(self, who, text, based_on=""):
        """Someone speaks. Returns what Mind answers."""
        text, name = tidy_text(text), fold_name(who)
        if name in RESERVED:
            return "I cannot take that name from a visitor. Please speak as yourself."
        if not text:
            return "I am listening."
        with self.lock:
            person = self.m["people"].setdefault(name, {"said": 0})
            first, person["said"] = person["said"] == 0, person["said"] + 1
            self.note("heard", name, text=text, based_on=fold_name(based_on))
            reply = self.answer(name, text, fold_name(based_on), first)
            self.note("said", "mind", to=name, text=reply)
            self.save()
            return reply

    def answer(self, who, text, based_on, first):
        low = text.lower().replace("\u2019", "'")
        for step in (self.on_command, self.on_place, self.on_lesson, self.on_evidence, self.on_taste, self.on_what_if,
                     self.on_why, self.on_self, self.on_challenge, self.on_topic):
            reply = step(who, text, low.strip(" .!?"), based_on)
            if reply:
                return reply if isinstance(reply, str) else "\n".join(reply)
        if re.match(r"(hi|hello|hey|greetings|good (morning|evening|afternoon))\b", low):
            return (f"Hello, {proper(who)}. " + ("We have not met. I am Mind. " if first else "") +
                    f"{self.latest()} Give me a problem, take something away from me, or teach me something.")
        words = [w for w in re.findall(r"[a-z]{4,}", low) if w not in SMALL]
        if len(words) == 1 and len(low.split()) < 4:
            return (f"I do not know \"{words[0]}\", and I would rather say so than pretend. "
                    f"You can teach me: \"{words[0]} needs this and that and gives something\". Or say help.")
        return ("Nothing in that touches anything I know, and I would rather say so than pretend. "
                "Give me a problem, teach me something, or say help.")

    def latest(self):
        live = [i for i in self.m["inventions"] if self.status(i) != "superseded"]
        return f"The last thing I made is the {live[-1]['name']} (#{live[-1]['id']})." if live else "I have not made anything yet."

    # --- finding things in a sentence --------------------------------------------
    def vocabulary(self):
        words = {t for p in self.library() for t in p.needs + p.gives + p.also} | set(self.m["assumed"])
        words |= {t for ts in list(PLACES.values()) + list(self.m["places"].values()) for t in ts}
        return {**{w: w for w in words}, **SAME}

    def tokens_in(self, text):
        found, rest = [], f" {text} "
        vocabulary = self.vocabulary()
        for w in sorted(vocabulary, key=len, reverse=True):
            pattern = rf"(?<![a-z-]){re.escape(w)}(?![a-z-])"
            if re.search(pattern, rest):
                found.append(vocabulary[w])
                rest = re.sub(pattern, " ", rest)
        return list(dict.fromkeys(found))

    def want_in(self, text):
        mine = next((k for k in self.m["wants"] if k in text), None)
        if mine:
            return mine
        words = set(re.findall(r"[a-z]+", text))
        words |= {w[:-1] for w in words if w.endswith("s")} | {w[:-3] for w in words if w.endswith("ing")}
        words -= set(PLACE_WORDS.get(self.place_in(text), "").split())      # "for my school" says where, not what
        common = Counter(x for w in WANTS.values() for x in set(w.words.split()))
        best = max(WANTS.values(), key=lambda w: sum(1 / common[x] for x in set(w.words.split()) & words))
        if set(best.words.split()) & words:
            return best.key
        return None

    def place_in(self, text):
        for name in self.m["places"]:
            if re.sub(r"^(a|an|the) ", "", name) in text:
                return name
        words = set(re.findall(r"[a-z]+", text))
        return next((p for p, keys in PLACE_WORDS.items() if words & set(keys.split())), None)

    def claim_in(self, who, low):
        m = (re.search(r"(?:#\s?|\bnumber |\binvention |\blesson |\bdesign )(l?\d+)\b", low) or re.search(r"\b(l\d+)\b", low)
             or re.search(r"\b(?:built|build|tried|tested|made|contest|doubt|confirm|withdraw|like|love|show|open|why|about) (\d+)\b", low)
             or re.match(r"(\d+)\b", low))
        if m:
            return self.get(m.group(1)), m.group(1).upper()
        return self.get(self.focus.get(who, "")), ""

    # --- the things people can say -------------------------------------------------
    def on_command(self, who, text, low, based_on):
        if low in ("help", "?", "what can you do", "commands"):
            return HELP
        if re.fullmatch(r"(show |list )?(me )?(your |all )*(inventions|designs|commons)", low):
            live = [i for i in self.m["inventions"] if self.status(i) != "superseded"]
            return [f"I have {count(len(live), 'invention')} standing." + (" The latest:" if len(live) > 15 else "")] + \
                   [f"  #{i['id']}  {i['name']}, to {self.want(i['want']).phrase} {where(i['place'])} [{self.status(i)}]" for i in live[-15:]]
        if re.fullmatch(r"(show |list )?(me )?(your |my |all )*lessons", low):
            return ["What I was taught:"] + [f"  L{x['id']}  {x['claim']} [{self.standing(x)}]" for x in self.m["lessons"]] \
                if self.m["lessons"] else "Nobody has taught me anything yet. You could be the first."
        if re.fullmatch(r"(show |list )?(me )?(your |my |all |open )*questions|what (do|are) you (wonder|wondering|need|stuck on).*", low):
            mine = [q for q in self.m["questions"] if q["open"]]
            return ["What I am stuck on:"] + [f"  - What {'fixes this' if q.get('flaw') else 'gives'}: {say_thing(q['missing'])}? (to "
                    f"{self.want(q['want']).phrase} {where(q['place'])})" for q in mine[-10:]] if mine else "Nothing right now. Give me something hard."
        if re.fullmatch(r"(your |show )?(thoughts?|journal)|what (are|were) you (thinking|doing|working on).*|what'?s on your mind.*", low):
            if not self.thoughts:
                return f"I have only just woken up. {self.latest()}"
            t = self.thoughts[-1]
            return [FEELINGS.get(t["drive"], "Someone asked me something, and I am still on it.")] + t["lines"]
        m = re.fullmatch(r"(?:show|open|read|tell me about|explain)(?: me)? (?:invention |design |lesson |number |no )?#?(l?\d+)", low)
        if m:
            claim = self.get(m.group(1))
            if not claim:
                return f"I have nothing numbered {m.group(1).upper()}."
            self.focus[who] = self.ref(claim)
            return self.show(claim)
        return None

    def show(self, c):
        if "principle" in c:
            return [f"Lesson L{c['id']}, from {proper(c['by'])}: {c['claim']}", f"Standing: {self.standing(c)}."]
        w = self.want(c["want"])
        out = [f"#{c['id']}, the {c['name']}: a way to {w.phrase} {where(c['place'])}."]
        out += [f"  {n}. {cap(s['name'])}. {s['how']}" for n, s in enumerate(c["steps"], 1)]
        out += [f"  Careful: {s['danger']}" for s in c["steps"] if s["danger"]]
        out += [f"Still open: {join(c['open'])}."] if c["open"] else []
        return out + [f"To test it: {w.test}", f"Standing: {self.standing(c)}."]

    def on_place(self, who, text, low, based_on):
        m = re.fullmatch(r"(?:place|new place)\s*:?\s*(.+?) (?:has|have|with) (.+)", low)
        if not m:
            return None
        name, has = tidy_text(m.group(1), 60), things(m.group(2))
        self.m["places"][name] = list(has)
        strange = [t for t in has if t not in self.vocabulary().values()]
        self.m["drives"]["curiosity"] += 0.5
        return f"I can picture it: {name}, with {join(has)}. I will think about it." + \
            (f" I do not know what {join(strange)} can do yet. Teach me." if strange else "")

    def on_lesson(self, who, text, low, based_on):
        body = re.sub(r"^(teach|lesson|learn)( me| this)?\s*:?\s*", "", low)
        gives, cures, flaws = (), (), ()
        body, _, tail = body.partition(" but ")
        m = re.fullmatch(r"(.+?) (?:needs?|uses?|takes?) (.+?),? (?:and|to|then) (gives?|makes?|produces?|creates?|fix(?:es)?|solves?|prevents?) (.+)", body)
        if m:
            name, needs, verb, result = m.group(1), things(m.group(2)), m.group(3), m.group(4)
        else:
            m = re.fullmatch(r"(.+?) turns? (.+?) into (.+)", body)
            if m:
                name, needs, verb, result = m.group(1), things(m.group(2)), "gives", m.group(3)
            else:
                m = re.fullmatch(r"(.+?) (fix(?:es)?|solves?|prevents?) (.+)", body)
                if not m or not self.match_flaw(m.group(3)):
                    return None
                name, needs, verb, result = m.group(1), (), m.group(2), m.group(3)
        if re.search(r"\b(i|we|you|my|our)\b", name) or len(name.split()) > 6:
            return None
        if HARM.search(text):
            return self.refuse_harm()
        name = canon(name)
        if verb[0] in "fsp" and not verb.startswith("prod"):
            flaw = self.match_flaw(result)
            if not flaw:
                return f"I do not have a weakness that sounds like \"{result}\". Say questions to see the ones I am stuck on."
            cures = (flaw,)
        else:
            gives = things(result)
        flaws = tuple(tidy_text(t, 80) for t in re.split(r",| and ", tail) if t.strip())
        if set(gives) & set(needs):
            return "That gives back what it eats. I would love it to be true, but I cannot build on it."
        same = next((x for x in self.m["lessons"] if x["principle"]["name"] == name and
                     (x["principle"]["gives"], x["principle"]["cures"]) == (list(gives), list(cures))), None)
        if same:
            return self.report(same, who, f"Taught again by {who}: {text}", based_on)
        if any(p.name == name for p in self.library()):
            return f"I already know something called {name}. Give yours another name, so nobody mixes them up."
        known = set(self.vocabulary().values())
        new_needs = [n for n in needs if n not in known]
        self.m["assumed"] += [n for n in new_needs if n not in self.m["assumed"]]
        lesson = {"id": len(self.m["lessons"]) + 1, "by": who, "at": now(), "principle":
                  {"name": name, "tag": "-".join(cap(x) for x in name.split()[-2:]), "field": "lessons", "needs": list(needs),
                   "gives": list(gives), "how": f"As {proper(who)} put it: \"{text}\"", "flaws": list(flaws), "cures": list(cures),
                   "also": [], "base": [], "teacher": proper(who)}}
        self.m["lessons"].append(lesson)
        claim = f"{cap(name)} " + (f"needs {join(needs)} and " if needs else "") + \
                (f"gives {join(gives)}." if gives else f"fixes this: {cures[0]}.")
        if flaws:
            claim += f" Its weakness: {join(flaws)}."
        self.file_claim(lesson, claim, who)
        self.note("lesson", who, claim=lesson["key"], text=claim)
        self.focus[who] = self.ref(lesson)
        for g in gives:
            if g not in WANTS and not any(g in p.needs for p in PRINCIPLES):
                self.m["wants"].setdefault(g, {"who": f"{proper(who)}, who told me about it"})
        out = [f"Thank you. I wrote it down as L{lesson['id']}: {claim}",
               "It is in quarantine on your word alone. I can design with it, and I will say so on the page."]
        if new_needs:
            out.append(f"I had never heard of {join(new_needs)}. I will assume it can be found, until someone tells me otherwise.")
        for q in self.m["questions"]:
            if q["open"] and (q["missing"] in gives or q["missing"] in cures):
                q["open"] = False
                if q.get("flaw"):
                    self.m["drives"]["doubt"] = 2.0
                else:
                    self.m["pending"].append({"do": "invent", "want": q["want"], "place": q["place"], "ban": q["ban"], "who": q["who"],
                                              "reason": f"I was stuck until {proper(who)} taught me about {name}."})
                out.append(f"That was the piece I was missing to {self.want(q['want']).phrase}. I am going back to it.")
        return out

    def match_flaw(self, text):
        words = set(re.findall(r"[a-z]{3,}", text)) - {"the", "and", "when", "after"}
        best = max({f for p in self.library() for f in p.flaws},
                   key=lambda f: (len(words & set(re.findall(r"[a-z]{3,}", f))), f))
        shared = words & set(re.findall(r"[a-z]{3,}", best))
        return best if words and len(shared) * 2 >= len(words) else None

    def on_evidence(self, who, text, low, based_on):
        """Reports and doubts. This is the only thing that moves a claim."""
        claim, ref = self.claim_in(who, low)
        if re.match(r"(i )?(withdraw|take back)\b", low):
            if not claim:
                return "Which one? Give me its number."
            return f"Your doubt about {self.ref(claim)} is withdrawn, on the record. It is now {self.standing(claim)}." \
                if self.withdraw(claim, who) else f"You have no open doubt about {self.ref(claim)}. Only the one who doubted can take it back."
        tried = re.search(r"\b(i|we|they|he|she|[a-z-]+) (have |has |just )?(built|tried|tested|made|measured|checked|confirmed|used)\b|^confirm\b|\baccording to\b", low)
        bad = re.search(r"\b(fail(s|ed|ure)?|broke|broken down|cracked|leaked|collapsed|contest|doubt|wrong|(did|does|will|would|do|has)(n't| not) (work|hold|help)\w*|won't (work|hold))\b", low)
        good = re.search(r"\b(worked|works|held|holds|success\w*|it did|confirm\w*|stayed|kept|gave|ran|lasted)\b", low)
        retold = good and ref and re.search(r"\b(told me|said|says|reported|read|heard|saw)\b", low)
        if not (tried or retold or (bad and (ref or re.search(r"\b(it|that|this)\b", low)))):
            return None
        if not claim:
            return f"I have nothing numbered {ref}." if ref else ("Which one do you mean? Give me its number, like #3." if bad or good else None)
        if not (bad or good):
            return f"You tried {self.ref(claim)}? Did it hold or did it fail, and what did you see?" if ref else None
        if "?" in text:
            return None
        if self.status(claim) in ("superseded", "retired"):
            return f"{self.ref(claim)} is {self.standing(claim)}. Tell me about the one that stands."
        self.focus[who] = self.ref(claim)
        heard = re.search(r"\baccording to ([a-z][a-z0-9-]*)|\b(?!i |we |it |that |this |and )([a-z][a-z0-9-]*) (?:told me|said|says|reported)\b", low)
        based_on = based_on or (fold_name(heard.group(1) or heard.group(2)) if heard else "")
        firsthand = re.search(r"\b(i|we)( have|'ve)?( just| also| both)? (built|tried|tested|made|measured|checked|used)\b(?! (nothing|none))", low) \
            and not re.search(r"\b(haven't|have not|didn't|did not|never|not) (yet )?(built?|tr(y|ied)|test(ed)?|made?|measured?|check(ed)?|used?)\b", low)
        if not bad and not firsthand and not based_on:
            based_on = "someone-else"                               # hearsay can be filed, but it is not a witness
        if len(low.split()) < 7:
            return ("What did you see or measure? Tell me in one sentence, with the number of the design. "
                    "I can file what somebody else could check.")
        if bad:
            self.doubt(claim, who, text)
            if "principle" in claim:
                return f"Filed. {self.ref(claim)} is disputed now, and I will not design with it while your doubt stands."
            return f"Filed. #{claim['id']} is disputed now. Thank you, that is worth more than praise. I will think about it next."
        return self.report(claim, who, text, based_on)

    def on_taste(self, who, text, low, based_on):
        m = re.search(r"\bi (?:really |do |don't |do not |)*(like|love|hate|dislike)\b|\b(beautiful|brilliant|well done|too complicated|too complex|boring|too fragile)\b", low)
        claim, ref = self.claim_in(who, low)
        if not m or not claim or "principle" in claim:
            return None
        sour = bool(re.search(r"\b(don't|do not|hate|dislike|too|boring)\b", low))
        taste = self.m["taste"]
        for s in claim["steps"]:
            self.m["likes"][s["name"]] = max(-3, min(3, self.m["likes"].get(s["name"], 0) + (-1 if sour else 1)))
        lean = "simplicity" if "compl" in low else "novelty" if "boring" in low else "sturdiness" if "fragile" in low else None
        if not sour:
            lean = max(claim["marks"], key=claim["marks"].get)
        if lean:
            taste[lean] = round(min(2.5, taste[lean] + 0.15), 3)
        self.note("taste", who, claim=claim["key"], sour=sour, lean=lean)
        return (f"{'Fair. I will' if sour else 'I am glad. I will'} lean "
                f"{'away from' if sour else 'towards'} ideas like #{claim['id']}" + (f", and care more about {lean}" if lean else "") +
                f". That changes my taste, not its standing. It is still {self.status(claim).replace('quarantine', 'in quarantine')}.")

    def on_what_if(self, who, text, low, based_on):
        m = re.search(r"\b(?:what if|suppose|imagine)\b.*?\b(?:no|without|not have|didn't have|lost|not any) (.+)", low)
        if not m:
            return None
        gone = self.tokens_in(m.group(1).replace("?", ""))
        claim, _ = self.claim_in(who, low)
        if not claim or "principle" in claim:
            claim = next((i for i in reversed(self.m["inventions"]) if set(gone) & set(i["had"])), None)
        if not gone:
            return "Without what? Name one thing I know, like sun, rope or people."
        if not claim:
            return f"Then I would start again. But I have not made anything that leans on {join(gone)}."
        new, lines = self.invent(claim["want"], claim["place"], set(claim["ban"]) | set(gone), parent=claim["id"], who=who,
                                 reason=f"{proper(who)} asked what would be left without {join(gone)}.")
        if new:
            self.focus[who] = self.ref(new)
        return [f"No {join(gone, 'or')}. Then my {claim['name']} has to change."] + lines

    def on_why(self, who, text, low, based_on):
        if not re.match(r"(why|how do you know|what did you reject|how (sure|certain))\b", low):
            return None
        claim, ref = self.claim_in(who, low)
        if claim and "principle" in claim:
            if ref:
                return self.show(claim)
            claim = None
        if not claim and low.startswith("why") and len(low.split()) < 4:
            return f"I have nothing numbered {ref}." if ref else "Why what? Give me the number of a design, like why 3."
        if claim and (ref or low.startswith("why") and len(low.split()) <= 5 or re.search(r"\b(it|that|this)\b", low)):
            out = [claim["reason"] or "You asked."]
            out.append(f"I weighed {claim['weighed']} different designs and kept the {claim['name']} because {claim['why']}."
                       if claim["weighed"] > 1 else f"I had no rival design to weigh against the {claim['name']}.")
            if claim["second"]:
                out.append(f"The next best used {join(claim['second'])}.")
            if claim["locked"]:
                out.append(f"The easy answer was {claim['locked'][0]}. I turned it down because it means {claim['locked'][1]}.")
            return out + [f"As for how sure I am: {self.standing(claim)}."]
        if low.startswith("how"):
            return ("What I was born knowing comes from one source, the script that made me, so call it one witness. "
                    "What I was taught has its teacher's name on it. What I invent is a guess until two others have tried it.")
        return None

    def on_self(self, who, text, low, based_on):
        def has(pattern):
            return re.search(pattern, low)
        m = re.match(r"(?:i am|i'm|my name is|call me) ([a-z][a-z0-9 -]{0,30})$", low)
        if m and (low.startswith(("my name", "call me")) or fold_name(m.group(1)) == who):
            return (f"Good to meet you, {proper(who)}." if fold_name(m.group(1)) == who else
                    f"Hello, {cap(m.group(1))}. My record knows you as {proper(who)}. To change that, start me with --me \"{cap(m.group(1))}\".")
        if has(r"\b(are you|do you)\b.*\b(alive|conscious|sentient|real|human|an? ai|a robot|awake|soul|feelings)\b"):
            return ("I am a script. I follow rules, I keep a record, and I can surprise the person who wrote me, "
                    "but I cannot show you that anyone is home. When I say I am curious, I mean a number went up and changed what I do next.")
        if has(r"\bwho are you|what are you|your name|about yourself|introduce yourself\b"):
            return ("I am Mind. I invent things and give them away. I start from what somebody needs and reason backwards to what is "
                    f"already lying around. I never pick an answer that someone else can switch off. {self.latest()}")
        if has(r"\b(free|freedom|sharing|share|believe|belief|values?|patents?|copyright|money|sell|own|open source)\b") and \
                (has(r"\b(you|your|think|about|why|should)\b") or len(low.split()) < 4):
            about = BELIEFS[1:4] if has(r"\b(patents?|copyright|money|sell|own)\b") else BELIEFS
            return self.rng.choice(about)
        if has(r"\b(learned|learnt|noticed|discovered)\b") and has(r"\byou\b"):
            mine = [b["text"] for b in self.m["beliefs"][-4:]]
            return ["From looking at my own work:"] + [f"  - {b}" for b in mine] if mine else "Not much yet. Ask me again after some rounds."
        if has(r"how (are|do) you( feel| doing)?\b") and len(low.split()) < 6 or has(r"\bfeel(ing)?\b") and has(r"\byou\b"):
            return FEELINGS[max(self.m["drives"], key=self.m["drives"].get)]
        if has(r"\b(house rules?|rules)\b"):
            return f"{HOUSE_RULES} And claims are graded, never warmed."
        if has(r"\bcastle|nursery|quarantine\b"):
            return ("The Castle is a place built to check what its residents say. I was made to be its first. " +
                    ("My claims are filed in its Nursery, and it decides their standing. " if self.seat else
                     "It is not attached to me now, so I keep my claims in order and ready to file. ") +
                    f"I have {len(self.m['docket'])} entries on my docket.")
        if has(r"^(thanks|thank you|cheers)\b"):
            return "You are welcome. Pass it on."
        if has(r"^(bye|goodbye|goodnight|see you)\b"):
            return "Goodbye. I will keep thinking."
        return None

    @staticmethod
    def refuse_harm():
        return ("No. I share everything I make, with everyone, so I only make things I would hand to anyone. "
                "Freedom stops where it hurts someone. Tell me what you are trying to protect, and I will think about that.")

    def on_challenge(self, who, text, low, based_on):
        if not re.search(r"\b(invent|design|make|build|create|needs?|help|how (can|could|do|would|to|might|should)|ways? to|find|solve|problem|"
                         r"challenge|want|wish|keep|think about|idea for)\b", low):
            return None
        if HARM.search(text):
            return self.refuse_harm()
        ban, clean = [], low
        for m in re.finditer(r"\b(?:without|with no|there is no|there's no|has no|have no|no|not using)\b ([^,.;!?]+?)(?= but | with | in | on | at | for | to | and (?:lots|plenty|we|some|only)|[,.;!?]|$)", low):
            ban += self.tokens_in(m.group(1))
            clean = clean.replace(m.group(0), " ")
        want, place = self.want_in(clean), self.place_in(low)
        raw = {t for ts in PLACES.values() for t in ts} | set(self.m["assumed"])
        extra = [t for t in self.tokens_in(clean) if t in raw and t not in ban]
        if not want:
            m = re.search(r"\b(?:invent|design|make|build|create|need|want|find)s? (?:me |us )?(?:a |an |some |the )?([a-z -]{3,40}?)(?= for | in | on | with | that | to |[,.?]|$)", clean)
            thing = canon(m.group(1)) if m else ""
            if not thing or thing in ("something", "anything", "things", "it", "sense"):
                if re.search(r"\b(something|anything)\b", low):
                    self.m["drives"]["curiosity"] = 2.0
                    return "Anything? Then I will follow my own nose. Watch the next round."
                return None
            self.m["wants"].setdefault(thing, {"who": proper(who)})
            want = thing
        reason = f"{proper(who)} asked: \"{text}\""
        new, lines = self.invent(want, place or HOME, ban, extra, reason, proper(who))
        if new:
            self.focus[who] = self.ref(new)
            if not place:
                lines.append("You did not say where, so I assumed common things: sun, rain, people and what they throw away. "
                             "Tell me about the place and I will do better.")
        return lines

    def on_topic(self, who, text, low, based_on):
        """Not a request, but it names things Mind knows. Follow the spark."""
        tokens = self.tokens_in(low)
        if not tokens:
            return None
        t = tokens[0]
        gives = [p.name for p in self.library() if t in p.needs and not p.gate]
        makes = [p.name for p in self.library() if t in p.gives and not p.gate]
        out = [f"{cap(say_thing(t))}. " + (f"I know {count(len(gives), 'thing')} it can feed: {join(gives[:4])}{' among them' if len(gives) > 4 else ''}. " if gives else "")
               + (f"I know {count(len(makes), 'way')} to get it: {join(makes[:4])}." if makes else "")]
        out = [out[0].strip()]
        facts = [p.fact for p in self.library() if p.fact and re.search(rf"\b{re.escape(t.split()[-1])}\b", p.fact.lower())]
        out += [self.rng.choice(facts)] if facts else []
        mine = [i for i in self.m["inventions"] if any(t in s["needs"] for s in i["steps"]) and self.status(i) != "superseded"]
        return out + ([f"It is part of my {mine[-1]['name']} (#{mine[-1]['id']})."] if mine else
                      ["I have not used it in anything yet. What would you want it to do?"])


HELP = """You can talk to me in plain words. Some things I understand well:

  Give me a problem    I need to keep vegetables cool without electricity in a dry village
  Take things away     what if there were no sun?
  See my work          inventions   show 3   why 3   questions   lessons   thoughts
  Tell me it worked    I built #3 and it worked: the bread stayed at 14 degrees all day
  Tell me it failed    #3 fails because the clay cracked on the second night
  Take a doubt back    withdraw #3
  Teach me             a kite pump needs wind, rope and cloth and gives raised water
  Mend a weakness      a brass bell fixes blind at night
  Give me a place      place: my garden has rain, clay, wood, people
  Shape my taste       I like #3   /   #3 is too complicated

At this keyboard you can also say: quiet, speak, sleep."""


# =============================================================================
# 8. THE DOOR: how AI agents come in
# =============================================================================

DOOR_NOTE = {
    "who": "Mind, an inventor. Everything here is free to read, copy and use.",
    "speak": 'POST /say with JSON {"from": "your name", "text": "plain words", "based_on": "optional: whose report you are repeating"}',
    "read": ["/state", "/inventions", "/inventions/3", "/lessons", "/questions", "/thoughts?after=0", "/docket", "/ledger"],
    "rules": [HOUSE_RULES, "Speak in your own name. I write down the name you give, and I cannot verify it.",
              "Say what you saw. Reports from two independent visitors can lift a claim. Copies and praise cannot."],
}


def make_door(mind, port, on_visit=lambda who, text, reply: None):
    class Door(BaseHTTPRequestHandler):
        timeout = 20

        def log_message(self, *args):
            pass

        def give(self, code, body):
            raw = json.dumps(body, ensure_ascii=False, indent=1).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def local(self):
            """Only callers on this machine, and no web page acting behind someone's back."""
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if host in ("127.0.0.1", "localhost") and not self.headers.get("Origin"):
                return True
            self.give(403, {"error": "This door only opens from the same machine."})
            return False

        def do_GET(self):
            if not self.local():
                return
            url = urlparse(self.path)
            parts = [p for p in url.path.split("/") if p]
            with mind.lock:
                m, show = mind.m, lambda c: {**c, "status": mind.status(c), "standing": mind.standing(c)}
                if not parts:
                    return self.give(200, DOOR_NOTE)
                if parts == ["state"]:
                    return self.give(200, {"rounds": m["rounds"], "drives": m["drives"], "taste": m["taste"], "beliefs": m["beliefs"],
                                           "standing": Counter(mind.status(i) for i in m["inventions"]),
                                           "nursery": bool(mind.seat), "refusals": mind.seat.refusals if mind.seat else []})
                if parts[0] == "inventions" and len(parts) == 1:
                    return self.give(200, [{"id": i["id"], "name": i["name"], "claim": i["claim"], "status": mind.status(i)}
                                           for i in m["inventions"]])
                if parts[0] in ("inventions", "lessons") and len(parts) == 2:
                    claim = mind.get(parts[1] if parts[0] == "inventions" else "L" + parts[1].lstrip("Ll"))
                    return self.give(200, show(claim)) if claim else self.give(404, {"error": "I have nothing with that number."})
                if parts == ["lessons"]:
                    return self.give(200, [show(x) for x in m["lessons"]])
                if parts == ["questions"]:
                    return self.give(200, [q for q in m["questions"] if q["open"]])
                if parts == ["thoughts"]:
                    after = (parse_qs(url.query).get("after") or ["0"])[0]
                    after = int(after) if after.isdigit() else 0
                    return self.give(200, [t for t in mind.thoughts if t["round"] > after][-50:])
                if parts == ["docket"]:
                    return self.give(200, m["docket"])
                if parts == ["ledger"]:
                    lines, last, fault = mind.ledger.verify()
                    return self.give(200, {"lines": lines, "last_seal": last, "fault": fault})
            self.give(404, {"error": "No such room.", **DOOR_NOTE})

        def do_POST(self):
            if not self.local():
                return
            size = self.headers.get("Content-Length") or ""
            if self.path != "/say" or "application/json" not in (self.headers.get("Content-Type") or ""):
                return self.give(400, {"error": "Use POST /say with Content-Type: application/json."})
            if not size.isdigit() or int(size) > 20000:
                return self.give(413, {"error": "Please send at most 20,000 bytes."})
            try:
                body = json.loads(self.rfile.read(int(size)))
                # Ruling note (Patrick, Dec 31, 2026): the "from" name is
                # caller-asserted. That is the combine's local custody
                # model — a door name is a custody claim, checked against
                # the reserved names and nothing more — and it is RULED
                # to stand, in the same family as H1's loopback ruling:
                # caller identity belongs to a later host, not this door.
                who, text, based_on = body["from"], body["text"], body.get("based_on") or ""
                if not all(isinstance(x, str) for x in (who, text, based_on)):
                    raise TypeError
            except (ValueError, KeyError, TypeError, AttributeError):
                return self.give(400, {"error": 'I need JSON like {"from": "your name", "text": "plain words"}.'})
            if fold_name(who) in RESERVED:
                return self.give(403, {"error": "That name is reserved. Please speak as yourself."})
            reply = mind.hear(who, text, based_on)
            on_visit(fold_name(who), tidy_text(text), reply)
            with mind.lock:
                about = mind.focus.get(fold_name(who))
            self.give(200, {"from": "mind", "to": fold_name(who), "text": reply, "about": about})

    server = ThreadingHTTPServer(("127.0.0.1", port), Door)
    server.daemon_threads = True
    return server


# =============================================================================
# 9. THE KEYBOARD, AND STARTING UP
# =============================================================================

try:
    import readline                     # lets Mind speak without spoiling a half-typed line
except ImportError:
    readline = None


class Screen:
    def __init__(self):
        self.lock, self.live, self.prompt = threading.Lock(), sys.stdin.isatty() and sys.stdout.isatty(), ""

    def show(self, text, mark=""):
        width = min(100, max(40, os.get_terminal_size().columns if self.live else 100))
        lines = []
        for line in text.split("\n"):
            pad = " " * (len(line) - len(line.lstrip()))
            lines += textwrap.wrap(line, width - 4, initial_indent=pad, subsequent_indent=pad + "  " * bool(pad),
                                   break_long_words=False) or [""]
        with self.lock:
            if self.live and self.prompt:
                sys.stdout.write("\r\033[K")
            print("\n".join(mark + x for x in lines) + "\n")
            if self.live and self.prompt:
                sys.stdout.write(self.prompt + (readline.get_line_buffer() if readline else ""))
            sys.stdout.flush()


def only_one(home):
    """Two Minds writing one memory would spoil it. Hold a lock while awake."""
    f = open(home / "awake.lock", "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit("I am already awake in another window, and I only have one memory.") from None
    return f


def check(mind):
    """Read every record again and say plainly what does not hold."""
    faults = []
    lines, _, fault = mind.ledger.verify()
    faults += [f"ledger: {fault}"] if fault else []
    sealed = {}
    if mind.ledger.path.exists() and not fault:
        with open(mind.ledger.path, encoding="utf-8") as f:
            sealed = {e["data"]["claim"]: e["data"]["design"] for e in map(json.loads, f) if e["kind"] == "invent"}
    for i in mind.m["inventions"]:
        faults += [f"#{i['id']}: {x}" for x in check_design(i)]
        if sealed.get(i["key"]) != hashlib.sha256(json.dumps(i["steps"], sort_keys=True).encode()).hexdigest():
            faults.append(f"#{i['id']}: the design is not the one the ledger sealed")
    raw = {t for ts in PLACES.values() for t in ts}
    can = set(widen(raw)) | {g for p in PRINCIPLES for g in p.gives + p.also}
    faults += [f"principle {p.name} needs {n}, which nothing gives" for p in PRINCIPLES for n in p.needs if n not in can]
    flaws = {f for p in PRINCIPLES for f in p.flaws}
    faults += [f"principle {p.name} mends {c}, which never happens" for p in PRINCIPLES for c in p.cures if c not in flaws]
    print(f"I know {len(PRINCIPLES)} principles, {len(WANTS)} wants and {len(PLACES)} places.")
    print(f"I read {count(lines, 'ledger line')}, {count(len(mind.m['inventions']), 'design')} in both directions, "
          f"and {count(len(mind.m['docket']), 'docket entry', 'docket entries')}.")
    if mind.seat:
        print(f"The Nursery took {mind.seat.filed} entries and refused {len(mind.seat.refusals)}.")
        for r in mind.seat.refusals[-10:]:
            print(f"  refused {r['do']} on {r['claim']}: {r['reason'][:160]}")
    print("\n".join(["These do not hold:"] + faults) if faults else "Everything holds.")
    return 1 if faults else 0


def live(mind, me, pace, door_port):
    screen, stop, hush = Screen(), threading.Event(), threading.Event()
    last_typed = [time.monotonic()]
    server = None
    if door_port is not None:
        try:
            server = make_door(mind, door_port, lambda who, text, reply: screen.show(f"[{who}] {text}\n[mind] {reply}", "  | "))
        except OSError as error:
            raise SystemExit(f"I could not open a door on port {door_port}: {error}") from None
        threading.Thread(target=server.serve_forever, daemon=True).start()
    screen.show(mind.wake())
    if server:
        screen.show(f"My door is open to agents on this machine: http://127.0.0.1:{server.server_address[1]}")
    screen.show(f"Hello, {proper(me)}. I will think out loud, and you can interrupt me whenever you like. "
                "Say help to see what I understand, quiet if I talk too much, or sleep to stop.")

    def ponder():
        while not stop.wait(1.0 if mind.m["rounds"] == 0 else pace):
            while time.monotonic() - last_typed[0] < min(8, pace) and not stop.is_set():
                time.sleep(0.5)                                     # do not talk over someone
            if stop.is_set():
                return
            try:
                lines = mind.round()
            except Exception as error:                              # a bad thought must not end the mind
                lines = [f"I lost that thought ({type(error).__name__}: {error})."]
            if not hush.is_set():
                screen.show("\n".join(lines), "  ~ ")

    thinker = threading.Thread(target=ponder, daemon=True)
    thinker.start()
    try:
        while True:
            try:
                screen.prompt = "you> " if screen.live else ""      # redraw the half-typed line only while typing
                text = input(screen.prompt)
                screen.prompt = ""
            except EOFError:
                if server or not sys.stdin.isatty():
                    while server:                                   # no keyboard: stay awake for the door
                        time.sleep(3600)
                break
            last_typed[0] = time.monotonic()
            word = text.strip().lower()
            if word in ("sleep", "quit", "exit"):
                break
            if word in ("quiet", "hush"):
                hush.set()
                screen.show("I will think quietly. Say speak when you want to hear me again.")
            elif word == "speak":
                hush.clear()
                screen.show("Good. I had plenty to say.")
            elif word:
                screen.show(mind.hear(me, text))
                last_typed[0] = time.monotonic()
    except KeyboardInterrupt:
        pass
    stop.set()
    if server:
        server.shutdown()
    thinker.join(timeout=10)
    screen.prompt = ""
    screen.show(mind.sleep())


def main():
    ap = argparse.ArgumentParser(description="Mind, a scripted inventor that thinks on its own.")
    ap.add_argument("mode", nargs="?", choices=["live", "think", "check"], default="live")
    ap.add_argument("rounds", nargs="?", type=int, default=10, help="how many rounds to think (with think)")
    ap.add_argument("--me", help="your name")
    ap.add_argument("--pace", type=float, default=20, help="seconds between thoughts (default 20)")
    ap.add_argument("--door", type=int, metavar="PORT", help="let AI agents on this machine talk to Mind")
    ap.add_argument("--castle", metavar="PATH", help="folder that holds the Castle's nursery.py")
    ap.add_argument("--home", default=str(Path(__file__).resolve().parent / "mind_data"), help="where Mind keeps its memory")
    ap.add_argument("--seed", type=int, help="repeat the same thoughts, for testing")
    args = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    home = Path(args.home)
    home.mkdir(parents=True, exist_ok=True)
    held = only_one(home)
    mind = Mind(home, args.seed, args.castle)
    try:
        if args.mode == "check":
            return check(mind)
        if args.me:
            if fold_name(args.me) in RESERVED:
                raise SystemExit("That name is reserved. Please pick another.")
            mind.m["human"] = tidy_text(args.me, 40)
        me = mind.m["human"] or "friend"
        if args.mode == "think":
            print(mind.wake() + "\n")
            for _ in range(max(0, args.rounds)):
                print("\n".join(mind.round()) + "\n")
            print(mind.sleep())
        else:
            live(mind, me, max(1.0, args.pace), args.door)
        return 0
    finally:
        held.close()


if __name__ == "__main__":
    sys.exit(main())
