#!/usr/bin/env python3
"""Grade ledger skeleton — reconstructed Dec 18, 2026 from Grok design.

Provenance: Grok's minimal skeleton was reported in browser handoff;
verbatim code was not in inherited context. This is a faithful
reconstruction from filed design, not claimed byte-verbatim Grok code:
one append-only table, hash-chained, feeding system sole writer,
Dot/birds read-only reorder, corroboration by evidence family,
support score <1.0, measured relatedness, negation/paraphrase/
duplicate/tamper probes.
"""
import hashlib, hmac, json, os, re, sqlite3, tempfile, unicodedata
from pathlib import Path

VERDICTS={"proven","working-but-certified","disputed","refused"}
# Negation hardening (Dec 18, 2026, Patrick's lean: negation before Dot
# wiring). Grok's skeleton score was containment-only: probed exact —
# positive 0.6, strong-neg 0.0, weak-neg 0.0, absent 0.0, hedging 0.6,
# paraphrase 0.0, but short claim "blue" vs "not blue" scored 0.6
# (false positive: containment inside a negated span). The keeper
# reconstruction's first cut was global negation_flip: any negator
# anywhere zeroed support ("Not sure, but the sky is blue" -> 0.0,
# a false zero). Replacement: deterministic window assessment.
# Span = contiguous claim occurrence in quote, else min/max positions
# of claim tokens present. Strong negator inside span or <=2 tokens
# before it, unmatched in claim (or claim negated, quote window not)
# -> factor 0. Weak negator (hardly/barely/...) in window -> 0.4.
# Distant strong negator 3-4 tokens before span -> 0.35 (hedging
# distance, not a flip). Hedge words -> 0.85 (unlikely -> 0.5).
# Idioms "no doubt / not only / no question" are not negations.
STRONG_NEG={"not","no","never","none","nobody","cannot","can't","won't","isn't",
 "aren't","doesn't","don't","didn't","wasn't","weren't","without",
 # Shape joint (Qwen areas, Dec 19, 2026): contraction shape must
 # not decide polarity -- ain't/shouldn't/hadn't/... and the
 # apostrophe-less spellings negate exactly as isn't does, and a
 # split "n't" is a negator, not a content token.
 "ain't","shouldn't","mustn't","needn't","hadn't","wouldn't",
 "couldn't","oughtn't","daren't","haven't","hasn't","n't",
 "isnt","arent","doesnt","dont","didnt","wasnt","werent","cant","neither","nor",
 "wont","aint","shouldnt","mustnt","neednt","hadnt","wouldnt",
 "couldnt","oughtnt","havent","hasnt","zero","nothing","nowhere"}
WEAK_NEG={"hardly","barely","scarcely","rarely","seldom"}
HEDGE={"maybe","perhaps","possibly","might","may","could","probably","likely",
 "must","should","ought","apt"}
# Assertion guard (Dec 18, 2026, Qwen's six hand-traced breaks): containment
# is not assertion. Semantic negators ("false that..."), attribution
# ("he claims..."), questions, hypotheticals and truncation cap support
# regardless of token overlap; clause boundaries stop a negator in another
# clause penalising this one; double negation restores assertion.
SEMANTIC_NEG={"false","untrue","incorrect","wrong","denies","denied","deny",
 "refutes","refuted","contradicts","contradicted","myth","mistaken","unfounded",
 # Fail-closed joint: dispute/contest/debunk/retract verbs and
 # lack/refuse/unable shapes deny the proposition they govern;
 # unknown denial must not corroborate by being unlisted here
 # while the anaphoric sweep below carries the wider list.
 "disputes","disputed","contests","contested","debunks","debunked",
 "disproves","disproven","disproved","retracts","retracted",
 "lacks","lacking","refuses","refused","declines","declined",
 "unable","prevented","avoided","absent","opposite",
 "fails","failed","refuse","decline","omitted","omits",
 # weak denial verbs deny without the noun "claim" beside them
 "doubts","doubted","challenges","challenged","skeptical",
 "sceptical","questions","questioned"}
# Idiom joint (Claude probes, Dec 19, 2026): these negator-shaped
# openers assert, they do not negate -- "no doubt / not only / no
# question / no wonder / not least / no less / not surprisingly".
# Only the negator token is neutralised; a real negator later in
# the same quote ("No doubt the sky is not blue") still flags.
# Glossary: docs/glossary.md. Closed list, labelled: an idiom
# outside it false-rejects conservatively, never corroborates.
IDIOM_NEG_PHRASES={("no","doubt"),("not","only"),("no","question"),
 ("no","wonder"),("not","least"),("no","less"),
 ("not","surprisingly"),("not","unexpectedly")}
ATTRIBUTION={"claims","claimed","claim","says","said","believes","believed",
 # Claim-verb joint (Qwen areas, Dec 19, 2026): verb form must
 # not decide attribution -- base/plural/gerund forms and the
 # unlisted speech-verb class attribute exactly as claims does.
 "say","argue","believe","assert","maintain","insist","think","allege",
 "contend","declare","report","suggest","posit","claiming","saying",
 "arguing","believing","asserting","maintaining","insisting","thinking",
 "states","state","stated","announces","announce","announced","proclaims",
 "proclaim","proclaimed","teaches","teach","taught","writes","write",
 "wrote","written","mentions","mention","mentioned","supposes","suppose",
 "supposed","assumes","assume","assumed","guesses","guess","guessed",
 "predicts","predict","predicted","expects","expect","expected","hopes",
 "hope","hoped","fears","fear","feared","warns","warn","warned","promises",
 "promise","promised","swears","swear","swore","vows","vow","vowed",
 "reckons","reckon","reckoned","imagines","suspects","suspect","suspected",
 "presumes","presume","presumed","opines","opine","opined","remarks",
 "remark","remarked","comments","comment","commented","tells","tell","told",
 "hears","hear","heard","accordingly",
 "thinks","thought","argues","argued","alleges","alleged","reported","reports",
 "according","suggests","suggested","speculates","rumoured","rumored",
 "insists","insisted","maintains","maintained","asserts","asserted",
 "declares","declared","contends","contended","posits","posited",
 "purportedly","allegedly","supposedly","reportedly","rumor","rumour"}
HYPOTHETICAL={"if","suppose","supposing","imagine","imagining","hypothetically","would",
 "assuming","presuppose","presupposing","picture","envision",
 # assume/pretend/counterfactual hypotheticals (claim-verb joint)
 "assume","pretend","pretending","counterfactually","hypothetical"}
STOP={"the","a","an","is","are","was","were","be","been","being","of","to","in",
 "on","at","for","and","or","but","it","its","this","that","these","those","as","by","with","from","during",
 # Subject-evidence joint (Patrick trust/instinct, Dec 19,
 # 2026): possessive determiners are function words exactly
 # as "the"/"its" are. Left in the content sequence, "his"
 # broke adjacency, so a content -ly subject ("wistfully his
 # dragonfly bit") asserted by invisibility while "the/its
 # dragonfly" flagged -- same shape, opposite verdict by
 # spelling of the determiner.
 "my","your","his","her","our","their","whose"}
CLAUSE_WORDS={"but","however","yet","although","though","whereas","while"}
NEG=STRONG_NEG
# Semantic slice (Dec 18, 2026): lexical-semantic paraphrase support.
# Canonicalisation = irregular forms + light stemming + a small curated
# synonym table. A quote whose canonical content tokens cover the claim's
# earns a paraphrase base (0.85, below exact containment 0.95); antonym
# contradiction and numeric mismatch cap support regardless of overlap.
# This is still lexical, not understanding: finite tables, no word-sense
# disambiguation, no entailment. Support remains refused as a truth
# measure; the slice only stops genuine paraphrases scoring near zero
# and contradictions scoring as partial support.
IRREGULAR={"froze":"freeze","frozen":"freeze","slept":"sleep","bought":"buy",
 "children":"child","men":"man","women":"woman","feet":"foot","teeth":"tooth",
 "mice":"mouse","geese":"goose","went":"go","gone":"go","better":"good",
 "bit":"bite","bitten":"bite","took":"take","gave":"give","made":"make","saw":"see","ran":"run",
 "won":"win","lost":"lose","fell":"fall","rose":"rise","arose":"rise"}
SYN_GROUPS=[{"cat","feline"},{"dog","canine"},{"sleep","nap","slumber","asleep"},
 {"day","daytime"},{"night","nighttime"},{"child","kid"},{"buy","purchase"},
 {"large","huge","big"},{"small","tiny"},{"car","automobile"},
 {"quick","rapid","fast"},{"jump","leap"},{"collect","gather"},
 {"begin","start","commence"},{"end","finish","conclude"},
 {"close","shut"},{"open","opened"},{"happy","glad"},{"sad","unhappy"},
 {"show","demonstrate"},{"ask","inquire"},{"answer","reply","respond"},
 {"house","home"},{"road","street"},{"ill","sick"},{"tired","exhausted"},{"decrease","drop","fall","decline"},
 {"doctor","dr"},{"mister","mr"},{"january","jan"},{"versus","vs"},
 {"february","feb"},{"august","aug"},{"september","sept"},
 {"october","oct"},{"november","nov"},{"december","dec"}]
def _stem(t):
    if t in IRREGULAR: t=IRREGULAR[t]
    if len(t)>4 and t.endswith("ies"): t=t[:-3]+"y"
    elif len(t)>5 and t.endswith("ing"):
        t=t[:-3]
        if len(t)>2 and t[-1]==t[-2]: t=t[:-1]
    elif len(t)>4 and t.endswith("ed"):
        t=t[:-2]
        if len(t)>2 and t[-1]==t[-2]: t=t[:-1]
    elif len(t)>3 and t.endswith("es"): t=t[:-2]
    elif len(t)>3 and t.endswith("s") and not t.endswith("ss"): t=t[:-1]
    if len(t)>4 and t.endswith("e"): t=t[:-1]
    return t
_SYN={}
for _g in SYN_GROUPS:
    _canon=_stem(sorted(_g)[0])
    for _w in _g: _SYN[_stem(_w)]=_canon
def canon(t):
    if t.endswith("'s"): t=t[:-2]
    s=_stem(t); return _SYN.get(s,s)
ANTONYMS=[("hot","cold"),("warm","cool"),("large","small"),("fast","slow"),
 ("up","down"),("alive","dead"),("increase","decrease"),("rise","fall"),
 ("before","after"),("more","less"),("first","last"),("day","night"),
 ("awake","sleep"),("open","shut"),("happy","sad"),("true","false"),
 ("always","never"),("all","none"),("win","lose"),("love","hate"),
 # Axis joint: one axis, many opposite spellings -- a one-to-one
 # map let safe/unsafe walk when safe/dangerous overwrote it.
 ("win","defeat"),("guilty","innocent"),("safe","unsafe"),
 ("safe","dangerous"),("inside","outside"),("indoors","outdoors"),
 ("north","south"),("east","west"),("young","old"),
 ("full","empty"),("open","blocked"),("open","closed"),
 ("awake","asleep"),("on","off")]
_ANT={}
for _a,_b in ANTONYMS:
    _ANT.setdefault(canon(_a),set()).add(canon(_b))
    _ANT.setdefault(canon(_b),set()).add(canon(_a))
# Exclusive axes: a different member of the same axis, with the
# claim member absent, contradicts -- weekday/month/direction/
# colour. Both members present ("monday, not tuesday") asserts.
_AXES=[{"monday","tuesday","wednesday","thursday","friday",
        "saturday","sunday"},
       {"january","february","march","april","may","june","july",
        "august","september","october","november","december"},
       {"north","south","east","west"},
       {"blue","green","grey","gray","red","orange","yellow",
        "purple","pink","brown","black","white","gold","silver",
        "violet","indigo","turquoise","teal","magenta","cyan"}]
def _clean(s):
    # Shape joint: spelling shape must not decide polarity or
    # content. NFKC folds fullwidth/ligatures, curly apostrophes
    # become straight (isn't == isn't), Cf/invisible characters
    # (ZWSP, word joiner, soft hyphen, BOM) are stripped wherever
    # they sit -- "n<ZWSP>ot" is "not", not a content token --
    # and combining marks fold (cafe == café). Hyphenated
    # negative prefixes join (non-blue -> nonblue, blue-less ->
    # blueless) so hyphenation cannot flip a content-missing
    # flag into an assertion; re-/co- join as genuine compounds.
    s=unicodedata.normalize("NFKC",s)
    s=s.replace("\u2019","'").replace("\u2018","'").replace("\u02bc","'")
    s="".join(c for c in s if unicodedata.category(c)!="Cf")
    s=unicodedata.normalize("NFKD",s)
    s="".join(c for c in s if not unicodedata.combining(c))
    s=s.lower()
    s=re.sub(r"-\s*\n\s*","",s)  # line-break hyphenation
    s=re.sub(r"\b(non|un|in|im|ir|il|dis)-(?=[a-z])",r"\1",s)
    s=re.sub(r"(?<=[a-z])-less\b","less",s)
    s=re.sub(r"\b(re|co)-(?=[a-z])",r"\1",s)
    def _num(m):
        x=m.group(0)
        if re.fullmatch(r"\d{1,3}(?:,\d{3})+",x):
            return str(int(x.replace(",","")))
        if "," in x and "." not in x: x=x.replace(",",".")
        if "." in x:
            return ("%f"%float(x)).rstrip("0").rstrip(".").replace(".","p")
        return str(int(x))
    s=re.sub(r"\d+(?:[.,]\d+)*",_num,s)
    s=re.sub(r"(?<=\d)(?=[a-z](?!\d))|(?<![0-9]p)(?<=[a-z])(?=\d)"," ",s)
    return s
def norm(s):
    # edge apostrophes are quote marks, not word parts: "'the" and
    # "blue'" must tokenise as the/blue or a quoted claim loses
    # content coverage (Claude idiom/double-negation probes).
    return " ".join(t for t in (x.strip("'") for x in
                    re.findall(r"[a-z0-9']+",_clean(s))) if t)
def token_list(s): return norm(s).split()
def _strip_idioms(toks):
    """Neutralise idiom negators in a token list (see IDIOM_NEG_PHRASES)."""
    out=list(toks)
    for i in range(len(out)-1):
        if (out[i],out[i+1]) in IDIOM_NEG_PHRASES: out[i]="_idiom_"
    return out
def tokens(s): return set(token_list(s))
def _clause_bounds(s):
    """Token indices that start a new clause (after . ; : ! ? , or clause word)."""
    toks=[]; bounds={0}
    for raw in re.findall(r"[a-z0-9']+|[.;:!? ,()\u2014-]".replace(" ",""),_clean(s)):
        if raw in ".;:!? ,()\u2014-".replace(" ",""):
            bounds.add(len(toks)); continue
        raw=raw.strip("'")
        if not raw: continue
        if raw in CLAUSE_WORDS: bounds.add(len(toks))
        toks.append(raw)
    return toks,bounds
def _same_clause(bounds,i,j):
    return not any(i<b<=j for b in bounds)
def relatedness(a,b):
    A,B=tokens(a),tokens(b)
    return round(len(A&B)/len(A|B),4) if A|B else 0.0
def _span(claim_t,quote_t):
    # canonical comparison: a negated/attributed paraphrase must still
    # locate its span, or the guards above it never fire
    ct=[canon(t) for t in claim_t]; qt=[canon(t) for t in quote_t]
    n=len(ct)
    for i in range(len(qt)-n+1):
        if qt[i:i+n]==ct: return i,i+n-1
    pos=[i for i,t in enumerate(qt) if t in set(ct)]
    return (min(pos),max(pos)) if pos else None
def semantic_coverage(claim,quote):
    # negators are polarity, not content: a double-negation quote
    # ("false that the sky is blue" for "sky is not blue") covers
    # the claim's content without repeating its negator
    ct={canon(t) for t in token_list(claim)
        if t not in STOP and t not in STRONG_NEG}
    if not ct: return 0.0
    qt={canon(t) for t in token_list(quote)}
    return len(ct&qt)/len(ct)
# Word-class joint (Qwen suites re-grade of e6fd4f04, Dec 19, 2026,
# run): shape alone cannot separate compound-head swap ("dog owner"
# -> "owner dog", meaning changed, 22/22 accepted) from medial
# adverb fronting ("dog silently" -> "silently dog", meaning kept,
# 0/90 rejected) -- same operation, same positions. Minimal honest
# classifier, raw token only, unknown defaults to argument
# (conservative: flags/abstains, never corroborates): adverb-class
# is a closed time/frequency set plus productive -ly morphology
# minus known -ly nouns. This is word class, not understanding:
# an unlisted non--ly adverb false-rejects (labelled), a -ly noun
# outside the exception list can still walk (labelled).
# Positional-class joint (Dec 19, 2026): focus particles
# (only/even/just/also) are scope-bearing, not manner adverbs --
# "only dog bit man" vs "dog only bit man" changes what is
# restricted, so they default to argument and never exempt.
# Symmetric-positional joint (Qwen re-grade of 90531266, Dec 19,
# 2026, run): the positional rule guarded index 0 only, so an
# unknown -ly noun at index 1 ("race filly" -> "filly race")
# walked 10/25, and genuine reverse fronting ("silently dog
# bit man" for "dog silently bit man") rejected 20/20 -- the
# fix had moved the hole. Position cannot carry this: the same
# swap is genuine or meaning-changing by the moved word's
# class, in either direction, at any index. So class is judged
# on the token alone, symmetrically: -ly morphology counts as
# adverb only where English derivation supports it. Noun-shaped
# endings are argument at EVERY index: -lly (filly, belly,
# holly; exceptions fully/wholly), -ley (medley, valley,
# trolley), -oly (monopoly, melancholy), -upply (supply,
# reply, apply), plus the known-noun list. Focus words never
# exempt. Boundaries, labelled: a -ly noun with adverb-shaped
# ending outside the list (e.g. "assembly" is listed; an
# unlisted one) can still walk; a genuine adverb with
# noun-shaped ending outside fully/wholly false-rejects;
# lexical word class, not understanding.
FOCUS_WORDS={"only","even","just","also"}
ADVERB_WORDS={"often","already","soon","again","today","yesterday",
 "tomorrow","now","then","almost",
 "nearly","quite","rather","always","never","sometimes","rarely",
 "hardly","barely","scarcely","seldom","recently","usually",
 "finally","suddenly"}
# Inverted-default -ly joint (Patrick trust/instinct, Dec 19,
# 2026): the derivational seed rule closed the sally/wally walk
# but made every genuine adverb with an unseeded stem false-
# reject (wistfully was the labelled example). English -ly is
# productively adverbial, so the default inverts: a -ly token
# is adverb-class UNLESS it is a known -ly noun/adjective (or
# verb homograph) in LY_ARGUMENTS below. Known arguments never
# exempt, symmetrically, at any index/direction: sally, wally,
# filly, belly, family, friendly, orderly, daily, early.
# Focus particles only/even/just/also still never exempt.
# Boundaries, labelled: an unknown -ly noun/adjective outside
# LY_ARGUMENTS can walk (the list is finite and lexical, not
# understanding); a known-list homograph used genuinely as an
# adverb (early, daily) false-rejects; support refused as
# truth; sealed canary withheld.
LY_ARGUMENTS={
 # -ly nouns / verb homographs in the labelled corpora
 "ally","anomaly","apply","assembly","barley","belly","billy",
 "bully","butterfly","dolly","family","filly","folly","gully",
 "holly","homily","italy","jelly","july","medley","melancholy",
 "molly","monopoly","parsley","pulley","rally","reply","sally",
 "supply","tally","telly","trolley","valley","volley","wally",
 "welly","alley","lily","doily","lolly","gilly","nelly","polly",
 "kelly","shelly","dilly","hilly","willy","jolly",
 "dragonfly","firefly","housefly","mayfly","gadfly","horsefly",
 "stonefly","damselfly","caddisfly","sawfly","whitefly","fruitfly",
 "hoverfly","scorpionfly",
 # -ly adjectives (argument when swapped with a noun)
 "beastly","bodily","brotherly","bubbly","burly","chilly",
 "comely","costly","cowardly","crumbly","cuddly","curly",
 "daily","deadly","earthly","early","elderly","fatherly",
 "frilly","gangly","ghostly","giggly","godly","heavenly",
 "homely","hourly","jiggly","kingly","leisurely","likely",
 "lively","lonely","lovely","manly","monthly","motherly",
 "neighbourly","neighborly","nightly","orderly","pearly",
 "portly","prickly","princely","queenly","saintly","scholarly",
 "seemly","shapely","sickly","silly","sisterly","soldierly",
 "sparkly","spindly","squiggly","stately","surly","swirly",
 "timely","ugly","ungainly","unlikely","unseemly","unwieldy",
 "weekly","wiggly","wobbly","worldly","wrinkly","yearly",
 "friendly"}
def _word_class(t):
    if t in FOCUS_WORDS: return "argument"
    if t in ADVERB_WORDS: return "adverb"
    if len(t)>=4 and t.endswith("ly"):
        if t in LY_ARGUMENTS: return "argument"
        return "adverb"  # inverted default: unknown -ly exempts
    return "argument"
# Swap-context joint (Patrick trust/instinct, Dec 19, 2026):
# token-alone class cannot tell an unknown -ly noun inside a
# compound ("the race zorblaxly bit" / "the zorblaxly race
# bit") from a genuine adverb, nor a homograph adverb ("early
# the dog bit" / "the dog early bit") from its adjective.
# Classify the SWAP, not the token: genuine fronting crosses
# the determiner boundary -- adjunct before "the"+argument in
# one ordering, verb-adjacent after the argument in the other
# ("silently the dog bit" / "the dog silently bit"). A swap
# staying inside the determiner phrase ("the zorblaxly race"
# / "the race zorblaxly") is a compound-head swap and flags,
# known or unknown. Known -ly nouns never front; homograph
# adverbs (early/daily/weekly/...) assert unless inside the
# determiner phrase. Boundaries, labelled: determiner-less
# unknown -ly genuine fronting flags conservatively (shape
# identical to an unknown-noun compound; abstain, never
# corroborate); lexical/structural, not understanding;
# support refused as truth; sealed canary withheld.
LY_HOMOGRAPH_ADVERBS={"early","daily","weekly","monthly",
 "yearly","hourly","nightly","likely"}
# Positive-fronting-evidence joint (Patrick trust/instinct,
# Dec 19, 2026): determiner-crossing was too narrow -- genuine
# fronting over a possessive ("wistfully his dog bit" / "his
# dog wistfully bit", incl. its and Patrick's) and over a bare
# plural subject ("wistfully dogs bit" / "dogs wistfully bit")
# carried no "the" to cross. Exemption now needs POSITIVE
# evidence, one of: (1) crossing a determiner phrase, where
# possessive determiners and 's-possessives count as the
# determiner; (2) bare-plural subject evidence -- adjunct at
# the head before a bare plural argument in one ordering,
# verb-adjacent after that argument in the other, and the
# adjunct not noun-shaped (-illy/-elly/-olly/-ully/-ley/-oly,
# -fly: lily, jolly, willy, dragonfly stay arguments).
# Determiner-less SINGULAR bare frames still flag, genuine and
# compound alike (shape identical; abstain, never corroborate;
# asserted 6/6 in the suite). Inside-phrase swaps flag in
# possessive phrases exactly as in determiner phrases.
# Boundaries, labelled: a coined adverb-shaped -ly noun over a
# bare plural can walk; singular bare genuine fronting
# false-rejects; structural/lexical, not understanding.
DETERMINERS={"the","a","an","this","that","these","those",
 "my","your","his","her","its","our","their","whose"}
def _is_det(t):
    return t in DETERMINERS or t.endswith("'s")
_BARE_PLURALS={"children","men","women","people","sheep","deer",
 "feet","teeth","geese","mice","oxen","they","alumni","cacti",
 "fungi","nuclei","syllabi","criteria","phenomena",
 # Collective joint (Patrick trust/instinct, Dec 19, 2026):
 # plural-only collectives carry positive plural evidence in
 # their own form, marked or unmarked -- "wistfully cattle
 # grazed" asserts, "this cattle" / "cattle is" mismatch and
 # flag. Closed list, unambiguously plural only.
 "cattle","police","clergy","dice","lice","vermin","gentry",
 "personnel"}
# Honest plural (hoist-evidence joint, Dec 19, 2026): an s-final
# token is plural EVIDENCE, not proof -- known singular s-final
# nouns (news, lens, series, physics...) never supply it, so a
# determiner-less singular frame cannot borrow plural evidence
# from its spelling. Regular s-final content arguments (dogs,
# ponds, gates) still do; a coined s-final singular can still
# borrow it -- labelled, lexical, not understanding.
_SINGULAR_S={"news","lens","series","species","gas","atlas","chaos",
 "cosmos","ethos","pathos","canvas","bias","alias","thesis",
 "analysis","crisis","basis","diagnosis","emphasis","oasis",
 "parenthesis","prognosis","synopsis","tennis","physics",
 "mathematics","economics","politics","athletics","gymnastics",
 "measles","mumps","rabies","shingles","billiards","checkers",
 "happiness","darkness","business","witness","fortress","cactus",
 "octopus","virus","status","campus","focus","bonus","genius",
 # positive-plural stratum: singular s-final nouns and
 # possessive pronouns never supply plural evidence
 "summons","means","gallows","headquarters","crossroads",
 "whereabouts","innings","molasses","shambles","herpes",
 "biceps","triceps","forceps","hers","yours","ours","theirs"}
# Positive-plural-only joint (Patrick trust/instinct, Dec 19,
# 2026): s-spelling alone is not plural evidence -- singular
# corps/kudos/bathos/logos/mythos/topos and proper James/Wales/
# Athens/Brussels/Naples/Barbados borrowed it exactly as dogs
# did. Bare evidence is now POSITIVE only: an irregular plural,
# plural agreement after the pair, a plural quantifier/numeral
# in the phrase, or regular plural morphology deriving from a
# known singular stem (dog->dogs, wolf->wolves, box->boxes,
# city->cities). An unseeded/coined plural (zorblaxes) flags
# conservatively -- abstain, never corroborate -- labelled.
_PLURAL_STEMS={
 "dog","cat","pond","gate","table","tree","bird","book","road",
 "house","field","flower","star","cloud","wind","wave","stone",
 "wolf","leaf","life","wife","knife","shelf","calf","half","loaf",
 "thief","box","watch","bush","class","fox","bus","city","baby",
 "family","story","party","body","country","company","day","way",
 "boy","girl","key","monkey","donkey","potato","tomato","hero",
 "echo","photo","piano","radio","studio","zoo","kangaroo","shoe",
 "bee","ant","goat","horse","cow","pig","duck","frog","bear",
 "lion","tiger","friend","worker","farmer","teacher","student",
 "child","man","woman","foot","tooth","mouse","goose","person",
 "thing","place","name","word","hand","eye","door","room","wall",
 "window","garden","river","lake","mountain","forest","island",
 "village","town","street","bridge","market","school","office",
 "letter","paper","song","game","idea","question","answer",
 "problem","example","result","reason","change","morning",
 "evening","night","week","month","year","hour","minute","group",
 "point","fact","case","part","side","kind","head","face","mother",
 "father","sister","brother","son","daughter","king","queen",
 "boat","ship","train","car","plane","wheel","fire","light",
 "sound","voice","animal","plant","seed","root","branch","egg",
 "fish","snake","spider","butterfly","bee","cat","dog"}
_PLURAL_QUANTIFIERS={"many","few","several","both","all","two",
 "three","four","five","six","seven","eight","nine","ten",
 "eleven","twelve","dozen","zero"}
_SINGULAR_MARKERS={"this","that","a","an","each","every","either",
 "neither","one"}
_PLURAL_MARKERS={"these","those"}|_PLURAL_QUANTIFIERS
_PLURAL_VERBS={"are","were","have","do","aren't","weren't",
 "haven't","don't"}
_SINGULAR_VERBS={"is","was","has","does","isn't","wasn't",
 "hasn't","doesn't"}
# Lexical agreement is positive evidence only for a known verb
# stem in subject-verb position: plural/base "dogs watch" vs
# singular "dog watches". Past forms (watched) are number-
# unmarked and grant nothing by themselves.
_VERB_STEMS={"watch","chase","seem","look","remain","run","bark",
 "sleep","eat","drink","stand","sit","wait","work","play","walk",
 "talk","smile","laugh","cry","shine","glow","flood","bite",
 "guard","follow","cross","enter","leave","reach","visit"}
# Invariant nouns take their number from the determiner/verb
# around them; unmarked, they abstain. Other singular s-final
# and proper singular arguments never borrow plural marking.
_PHRASE_MODIFIERS={"old","young","new","big","small","large",
 "little","great","good","bad","first","last","other","same",
 "own","black","white","brown","red","blue","green","long",
 "short","high","low","dark","bright","quiet","loud","happy",
 "sad","wild","tame","full","empty","open","closed","free",
 "busy","ready","able","sure","certain","main","whole"}
_AMBIGUOUS_NUMBER={"sheep","deer","fish","corps","series",
 "species","aircraft",
 # Invariant collectives: singular and plural share one form,
 # so number comes from marking alone -- "these offspring" /
 # "offspring are" assert, "this offspring" asserts singular,
 # unmarked "offspring played" abstains, exactly as an unknown
 # unmarked argument abstains. Never guessed either way.
 "offspring","swine","salmon","trout","bison","moose","shrimp",
 "squid","livestock","folk","poultry"}
_SINGULAR_NUMBER={"kudos","bathos","logos","mythos","topos",
 "james","wales","athens","brussels","naples","barbados"}
def _plural_stem_candidates(t):
    cands=set()
    if t.endswith("ies") and len(t)>4: cands.add(t[:-3]+"y")
    if t.endswith("ves") and len(t)>4:
        cands.add(t[:-3]+"f"); cands.add(t[:-3]+"fe")
    if t.endswith(("ses","xes","zes","ches","shes")) and len(t)>4:
        cands.add(t[:-2])
    if t.endswith("oes") and len(t)>4: cands.add(t[:-2])
    if t.endswith("s") and len(t)>3: cands.add(t[:-1])
    return cands
def _bare_plural(t):
    if t in _SINGULAR_S: return False
    if t in _BARE_PLURALS: return True
    return bool(_plural_stem_candidates(t)&_PLURAL_STEMS)
def _arg_number(t):
    # Plural-number joint (Patrick trust/instinct, Dec 19,
    # 2026): number is read from marking, not spelling alone.
    # A coined s-final argument (zorblaxes) is unknown until a
    # plural determiner/quantifier/numeral or plural verb marks
    # it; unmarked it abstains. Invariant nouns (sheep, corps,
    # series) are ambiguous and take either marking. Known
    # singulars (kudos, James, news) stay singular however they
    # are dressed, and a number mismatch vetoes the exemption.
    if t in _AMBIGUOUS_NUMBER: return "ambiguous"
    if t in _BARE_PLURALS: return "plural"
    if t in _SINGULAR_S or t in _SINGULAR_NUMBER: return "singular"
    if _plural_stem_candidates(t)&_PLURAL_STEMS: return "plural"
    if t.endswith("s"): return "unknown"
    return "singular"
def _marker_number(t):
    if t in _PLURAL_MARKERS or (t.isdigit() and int(t)!=1):
        return "plural"
    if t in _SINGULAR_MARKERS or t=="1": return "singular"
    return None  # the / possessive: number-unmarked
def _verb_number(t):
    if t in _PLURAL_VERBS or t in _VERB_STEMS: return "plural"
    if t in _SINGULAR_VERBS: return "singular"
    if _plural_stem_candidates(t)&_VERB_STEMS: return "singular"
    return None  # past / unmarked verb forms
def _number_compatible(marker,arg):
    if marker is None: return True
    number=_arg_number(arg)
    if number=="ambiguous": return True
    if number=="unknown": return marker=="plural"
    return marker==number
def _swap_patterns(raw,adj,arg):
    pats=set()
    # Determiner/quantifier/numeral phrase, with up to three
    # modifiers between marker and argument ("wistfully these
    # old zorblaxes watched" / "these old zorblaxes wistfully
    # watched"). The marker's number must agree with the
    # argument's: "these dog", "this dogs", "many dog" and
    # "two dog" are mismatches and veto, however clean the
    # crossing shape. An adjunct between marker and argument
    # is inside the phrase and vetoes, as before.
    for i,marker in enumerate(raw):
        if not (_is_det(marker) or _marker_number(marker)):
            continue
        for j in range(i+1,min(len(raw),i+5)):
            if raw[j]!=arg: continue
            between=raw[i+1:j]
            if any(t!=adj and t not in _PHRASE_MODIFIERS
                   and t not in _PLURAL_STEMS for t in between):
                continue
            # Head-stop: a plural/collective/ambiguous noun
            # between marker and a later token IS the phrase
            # head, so the later token is not ("these fish
            # gathered" -- gathered is the verb, not a singular
            # head mismatching "these"). Compound modifiers are
            # singular stems and still pass ("these dog owners"
            # shape); a plural compound modifier ("these sheep
            # dogs") abstains -- labelled.
            if any(t!=adj and _arg_number(t) in
                   ("plural","ambiguous") for t in between):
                continue
            if adj in between:
                pats.add("inside"); continue
            if not _number_compatible(_marker_number(marker),arg):
                pats.add("number-mismatch"); continue
            if i>0 and raw[i-1]==adj: pats.add("front")
            if j+1<len(raw) and raw[j+1]==adj: pats.add("medial")
            # verb-medial: "these dogs are wistfully watching"
            if (j+2<len(raw) and raw[j+2]==adj
                    and _verb_number(raw[j+1])):
                if _number_compatible(_verb_number(raw[j+1]),arg):
                    pats.add("medial")
                else:
                    pats.add("number-mismatch")
            # a number-marked verb right after the phrase must
            # agree too: "these dogs is ..." vetoes
            if (j+1<len(raw) and _verb_number(raw[j+1])
                    and not _number_compatible(
                        _verb_number(raw[j+1]),arg)):
                pats.add("number-mismatch")
    # Bare pair at ANY position (position gate removed, Dec 19,
    # 2026). Positive plural only: irregular/known-stem plural,
    # or plural verb agreement (auxiliary, negative auxiliary,
    # or lexical base form) marking the argument plural --
    # "zorblaxes aren't watching" and "zorblaxes watch" assert,
    # coined and unseeded. Singular agreement never grants bare
    # evidence (determiner-less singular frames abstain, shape
    # identical to a compound), and any number mismatch --
    # plural verb over a known singular, singular verb over a
    # plural/unknown s-final argument -- vetoes. Unmarked
    # coined plurals ("zorblaxes watched", past verb) abstain.
    for i in range(len(raw)-1):
        pair=(raw[i],raw[i+1])
        if pair==(arg,adj) or pair==(adj,arg):
            nxt=raw[i+2] if i+2<len(raw) else None
            verb=_verb_number(nxt) if nxt else None
            if verb and not _number_compatible(verb,arg):
                pats.add("number-mismatch"); continue
            if verb=="singular": continue
            # pronoun subject: a pronoun cannot be a compound
            # head, so bare fronting over he/she/we/you/i is
            # positive evidence exactly as over they/it
            plural=(_arg_number(arg)=="plural"
                    or verb=="plural"
                    or arg in {"he","she","we","you","i","they","it"})
            if plural:
                pats.add("bare-front" if pair==(adj,arg)
                         else "bare-medial")
        # verb-medial bare: "dogs are wistfully watching"
        if (raw[i]==arg and i+2<len(raw) and raw[i+2]==adj
                and _verb_number(raw[i+1])):
            verb=_verb_number(raw[i+1])
            if not _number_compatible(verb,arg):
                pats.add("number-mismatch")
            elif verb=="plural":
                pats.add("bare-medial")
    return pats
def _content_argument(t):
    # The argument member must be a content argument, not a
    # second adjunct: focus/adverb/determiner tokens cannot
    # supply the argument side of fronting evidence. A -ly
    # token is handled in _is_fronting_swap: determiner
    # crossing proves it sits in subject-argument position
    # ("silently the dragonfly bit" / "the dragonfly silently
    # bit"), so a content -ly subject asserts; a bare -ly
    # argument still cannot supply the argument side.
    return (t not in FOCUS_WORDS and t not in ADVERB_WORDS
        and t not in _PLURAL_VERBS and t not in _SINGULAR_VERBS
        and not _is_det(t))
def _is_fronting_swap(claim_raw,quote_raw,x,y):
    # Hoist-evidence joint (Patrick trust/instinct, Dec 19,
    # 2026): positive fronting evidence was required only of
    # unknown -ly; ADVERB_WORDS and homograph branches exempted
    # on identity alone, so determiner-less singular frames
    # ("early dog bit" / "dog early bit", "yesterday dog bit")
    # asserted while the same shape with an unknown -ly
    # flagged. Evidence is now hoisted over ALL branches:
    # every adjunct candidate -- time/frequency word, homograph
    # adverb, or unknown -ly -- needs the same positive
    # evidence (determiner/possessive crossing front+medial,
    # or bare-plural bare-front+bare-medial), the argument
    # member must be a content argument, and inside-phrase
    # vetoes every branch. Noun-shape gate dropped: it
    # false-rejected genuine shrilly over a bare plural;
    # known -ly nouns (lily, dragonfly...) still flag via
    # LY_ARGUMENTS, and an unknown coined -ly noun over a bare
    # plural can walk -- labelled, shape-identical to a
    # genuine unknown adverb there. Focus never exempt;
    # known -ly nouns/adjectives never front.
    for adj,arg in ((x,y),(y,x)):
        if adj in FOCUS_WORDS: continue
        if not _content_argument(arg): continue
        if adj in LY_ARGUMENTS and adj not in LY_HOMOGRAPH_ADVERBS:
            continue  # known noun/adjective never fronts
        if not (adj in ADVERB_WORDS or adj in LY_HOMOGRAPH_ADVERBS
                or (len(adj)>=4 and adj.endswith("ly"))):
            continue
        pats=(_swap_patterns(claim_raw,adj,arg)
              |_swap_patterns(quote_raw,adj,arg))
        if "inside" in pats or "number-mismatch" in pats:
            continue
        # content -ly subject: only determiner/possessive
        # crossing (arg after the determiner in both
        # orderings) proves the -ly argument's role; bare
        # patterns with a -ly argument never exempt, so a
        # second adjunct cannot supply the argument side.
        if arg.endswith("ly") and pats!={"front","medial"}:
            continue
        if pats & {"front","bare-front"} and \
                pats & {"medial","bare-medial"}:
            return True
    return False
def _number_mismatch(claim_raw,quote_raw,craw):
    # A number mismatch vetoes even when the reordering is not
    # a single transposition ("wistfully each dogs watched" /
    # "each dogs wistfully watched" moves the quantifier too,
    # so no swapped sequence matches and the walk asserted).
    # Scan every adjunct candidate against every content
    # argument in the claim; mismatch in either ordering
    # abstains. Conservative by design: mismatched evidence
    # never corroborates.
    for adj in craw:
        if adj in FOCUS_WORDS: continue
        if adj in LY_ARGUMENTS and adj not in LY_HOMOGRAPH_ADVERBS:
            continue
        if not (adj in ADVERB_WORDS or adj in LY_HOMOGRAPH_ADVERBS
                or (len(adj)>=4 and adj.endswith("ly"))):
            continue
        for arg in craw:
            if arg==adj or not _content_argument(arg): continue
            pats=(_swap_patterns(claim_raw,adj,arg)
                  |_swap_patterns(quote_raw,adj,arg))
            if "number-mismatch" in pats: return True
    return False
_BE={"was","were","been","be","is","are","got","gets","getting"}
def _by_agent(qtoks,agent):
    """Index of 'by' governing agent, allowing determiner /
    modifier / possessive material between by and agent
    ("bitten by the big brown dog", "by John's dog") -- shape
    of the by-phrase must not decide passive exemption."""
    for k in range(agent-1,max(-1,agent-6),-1):
        if qtoks[k]=="by": return k
        if qtoks[k] in _BE or qtoks[k] in STRONG_NEG: return None
    return None
def semantic_guard(claim,quote):
    """(kind, cap): contradiction caps support however much overlaps."""
    ct={canon(t) for t in token_list(claim)
        if t not in STOP and t not in STRONG_NEG}
    qt={canon(t) for t in token_list(quote)}
    # Numeric axis: number shape must not decide -- 1,000 == 1000
    # and 3.50 == 3.5 assert, while 5 vs 5,000 and 3 vs 3.5 are
    # mismatches (digit-set subset let both walk).
    def _nums(x):
        # _clean already canonicalises 1,000->1000, 3.50->3p5
        return {m.replace("p",".") for m in
                re.findall(r"\d+(?:p\d+)?",_clean(x))}
    claim_nums=_nums(claim); quote_nums=_nums(quote)
    if claim_nums and quote_nums and not claim_nums<=quote_nums:
        return ("numeric-mismatch",0.25)
    for t in ct:
        if t not in qt and _ANT.get(t,set())&qt:
            return ("antonym-contradiction",0.0)
    _craw={canon(t) for t in token_list(claim)}
    for _axis in _AXES:
        _ca={canon(t) for t in _axis}&_craw
        _qa={canon(t) for t in _axis}&qt
        if _ca and _qa and not _ca&_qa and len(ct&qt)>=1:
            return ("antonym-contradiction",0.0)
    # Role reversal (Qwen re-grades Dec 18-19, 2026): cap WITHDRAWN. A
    # lexical detector cannot separate "dog bit man/man bit dog"
    # (reversal) from "cat met dog/dog met cat" (symmetric, meaning
    # preserved) -- that is verb valency, not token order. So the
    # detector is a FLAG only: no score cap, but guard_kind=
    # role-reversal routes the row to disputed/abstain and it never
    # corroborates. Detection: any single transposition of canonical
    # content tokens appearing as a subsequence of the quote's content
    # tokens inside ONE assertion unit -- extra words between the
    # endpoints ("man quickly bit dog", "man bit quickly dog") do not
    # walk through. Passive by-agent ("man was bitten by dog" for
    # claim "dog bit man") is genuine support wearing swapped
    # endpoints, exempt ONLY structurally and locally: the "by" must
    # sit immediately before the agent token and a be-verb must sit in
    # the same assertion unit before that agent. The old global test
    # (any "by" + any be-verb anywhere in the quote) let "man bit dog
    # by accident. It was Tuesday." decide -- Qwen's walk, Dec 19.
    craw=[t for t in token_list(claim)
          if t not in STOP and t not in STRONG_NEG]
    cseq=[canon(t) for t in craw]
    # Shape, not word identity (Qwen re-grade of 94c8c004, Dec 19,
    # 2026, run): the adjunct whitelist failed both directions --
    # inside/outside/upstairs stayed in the lexicon and walked as
    # arguments, while unlisted adverbs (silently, swiftly, ...)
    # fronting medially false-rejected 15/15. One word needed two
    # answers ("swiftly" exempt fronted, not exempt in a reversal);
    # a lookup cannot see the difference, the operation's shape can.
    # Exemption: an adjacent swap is meaning-preserving fronting
    # only when _is_fronting_swap proves positive fronting
    # evidence (position gate removed Dec 19, 2026: head/pivot
    # position false-rejected genuine non-head adjunct fronting;
    # evidence, not position, is the gate):
    # "dog silently chased mouse" -> "silently dog chased mouse"
    # swaps argument+adverb pre-pivot. Two arguments ("dog owner"
    # -> "owner dog") flag/abstain -- compound-head swap changes
    # who bit whom. A swap touching or crossing the pivot ("dog
    # bit man" -> "bit dog man") still flags, as does any adjacent
    # argument swap past the head ("gave Bob book" -> "gave book
    # Bob"). The pivot-crossing pass below excludes nothing, so
    # every token stays an eligible crossing endpoint. Boundaries,
    # labelled: unlisted non--ly adverb false-rejects;
    # determiner-less unknown -ly fronting flags (swap-context
    # joint above); symmetric abstain,
    # crafted claim
    # passive in same unit, support-refused-as-truth stand.
    pivot=len(cseq)//2
    claim_raw=token_list(claim)
    qtoks,bounds=_assertion_unit_bounds(quote)
    if _number_mismatch(claim_raw,qtoks,craw):
        return ("role-reversal",1.0)  # number mismatch: abstain
    qpos=[(i,canon(t)) for i,t in enumerate(qtoks) if t not in STOP]
    def unit_of(i):
        return max(b for b in bounds if b<=i)
    if len(cseq)>=3:
        for a in range(len(cseq)):
            for b in range(a+1,len(cseq)):
                if cseq[a]==cseq[b]: continue
                if (b==a+1
                        and _is_fronting_swap(claim_raw,qtoks,
                                              craw[a],craw[b])):
                    continue  # adverb fronting, meaning preserved
                swapped=list(cseq); swapped[a],swapped[b]=swapped[b],swapped[a]
                # greedy subsequence match of swapped in qpos
                matched=[]; need=0
                for i,t in qpos:
                    if need<len(swapped) and t==swapped[need]:
                        matched.append(i); need+=1
                if need<len(swapped): continue
                if len({unit_of(i) for i in matched})!=1: continue
                # structural passive: by-agent + be-verb, same unit
                agent=matched[b]
                passive=(_by_agent(qtoks,agent) is not None and
                         any(qtoks[i] in _BE
                             for i in range(matched[a],agent)))
                # dative shift is genuine shape, not reversal:
                # "gave bob the book" == "gave the book to bob"
                _dative=((agent>0 and qtoks[agent-1] in {"to","for"})
                         or any(claim_raw[i] in {"to","for"}
                                and i+1<len(claim_raw)
                                and claim_raw[i+1]==craw[b]
                                for i in range(len(claim_raw)))
                         and bool({canon(t) for t in craw}&
                                  {"give","send","show","tell","offer",
                                   "hand","pass","teach","bring","lend"}))
                if not passive and not _dative:
                    return ("role-reversal",1.0)  # flag, not cap: abstain
        # Pivot crossing (Qwen predicted walk, Dec 19, 2026): a fronted
        # or medial adjunct defeats every single transposition --
        # claim "dog bit man yesterday" vs quote "yesterday man bit
        # dog" is two disjoint swaps, so no swapped sequence is a
        # subsequence. Endpoint order around an interior pivot is the
        # invariant: a claim token from BEFORE the pivot appearing
        # AFTER it in the quote, while a claim token from AFTER the
        # pivot appears BEFORE it, same assertion unit. Genuine fronted
        # adjunct ("yesterday dog bit man") and topicalisation ("man
        # dog bit yesterday") cross on one side only and do not flag.
        # Structural passive stays exempt, same local test as above:
        # "by" immediately before the crossed agent token and a be-verb
        # between the crossed patient token and that agent.
        pos={}
        for i,t in qpos: pos.setdefault(t,[]).append(i)
        # Units carrying a structural passive of this claim (be-verb,
        # claim-token participle immediately before the by-phrase,
        # claim-token agent) do not flag on crossing: fronted passive
        # ("yesterday man was bitten by dog") crosses around every
        # pivot, not only the verb. A reversal sharing a unit with a
        # crafted claim passive remains the labelled lexical boundary.
        passive_units=set()
        for agent,t in qpos:
            if t not in cseq: continue
            by=_by_agent(qtoks,agent)
            if by is None: continue
            if by>0 and canon(qtoks[by-1]) in cseq and any(
                    qtoks[i] in _BE
                    and unit_of(i)==unit_of(agent) for i in range(by)):
                passive_units.add(unit_of(agent))
        # Compound-head reversal under fronting ("dog owner bit man
        # yesterday" -> "yesterday owner dog bit man") defeats both
        # passes above: two swaps, no pivot crossing. Invariant: a
        # claim-head argument+argument pair reversed adjacently in
        # quote content order, same unit, no structural passive.
        qcontent=[t for _,t in qpos]
        for a in (0,1):
            if a+1>=len(cseq) or cseq[a]==cseq[a+1]: continue
            if _is_fronting_swap(claim_raw,qtoks,craw[a],craw[a+1]):
                continue  # genuine fronting, not a compound reversal
            for j in range(len(qcontent)-1):
                if (qcontent[j],qcontent[j+1])==(cseq[a+1],cseq[a]) and \
                        unit_of(qpos[j][0])==unit_of(qpos[j+1][0]) and \
                        unit_of(qpos[j][0]) not in passive_units:
                    return ("role-reversal",1.0)
        for k in range(1,len(cseq)-1):
            for piv in pos.get(cseq[k],[]):
                if unit_of(piv) in passive_units: continue
                for a in range(k):
                    if cseq[a]==cseq[k]: continue
                    for agent in pos.get(cseq[a],[]):
                        if agent<=piv or unit_of(agent)!=unit_of(piv):
                            continue
                        for b in range(k+1,len(cseq)):
                            # trailing ADJUNCT fronting ("... yesterday"
                            # -> "yesterday quickly dog bit man") crosses
                            # on the tail token only. A trailing
                            # ARGUMENT is not exempt: claim "dog
                            # silently bit man" / quote "silently man
                            # bit dog" walked because the tail man was
                            # excluded and no single transposition
                            # matched (adjunct+reversal shape hole).
                            if b==len(cseq)-1 and (craw[b] in ADVERB_WORDS
                                    or craw[b].endswith("ly")): continue
                            if cseq[b] in (cseq[k],cseq[a]): continue
                            for patient in pos.get(cseq[b],[]):
                                if patient>=piv or unit_of(patient)!=unit_of(piv):
                                    continue
                                passive=(_by_agent(qtoks,agent) is not None
                                         and any(qtoks[i] in _BE
                                                 for i in range(patient,agent)))
                                if not passive:
                                    return ("role-reversal",1.0)
    return ("semantic-ok",1.0)

def _sentence_negation(claim,quote):
    """Qwen anaphoric / fail-closed / contradiction-sweep / clause
    boundary joint (Dec 19, 2026). Sweep EVERY sentence/clause unit,
    not only neighbours of the first matching proposition: an
    anaphoric denial ("that is false / not so / a lie / nonsense"),
    a repeated proposition of opposite polarity, a pronoun
    repetition ("it is not blue"), or a same-subject colour
    contradiction anywhere in the quote flags, in either order and
    at any distance. Repetition is presence, not parity: two
    denials do not cancel. Parity still governs one governing
    chain/unit relative to the claim's polarity, so a negated
    proposition plus one denial asserts. Denial-shaped anaphoric
    predicates fail closed (non-corroborating) even when weak
    (doubtful/unsupported); concrete other-content negation
    ("that is not green", "rain is not falling") asserts. A
    leading discourse "No," before the proposition/affirmation is
    not a flip; a trailing bare "No." is a denial. Boundaries:
    denial predicate list is closed/lexical; an unknown concrete
    predicate can walk; structural, not understanding."""
    ct=token_list(claim); ctset=set(ct)
    claim_strong=1 if ctset&STRONG_NEG else 0
    content={w for w in ctset if w not in STOP and w not in STRONG_NEG}
    if len(content)<2: return 0
    # clause units: sentence punctuation, semicolon/colon, commas,
    # and clause words all bound a unit for the sweep
    raw_units=re.split(r"[.!?;:]+|,|\(|\)|\[|\]|/|\u2014|\n|\b(?:but|however|yet|although|though|"
                       r"whereas|nevertheless|nonetheless|because|since|while|when)\b",
                       _clean(quote).replace("anything but",
                                              "anythingbut"))
    units=[_strip_idioms(token_list(u)) for u in raw_units]
    units=[u for u in units if u]
    if not units: return 0
    # Direction joint (Qwen areas, Dec 19, 2026): direction is a
    # vector, not token presence -- comparative order, percent
    # magnitude, net mix and motion toward/away from truth decide
    # polarity; a false-side token alone does not. Denial purely
    # as direction (falser / away from truth / 10% true / odds
    # against) denies; net-true direction affirms.
    _dq=" "+" ".join(token_list(quote))+" "
    _wn={"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,
         "seven":7,"eight":8,"nine":9,"ten":10,"twenty":20,"thirty":30,
         "forty":40,"fifty":50,"sixty":60,"seventy":70,"eighty":80,
         "ninety":90,"hundred":100}
    def _num(w):
        if w in _wn: return _wn[w]
        try: return float(w.replace("p","."))
        except ValueError: return None
    _dtoks=token_list(quote)
    for _i,_w in enumerate(_dtoks):
        _n=_num(_w)
        if _n is None: continue
        _win=_dtoks[_i+1:_i+4]
        if "percent" in _win or ("%" in quote and _win and _win[0] in ("true","false")):
            _pol=next((x for x in _win if x in ("true","false")),None)
            if _pol=="true":
                return -1 if _n<50 else (3 if _n==50 else 2)
            if _pol=="false":
                return 2 if _n<50 else (-1 if _n>50 else 3)
        if _win and _win[0] in ("chance","probability") or \
           ("percent" in _win and any(x in ("chance","probability")
                                     for x in _win)):
            return -1 if _n<50 else (3 if _n==50 else 2)
    if "one tenth true" in _dq or "one tenth chance" in _dq: return -1
    if "one tenth false" in _dq: return 2
    _m=re.search(r"probability[^0-9a-z]+([0-9]+p[0-9]+)",_dq)
    if _m:
        _v=float(_m.group(1).replace("p","."))
        return -1 if _v<0.5 else (3 if _v==0.5 else 2)
    if "odds" in _dtoks and "against" in _dtoks: return -1
    if "odds" in _dtoks and ("favour" in _dtoks or "favor" in _dtoks):
        return 2
    _aff_dir=[r"more (?:true|right|correct) than (?:false|wrong|incorrect|not)",
      r"less (?:false|wrong|incorrect) than (?:true|right|correct)",
      r"(?:truer|closer|nearer)[^.]*than[^.]*(?:false|falsehood|wrong|lie)",
      r"closer to (?:the )?truth",r"nearer to (?:the )?truth",
      r"towards? (?:the )?truth",r"trueward",r"increasingly true",
      r"more and more true",r"partly false but mostly true",r"true more often than false",
      r"truth value[^.]*(?:rising|going up)",r"more right than wrong",
      r"more correct than incorrect"]
    _den_dir=[r"more (?:false|wrong|incorrect) than (?:true|right|correct|not)",
      r"less (?:true|right|correct) than (?:false|wrong|incorrect)",
      r"falser",r"further from (?:the )?truth",r"farther from (?:the )?truth",
      r"away from (?:the )?truth",r"towards? (?:untruth|falsehood)",
      r"into untruth",r"against the truth",r"falseward",
      r"decreasingly true",r"less and less true",r"mostly false",
      r"truth value[^.]*(?:falling|going down|receding)",
      r"truth of[^.]*receding",r"(?:leaning|tending|leans|tends) false",
      r"partly false(?! but mostly true)"]
    if any(re.search(rx,_dq) for rx in _aff_dir): return 2
    if any(re.search(rx,_dq) for rx in _den_dir): return -1
    if "untruth" in _dtoks and content&set(_dtoks): return -1
    denial_pred={"false","untrue","incorrect","wrong","mistaken","unfounded",
      "lie","falsehood","nonsense","bogus","fabrication","myth","denied",
      "refuted","contradicted","doubtful","questionable","dubious","absurd",
      "ridiculous","preposterous","impossible","unsupported","unproven",
      "fails","failed","invalid","unsound","untenable","incredible",
      "implausible","unreal","fictitious","fabricated","baseless",
      "groundless","spurious","erroneous","inaccurate","untruthful",
      # Fail-closed: weak/unknown denial shapes must not
      # corroborate by absence from this list -- unconfirmed,
      # contested, fake, hoax, debunked, retracted, misleading
      # all deny or suspend the proposition they point at.
      "unconfirmed","unverified","contested","disputed","debunked",
      "disproven","disproved","retracted","fake","hoax","phony",
      "counterfeit","invented","misleading","deceptive","propaganda",
      "shaky","suspect","fishy","sketchy","unsubstantiated",
      "uncorroborated","dispute","disputes","contest","fiction","lies","baloney",
      "rubbish","garbage","rejected","rejecting","dismissed","reject",
      "rejects","dismiss",
      "contests","debunk","disprove","retract","yarn","stretch"}
    affirm_pred={"true","correct","right","accurate","valid","sound","truth",
      "yes","indeed","exactly",
      "tenable","credible","plausible","real","established","verified",
      "confirmed","proven","proved","hold","stand"}
    weak_denial={"doubtful","questionable","dubious","unsupported","unproven"}
    anaphor={"that","this","it","these","those","which","such","above",
      "everything","nothing","whole","entire","all","every","each","none",
      "thing","part","totality",
      "foregoing","preceding","previous","earlier","claim","statement",
      "assertion","proposition","words","word","quote","quoted"}
    discourse={"actually","indeed","clearly","plainly","obviously",
      "certainly","absolutely","simply","really","truly","just","merely",
      "still","well","so","and","in","fact","reality","truth","course"}
    colours={"blue","green","grey","gray","red","orange","yellow","purple",
      "pink","brown","black","white","gold","silver","violet","indigo",
      "turquoise","teal","magenta","cyan","beige","ivory","maroon","olive",
      "scarlet","crimson","azure","emerald","puce","vermilion","ochre",
      "amber","jade","ruby","sapphire","lavender","lilac","mauve",
      "chartreuse","cerulean","cobalt","ultramarine","sienna","umber",
      "coral","salmon","peach","mint","lime","khaki","tan","cream",
      "charcoal","slate","navy","burgundy","fuchsia","aqua","periwinkle"}
    def flips(t):
        return sum(w in STRONG_NEG or w in SEMANTIC_NEG for w in t)
    def unit_flips(t):
        # denial predicates outside SEMANTIC_NEG flip once each;
        # affirmation predicates flip only under a negator (counted
        # by the negator itself), never alone
        # neither...nor is one negation, not two flips
        _nn=1 if "neither" in t and "nor" in t else 0
        # a denial-shaped word that is claim content ("council
        # rejected the plan") is the proposition, not a flip
        return flips(t)-_nn+sum(w in denial_pred
                                and w not in SEMANTIC_NEG
                                and w not in content for w in t)
    # proposition units: full content present
    matching=opposite=False; matching_flips=0; matching_governed=False; opposite_governed=False
    prop_idx=set()
    _content_c={canon(w) for w in content}
    for i,u in enumerate(units):
        # canonical content: "dog did not bite man" is the negated
        # proposition however far from the asserted repetition --
        # bit/bite spelling must not decide position (Qwen
        # position probes, Dec 19, 2026)
        if _content_c<={canon(w) for w in u}:
            prop_idx.add(i)
            _gov=bool(set(u)&(SEMANTIC_NEG|denial_pred)) or (
                bool(set(u)&STRONG_NEG) and bool(set(u)&affirm_pred))
            if unit_flips(u)%2==claim_strong:
                matching=True; matching_flips=max(matching_flips,unit_flips(u)); matching_governed=matching_governed or _gov
            else:
                opposite=True; opposite_governed=opposite_governed or _gov
    # partial pronoun repetition / colour contradiction
    claim_colours=content&colours
    subject=next((w for w in ct if w in content),None)
    for i,u in enumerate(units):
        if i in prop_idx: continue
        us=set(u)
        pronoun=bool(us&{"it","that","this"})
        if pronoun and content and (content-{subject})<=us and len(content)>=2:
            # "the sky is not green; it is blue": pronoun unit
            # asserts the predicate; parity decides matching
            if (flips(u)%2)!=claim_strong: opposite=True
            else: matching=True
            prop_idx.add(i); continue
        if pronoun and (content&us) and flips(u):
            # "it is not blue": predicate repeated under negation
            if (flips(u)%2)!=claim_strong: opposite=True
            else: matching=True
            prop_idx.add(i); continue
        if claim_colours and (pronoun or subject in us):
            other=(us&colours)-claim_colours
            if other and not flips(u):
                opposite=True; prop_idx.add(i); continue
        # exclusive-property axis, not colour list: a unit
        # carrying the antonym of a claim predicate ("box is
        # full. it is empty") contradicts however the claim
        # predicate itself appears in the matching unit;
        # negated antonym ("it is not empty") asserts
        if pronoun or subject in us:
            _ants=set()
            for _w in content: _ants|=_ANT.get(canon(_w),set())
            if {canon(w) for w in us}&_ants:
                if (flips(u)%2)==claim_strong:
                    opposite=True
                else:
                    matching=True
                prop_idx.add(i)
    if not (matching or opposite):
        # proposition may span comma clauses ("the sky, which is
        # not green, is blue"): fall back to sentence units
        sents=[_strip_idioms(token_list(x)) for x in
               re.split(r"[.!?;:\n]+",_clean(quote))]
        for raw in re.split(r"[.!?;:\n]+",_clean(quote)):
            # drop parenthetical/relative segments with no claim
            # content before counting flips
            segs=[_strip_idioms(token_list(x)) for x in
                  re.split(r",|\(|\)|\u2014",raw)]
            # keep negator-only segments ("sky is (not) blue"):
            # dropping them by shape erased the negation
            kept=[x for x in segs if content&set(x) or
                  (set(x)&(STRONG_NEG|SEMANTIC_NEG) and not
                   [w for w in x if w not in STOP
                    and w not in STRONG_NEG
                    and w not in SEMANTIC_NEG])]
            u=[w for x in kept for w in x] or _strip_idioms(token_list(raw))
            if u and _content_c<={canon(w) for w in u}:
                _gov=bool(set(u)&(SEMANTIC_NEG|denial_pred)) or (
                    bool(set(u)&STRONG_NEG) and bool(set(u)&affirm_pred))
                if unit_flips(u)%2==claim_strong:
                    matching=True; matching_flips=max(matching_flips,unit_flips(u)); matching_governed=matching_governed or _gov
                else:
                    opposite=True; opposite_governed=opposite_governed or _gov
        if not (matching or opposite): return 0
    if matching and opposite:
        return -1  # contradiction sweep: both polarities present
    # anaphoric denial / affirmation units anywhere
    # Position/zone/valence joint (Qwen areas, Dec 19, 2026):
    # position -- elliptical trailing negation ("it is not.",
    # "no way", bare "not"), bare antonym/colour fragments and
    # bare denial fragments in their own unit deny at any
    # position; zone -- definite/possessive/gerund/wh subjects
    # and the full copula/modal/auxiliary shape enter the sweep,
    # claim content mixed into a denial unit no longer exempts
    # it, and other-topic denial with its own concrete topic
    # ("rumour about rain is false") stays out; valence --
    # hardly/scarcely/barely/almost/nearly flip an affirmation
    # predicate to denial and neutralise a denial predicate,
    # comparatives read direction (more true than false
    # affirms), hedged affirmation (sort of/partly/mostly true)
    # caps instead of corroborating at full credit, sarcasm
    # shape (yeah right / oh sure) denies, unknown -ing/-ed
    # predicates fail closed like any unknown, and
    # morphologically negative-shaped positives (flawless,
    # undeniable) assert. Lists remain closed and labelled.
    denial_parities=set(); affirmation=False; weak_affirm=False
    _positive={"beautiful","remarkable","interesting","surprising",
      "wonderful","amazing","lovely","great","good","nice","fine",
      "clear","obvious","important","useful","helpful","impressive",
      "striking","notable","significant","pleasant","pretty",
      "bright","calm","quiet","warm","cool","fresh","clean",
      "gorgeous","splendid","marvellous","marvelous","excellent",
      "fantastic","superb","brilliant","delightful","elegant",
      "stellar","impeccable","solid","persuasive","conclusive",
      "decisive","airtight","watertight","bulletproof","fact",
      "gospel","delight","wonder","poetry","fascinating",
      "convincing","compelling","charming","breathtaking",
      "shining","flawless","faultless","doubtless","priceless",
      "timeless","harmless","unassailable","undeniable",
      "unquestionable","indisputable","infallible","insightful",
      "ingenious","intact","distinct","spot","dead","bang"}
    _neutral={"monday","tuesday","wednesday","thursday","friday",
      "saturday","sunday","january","february","march","april",
      "may","june","july","august","september","october",
      "november","december","today","tomorrow","yesterday",
      "morning","afternoon","evening","night","noon","midnight",
      "raining","snowing","sunny","cloudy","windy","cold","hot",
      "dark","light","dim","late","early","wet","dry","loud",
      "overhead","daytime","wooden","rectangular","triangular",
      "alphabetical","metallic","open","closed","full",
      # fragment joint: headings/captions are not denials
      "weather","news","update","note","notes","overview","summary",
      "sources","background","period","introduction","conclusion",
      "results","discussion","abstract","references","maybe","perhaps",
      "apparently"}
    _speech={"remark","version","account","story","tale","idea",
      "notion","theory","report","note","claim","statement",
      "assertion","proposition","words","word","quote","quoted",
      "rumour","rumor","forecast","news","message","post","text",
      "sentence","line","passage","argument","case","point","thing","part",
      "bit","detail","aspect","syllable","element","component","fragment",
      "segment","count","respect","single",
      "everything","nothing","part","whole","entirety"}
    _copula={"is","are","was","were","be","been","being","seems",
      "seem","appears","appear","remains","remain","proves",
      "prove","feels","feel","looks","look","sounds","sound",
      "rings","ring","got","gets","get","turns","turned","turn",
      "cannot","can't","does","do","did","holds","hold","stands",
      "stand","fails","fail","will","would","should","ought",
      "must","can","could","may","might","deserves","deserve",
      "falls","fall","collapses","collapse","survives","survive"}
    _flip_mod={"hardly","scarcely","barely","almost","nearly"}
    _hedge_mod={"sort","kind","somewhat","partly","mostly",
      "partially","largely","roughly","ish"}
    _ants_all=set()
    for _w in content: _ants_all|=_ANT.get(canon(_w),set())
    for i,u in enumerate(units):
        if i in prop_idx: continue
        t=list(u)
        while t and t[0] in discourse: t=t[1:]
        if not t: continue
        ts=set(t)
        if t==["no"] or t==["nope"]:
            nxt=units[i+1] if i+1<len(units) else []
            if i==0 or (nxt and (content<=set(nxt) or set(nxt)&anaphor)):
                continue
            denial_parities.add(1); continue
        if t in (["not","so"],["not","true"],["false"],["wrong"],
                 ["untrue"],["falsehood"],["nonsense"],
                 ["no","way"],["neither"],["yeah","right"],
                 ["oh","sure"]):
            denial_parities.add(1); continue
        if t in (["not"],["it","is","not"],["is","not"],
                 ["did","not"],["does","not"],["do","not"]):
            # elliptical negation denies an asserted proposition;
            # with none asserted it is the proposition's own
            # negation ("Blue, the sky is not") -- presence in
            # the sweep, not a second flip
            if matching: denial_parities.add(1)
            continue
        # elliptical negation: pronoun/auxiliary + negator and
        # nothing else ("it isn't", "the dog did not") -- the
        # missing predicate is the claim's, at any position
        _ellip={"it","that","this","he","she","they","we","is",
          "are","was","were","do","does","did","has","have","had",
          "not","no","never","n't","isn't","aren't","wasn't",
          "weren't","don't","doesn't","didn't","haven't","hasn't",
          "ain't","isnt","didnt","doesnt","in","fact","at","all","least",
          "way","means","case","whatsoever","stretch","bit","circumstances",
          "definitely","surely","undoubtedly","positively","nope","will",
          "would","could","should","must","can","may","might","shall","be",
          "such","thing","under","by","any","respect","time","one","a",
          # elliptical + adjunct/verb (Qwen areas): one unlisted
          # adjunct token must not dissolve elliptical denial
          "today","now","here","there","anymore","ever","again","view",
          "opinion","present","moment","right","slightest","remotely",
          "close","long","shot","second","earth","world","my","to","for",
          "me","hold","holds","stand","stands","work","works","fly","pass",
          "do","longer","won't","can't","couldn't","wouldn't","shouldn't",
          "mustn't","shan't","wont","cant","couldnt","wouldnt","i","deny",
          "denies","denied","reject","rejects","dispute","disputes"}
        if ts&(STRONG_NEG|{"nope"}) and ts<=(_ellip|content|STOP):
            if matching: denial_parities.add(1)
            continue
        if t and t[0] in ("it","that","this") and \
           ts&(STRONG_NEG|{"nope"}) and not (content&ts) and len(t)<=6 \
           and not (ts&colours) and t[-1] in \
           {"hold","stand","work","fly","pass","do"}:
            if matching: denial_parities.add(1)
            continue
        if ts&{"deny","denies","denied","reject","rejects","dispute",
               "disputes"} and ts&anaphor and not (content&ts):
            denial_parities.add(1); continue
        if t[:2] in (["yeah","right"],["oh","sure"]):
            denial_parities.add(1); continue
        if t in (["yeah"],["sure"],["right"]) and i+1<len(units) and \
           units[i+1] in (["right"],["sure"]):
            denial_parities.add(1); continue
        if t in (["uh","uh"],["nuh","uh"],["fat","chance"],["no","chance"],
                 ["not","a","chance"],["hell","no"],["no","sir"],
                 ["never","ever"],["get","real"],["sure","sure"],
                 ["right","right"],["yeah","sure"],["not","a","hope"],
                 ["no","hope"],["not","likely"],["hardly","likely"],
                 ["most","unlikely"],["very","unlikely"],
                 ["extremely","unlikely"],["not","possible"],
                 ["totally","not"],["completely","not"],["utterly","not"],
                 ["not","even","close"],["not","in","the","slightest"],
                 ["never","in","a","million","years"],
                 ["not","in","a","million","years"],["not","ever"],
                 ["not","anymore"],["not","any","longer"],["not","now"],
                 ["not","today"]):
            denial_parities.add(1); continue
        # Totality / elliptical / fragment-tail joint (Qwen
        # areas, Dec 19, 2026): a fragment tail decides by its
        # predicate shape, not its length -- negated affirmation
        # ("not true at all", "never true", "not at all"),
        # intensified denial noun ("pure/total fiction",
        # "made up"), bare weak negator ("hardly"), and
        # totality subjects ("whole thing", "nothing in it")
        # deny; negated denial ("not false at all") and
        # intensified affirmation ("pure truth", "yes indeed",
        # elliptical "it is") affirm. Numeral list markers are
        # not predicates.
        _intens={"pure","total","complete","utter","simply","absolutely",
          "completely","totally","wholly","entirely","really","truly",
          "just","plain","sheer","outright","percent","100","in","toto",
          "every","all","respect","respects","through","and","bit","part",
          "detail","single","word","syllable","aspect","element","zero","0",
          "nothing","none","no","not","never"}
        _frag=[w for w in t if w not in discourse or w in affirm_pred]
        if _frag and all(w.isdigit() for w in _frag):
            continue
        if t in (["hardly"],["scarcely"],["barely"],["made","up"],
                 ["not","at","all"],["not","in","the","least"],
                 ["not","remotely"],["not","even"]):
            denial_parities.add(1); continue
        if t in (["yes"],["yes","indeed"],["indeed"],["it","is"],
                 ["yes","it","is"],["that","is","so"]):
            affirmation=True; continue
        if t in (["yep"],["yeah"],["sure"],["yes","it","is"]):
            affirmation=True; continue
        if t in (["sure","is"],["always"],["in","every","way"],
                 ["in","every","sense"],["at","all","times"],["for","sure"],
                 ["for","certain"],["most","certainly"],["oh","yes"],
                 ["it","holds"],["that","holds"],["always","was"],
                 ["still","does"],["still","will"],["now"],["forever"],
                 ["in","my","view"],["in","my","opinion"]):
            affirmation=True; continue
        if len(t)<=5 and t[:2] in (["it","is"],["that","is"]) and \
           set(t[2:])<={"now","here","always","forever","today","still",
                        "the","case","in","my","view","opinion","every",
                        "way","sense","at","all","times","for","sure",
                        "certain","true","right","correct","so"}:
            affirmation=True; continue
        if len(t)<=6 and t[0] in ("it","that","this") and \
           set(t[1:])<={"will","would","could","should","must","can",
                        "might","shall","does","did","has","been","be",
                        "was","is","truly","certainly","definitely",
                        "really","so","indeed","always","forever","in",
                        "my","view","opinion","now","today"}:
            affirmation=True; continue
        if t in (["not","exactly"],["not","quite"],["not","entirely"],
                 ["not","completely"],["sort","of","not"],
                 ["kind","of","not"],["not","really"]):
            weak_affirm=True; continue
        if len(_frag)<=7 and not (content&set(_frag)):
            _fset=set(_frag)
            _rest=[w for w in _frag if w not in _intens
                   and w not in STRONG_NEG
                   and w not in {"at","all","remotely","even","least",
                                 "the","a","an","in","of","it","is"}]
            if (_fset&STRONG_NEG or "0" in _fset) and _rest and all(
                    w in affirm_pred for w in _rest):
                denial_parities.add(1); continue
            if _fset&STRONG_NEG and _rest and all(
                    w in denial_pred or w in SEMANTIC_NEG
                    for w in _rest):
                affirmation=True; continue
            if _rest and all(w in denial_pred or w in SEMANTIC_NEG
                             for w in _rest) and len(_rest)<=2:
                denial_parities.add(1); continue
            if _rest and all(w in affirm_pred for w in _rest) \
               and len(_rest)<=2 and not (_fset&STRONG_NEG):
                affirmation=True; continue
        # bare fragment: one evaluative/antonym/colour word in
        # its own unit ("Empty.", "Grey, in fact", "baloney"
        # stranded by a comma) corrects the proposition;
        # positive/neutral/claim fragments assert
        _core=[w for w in t if w not in discourse and w not in STOP
               and w not in {"way","by","fact","course","dr","mr","mrs",
                             "ms","prof","st","etc","eg","ie","vs"}]
        if len(_core)==1:
            _w=_core[0]
            if _w in _positive or _w in _neutral or _w in affirm_pred \
               or _w in content or canon(_w) in _content_c:
                continue
            if _w in colours or canon(_w) in _ants_all \
               or _w in denial_pred or _w in SEMANTIC_NEG \
               or not _w.endswith(("ing","ed","ly")):
                denial_parities.add(1); continue
        pred=t; _cop=None
        for j,w in enumerate(t):
            if w in _copula:
                pred=t[j+1:]; _cop=j; break
        if _cop is None and not (ts&anaphor):
            # verb-phrase denial without a copula ("falls apart"
            # handled by copula set; "collapses under scrutiny")
            if not (ts&denial_pred or ts&SEMANTIC_NEG):
                continue
            pred=t
        ps=set(pred)
        _pred_core=[w for w in pred if w not in STOP
                    and w not in STRONG_NEG and w not in discourse
                    and w not in {"a","an","the","simply","absolutely",
                                  "just","really","truly","very","so","case",
                                  "plainly","clearly","obviously","sort",
                                  "kind","somewhat","partly","mostly",
                                  "partially","largely","roughly","hardly",
                                  "scarcely","barely","almost","nearly",
                                  "more","less","than","neither","nor","ish",
                                  "completely","totally","utterly","entirely",
                                  "wholly","altogether","thoroughly","fully",
                                  "percent","100","respect","respects","toto",
                                  "through","every","all","zero","0"}]
        _known=bool(ps&denial_pred) or bool(ps&SEMANTIC_NEG)
        _morph=any(w not in _positive and
                   ((w.startswith(("un","dis","non")) and len(w)>5)
                    or w in {"invalid","incorrect","impossible",
                             "irregular","illegal","inaccurate",
                             "incredible","implausible","insufficient",
                             "incomplete","inconsistent","incoherent"}
                    or w.endswith(("less","free")))
                   for w in _pred_core)
        _abstract=any(w.endswith(("ness","ity","hood","tion","sion",
                                  "ment","ance","ence","ism"))
                      for w in _pred_core)
        _noun_pred=bool(pred and pred[0] in {"a","an"}) or (
            len(_pred_core)==1 and not _pred_core[0].endswith(
                ("ing","ed","ly","ful","able","ible","ic","al","ous",
                 "ive","ant","ent","est","er")))
        # zone by shape: anaphor, speech noun, definite/
        # possessive/gerund/infinitive/wh subject
        _subj=t[:_cop] if _cop is not None else t[:2]
        _zone=bool(ts&anaphor) or bool(set(_subj)&_speech) or (
            _cop is not None and bool(_subj) and (
                _subj[0] in {"the","a","an","his","her","their",
                             "my","your","our","what","whatever",
                             "saying","claiming","to"}
                or _subj[0].endswith("'s")
                or _subj[0].endswith("ing")))
        # other-topic denial carries its own concrete topic
        # (>=2 content words that are neither claim, speech,
        # denial, affirmation nor function) and stays out --
        # "rumour about rain is false" is not about this claim
        _topic=[w for w in _subj if w not in STOP and w not in discourse
                and w not in _copula and w not in denial_pred
                and w not in affirm_pred and w not in anaphor
                and w not in _speech and w not in content
                and w not in STRONG_NEG and w not in _positive
                and w not in {"_idiom_","doubt","only","question","whole","entire",
                              "everything","nothing","all","every","each",
                              "none","thing","part","percent","bit","detail",
                              "aspect","syllable","element","component",
                              "fragment","segment","count","respect","single",
                              "parts","bits","details","aspects","elements",
                              "components","there","one","any","single",
                              "wonder","least","less","made","up",
                              "thin","air","scrutiny","apart",
                              "merit","foundation","basis","out"}]
        if len(_topic)>=2 and not (content&ts):
            continue
        if len(_topic)==1 and not (content&ts) and _subj and \
           _subj[0] not in anaphor and not (set(_subj)&_speech - {"claim"}) \
           and "claim" in _subj:
            continue  # "soup claim is false": own concrete topic
        # claim content mixed into the unit exempts it only when
        # no denial shape rides along ("sky is not green"
        # asserts; "remark about the sky is false" denies)
        if content&ts and not _known and not _morph:
            _unk_mixed=[w for w in _pred_core
                        if w not in content and w not in _positive
                        and w not in _neutral and w not in colours
                        and w not in affirm_pred]
            if not (_zone and _unk_mixed):
                continue
        _unknown=(_zone and _cop is not None and not (ps&affirm_pred) and any(
            w not in _positive and w not in _neutral
            and w not in colours and w not in affirm_pred
            and w not in content
            for w in _pred_core))
        _phrase_denial=("made up" in " ".join(pred)
            or "to doubt" in " ".join(pred)
            or pred[:2]==["in","doubt"]
            or "without merit" in " ".join(t)
            or "without foundation" in " ".join(t)
            or "without truth" in " ".join(t)
            or "out of thin air" in " ".join(t)
            or "falls apart" in " ".join(t)
            or "fall apart" in " ".join(t)
            or "under scrutiny" in " ".join(t)
            or "without" in pred and bool(ps&{"merit","foundation",
                                              "truth","basis","support"}))
        has_denial=(_known or _morph or _abstract or _phrase_denial
                    or (_noun_pred and _zone
                        and not (ps&_positive)
                        and not (ps&_neutral) and not (ps&colours)
                        and not (ps&affirm_pred))
                    or _unknown)
        if not _zone and not (_known or _morph or _abstract
                              or _phrase_denial):
            has_denial=False
        has_affirm=bool(ps&affirm_pred)
        negated=bool(set(t)&STRONG_NEG)
        # valence modifiers read direction, both ways
        _far_phrase=any(ph in " ".join(t) for ph in
                        ("far from","anythingbut","nowhere near"))
        if _far_phrase and has_denial and not has_affirm:
            continue  # far from false affirms by flipping denial
        if _far_phrase and has_affirm and not has_denial:
            denial_parities.add(1); continue
        if ts&_flip_mod and has_affirm and not has_denial:
            denial_parities.add(1); continue
        if ts&_flip_mod and has_denial and not has_affirm:
            continue  # hardly/almost false: denial neutralised
        if "than" in t and has_affirm and has_denial:
            _first_aff=min(t.index(w) for w in t if w in affirm_pred)
            _first_den=min(t.index(w) for w in t
                           if w in denial_pred or w in SEMANTIC_NEG)
            _less=[j for j,w in enumerate(t) if w=="less"]
            if _less and _less[0]<_first_den and _first_den<_first_aff:
                affirmation=True; continue
            if _less and _less[0]<_first_aff and _first_aff<_first_den:
                denial_parities.add(1); continue
            if _first_aff<_first_den:
                affirmation=True; continue
            denial_parities.add(1); continue
        if has_denial or (negated and (has_affirm or ps&{"so","case"})):
            _extra=0
            if has_denial and not _known: _extra=1
            if _phrase_denial and "not" in t and "without" in t \
               and t.index("not")<t.index("without"):
                affirmation=True; continue
            if _phrase_denial:
                _extra=max(_extra,1)
                # "without" is itself a STRONG_NEG token; the
                # phrase is one flip, not two
                if "without" in t and _known is False:
                    denial_parities.add(1); continue
            denial_parities.add((unit_flips(t)+_extra)%2)
        elif has_affirm and not negated:
            if ts&_hedge_mod or "more or less" in " ".join(t):
                weak_affirm=True
            else:
                affirmation=True
        elif negated and ps&weak_denial:
            denial_parities.add(1)
    if len(denial_parities)>1:
        return -1  # denial and double-denial both present: disputed
    if affirmation and denial_parities:
        return -1  # "that is true. that is false." contradiction
    if denial_parities:
        d=next(iter(denial_parities))
        if matching:
            return -1 if d else 1
        # opposite proposition: one denial flips it back to claim
        return 1 if d else -1
    if weak_affirm and matching and not denial_parities:
        return 3  # hedged affirmation caps, never full credit
    if affirmation:
        return 0 if matching else -1
    if matching and matching_flips>=2 and matching_flips%2==claim_strong:
        return 1  # parity: even flips in the proposition unit assert
    if matching and matching_governed and matching_flips+claim_strong>=2:
        return 1  # governed double negation in the proposition unit
    if matching and not opposite:
        return 2  # asserted; other-content negation is out of scope
    # opposite-only repetition is presence, not parity: "sky is
    # not blue" twice does not double-negate into assertion
    if opposite and not matching:
        return -1 if opposite_governed else -2
    return 0
def negation_assessment(claim,quote):
    """Return (kind, factor): none/strong/weak/distant/hedge."""
    ct=token_list(claim); qt,bounds=_clause_bounds(quote)
    span=_span(ct,qt)
    if span is None: return ("absent",1.0)  # base score already ~0
    sent=_sentence_negation(claim,quote)
    if sent==-2: return ("strong",0.0)
    if sent<0: return ("semantic-negation",0.0)
    if sent==1: return ("double-negation",1.0)
    if sent==3: return ("hedge",0.5)
    # symbol negation shape: no lexical token to catch
    if any(c in quote for c in "\U0001f6ab\u00ac\u2260\u2717\u2718") and \
            not any(c in claim for c in "\U0001f6ab\u00ac\u2260\u2717\u2718"):
        return ("semantic-negation",0.0)
    _qt=token_list(quote)
    _content={w for w in token_list(claim) if w not in STOP}
    if any(w=="free" and i>0 and _qt[i-1] in _content
           for i,w in enumerate(_qt)):
        return ("semantic-negation",0.0)  # "blue-free" shape
    _nq=" "+norm(quote)+" "
    _phrases=(" anything but "," other than "," nowhere near ",
              " far from "," opposite of "," free of "," devoid of ",
              " absent from ")
    _phrase_hit=False
    for _ph in _phrases:
        _idx=_nq.find(_ph)
        while _idx>=0:
            _after=_nq[_idx+len(_ph):].split()[:1]
            # "far from false" affirms; the phrase denies only
            # what follows it, and a denial predicate there
            # flips it back
            if not (_after and _after[0] in
                    {"false","wrong","incorrect","untrue","mistaken"}):
                _phrase_hit=True; break
            _idx=_nq.find(_ph,_idx+1)
        if _phrase_hit: break
    if _phrase_hit and not any(ph in " "+norm(claim)+" " for ph in
                    (" anything but "," other than "," opposite of ")):
        return ("semantic-negation",0.0)
    lo,hi=span
    # strip idiom negators in quote (no doubt / not only / ...)
    qt2=_strip_idioms(qt)
    claim_strong=bool(set(ct)&STRONG_NEG)
    window=[i for i in range(max(0,lo-6),hi+1) if _same_clause(bounds,i,lo) or lo<=i<=hi]
    # clause-boundary joint: a parenthetical/relative segment inside
    # the span carrying no claim content ("the sky, which is not
    # green, is blue" / "the sky (not green) is blue") does not
    # negate the claim; its negators are out of scope
    _content={w for w in ct if w not in STOP and w not in STRONG_NEG}
    _segs=sorted(bounds)+[len(qt2)]
    _ignored=set()
    for _a,_b in zip(_segs,_segs[1:]):
        # "(not green)" is out of scope; "(not)" alone is the
        # negation itself and must not be ignored by its shape
        _seg=[w for w in qt2[_a:_b] if w not in STOP
              and w not in STRONG_NEG and w not in SEMANTIC_NEG]
        if lo<_a and _b-1<hi and not (_content&set(qt2[_a:_b])) and _seg:
            _ignored.update(range(_a,_b))
    strong_at=[i for i in window if qt2[i] in STRONG_NEG and i not in _ignored]
    semantic_at=[i for i in window if qt2[i] in SEMANTIC_NEG and qt2[i] not in ct and i not in _ignored]
    # Negation-chain parity (Claude double-negation probes): a
    # chain of negators governing the span ("not true that...",
    # "false that...", "cannot deny...") flips once per negator;
    # even asserts, odd flags -- "not false that the sky is not
    # blue" is three flips and must not assert. Only negators
    # linked to the span by function/truth words form a chain;
    # negators over other content ("not green, not grey") do not.
    _chain_words=STOP|STRONG_NEG|SEMANTIC_NEG|{"true","correct","right",
     "accurate","that","it","this","claim","statement","assertion",
     "quote","quoted","_idiom_","doubt","only","question","wonder",
     "least","less","surprisingly","unexpectedly","one","anyone",
     "anybody","can","could"}
    chain=[i for i in range(max(0,lo-16),lo) if i not in _ignored and (qt2[i] in STRONG_NEG or
           (qt2[i] in SEMANTIC_NEG and qt2[i] not in ct)) and
           all(qt2[m] in _chain_words for m in range(i+1,lo))]
    if chain and sent!=2:
        inner=len([i for i in strong_at if lo<=i<=hi])
        total=len(chain)+inner+(1 if claim_strong else 0)
        if total%2==0: return ("double-negation",1.0)
        if semantic_at or {"true","correct","right","accurate"}&set(qt2[:lo]):
            return ("semantic-negation",0.0)
        return ("strong",0.0)
    # double negation: strong+strong in same clause, no chain
    if sent!=2 and not claim_strong and len(strong_at)>=2:
        return ("double-negation",1.0)
    # semantic negator governing or inside the span ("fails to
    # bite", "lacks blue") denies; before-span only was the hole
    if sent!=2 and not claim_strong and semantic_at and \
            any(lo-6<=i<=hi for i in semantic_at):
        return ("semantic-negation",0.0)
    # trailing negator shape: "blue no longer / never again /
    # not" denies; "blue, not green" (clause-bound) asserts
    if sent!=2 and not claim_strong:
        _tail=qt2[hi+1:hi+5]
        if _tail and (_tail[0] in STRONG_NEG and (
                len(_tail)==1 or _tail[1] in
                {"longer","more","again","sense","way","means"})):
            return ("strong",0.0)
        if _tail[:3]==["in","no","sense"] or _tail[:2]==["no","longer"]:
            return ("strong",0.0)
    if sent!=2 and claim_strong and not strong_at:
        # claim negated, quote window asserts it plainly: flip,
        # but only when overlap is real (span from shared tokens)
        if relatedness(claim,quote)>=0.3: return ("strong",0.0)
    if sent!=2 and not claim_strong and strong_at:
        if any(lo-2<=i<=hi for i in strong_at): return ("strong",0.0)
        return ("distant",0.35)
    if not (set(ct)&WEAK_NEG) and any(qt2[i] in WEAK_NEG for i in window if i>=lo-4):
        return ("weak",0.4)
    if "unlikely" in [qt2[i] for i in window if i>=lo-4] and "unlikely" not in ct:
        return ("hedge",0.5)
    if not (set(ct)&HEDGE) and any(qt2[i] in HEDGE for i in window if i>=lo-4):
        return ("hedge",0.85)
    return ("none",1.0)
def negation_flip(claim,quote):  # back-compat: strong flip only
    return negation_assessment(claim,quote)[0]=="strong"
def _assertion_unit_bounds(quote):
    """Bounds for attribution/hypothetical scan: sentence punctuation
    and clause words split; commas do NOT (post-span parenthetical
    attribution -- "The sky is blue, according to John" -- is the
    same assertion unit; Qwen re-grade Dec 18, 2026)."""
    toks=[]; bounds={0}
    for raw in re.findall(r"[a-z0-9']+|[.;:!?]",_clean(quote)):
        # claim-verb joint: colon/semicolon must not split the
        # assertion unit and hide attribution ("John claims: ...")
        if raw in ".!?":
            bounds.add(len(toks)); continue
        raw=raw.strip("'")
        if not raw: continue
        if raw in CLAUSE_WORDS: bounds.add(len(toks))
        toks.append(raw)
    return toks,bounds
def assertion_guard(claim,quote):
    """Return (kind, cap): quote must assert, not merely contain, the
    claim. Attribution/hypothetical scan the WHOLE assertion unit
    containing the span, before and after it -- attribution is not
    directional (post-span "says John" counts)."""
    ct=token_list(claim); qt,bounds=_clause_bounds(quote)
    span=_span(ct,qt)
    if span is None: return ("absent",0.0)
    lo,hi=span
    if any(c in quote for c in "?\uff1f\u2753"):
        # answered question-ellipsis affirms ("Is it? Yes.")
        _qa=re.search(r"\?\s*(yes|yep|absolutely|it is|of course|"
                      r"always has been|sure is)\b",quote.lower())
        if not _qa:
            for sent in re.split(r"(?<=[.!])\s+",quote):
                if any(c in sent for c in "?\uff1f\u2753") and {canon(t) for t in token_list(sent)}&{canon(t) for t in ct}:
                    return ("question",0.0)
    _ut,ub=_assertion_unit_bounds(quote)
    unit=[qt[i] for i in range(len(qt))
          if not (lo<=i<=hi) and _same_clause(ub,min(i,lo),max(i,hi))]
    _attr=set(unit)&ATTRIBUTION
    if _attr and set(unit)&{"evidence","data","studies","study"}:
        _attr-={"suggests","suggest","suggested"}
    if _attr and (set(unit)&{"correctly","rightly","accurately",
                            "truthfully"} or
                  re.search(r"\b(he|she|they|it) is (right|correct)\b",
                            norm(quote))):
        _attr=set()  # endorsed attribution asserts in speaker voice
    # "The claim '...' is (not) false/true": the speaker endorses
    # or denies the proposition; the negation guard decides, the
    # noun "claim" alone is not attribution (Claude probes).
    _endorsed=_attr<={"claim"} and bool(set(unit)&
        {"claim","statement","assertion","proposition"}) and bool(set(unit)&
        (SEMANTIC_NEG|{"true","correct","right","accurate","falsehood"}))
    if _attr and not _endorsed and not (set(unit)&{"confirmed","proved","proven","verified"}) \
       and not (set(ct)&ATTRIBUTION):
        return ("attribution",0.20)
    if set(unit)&HYPOTHETICAL and not (set(ct)&HYPOTHETICAL):
        return ("hypothetical",0.20)
    if "in a world where" in norm(quote):
        return ("hypothetical",0.20)
    if norm(quote).startswith("word is "):
        return ("attribution",0.20)
    if re.search(r"\bin (?!my\b|our\b)[a-z']+ view\b|\bview is that\b|"
                 r"\bof the opinion that\b|\bsake of argument\b",
                 norm(quote)):
        return ("attribution",0.20)
    if re.match(r"\s*let\b[^.]*\bbe\b",norm(quote)):
        return ("hypothetical",0.20)
    _complete=norm(claim) and norm(claim) in norm(quote) and \
        not re.search(r"\b(and|or|but|the|a|of|to|is|are|was|with)"
                      r"\s*(\.\.\.|\u2026|--|\u2014)\s*$",quote.strip())
    if not _complete and ("..." in quote or "\u2026" in quote or re.search(
            r"(\u2014|--|\.\s*\.\s*\.|\.\.)\s*$",quote.strip()) or \
            (qt and qt[-1] in {"and","or","but","the","a","of","to","is","are","was","with"}
             and qt[-2:] not in (["it","is"],["that","is"])
             and not (qt[-1] in {"is","are","was"}
                      and re.search(r"[.!;]\s+[^.!;]*\.?$",quote.strip())))):
        return ("truncated",0.20)
    return ("asserted",1.0)
def content_floor(claim,quote):
    """(kind, cap): a proposition needs >=2 content tokens, mostly present."""
    ct=[t for t in token_list(claim)
        if t not in STOP and t not in STRONG_NEG]
    if len(ct)<2: return ("thin-claim",0.35)
    coverage=semantic_coverage(claim,quote)
    if coverage<0.6: return ("content-missing",0.25)
    if coverage<1.0: return ("content-partial",round(0.6*coverage,4))
    return ("content-ok",1.0)
# Guard-kind gate (Qwen re-grade Dec 18, 2026): the score alone migrated
# the bypass -- attribution rows at 0.30 still corroborated because only
# support>0 was checked and the guard kind was never stored. Now the
# most restrictive guard kind is stored on the row, and corroboration
# gates on it regardless of score.
NON_CORROBORATING={"attribution","hypothetical","truncated","question",
 "content-missing","content-partial","thin-claim","numeric-mismatch",
 "semantic-negation","strong","weak","distant","antonym-contradiction",
 "role-reversal","absent"}
CORROBORATING={"asserted","hedge","double-negation"}
def guard_fired(claim,quote):
    """Full fired set [(kind,cap/factor),...] (Qwen audit defect:
    stored guard_kind was lowest cap, not cause -- "The sky is"
    stored truncated while content-missing also fired). The row now
    stores every fired guard; guard_kind remains most-restrictive."""
    fired=[]
    k,f=negation_assessment(claim,quote)
    if k!="none": fired.append((k,f))
    for k,cap in (assertion_guard(claim,quote),content_floor(claim,quote),
                  semantic_guard(claim,quote)):
        if k not in ("asserted","content-ok","semantic-ok"):
            fired.append((k,cap))
    return fired
def support_assessment(claim,quote):
    """(score, guard_kind): most restrictive guard wins; ties favour
    the non-corroborating kind so the stored kind never flatters.
    Role-reversal flag (cap 1.0, withdrawn cap) still wins the kind
    over asserted so the row abstains."""
    score=support_score(claim,quote)
    cands=[(cap,k) for k,cap in guard_fired(claim,quote)]
    if not cands: return (score,"asserted")
    cands.sort(key=lambda c:(c[0],c[1] in CORROBORATING))
    return (score,cands[0][1])
def support_score(claim,quote):
    ct,qt=token_list(claim),token_list(quote); it=iter(qt)
    subseq=all(any(t==q for q in it) for t in ct) if ct else False
    if norm(claim) and norm(claim) in norm(quote): base=0.95
    elif subseq: base=0.90  # claim in order, intervening words (e.g. double neg)
    else: base=min(0.85, relatedness(claim,quote))  # never 1.0
    if semantic_coverage(claim,quote)>=1.0 and \
       len([t for t in ct if t not in STOP])>=2:
        base=max(base,0.85)  # full canonical paraphrase, below exact 0.95
    kind,factor=negation_assessment(claim,quote)
    score=base*factor
    for _k,cap in (assertion_guard(claim,quote),content_floor(claim,quote),
                   semantic_guard(claim,quote)):
        score=min(score,cap)
    return round(score,4)

class GradeLedgerWriter:
    def __init__(self,path,writer_token,hmac_key=None):
        # Forgery bound (Qwen re-grade Dec 18, 2026): entry_hash is
        # self-computable, so unkeyed it is tamper-EVIDENCE only --
        # a correct-hash direct-SQL forgery corroborated. With an
        # external HMAC key (arg or GRADE_LEDGER_HMAC_KEY env, never
        # stored in the DB) rows are authenticated; without one,
        # authenticity is refused, not claimed.
        self.db=sqlite3.connect(path); self.writer_token=writer_token
        key=hmac_key if hmac_key is not None else os.environ.get("GRADE_LEDGER_HMAC_KEY")
        self.hmac_key=key.encode() if isinstance(key,str) else key
        self.db.execute("""CREATE TABLE IF NOT EXISTS grade_ledger(
        seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, claim_id TEXT,
        claim_text TEXT, source_uri TEXT, source_hash TEXT,
        evidence_family TEXT, grader TEXT, rubric TEXT, verdict TEXT,
        support REAL, guard_kind TEXT, guard_fired TEXT, relatedness REAL, relation TEXT,
        prev_hash TEXT, entry_hash TEXT UNIQUE)""")
        cols=[r[1] for r in self.db.execute("PRAGMA table_info(grade_ledger)")]
        for col in ("guard_kind","guard_fired"):  # legacy: fail-closed NULLs
            if col not in cols:
                self.db.execute(f"ALTER TABLE grade_ledger ADD COLUMN {col} TEXT")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_update BEFORE UPDATE ON grade_ledger BEGIN SELECT RAISE(ABORT,'append-only'); END")
        self.db.execute("CREATE TRIGGER IF NOT EXISTS no_delete BEFORE DELETE ON grade_ledger BEGIN SELECT RAISE(ABORT,'append-only'); END")
    def _entry_hash(self,d):
        msg=json.dumps(d,sort_keys=True).encode()
        if self.hmac_key: return hmac.new(self.hmac_key,msg,hashlib.sha256).hexdigest()
        return hashlib.sha256(msg).hexdigest()
    def append(self,token,**e):
        if token!=self.writer_token: raise PermissionError("feeding system is sole writer")
        if e["verdict"] not in VERDICTS: raise ValueError(e["verdict"])
        _quote=e.pop("quote")
        e["support"],e["guard_kind"]=support_assessment(e["claim_text"],_quote)
        e["guard_fired"]=json.dumps(guard_fired(e["claim_text"],_quote))
        e["relatedness"]=relatedness(e["claim_text"],e.get("related_to",""))
        if e["support"]==0.0 and e["verdict"] in ("proven","working-but-certified"): e["verdict"]="disputed"
        if e["guard_kind"]=="role-reversal": e["verdict"]="disputed"  # abstain
        dup=self.db.execute("SELECT 1 FROM grade_ledger WHERE claim_id=? AND source_hash=? AND grader=?",(e["claim_id"],e["source_hash"],e["grader"])).fetchone()
        if dup: raise ValueError("duplicate: echo is not corroboration")
        prev=self.db.execute("SELECT entry_hash FROM grade_ledger ORDER BY seq DESC LIMIT 1").fetchone()
        e["prev_hash"]=prev[0] if prev else "GENESIS"
        e.pop("related_to",None)
        e["entry_hash"]=self._entry_hash(e)
        cols=list(e); self.db.execute(f"INSERT INTO grade_ledger({','.join(cols)}) VALUES({','.join('?'*len(cols))})",[e[c] for c in cols]); self.db.commit()
        return e
    def corroboration(self,claim_id):
        # Gate on stored guard_kind regardless of score (attribution at
        # 0.20 must not corroborate), and only count hash-verifying rows
        # so a sloppy forgery cannot mint corroboration; a correct-
        # hash forgery can, unless hmac_key is set (see __init__).
        cols=[c[0] for c in self.db.execute("SELECT * FROM grade_ledger LIMIT 0").description]
        fams=set()
        for row in self.db.execute("SELECT * FROM grade_ledger WHERE claim_id=? AND verdict IN ('proven','working-but-certified') AND support>0",(claim_id,)):
            d=dict(zip(cols,row))
            if d.get("guard_kind") not in CORROBORATING: continue
            h=d.pop("entry_hash"); d.pop("seq")
            if not hmac.compare_digest(self._entry_hash(d),h or ""): continue
            fams.add(d["evidence_family"])
        return len(fams)
    def reorder(self,claim_ids):  # Dot/birds: read-only salience reorder
        return sorted(claim_ids,key=lambda c:-self.corroboration(c))
    def verify_chain(self):
        prev="GENESIS"
        for row in self.db.execute("SELECT * FROM grade_ledger ORDER BY seq"):
            d=dict(zip([c[0] for c in self.db.execute("SELECT * FROM grade_ledger LIMIT 0").description],row))
            if d["prev_hash"]!=prev: return False
            h=d.pop("entry_hash"); d.pop("seq")
            if not hmac.compare_digest(self._entry_hash(d),h or ""): return False
            prev=h
        return True
    def reader(self):
        """Hand Dot/birds a keyless Reader: counts, never rows/key."""
        return GradeLedgerReader(self.corroboration,self.verify_chain)

class GradeLedgerReader:
    """Reader side of writer/reader split (Qwen Dec 18, 2026).

    Holds only two bound count/verify callables. No db handle, no
    writer_token, no hmac_key attribute exists to leak or mint with;
    __slots__ blocks attaching one. In-process Python cannot stop a
    determined introspector reaching closure cells -- that boundary
    is a process/service split, named plainly, not claimed here.
    """
    __slots__=("_corroboration","_verify_chain")
    def __init__(self,corroboration,verify_chain):
        self._corroboration=corroboration; self._verify_chain=verify_chain
    def corroboration(self,claim_id): return self._corroboration(claim_id)
    def verify_chain(self): return self._verify_chain()
    def reorder(self,claim_ids):
        return sorted(claim_ids,key=lambda c:-self.corroboration(c))

GradeLedger=GradeLedgerWriter  # back-compat alias

def self_test():
    with tempfile.TemporaryDirectory() as td:
        L=GradeLedger(str(Path(td)/"g.db"),"feeding-only"); base=dict(ts="2026-12-18T00:00:00Z",claim_id="c1",claim_text="The sky is blue",source_uri="plant://sky",source_hash="h1",evidence_family="weather",grader="grok",rubric="v1",verdict="proven",quote="The sky is blue on clear days",relation="supports")
        e=L.append("feeding-only",**base); assert e["support"]==0.95 and e["support"]<1.0; print("support<1 PASS",e["support"])
        try: L.append("feeding-only",**base); assert False
        except ValueError: print("duplicate refused PASS")
        neg=dict(base,claim_id="c2",claim_text="The sky is not blue",source_hash="h2",quote="The sky is blue")
        e2=L.append("feeding-only",**neg); assert e2["support"]==0.0 and e2["verdict"]=="disputed"; print("negation downgraded PASS")
        para=dict(base,claim_id="c3",claim_text="Blue sky overhead",source_hash="h3",quote="The sky is blue",related_to="The sky is blue")
        e3=L.append("feeding-only",**para); assert 0<e3["relatedness"]<1 and e3["support"]<0.95; print("paraphrase measured, not containment PASS",e3["relatedness"],e3["support"])
        assert L.corroboration("c1")==1; print("corroboration families PASS")
        assert L.verify_chain(); print("hash chain PASS")
        # tamper: bypass triggers in a copy is hard; simulate by direct prev mismatch check
        try: L.db.execute("UPDATE grade_ledger SET verdict='proven' WHERE claim_id='c2'"); assert False
        except sqlite3.DatabaseError: print("tamper update blocked PASS")
        try: L.append("bird",**dict(base,claim_id="c9",source_hash="h9")); assert False
        except PermissionError: print("sole writer PASS")
    # negation-hardening probes: (name, claim, quote, kind, score)
    probes=[
     ("positive","The sky is blue","The sky is blue on clear days","none",0.95),
     ("strong-neg","The sky is blue","The sky is not blue","strong",0.0),
     ("strong-short","blue","The sky is not blue","strong",0.0),
     ("neg-vs-positive","The sky is not blue","The sky is blue","strong",0.0),
     ("matched-neg","The sky is not blue","The sky is not blue today","none",0.95),
     ("weak-neg","The sky is blue","The sky is hardly blue","weak",0.36),
     ("absent","The sky is blue","Bananas cure all known diseases overnight","absent",0.0),
     ("hedging","The sky is blue","Maybe the sky is blue","hedge",0.8075),
     ("hedge-not-sure","The sky is blue","Not sure, but the sky is blue","none",0.95),
     ("idiom-no-doubt","The sky is blue","No doubt the sky is blue","none",0.95),
     ("unlikely","The sky is blue","It is unlikely the sky is blue","hedge",0.475),
    ]
    for name,c,q,kind,score in probes:
        k,f=negation_assessment(c,q); s=support_score(c,q)
        print(f"probe {name}: kind={k} factor={f} score={s}")
        assert k==kind and s==score,(name,k,s)
    print("negation probes PASS (no false zero on hedging)")
    # Qwen six breaks (claim "The sky is blue"): ceilings, not exact scores
    qwen=[("semantic-negator","It is false that the sky is blue",0.0),
          ("attribution","He claims the sky is blue",0.20),
          ("reported","It was reported that the sky is blue",0.20),
          ("truncated","The sky is blue and...",0.20),
          ("question","Is the sky blue?",0.0),
          ("other-clause","Rain is not falling, but the sky is blue",None)]
    for name,q,ceil in qwen:
        s=support_score("The sky is blue",q); print(f"qwen {name}: score={s}")
        assert (s<=ceil if ceil is not None else s>=0.9),(name,s)
    s=support_score("The sky is blue","It is not true that the sky is not blue")
    print(f"qwen double-negation: score={s}"); assert s>=0.9,s
    print("qwen six PASS")
    print("ALL PASS")
if __name__=="__main__": self_test()
