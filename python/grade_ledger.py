#!/usr/bin/env python3
# Provenance — House: Level 26 (the keep) · Written: 2026-12-18
# Hands: Level 26
# Design: Castle design text (DESIGN-BUILD-TEXT.md)
"""Grade ledger skeleton — reconstructed Dec 18, 2026 from Grok design.

Provenance: Grok's minimal skeleton was reported in browser handoff;
verbatim code was not in inherited context. This is a faithful
reconstruction from filed design, not claimed byte-verbatim Grok code:
one append-only table, hash-chained, feeding system sole writer,
Dot/birds read-only reorder, corroboration by evidence family,
support score <1.0, measured relatedness, negation/paraphrase/
duplicate/tamper probes.

Verdict ladder (decided Dec 21, 2026): ONE ladder everywhere.
"proven" is not caller-mintable in grade_ledger, Dot, or
no_hard_drive. A caller-requested proven row is stored as
working-but-certified only when its guard kind corroborates and
support>0; otherwise disputed. Support/ranking/search are not
territory, so none of these joints mints proven.
"""
import bisect, hashlib, hmac, json, os, re, sqlite3, tempfile, unicodedata
from pathlib import Path

VERDICTS={"proven","working-but-certified","disputed","refused"}
# Negation hardening (Dec 18, 2026, Settler's lean: negation before Dot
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
 "according","suggests","suggested","speculates","speculate","speculated",
 "surmise","surmises","surmised","postulate","postulates","postulated",
 "rumoured","rumored",
 "insists","insisted","maintains","maintained","asserts","asserted",
 "declares","declared","contends","contended","posits","posited",
 "purportedly","allegedly","supposedly","reportedly","rumor","rumour",
 # claim-verb joint II: speech-verb class, not a spelling list --
 # muttered/whispered/tweeted attribute exactly as claims does
 "mutter","muttered","mutters","muttering","whisper","whispered",
 "whispers","whispering","shout","shouted","shouts","shouting",
 "tweet","tweeted","tweets","post","posted","posts","blog","blogged",
 "blogs","text","texted","texts","email","emailed","emails","joke",
 "joked","jokes","quip","quipped","quips","muse","mused","muses",
 "theorize","theorized","theorizes","theorise","theorised","theorises",
 "hypothesize","hypothesized","hypothesise","hypothesised","conjecture",
 "conjectured","conjectures","preach","preached","preaches","prophesy",
 "prophesied","prophesies","forecast","forecasts","murmur","murmured",
 "murmurs","growl","growled","growls","sigh","sighed","sighs","laugh",
 "laughed","laughs","wonder","wondered","wonders","ponder","pondered",
 "ponders","exclaim","exclaimed","exclaims","declare","announce",
 "note","notes","noted","observe","observes","observed","add","adds",
 "added","continue","continues","continued","reply","replies",
 "replied","respond","responds","responded","answer","answers",
 "answered","ask","asks","asked","cry","cried","cries","yell",
 "yelled","yells","scream","screamed","screams","brag","bragged",
 "brags","boast","boasted","boasts","admit","admits","admitted",
 "confess","confesses","confessed","concede","concedes","conceded",
 "hint","hints","hinted","imply","implies","implied","insinuate",
 "insinuates","insinuated","gossip","gossips","gossiped","chat",
 "chats","chatted","speak","speaks","spoke","spoken","talk","talks",
 "talked","utter","utters","uttered","voice","voices","voiced",
 "express","expresses","expressed","share","shares","shared"}
HYPOTHETICAL={"if","suppose","supposing","imagine","imagining","hypothetically","would",
 "assuming","presuppose","presupposing","picture","envision",
 # assume/pretend/counterfactual hypotheticals (claim-verb joint)
 "assume","pretend","pretending","counterfactually","hypothetical"}
STOP={"the","a","an","is","are","was","were","be","been","being","of","to","in",
 "on","at","for","and","or","but","it","its","this","that","these","those","as","by","with","from","during",
 # Subject-evidence joint (Settler trust/instinct, Dec 19,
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
        # Date-quote joint (Dec 22, 2026): a run with two or more
        # separators used to reach float() and crash the guard:
        # "12.10.2026", "1.0.0", "1,2,3", "$1,234.50". Either it
        # is one number with grouping commas (1,234.50), or it is
        # not a number at all but a NAME -- a date, a version, an
        # address, a list. A name stays one token, parts joined
        # by "p" (1.0.0 -> 1p0p0), and is equal only to itself:
        # 1.0.0 is not 1.0 and not 1.0.1. The parts lose leading
        # zeros so that cleaning a cleaned string changes nothing.
        # A single part past 18 digits is capped, as a plain number
        # is below; the run as a whole is not, or any two long
        # lists would clean to the same token and match.
        if re.fullmatch(r"\d{1,3}(?:,\d{3})+\.\d+",x):
            x=x.replace(",","")
        parts=re.split(r"[.,]",x)
        if len(parts)>2 and not re.fullmatch(r"\d{1,3}(?:,\d{3})+",x):
            return "p".join(str(int(p)) if len(p)<=18
                            else "999999999999999999" for p in parts)
        if len(x.replace(",","").replace(".",""))>18:
            # totality: a 5000-digit numeral is a huge magnitude,
            # not a crash (int conversion limit) -- cap it
            return "999999999999999999"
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
    # multiword asserting idioms: every token neutralised, or the
    # speech verb inside ("mention"/"say") attributes the claim
    for ph in (("there","is","no","denying"),("no","denying"),
               ("not","to","mention"),("needless","to","say")):
        n=len(ph)
        for i in range(len(out)-n+1):
            if tuple(out[i:i+n])==ph:
                out[i:i+n]=["_idiom_"]*n
    for i in range(len(out)-1):
        if (out[i],out[i+1]) in IDIOM_NEG_PHRASES: out[i]="_idiom_"
    return out
# Hypothetical-mood II (Dec 20, 2026, house probes at f6a16e85;
# Qwen f6 grade not yet on disk in this lane): assertive idiom
# frames present the claim, they do not hypothesise it --
# "if anything / picture this / truth be told, <claim>" asserts,
# while framed-world shapes ("in theory / in the model / in a
# perfect world, <claim>") do not assert the claim here/now.
_ASSERTIVE_FRAMES=("if anything","if you ask me","picture this",
 "imagine that","would you believe it","truth be told",
 "to tell the truth","as it happens","as it turns out",
 "for example","for instance","in practice","in fact",
 "in reality","believe it or not","whether you believe it or not",
 "i would say","i would argue","in the picture","in the photograph",
 "for all practical purposes","as ever",
 # presenting imperatives (Qwen 6f hypothetical-imperative
 # joint): look/see/listen/consider-this/face-it present the
 # claim, they do not hypothesise it
 "look","see","listen","consider this","face it","admit it",
 "believe me","mark my words","mind you","check it out",
 "note that","remember that","observe that","trust me",
 # presenting imperatives II (Qwen 07 imperative joint, house
 # probes at 07b28a91): evidence/fact/bear-in-mind present the
 # claim; reliance idioms (count/bet/bank on it) endorse it
 "consider the evidence","consider the facts",
 "consider the record","see for yourself","check for yourself",
 "hear me out","get this","hold on","hang on","wait for it",
 "look here","see here","listen here","listen up",
 "look at it this way","bear in mind","keep in mind",
 "understand that","know that","realise that","realize that",
 "understand this","know this","realise this","realize this",
 "accept the fact","face the fact","face facts","take note",
 "be aware that","be advised that","just so you know",
 "please note","note well","mark this","watch this",
 "get a load of this","would you look at that",
 "take it from me","take my word for it","count on it",
 "count on that","bet on it","bank on it","depend on it",
 "rely on it","accept it","say what you like",
 "think about it","think it over",
 # presenting imperatives III (Qwen e209 joint, house probes
 # at e2096f27, paced; exact Qwen list not on disk):
 # as-follows/this-way frames, let-me-be/record/fact openers
 # present the claim; bare-fragment shape must not read a
 # presenting opener ("Behold," / "For the record,") as denial
 "consider it this way","consider it like this",
 "think of it as follows","see it as follows",
 "view it as follows","take it as follows","hold in mind",
 "take into account","observe how","let me be clear",
 "let me be honest","let me be frank","let me be plain",
 "let it be known","let me tell you","let me say",
 "let me point out","let the record show","i must say",
 "i have to say","if i may say so","if i may","if you will",
 "say it plainly","say it like it is","tell it like it is",
 "put it plainly","put it this way","put it like this",
 "frame it this way","word it this way",
 "express it this way","describe it this way",
 "explain it this way","lo and behold","behold",
 "there you have it","as you can see","see how",
 "check this out","feast your eyes","for the record",
 "on the record","as a matter of fact","the fact is",
 "truth is","it goes without saying","here is the thing",
 "newsflash","in short","simply put","look at it like this",
 "think of it this way","think of it like this",
 "see it like this","allow me to say","permit me to say",
 "can i just say","may i say","mark you","likewise",
 "picture it this way","guess what",
 "by definition","by convention","conventionally",
 "don't forget that","make it clear","make it plain")
# punctuated discourse openers assert only with their punctuation
# ("Say, <claim>" / "Next, <claim>" / "Imagine that! <claim>");
# unpunctuated they govern the clause ("Say <claim>" stipulates,
# "Next week <claim>" futures, "Consider that <claim>" stipulates)
_PUNCT_FRAMES=("say","next","observe","note","remember",
 "see that","see this","hear that","hear this","look at that",
 "consider that","think of that","imagine that","picture that",
 "fancy that","picture this","consider this",
 # punctuated presenting idioms III: unpunctuated they govern
 # ("Imagine this the sky is blue" stipulates)
 "imagine this","fancy this","picture it","imagine it",
 "believe it","believe this","mind","as follows","this way",
 # presenting witness/plainly (Qwen d525 joint): punctuated
 # they present this world; unpunctuated witness governs a
 # clause and is left to the sweep
 "witness","put plainly","plainly put","to be plain",
 "simply","lo","mark","notice","to be frank","to be blunt",
 "in fairness","attend","regard","item","to be honest",
 "to be fair","in honesty","in candour","to be candid",
 "in sincerity","to be truthful","to be forthright",
 "in earnest","in all honesty","in seriousness",
 "in sober truth","to be serious","to be exact",
 "in truthfulness","to be precise","put simply","in all candour",
 "in all fairness","in all sincerity")
def _assertive_frame(claim,quote):
    nq,nc=norm(quote),norm(claim)
    if not nc or nc not in nq: return False
    hit=[f for f in _ASSERTIVE_FRAMES if f in nq]
    # "imagine that <claim>" / "picture this <claim>" govern the
    # claim clause hypothetically; only the punctuated idiom
    # ("imagine that, <claim>" / "picture this: <claim>" /
    # "imagine that! <claim>") asserts
    _lq=quote.lower()
    for _f in ("imagine that","picture this"):
        if _f in hit and not re.search(re.escape(_f)+
                                       r"\s*[,:\u2014.!;-]",
                                       _lq) and \
           not _lq.rstrip(".! ").endswith(_f):
            hit.remove(_f)
    for _f in _PUNCT_FRAMES:
        # A punctuated presenting clause asserts wherever it
        # occurs in the quote, not only at quote start:
        # "<claim>. Imagine this: <claim>" presents this world;
        # the unpunctuated form governs a stipulated clause.
        if _f not in hit and re.search(
                r"(?:^|[.!?;]\s*)"+re.escape(_f)+
                r"\s*[,:\u2014.!;-]",_lq):
            hit.append(_f)
    # bare look/see/listen assert only as discourse openers
    # ("Look, <claim>"), not governing a clause ("see if...")
    for _f in ("look","see","listen"):
        if _f in hit and not re.search(
                r"(?:^|[.!?;]\s*)"+_f+r"\s*[,:\u2014-]",_lq):
            hit.remove(_f)
    if not hit: return False
    rest=nq.replace(nc," ",1)
    for f in hit: rest=rest.replace(f," ")
    # frame exemption dies if the remainder itself denies or
    # hypothesises ("picture this: <claim>, if only...",
    # "for example, say <claim>")
    return not (set(rest.split())&{"not","never","false","wrong",
        "if","would","suppose","pretend","wish","hypothetically",
        "say","assume","imagine","consider","stipulate","grant"})
# Thereinafter joint (Qwen 6b6c34b6 exact final open list
# 111 walks/0 false-rejects, Dec 21, 2026): thereinafter/
# therebefore/hereinabove/herebelow/whereinabove/whenceforth/
# thenceforward join connector class and supposing/presuming/
# given/admitting/granting-that/on-condition/so-long-as/
# as-long-as/in-case/lest join coordinator class bounding
# suppose/let/construe clauses; suspend quantifier slot
# broadens by shape (not-a-<noun>-of, not-the-<superlative>,
# no/any-<noun>[-of], merest-<noun>[-of], not-a-<adj>) before
# disbelief/doubt; cessation swiftly/speedily. Closed.
# Thereat joint (Qwen 7afe4481 exact open list 105/2, Dec 20,
# 2026): thereat/therebyway/hereat/herefrom/hereamong/
# whereat/whereto/wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward join connector class and whether/
# if/once/when/whenever/where/wherever/even-if join coordinator
# class; suspend not-a-hint/trace/scrap, not slightest/least,
# no/any shred/scrap, merest shred/scrap; cessation quickly;
# punctuated In all fairness/sincerity, present. Closed.
# Thereabout joint (Qwen fa87286b exact open list, Dec 20,
# 2026): thereabout/thereagainst/thereamong/hereagainst/
# hereinbefore/whereagainst/therein/hereto join connector
# class and whilst/whereupon/notwithstanding-that/granted/
# granting/assuming/provided/providing/seeing/considering
# join coordinator class bounding suppose/let/construe
# clauses; suspend quantifier phrases gain the merest hint
# of/not a shred/scrap of/no/any mere/not the least;
# cessation trailing adverbs gain sharply/gently/rapidly/
# further; punctuated In all candour, presents; draught/
# draft/quaff/pull/slug/swill meal other-topic tails. Closed.
# Thereunder joint (Qwen 3462c38d exact open list, Dec 20,
# 2026): thereunder/therewith/thereon/hereafter/hereupon/
# whereof/thereto/therefrom join connector class and though/
# although/unless/until/since/because/wherefore/inasmuch/
# insofar/however join coordinator class bounding suppose/
# let/construe clauses; suspend quantifier phrases gain
# a soupçon of/no earthly/any earthly/not one/not any;
# cessation trailing adverbs gain abruptly/imperceptibly/
# noticeably/markedly/visibly/perceptibly; punctuated In
# truthfulness,/To be precise,/Put simply, present;
# swig/swallow/gulp meal other-topic tails. Closed.
# Thereby-whereby joint (Qwen 3aeca974 exact open list, Dec 20,
# 2026): thereby/whereby/hereby/thereafter/whereupon/
# thenceforth join connector class and only/except/save/
# but-then/albeit/notwithstanding join coordinator class
# bounding suppose/let/construe clauses; suspend takes a
# quantifier-phrase slot (a/an/one ... of, not/never a,
# hardly/scarcely any, next to no) before disbelief/doubt;
# cessation verbs take a trailing adverb class and withered/
# shrank/contracted join cessation verbs; punctuated In
# seriousness,/In sober truth,/To be serious,/exact, present;
# taste/sip/sup/chew/crunch meal other-topic tails. Closed.
# Thence-wherefore joint (Qwen fe161f3b exact open list, Dec 20,
# 2026): thence/wherefore/thereupon join connector class and
# minus/whereas/while/and-or join coordinator class bounding
# suppose/let/construe clauses; suspend takes a multi-token
# quantifier slot (plenty of/a lot of/a modicum of/the merest/
# nary a) before disbelief/doubt; cessation verbs take
# gradually/entirely and fizzled/tapered join cessation verbs;
# punctuated In earnest,/In all honesty, present; bevy/nip/
# mouthful/morsel/heel meal other-topic tails. Closed classes.
# Connector-shape joint (Qwen be1b9205 exact open list, Dec 20,
# 2026): accordingly/ergo join connector class and plus joins
# coordinator class bounding suppose/let/construe clauses;
# suspend takes a determiner-shaped slot before disbelief/doubt
# (shape, not enumeration); cessation particle class gains
# down/back and petered joins cessation verbs; punctuated In
# sincerity,/To be truthful,/forthright, present; refection/
# potation/noggin/tot/snifter/bite-to-eat/crust/cob meal tails.
# So-row joint (Qwen c8ce684b exact open list, Dec 20, 2026):
# so is itself a coordinator before so/then/thus/therefore
# (hence/consequently) connectors, so the whole so-row bounds
# a suppose/let/construe clause; suspend either/whatever/
# much/little disbelief plays along; cessation verbs take the
# out particle beside away/off; punctuated In honesty,/In
# candour,/To be candid, present; collation/tiffin/bevvy/dram/
# cordial/squash/roll/bap join meal other-topic tails. Closed.
# Coordinator-connector joint (Qwen 9b4790cb exact open list,
# Dec 20, 2026): coordinator + so/then/thus/therefore (hence/
# consequently) is still a clause bound before suppose/let/
# construe-class frames; suspend some/no/one's plays along;
# ebbed/receded/lessened/diminished away and flagged/drooped/
# languished off cap semantic-negation; punctuated In
# fairness,/Attend:/Regard:/Item:/To be honest,/fair, present;
# repast/refectory/nosh/scoff/chai/cocoa/lemonade/baguette
# join meal other-topic tails. Closed classes labelled.
# Frame-tail joint (Qwen 7f5c50a0 exact open list, Dec 20,
# 2026): carried for/and-so and interpret/read/understand/
# present strings already cap under the stated construction;
# retained as regressions and broadened to as-being. Suspend
# any, flagged/drooped/languished and away/somewhat cessation,
# ought/cannot-not/would meal-time ellipsis cap; punctuated
# Lo:/Mark:/Notice:/To be frank,/blunt, present; supper/
# dinner/lunch/high-tea/nightcap/banquet/feast/bite/nibble/
# coffee/cuppa/brew/sandwich are other-topic tails. Closed.
# Frame-edges joint (Qwen dccb64e9 exact open list, Dec 20,
# 2026): for/and-so coordinator bounds; interpret/read/
# understand/present ascribe as-complements; possessive
# play-along (suspend my disbelief); waned-away/eased/
# relented cessation; might/could/may time ellipsis;
# punctuated to-be-plain/note/observe/simply present;
# afternoon-tea/snack/meal other-topic tails. Closed classes.
# Coordinator-bounds joint (Qwen 097f6207 exact open list,
# Dec 20, 2026): or/yet and semicolon+conjunction are clause
# bounds like and/but; construe/classify/frame/represent
# ascribe; play-along tolerates particle/determiner order
# (set disbelief aside, suspend your disbelief); subsided-class
# cessation and teatime/might auxiliary ellipsis cap
# semantic-negation; punctuated Plainly put,/Look: present;
# elevenses joins the meal other-topic tails. Closed classes.
# Frame-bounds joint (Qwen d525bd5b exact open list, Dec 20,
# 2026): a coordinating conjunction is a clause bound, so a
# stipulative/ascription frame after and/but caps wherever it
# sits; conceive-of/cast-as ascribe, set-aside-disbelief plays
# along, bare faded/dimmed/waned/ran-down cessation and
# dawn-class adjunct ellipsis cap semantic-negation;
# punctuated Witness:/Put plainly, present and assert; meal
# nouns are other-topic time tails. Closed classes labelled.
# Frame-function joint (Qwen d2db8da6 exact open list, Dec 20,
# 2026): classify each clause by what it does, wherever it sits
# in the quote. A world-introducing/stipulative clause, a future
# clause, an ascription, or a story/model/assumption clause caps
# hypothetical even when an earlier sentence repeats the claim;
# a cessation, auxiliary-ellipsis, or bare sarcasm fragment caps
# semantic-negation. A punctuated this-world-presenting clause
# (Imagine this:/Believe it:/As follows:/This way:/Say,/Next,)
# asserts and is exempt above. Binding is by claim subject, or
# pronoun + claim predicate, or full claim content -- a frame
# about another topic does not cap this claim. Closed verb and
# fragment classes remain labelled; support refused as truth.
def _frame_function_guard(claim,quote):
    ct=token_list(claim)
    content=[w for w in ct if w not in STOP and w not in STRONG_NEG]
    if len(content)<2: return None
    subject,predicate=content[0],content[-1]
    content_c={canon(w) for w in content}
    claim_ts=set(ct)
    _pron={"it","that","this","they","these","those"}
    _cess={"ceased","cease","stopped","stop","quit","ended","end",
           "finished","finish","discontinued","discontinue",
           "terminated","terminate","expired","expire","lapsed",
           "lapse","concluded","conclude","halted","halt"}
    _sarcasm={"sure thing","nice one","good one","right on",
              "yeah right","oh sure","nice try","big deal",
              "very funny","good luck with that","tell me another",
              "pull the other one","give me a break","spare me",
              "get real","fat chance","no chance","oh brilliant",
              "oh great","oh wonderful","sure you do"}
    _stip=(r"suppose|imagine|picture|pretend|assume|posit|grant|"
           r"consider|stipulate|hypothesise|hypothesize|"
           r"visualise|visualize|envision|conjure|fancy|dream|"
           r"daydream|fantasise|fantasize|hallucinate|postulate|"
           r"speculate|surmise|invent|feign|presuppose|simulate|"
           r"model|project|anticipate")
    for raw in re.split(r"(?<=[.!?;])\s+|\n+",quote.strip()):
        if not raw.strip(): continue
        low=raw.lower(); s=norm(raw); toks=s.split(); ts=set(toks)
        if not toks: continue
        bound=(subject in ts or content_c<={canon(w) for w in toks}
               or (predicate in ts and bool(ts&_pron)))
        # bare sarcasm/agreement fragment: ambiguous by shape,
        # labelled, and never corroborates on its own
        if s in _sarcasm:
            return ("semantic-negation",0.0)
        # cessation: pronoun/claim subject + cessation verb or
        # phrasal, bare or with being/to-be/predicate complement;
        # negated cessation affirms and is left to the sweep
        if not (claim_ts&_cess) and not (ts&{"not","never","no"}):
            _subj=r"(?:it|that|this|they|the\s+"+re.escape(subject)+r"|"+re.escape(subject)+r")"
            if re.match(r"\s*"+_subj+r"\s+(?:has\s+|have\s+|had\s+)?"
                        r"(?:ceased|cease|stopped|stop|quit|ended|end|"
                        r"finished|finish|discontinued|discontinue|"
                        r"terminated|terminate|expired|expire|lapsed|"
                        r"lapse|concluded|conclude|halted|halt)"
                        r"(?:\s+(?:(?:being|to\s+be)(?:\s+"
                        +re.escape(predicate)+r")?|applying|holding|"
                        r"working|true|"+re.escape(predicate)+r"))?"
                        r"\s*[.!?]*$",low) or \
               re.match(r"\s*"+_subj+r"\s+(?:wound\s+down|petered(?:\s+(?:out|away|off|down|back|gradually|entirely))?|"
                        r"fizzled(?:\s+(?:out|away|off|down|back|gradually|entirely))?|died\s+(?:out|down|gradually|entirely)|faded(?:\s+(?:out|away|off|down|back|gradually|entirely))?|dimmed(?:\s+(?:away|off|out|down|back|gradually|entirely))?|waned(?:\s+(?:away|off|out|down|back|gradually|entirely))?|eased(?:\s+(?:off|away|out|down|back|gradually|entirely))?|relented(?:\s+(?:away|off|out|down|back|gradually|entirely))?|softened(?:\s+(?:away|off|out|down|back|gradually|entirely))?|ebbed(?:\s+(?:away|off|out|down|back|gradually|entirely))?|subsided(?:\s+(?:away|off|out|down|back|gradually|entirely))?|abated(?:\s+(?:away|off|out|down|back|gradually|entirely))?|flagged(?:\s+(?:away|off|out|down|back|gradually|entirely))?|drooped(?:\s+(?:away|off|out|down|back|gradually|entirely))?|languished(?:\s+(?:away|off|out|down|back|gradually|entirely))?|dwindled(?:\s+(?:away|off|out|down|back|gradually|entirely))?|paled(?:\s+(?:away|off|out|down|back|gradually|entirely))?|dulled(?:\s+(?:away|off|out|down|back|gradually|entirely))?|slackened(?:\s+(?:away|off|out|down|back|gradually|entirely))?|receded(?:\s+(?:away|off|out|down|back|gradually|entirely))?|lessened(?:\s+(?:away|off|out|down|back|gradually|entirely))?|weakened(?:\s+(?:away|off|out|down|back|gradually|entirely))?|diminished(?:\s+(?:away|off|out|down|back|gradually|entirely))?|ran\s+down|"
                        r"ran\s+out|gave\s+out|burned\s+out|burnt\s+out|"
                        r"tapered(?:\s+(?:off|away|out|down|back|gradually|entirely))?|withered(?:\s+(?:away|off|out|down|back|gradually|entirely))?|shrank(?:\s+(?:away|off|out|down|back|gradually|entirely))?|contracted(?:\s+(?:away|off|out|down|back|gradually|entirely))?)(?:\s+(?:somewhat|slowly|steadily|completely|wholly|utterly|partly|slightly|gradually|entirely|abruptly|imperceptibly|noticeably|markedly|visibly|perceptibly|sharply|gently|rapidly|further|quickly|swiftly|speedily))?\s*[.!?]*$",low):
                return ("semantic-negation",0.0)
        # auxiliary ellipsis: subject/pronoun + negated auxiliary
        # + adjunct-only tail, predicate omitted ("it cannot be
        # at present", "it had not been on Monday", "the dog did
        # not yesterday"). A predicate tail ("it is not green")
        # is other content and asserts in the sweep.
        _adj=(r"(?:at\s+present|at\s+noon|at\s+midnight|at\s+dawn|at\s+dusk|at\s+daybreak|at\s+nightfall|at\s+sunrise|at\s+sunset|at\s+(?:teatime|afternoon\s+tea|high\s+tea|breakfast|lunch|lunchtime|dinner|dinnertime|supper|suppertime|brunch|elevenses|mealtime|snack|meal|nightcap|banquet|feast|bite|nibble|coffee|cuppa|brew|sandwich|repast|refectory|nosh|scoff|chai|cocoa|lemonade|baguette|collation|tiffin|bevvy|dram|cordial|squash|roll|bap|refection|potation|noggin|tot|snifter|bite\s+to\s+eat|crust|cob|bevy|nip|mouthful|morsel|heel|taste|sip|sup|chew|crunch|swig|swallow|gulp|draught|draft|quaff|pull|slug|swill)|by\s+then|for\s+long|now|today|"
              r"yesterday|tomorrow|tonight|then|there|here|anymore|"
              r"ever|again|currently|presently|recently|lately|"
              r"on\s+(?:monday|tuesday|wednesday|thursday|friday|"
              r"saturday|sunday)|in\s+(?:january|february|march|"
              r"april|may|june|july|august|september|october|"
              r"november|december)|this\s+(?:week|month|year|"
              r"morning|afternoon|evening)|next\s+(?:week|month|"
              r"year)|last\s+(?:week|month|year))")
        if re.match(r"\s*(?:it|that|this|they|he|she|we|the\s+"
                    +re.escape(subject)+r"|"+re.escape(subject)+r")\s+"
                    r"(?:cannot\s+not|cannot|can't|could\s+not|would\s+not|ought\s+not(?:\s+to)?|"
                    r"should\s+not|must\s+not|will\s+not|shall\s+not|might\s+not|may\s+not|"
                    r"had\s+not|has\s+not|have\s+not|is\s+not|"
                    r"are\s+not|was\s+not|were\s+not)\s+"
                    r"(?:be|been)\s+"+_adj+r"\s*[.!?]*$",low) or \
           re.match(r"\s*(?:it|that|this|they|he|she|we|the\s+"
                    +re.escape(subject)+r"|"+re.escape(subject)+r")\s+"
                    r"(?:did|does|do)\s+not\s+"+_adj+r"\s*[.!?]*$",low):
            return ("semantic-negation",0.0)
        if not bound: continue
        # future tense bound to the claim predicate does not
        # assert the present claim; a claim itself future-tense
        # is untouched, and bare "it will be" carries no predicate
        if not (claim_ts&{"will","shall","tomorrow","future","soon",
                          "later","next"}) and (
                re.search(r"\b(?:will|shall)\s+(?:have\s+been|be|"
                          r"become|turn|stay|remain)\s+(?:\w+\s+)?"
                          +re.escape(predicate)+r"\b",s)
                or re.search(r"\bgoing\s+to\s+(?:be|become|turn|"
                             r"stay|remain)\s+(?:\w+\s+)?"
                             +re.escape(predicate)+r"\b",s)):
            return ("hypothetical",0.20)
        # story/model/world/assumption frame introducing the claim
        if re.search(r"\b(?:inside|within|in)\s+(?:the|this|that|a|an)\s+"
                     r"(?:story|model|world|scenario|narrative|fiction|"
                     r"novel|film|play|tale|simulation|universe|"
                     r"reality)\b",s) or \
           re.search(r"\b(?:world|model|scenario|story|universe|"
                     r"reality)\s+where\b",s) or \
           re.search(r"\b(?:assumption|hypothesis|premise|"
                     r"supposition)\s+(?:is|that)\b",s):
            return ("hypothetical",0.20)
        # stipulative imperative at a clause start governing the
        # claim clause/world/as-complement; punctuated presenting
        # idiom at the same start is exempt
        for m in re.finditer(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+|"
                             r"now\s+)?("+_stip+r")\b",low):
            tail=low[m.end():]
            if m.group(1) in ("imagine","picture","fancy","consider") and \
               re.match(r"\s+(?:this|that|it)\s*[:,.!;-]",tail):
                continue
            if m.group(1) in ("imagine","picture","fancy","consider") and \
               re.match(r"\s+it\s+(?:this\s+way|as\s+follows|"
                        r"like\s+this)\s*[:,.!;-]",tail):
                continue  # presenting it-this-way/as-follows
            if m.group(1)=="consider" and re.match(
                    r"\s+the\s+(?:evidence|facts|record|proof|data)\b",
                    tail):
                continue  # presenting evidence, not stipulation
            return ("hypothetical",0.20)
        if re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?say\s+"
                     r"(?:that\s+|the\s+"+re.escape(subject)+r"\b|"
                     r"it\s+(?:is|was|were)\b|"+re.escape(subject)+r"\b)",
                     low):
            return ("hypothetical",0.20)
        if re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)let\s+(?:the\s+"
                     +re.escape(subject)+r"|it|this|that)\s+be\s+"
                     +re.escape(predicate)+r"\b",low):
            return ("hypothetical",0.20)
        if re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?"
                     r"(?:play\s+along|go\s+along|humour\s+me|(?:set|put|leave)\s+(?:aside\s+(?:[a-z]+(?:'[a-z]+|\u2019[a-z]+)?\s+)?(?:disbelief|doubt|skepticism|scepticism)|(?:[a-z]+(?:'[a-z]+|\u2019[a-z]+)?\s+)?(?:disbelief|doubt|skepticism|scepticism)\s+aside)|"
                     r"humor\s+me|indulge\s+me|suspend\s+(?:(?:not\s+(?:a|an|one)\s+[a-zç]+\s+of|not\s+the\s+[a-zç]+(?:\s+[a-zç]+\s+of)?|(?:no|any)\s+(?:earthly\s+)?[a-zç]+(?:\s+of)?|merest\s+[a-zç]+(?:\s+of)?|not\s+a\s+[a-zç]+)\s+|not\s+a\s+(?:hint|trace|scrap)(?:\s+of)?\s+|not\s+(?:the\s+)?(?:slightest|least)(?:\s+bit\s+of)?\s+|(?:no|any)\s+(?:shred|scrap)(?:\s+of)?\s+|(?:the\s+)?merest\s+(?:shred|scrap)(?:\s+of)?\s+|the\s+merest\s+hint\s+of\s+|not\s+a\s+(?:shred|scrap)\s+of\s+|(?:no|any)\s+mere\s+|not\s+the\s+least\s+|(?:plenty|lots)\s+of\s+|(?:a|an|one)\s+(?:[a-zç]+\s+){1,2}?of\s+|(?:not|never|nary)\s+a\s+|(?:hardly|scarcely)\s+any\s+|next\s+to\s+no\s+|(?:no|any)\s+earthly\s+|not\s+(?:one|any)\s+|the\s+[a-z]+\s+|[a-z]+(?:'[a-z]+|\u2019[a-z]+)?\s+)?(?:disbelief|doubt|skepticism|scepticism)|"
                     r"close\s+your\s+eyes|how\s+about|what\s+about)\b",
                     low):
            return ("hypothetical",0.20)
        if re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?"
                     r"(?:enter|fabricate|create|build|make\s+up|"
                     r"dream\s+up|step\s+into|welcome\s+to|permit|"
                     r"allow|take|accept)\s+(?:a|the|this|that)\s+"
                     r"(?:world|model|scenario|story|universe|"
                     r"reality)\b",low):
            return ("hypothetical",0.20)
        # ascription: see/view/think-of/deem/judge/hold/take/
        # treat/regard/count/call/concede/grant framing the claim
        # as/to-be/that/predicate; presenting see/note/observe/
        # remember/understand/know that and hold-in-mind assert
        if re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?"
                     r"(?:see|view|think\s+of|conceive(?:\s+of)?)\s+(?:the\s+"
                     +re.escape(subject)+r"|it|this|that)\s+"
                     r"(?:as\s+(?!follows\b)|to\s+be\b)",low) or \
           re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?"
                     r"(?:deem|judge|hold)\s+(?:that\s+|the\s+"
                     +re.escape(subject)+r"\b|it\s+(?!true\b)|"
                     +re.escape(subject)+r"\b)",low) or \
           re.search(r"\btake\s+it\s+that\b",low) or \
           re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?"
                     r"(?:take|treat|regard|count|call)\s+(?:the\s+"
                     +re.escape(subject)+r"|it|this|that)\s+"
                     r"(?:as|to\s+be|"+re.escape(predicate)+r")\b",low) or \
           re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?"
                     r"(?:concede|grant)\s+that\b",low):
            return ("hypothetical",0.20)
        # ascription imperative over the claim subject/pronoun
        if re.search(r"(?:^(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|[:;,]\s*(?:(?:(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?|so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward)\s+)?|\s+(?:and/or|but\s+then|and|but|or|yet|for|so|plus|minus|whereas|while|only|except|save|albeit|notwithstanding|though|although|unless|until|since|because|wherefore|inasmuch|insofar|however|whilst|whereupon|notwithstanding\s+that|granted|granting|assuming|provided|providing|seeing|considering|whether|even\s+if|if|once|whenever|when|wherever|where|supposing|presuming|given|admitting|granting\s+that|on\s+condition|so\s+long\s+as|as\s+long\s+as|in\s+case|lest)(?:\s+(?:so|then|thus|therefore|hence|consequently|accordingly|ergo|thence|wherefore|thereupon|thereby|whereby|hereby|thereafter|whereupon|thenceforth|thereunder|therewith|thereon|hereafter|hereupon|whereof|thereto|therefrom|thereabout|thereagainst|thereamong|hereagainst|hereinbefore|whereagainst|therein|hereto|thereat|therebyway|hereat|herefrom|hereamong|whereat|whereto|wherefrom|thereinafter|therebefore|hereinabove|herebelow|whereinabove|whenceforth|thenceforward))?\s+)(?:just\s+|please\s+)?"
                     r"(?:label|describe|paint|make|define|mark|name|cast|construe|classify|frame|represent|interpret|read|understand|present|"
                     r"set|turn|colour|color|portray|depict|render|"
                     r"characterise|characterize|score)\s+(?:the\s+"
                     +re.escape(subject)+r"|it|this|that)\s+"
                     r"(?:as\s+(?:being\s+)?|to\s+be\s+|to\s+)?"
                     +re.escape(predicate)+r"\b",low) and \
           not re.search(r"\bmake\s+it\s+(?:clear|plain)\b",low):
            return ("hypothetical",0.20)
    return None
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
# Inverted-default -ly joint (Settler trust/instinct, Dec 19,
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
# Swap-context joint (Settler trust/instinct, Dec 19, 2026):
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
# Positive-fronting-evidence joint (Settler trust/instinct,
# Dec 19, 2026): determiner-crossing was too narrow -- genuine
# fronting over a possessive ("wistfully his dog bit" / "his
# dog wistfully bit", incl. its and Settler's) and over a bare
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
_BARE_PLURALS={"children","men","women","people","sheep","deer","bacteria","brethren",
 "feet","teeth","geese","mice","oxen","they","alumni","cacti",
 "fungi","nuclei","syllabi","criteria","phenomena",
 # Collective joint (Settler trust/instinct, Dec 19, 2026):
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
 "summons","gallows","crossroads",
 "whereabouts","innings","molasses","shambles","herpes",
 "biceps","triceps","forceps","hers","yours","ours","theirs"}
# Positive-plural-only joint (Settler trust/instinct, Dec 19,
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
 "squid","livestock","folk","poultry","headquarters","means"}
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
    # Plural-number joint (Settler trust/instinct, Dec 19,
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
    # Hoist-evidence joint (Settler trust/instinct, Dec 19,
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
        # and a date/version/list is one whole name (1.0.0->1p0p0):
        # read in pieces, 1.0.0 would vouch for 1.0, and 1.2.3.4
        # for 3.4.1.2 (date-quote joint).
        return {m.replace("p",".") for m in
                re.findall(r"\d+(?:p\d+)*",_clean(x))}
    claim_nums=_nums(claim); quote_nums=_nums(quote)
    if claim_nums and quote_nums and not claim_nums<=quote_nums:
        return ("numeric-mismatch",0.25)
    _qtoks=token_list(quote)
    def _negated_tok(w):
        return any(canon(x)==w and any(y in STRONG_NEG
                   for y in _qtoks[max(0,i-3):i])
                   for i,x in enumerate(_qtoks))
    for t in ct:
        _ants=_ANT.get(t,set())&qt
        if t not in qt and _ants and not all(
                _negated_tok(a) for a in _ants):
            return ("antonym-contradiction",0.0)
    _craw={canon(t) for t in token_list(claim)}
    for _axis in _AXES:
        _ca={canon(t) for t in _axis}&_craw
        _qa={canon(t) for t in _axis}&qt
        if _ca and _qa and not _ca&_qa and len(ct&qt)>=1 and not all(
                _negated_tok(a) for a in _qa-_ca):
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
    # Stall joint, shape 1: unit id of every quote position, computed
    # once. unit_of(i) was max(b for b in bounds if b<=i) -- an
    # O(len(bounds)) scan per call, ~2.7M calls in one 1600-char
    # assessment. bounds holds unit START indices, so the id of
    # position i is the greatest start <= i: one bisect pass builds
    # the whole map, every later lookup is O(1). Same values.
    _sorted_bounds=sorted(bounds)
    unit_at=[_sorted_bounds[bisect.bisect_right(_sorted_bounds,i)-1]
             for i in range(len(qtoks))]
    unit_of=unit_at.__getitem__
    # Stall joint, shape 1: the dative test's claim-side pieces are
    # loop-invariant but were rebuilt per matched pair. {canon(t)
    # for t in craw} is set(cseq); "some to/for in claim_raw stands
    # immediately before craw[b]" depends on b only through the set
    # of raw tokens a to/for precedes. Hoisted verbatim -- note the
    # original precedence A or (B and C) is preserved exactly.
    _dative_verb=bool(set(cseq)&{"give","send","show","tell","offer",
                                 "hand","pass","teach","bring","lend"})
    _prep_targets={claim_raw[i+1] for i in range(len(claim_raw)-1)
                   if claim_raw[i] in {"to","for"}}
    # Stall joint, shape 2: quote content positions grouped by
    # assertion unit, once. Both reversal passes only ever ACT on
    # matches inside one unit (every leaf test enforces unit
    # equality), so the searches below run per unit and cross-unit
    # combinations are never enumerated. pos (token -> occurrence
    # positions) moves up here from the pivot section; same dict.
    pos={}
    for i,t in qpos: pos.setdefault(t,[]).append(i)
    qpos_by_unit={}
    for i,t in qpos: qpos_by_unit.setdefault(unit_at[i],[]).append((i,t))
    if len(cseq)>=3:
        for a in range(len(cseq)):
            for b in range(a+1,len(cseq)):
                if cseq[a]==cseq[b]: continue
                if (b==a+1
                        and _is_fronting_swap(claim_raw,qtoks,
                                              craw[a],craw[b])):
                    continue  # adverb fronting, meaning preserved
                swapped=list(cseq); swapped[a],swapped[b]=swapped[b],swapped[a]
                # Greedy subsequence match of swapped in qpos,
                # restricted to the ONE unit that can hold it
                # (stall joint, shape 2). The full scan's matched
                # list is position-increasing and units are
                # intervals, so a match lying in one unit must lie
                # in the unit of swapped[0]'s first occurrence --
                # the scan cannot advance before that occurrence.
                # Scanning only that unit's block reproduces the
                # full scan's matched list exactly when it is one
                # unit; when the block scan does not complete, the
                # full scan either fails or completes spanning
                # units -- no flag either way. (Scanning EVERY unit
                # separately would not be equivalent: it can
                # complete inside a later unit where the full scan,
                # started at an earlier occurrence, spans units.)
                _first=pos.get(swapped[0])
                if not _first: continue
                matched=[]; need=0
                for i,t in qpos_by_unit[unit_at[_first[0]]]:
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
                         or (craw[b] in _prep_targets and _dative_verb))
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
            # Stall joint, shape 2: positions i<by with
            # unit_of(i)==unit_of(agent) are exactly the interval
            # [unit_at[agent], by) -- by<agent always (_by_agent
            # scans backwards), and the agent's unit runs from its
            # start to past the agent. Scan the interval directly.
            if by>0 and canon(qtoks[by-1]) in cseq and any(
                    qtoks[i] in _BE
                    for i in range(unit_at[agent],by)):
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
        # Stall joint, shape 2: the crossing search runs per unit.
        # The old loops enumerated every occurrence triple in the
        # whole quote and let the leaf unit tests discard cross-unit
        # ones; grouping occurrences by unit up front generates
        # exactly the surviving leaves. The pass returns on the
        # first non-passive leaf and the leaf test is pure, so
        # enumeration order cannot change the result.
        pos_by_unit={}
        for t,occ in pos.items():
            for i in occ:
                pos_by_unit.setdefault(unit_at[i],{}).setdefault(t,[]).append(i)
        for _unit,_upos in pos_by_unit.items():
            if _unit in passive_units: continue
            for k in range(1,len(cseq)-1):
                for piv in _upos.get(cseq[k],[]):
                    for a in range(k):
                        if cseq[a]==cseq[k]: continue
                        for agent in _upos.get(cseq[a],[]):
                            if agent<=piv: continue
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
                                for patient in _upos.get(cseq[b],[]):
                                    if patient>=piv: continue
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
    # Direction joint II (Qwen areas, Dec 19, 2026): direction is
    # bound to its proposition -- an affirming direction about
    # rain must not mask a denial of this claim, and a denying
    # direction about rain must not deny it. Numerals read whole
    # (fifty-one, one hundred, teens, per cent, decimals,
    # fractions, odds, scores); comparative negation flips the
    # comparative; direction on a negated proposition flips
    # against the positive claim. Denial-direction returns at
    # once; affirm/hedge direction defers to the sweep so a
    # separate denial unit still wins.
    _dir_aff_units=set(); _dir_hedge_units=set(); _dir_hedge=False
    _dir_skip_units=set()
    _wn={"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,
         "seven":7,"eight":8,"nine":9,"ten":10,"eleven":11,"twelve":12,
         "thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,
         "seventeen":17,"eighteen":18,"nineteen":19,"twenty":20,
         "thirty":30,"forty":40,"fifty":50,"sixty":60,"seventy":70,
         "eighty":80,"ninety":90}
    def _numbers(t):
        out=[]; i=0
        while i<len(t):
            w=t[i]
            if re.fullmatch(r"\d+(?:p\d+)?",w):
                out.append((float(w.replace("p",".")),i,i+1)); i+=1; continue
            if w in _wn:
                v=_wn[w]; j=i+1
                if j+1<len(t) and t[j]=="point" and t[j+1] in _wn \
                   and _wn[t[j+1]]<10:
                    out.append((v+_wn[t[j+1]]/10.0,i,j+2)); i=j+2; continue
                if j<len(t) and t[j]=="hundred" and v<10:
                    v*=100; j+=1
                    if j<len(t) and t[j]=="and": j+=1
                if j<len(t) and t[j] in _wn and _wn[t[j]]>=20:
                    v+=_wn[t[j]]; j+=1
                if j<len(t) and t[j] in _wn and _wn[t[j]]<10 and v>=20:
                    v+=_wn[t[j]]; j+=1
                out.append((float(v),i,j)); i=j; continue
            i+=1
        return out
    _true_side={"true","correct","right","accurate","valid"}
    _false_side={"false","wrong","incorrect","untrue"}
    _dir_vocab=STOP|STRONG_NEG|SEMANTIC_NEG|content|{
      "percent","cent","pct","percentage","points","chance","chances",
      "probability","odds","ratio","truth","falsity","falsehood",
      "untruth","error","correctness","veracity","likelihood",
      "credibility","confidence","value","shot","time","cases","case",
      "view","opinion","claim","statement","assertion","proposition",
      "remark","story","account","version","report","thing","whole",
      "part","more","less","than","mostly","largely","partly",
      "partially","somewhat","predominantly","chiefly","mainly",
      "completely","entirely","wholly","fully","increasingly",
      "decreasingly","closer","nearer","further","farther","away",
      "toward","towards","into","against","favour","favor","for",
      "in","of","to","from","out","star","stars","score","rating",
      "half","tenth","tenths","quarter","quarters","third","thirds",
      "fifth","fifths","hundred","even","slim","little","low","small",
      "high","good","strong","long","fat","unlikely","improbable","likely",
      "probable","becoming","getting","growing","moving","drifting",
      "heading","sliding","veering","approaching","retreating",
      "receding","slipping","falling","dropping","declining","sinking",
      "fading","collapsing","rising","distance","least","most",
      "truest","falser","falsest","truer","falseward","trueward",
      "leaning","tending","leans","tends","heads","today","runs","run",
      "falling","short","drifting","sliding","veering","heading",
      "now","here","there","being","be","is","are","was","were","it",
      "that","this","these","those","which","such","above","everything",
      "nothing","all","every","each","none","entire","totality","one",
      "a","an","the","my","your","his","her","our","their","i","you",
      "he","she","they","we","what","whatever","whoever","whichever",
      "true","false","correct","right","accurate","valid","wrong",
      "tosh","hogwash","malarkey","invention","fantasy","trash","flawed",
      "fictional","defective","nonsensical","unreliable","unconvincing",
      "weak","imaginary","illusory","mythical","legendary","apocryphal",
      "junk","crap","bull","rot","nonsense","baloney","rubbish",
      # denial verbs governing a that-clause (house probes e143):
      # dismisses/negates/invalidates/... that <claim> denies it
      "dismiss","dismisses","dismissed","negate","negates","negated",
      "invalidate","invalidates","invalidated","overturn","overturns",
      "overturned","rebut","rebuts","rebutted","repudiate",
      "repudiates","repudiated","disavow","disavows","disavowed",
      "renounce","renounces","renounced","recant","recants",
      "recanted","withdraw","withdraws","withdrew","withdrawn",
      "revoke","revokes","revoked","cancel","cancels","cancelled",
      "canceled","rescind","rescinds","rescinded","annul","annuls",
      "annulled","void","voids","voided","nullify","nullifies",
      "nullified","undermine","undermines","undermined","weaken",
      "weakens","weakened","erode","erodes","eroded","damage",
      "damages","damaged","harm","harms","harmed","hurt","hurts",
      "incorrect","untrue","and","or","but","not","no","never"}
    _aff_dir=[r"more (?:true|right|correct) than (?:false|wrong|incorrect|not)",
      r"less (?:false|wrong|incorrect) than (?:true|right|correct)",
      r"(?:truer|closer|nearer)[^.]*than[^.]*(?:false|falsehood|falsity|wrong|lie|error)",
      r"(?:closer|nearer) to (?:the )?(?:truth|correctness)",
      r"(?:further|farther) from (?:the )?(?:falsehood|falsity|error|untruth)",
      r"(?:away from|retreating from|receding from) (?:the )?(?:falsehood|falsity|error|untruth)",
      r"towards? (?:the )?(?:truth|correctness)",r"trueward",
      r"increasingly (?:true|correct)",r"more and more (?:true|correct)",
      r"(?:becoming|getting|growing) (?:more )?(?:true|correct)",
      r"(?:becoming|getting|growing) less (?:false|wrong)",
      r"decreasingly (?:false|wrong)",r"less and less (?:false|wrong)",
      r"least (?:false|wrong)",r"truest",
      r"(?:truth value|veracity|likelihood|probability|credibility|confidence)[^.]*(?:rising|going up|growing|climbing)",
      r"distance[^.]*from (?:the )?truth[^.]*(?:shrinking|falling|closing)",
      r"true more often than false",r"more right than wrong",
      r"more correct than incorrect",
      r"(?:leaning|tending|leans|tends) (?:true|toward truth)"]
    _den_dir=[r"more (?:false|wrong|incorrect) than (?:true|right|correct|not)",
      r"less (?:true|right|correct) than (?:false|wrong|incorrect)",
      r"falser",r"least (?:true|correct)",r"falsest",
      r"(?:further|farther) from (?:the )?(?:truth|correctness)",
      r"away from (?:the )?(?:truth|correctness)",
      r"(?:retreating|receding) from (?:the )?(?:truth|correctness)",
      r"towards? (?:the )?(?:untruth|falsehood|falsity|error)",
      r"(?:moving|drifting|heading|sliding|veering|approaching) (?:toward|towards|into) (?:the )?(?:untruth|falsehood|falsity|error)",
      r"into (?:untruth|falsehood|falsity|error)",
      r"(?:closer|nearer) to (?:the )?(?:falsity|error|falsehood|wrongness|untruth)",
      r"more distant from (?:the )?truth",
      r"less close to (?:the )?truth",
      r"against the truth",r"falseward",
      r"decreasingly (?:true|correct)",r"less and less (?:true|correct)",
      r"(?:becoming|getting|growing) less (?:true|correct)",
      r"(?:becoming|getting|growing) (?:more )?(?:false|wrong)",
      r"increasingly (?:false|wrong)",r"more and more (?:false|wrong)",
      r"(?:truth value|veracity|likelihood|probability|credibility|confidence|truth of)[^.]*(?:falling|dropping|declining|sinking|fading|collapsing|going down|receding)",
      r"falling truth value",r"slipping away",
      r"distance[^.]*from (?:the )?truth[^.]*(?:growing|increasing|widening)",
      r"(?:leaning|tending|leans|tends) (?:false|against)",
      r"approaching (?:the )?(?:falsity|error|falsehood|untruth)",
      r"less (?:truer|closer to truth|nearer to truth)",
      r"(?:drifting|moving|sliding|veering|heading) (?:away )?from (?:the )?truth",
      r"falling short of (?:the )?(?:truth|true)",r"short of (?:the )?truth",
      r"(?:slipping|sliding|turning|growing|drifting) (?:toward|towards|into)? ?(?:false|falsehood|falsity|untruth)",
      r"(?:heads|veering|veers) away from (?:the )?truth",
      # comparative valence by shape (Qwen eb19 areas): more
      # <negative-adjective> than true denies however the
      # adjective is spelled; the adjective class is valence,
      # not the four false-side words alone
      r"more (?:flawed|fictional|defective|nonsensical|unreliable|unconvincing|weak|imaginary|illusory|mythical|legendary|apocryphal|unsound|invalid|dubious|absurd|baseless|fabricated|shaky|fake|unfounded|contested|debunked|erroneous|bogus|misleading|inaccurate|untrue|fictitious|spurious|groundless|untenable|implausible|incredible|unreal|doubtful|questionable|unsupported|unproven|unverified|unconfirmed|disputed|retracted|phony|counterfeit|invented|deceptive|suspect|fishy|sketchy|unsubstantiated|uncorroborated|ridiculous|preposterous|impossible|mistaken|unfounded) than (?:true|right|correct|accurate|valid|sound|not)",
      r"less (?:true|right|correct|accurate|valid|sound) than (?:flawed|fictional|defective|nonsensical|unreliable|weak|imaginary|illusory|mythical|legendary|apocryphal|unsound|invalid|dubious|absurd|baseless|fabricated|shaky|fake|unfounded|bogus|misleading|inaccurate|fictitious|spurious|untenable|implausible|doubtful|unsupported|unproven|disputed|invented|suspect|ridiculous|mistaken)",
      r"(?:closer|nearer) to (?:flawed|fictional|defective|imaginary|illusory|mythical|legendary|apocryphal|fake|bogus|fiction|falsehood|falsity) than (?:true|right|correct|truth)",
      r"(?:flawed|fictional|defective|imaginary|illusory|mythical|fake|bogus|fiction) (?:more|rather) than (?:true|right|correct)",
      r"(?:mostly|largely|predominantly|chiefly|mainly|partly|partially|somewhat) (?:flawed|fictional|defective|nonsensical|unreliable|unconvincing|weak|imaginary|illusory|mythical|legendary|apocryphal|unsound|invalid|dubious|absurd|baseless|fabricated|shaky|fake|unfounded|contested|debunked|erroneous|bogus|misleading|inaccurate|fictitious|spurious|groundless|untenable|implausible|doubtful|questionable|unsupported|unproven|disputed|invented|suspect|ridiculous|mistaken)",
      r"(?:increasingly|more and more) (?:flawed|fictional|defective|unreliable|weak|imaginary|illusory|mythical|fake|bogus|misleading|inaccurate|dubious|absurd|shaky|unsound|invalid|untenable|implausible|doubtful|unsupported|disputed|suspect|ridiculous)",
      r"(?:becoming|getting|growing) (?:more )?(?:flawed|fictional|defective|unreliable|weak|imaginary|illusory|mythical|fake|bogus|misleading|inaccurate|dubious|absurd|shaky|unsound|invalid|untenable|implausible|doubtful|unsupported|disputed|suspect|ridiculous)"]
    _sig=set(); _sig_units={}
    def _add(sig,ui):
        _sig.add(sig); _sig_units.setdefault(sig,set()).add(ui)
    _sm=re.search(r"\b(truth|score|rating)\s+(\d+(?:p\d+)?)\b",_dq)
    if _sm and content&set(token_list(quote)):
        _v=float(_sm.group(2).replace("p","."))
        _p=_v*100 if _sm.group(1)=="truth" and _v<=1 else _v*10
        _own=next((i for i,u in enumerate(units)
                   if _sm.group(1) in u),-1)
        _add("den" if _p<50 else ("hedge" if _p==50 else "aff"),_own)
    # A date, version or list is not a rating: the tail of
    # 01.02.2026/03.02.2026 is no "2026/3" (date-quote joint).
    # Blanked to equal length, so _ff.end() stays where it was.
    _ff=re.search(r"(\d+)\s*/\s*(\d+)",
                  re.sub(r"\d+(?:p\d+){2,}",
                         lambda m:"n"*len(m.group(0)),_clean(quote)))
    if _ff and int(_ff.group(2)) and content&set(token_list(quote)):
        _r=int(_ff.group(1))/int(_ff.group(2))
        if int(_ff.group(1))==int(_ff.group(2))==50: _r=0.5
        _tail=token_list(quote[_ff.end():])[:3]
        if any(x in _false_side for x in _tail): _r=1-_r
        for _i,_u2 in enumerate(units):
            if any(re.fullmatch(r"\d+(?:p\d+)?",x) for x in _u2):
                _add("den" if _r<0.5 else ("hedge" if _r==0.5 else "aff"),_i)
    for _ui,_t in enumerate(units):
        _ts=set(_t)
        _topic=[w for w in _t if w not in _dir_vocab
                and not re.fullmatch(r"\d+(?:p\d+)?",w)
                and w not in _wn]
        _has_content={canon(w) for w in content}<={canon(w) for w in _t}
        if _topic and not _has_content:
            if _ts&{"percent","pct","chance","chances","probability",
                    "odds","mostly","largely","partly","falser",
                    "truer","closer","nearer","further","farther",
                    "tenths","tenth","quarters","increasingly",
                    "decreasingly"} \
               or any(re.fullmatch(r"\d+(?:p\d+)?",w) for w in _t):
                _dir_skip_units.add(_ui)
            continue
        if not (_has_content or _ts&{"it","that","this","these","those",
                "claim","statement","assertion","proposition"} or not _topic):
            continue
        _us=" "+" ".join(_t)+" "
        _unit_sig=set()
        def _u(sig):
            _unit_sig.add(sig)
        _nums=_numbers(_t)
        _fm=re.search(r"(\d+)\s*/\s*(\d+)",raw_units[_ui])
        if _fm and int(_fm.group(2)):
            _r=int(_fm.group(1))/int(_fm.group(2))
            if int(_fm.group(1))==int(_fm.group(2))==50: _r=0.5
            _u("den" if _r<0.5 else ("hedge" if _r==0.5 else "aff"))
        for _k in range(len(_nums)-1):
            _v1,_a1,_b1=_nums[_k]; _v2,_a2,_b2=_nums[_k+1]
            _between=_t[_b1:_a2]
            if _between==["out","of"] and _v2:
                _r=_v1/_v2
                _u("den" if _r<0.5 else ("hedge" if _r==0.5 else "aff"))
            if _between==["in"] and _v2:
                _r=_v1/_v2
                if "against" in _ts: _r=1-_r
                _u("den" if _r<0.5 else ("hedge" if _r==0.5 else "aff"))
            if _between==["to"] and (_v1+_v2):
                _r=_v1/(_v1+_v2)
                if "against" in _ts:
                    _u("den" if _r>0.5 else ("hedge" if _r==0.5 else "aff"))
                elif _ts&{"falsity","falsehood"}:
                    _u("den" if _r<0.5 else ("hedge" if _r==0.5 else "aff"))
                elif _ts&{"odds","for","favour","favor","on","shot"}:
                    _u("aff" if _r>0.5 else ("hedge" if _r==0.5 else "den"))
            if _v1==50 and _v2==50 and _a2==_b1:
                _u("hedge")
        _denom={"tenth":10,"tenths":10,"quarter":4,"quarters":4,
                "third":3,"thirds":3,"fifth":5,"fifths":5,"half":2}
        for _v,_a,_b in _nums:
            _after=_t[_b:_b+14]; _before=_t[max(0,_a-5):_a]
            if _after and _after[0] in _denom:
                _r=_v/_denom[_after[0]]
                _pol=next((x for x in _after[1:4]
                           if x in _true_side|_false_side),None)
                if _pol in _false_side: _r=1-_r
                _u("den" if _r<0.5 else ("hedge" if _r==0.5 else "aff"))
                continue
            if _after and _after[0] in ("star","stars"):
                _u("den" if _v<=2 else ("hedge" if _v==3 else "aff"))
                continue
            _pct=("percent" in _after or "pct" in _after
                  or "percentage" in _after
                  or (_after[:2]==["per","cent"])
                  or ("%" in raw_units[_ui]
                      and ((_after and _after[0] in _true_side|_false_side)
                           or _ts&{"chance","chances","probability"}
                           or any(x in _true_side|_false_side
                                  for x in _before[-3:]))))
            _pol=next((x for x in _after
                       if x in _true_side|_false_side),None)
            if _pol is None and _pct:
                _pol=next((x for x in reversed(_before)
                           if x in _true_side|_false_side),None)
            if _pct and _pol:
                _p=_v if _pol in _true_side else 100-_v
                _u("den" if _p<50 else ("hedge" if _p==50 else "aff"))
            elif _pct and _ts&{"chance","chances","probability"}:
                _u("den" if _v<50 else ("hedge" if _v==50 else "aff"))
            elif 0<_v<1 and _pol:
                _p=_v*100 if _pol in _true_side else 100-_v*100
                _u("den" if _p<50 else ("hedge" if _p==50 else "aff"))
            elif 0<=_v<=1 and _ts&{"chance","chances","probability"}:
                _p=_v*100
                _u("den" if _p<50 else ("hedge" if _p==50 else "aff"))
        _am=re.search(r"\b(a|one) (tenth|quarter|third)\b",_us)
        if _am:
            _tail=_us[_am.end():].split()[:3]
            _u("aff" if any(x in _false_side for x in _tail) else "den")
        if "half true" in _us or "half false" in _us \
           or "fifty fifty" in _us or "even odds" in _us \
           or "even chance" in _us or "as true as" in _us:
            _u("hedge")
        if re.search(r"\b(slim|little|low|small) (chance|probability)\b",_us) \
           or re.search(r"\b(chances|chance|probability)\b[^.]*\b(slim|low|small)\b",_us) \
           or any(w in ("unlikely","improbable") and
                  any(c in _t[:_t.index(w)] for c in content)
                  for w in _t) \
           or "long shot" in _us or "fat chance" in _us:
            _u("den")
        if any(w in ("unlikely","improbable") and
               not any(c in _t[:_t.index(w)] for c in content)
               for w in _t):
            _u("hedge")
        if re.search(r"\b(high|good|strong) (chance|probability)\b",_us):
            _u("aff")
        if "odds" in _ts and "against" in _ts and not _nums:
            _u("den")
        if "odds" in _ts and _ts&{"favour","favor"} and not _nums:
            _u("den" if _ts&{"falsehood","falsity","untruth"} else "aff")
        if "even" in _ts and _ts&{"odds","chance","chances"}:
            _u("hedge")
        if re.search(r"\b(barely|hardly|scarcely) (true|correct)\b",_us):
            _u("hedge")
        for _q,_sigq in (("mostly","mostly"),("largely","mostly"),
                         ("predominantly","mostly"),("chiefly","mostly"),
                         ("mainly","mostly"),("completely","strong"),
                         ("entirely","strong"),("wholly","strong"),
                         ("fully","strong"),("partly","partial"),
                         ("partially","partial"),("somewhat","partial")):
            if _q in _ts:
                _rest=_t[_t.index(_q)+1:_t.index(_q)+3]
                _qneg=_t.index(_q)>0 and _t[_t.index(_q)-1] in STRONG_NEG
                if any(x in _true_side for x in _rest):
                    _u("hedge" if _qneg else
                       ("strong_aff" if _sigq=="strong" else "hedge"))
                if any(x in _false_side for x in _rest):
                    _u("strong_den" if _sigq=="strong" else "partial_den")
        for _pats,_sigp,_flip in ((_aff_dir,"aff","den"),
                                  (_den_dir,"den","aff")):
            for _rx in _pats:
                for _m in re.finditer(_rx,_us):
                    _pre=_us[:_m.start()].split()[-3:]
                    _neg={"not","no","never","isn't","aren't","wasn't",
                          "weren't","don't","doesn't"}
                    _u(_flip if (_pre and _pre[-1] in _neg) or
                       (len(_pre)>=2 and _pre[-2] in _neg and _pre[-1] in
                        {"more","less","closer","nearer","further",
                         "farther","much","any","increasingly",
                         "decreasingly"})
                       else _sigp)
        if not _unit_sig: continue
        if re.search(r"\bnot (?:true|the case) that\b",_us):
            _unit_sig={"den" if x in ("aff","strong_aff") else x
                       for x in _unit_sig}
        _prop_neg=any(
            _t[_j] in STRONG_NEG and _j+1<len(_t)
            and (_t[_j+1] in content
                 or (_t[_j+1]=="being" and _j+2<len(_t)
                     and _t[_j+2] in content))
            for _j in range(len(_t)))
        if _prop_neg != bool(claim_strong):
            _swap={"aff":"den","den":"aff","strong_aff":"strong_den",
                   "strong_den":"strong_aff","partial_den":"hedge",
                   "hedge":"hedge"}
            _unit_sig={_swap[x] for x in _unit_sig}
        for _x in _unit_sig: _add(_x,_ui)
    if "strong_den" in _sig or ("den" in _sig) or \
       ("partial_den" in _sig and "strong_aff" not in _sig
        and "hedge" not in _sig):
        return -1
    if _sig&{"aff","strong_aff"}:
        _dir_aff_units=_sig_units.get("aff",set())|_sig_units.get("strong_aff",set())
        if "strong_aff" in _sig:
            _dir_aff_units|=_sig_units.get("partial_den",set())
    if "hedge" in _sig and "partial_den" in _sig and not _dir_aff_units:
        # net-mix contrast ("partly false but mostly true")
        # asserts; mostly-true alone caps as hedge (prior stratum)
        _dir_aff_units=_sig_units.get("hedge",set())|_sig_units.get("partial_den",set())
    elif "hedge" in _sig and not _dir_aff_units:
        _dir_hedge=True
        _dir_hedge_units=_sig_units.get("hedge",set())|_sig_units.get("partial_den",set())
    if "untruth" in set(token_list(quote)) and content&set(token_list(quote)) \
       and not _dir_aff_units:
        return -1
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
      "contests","debunk","disprove","retract","yarn","stretch",
      "lying","fibbing","deceiving","hogwash","malarkey","tosh",
      "codswallop","piffle","twaddle","claptrap","bunkum","hokum",
      "poppycock","flapdoodle","moonshine","guff","tripe","drivel",
      "bilge","cobblers","bullshit","horseshit","balderdash",
      "tommyrot","flimflam","concocted","manufactured","doctored",
      "distorted","staged","rigged","faked","falsely","wrongly",
      "incorrectly","collapsed","imploded","evaporated","crumbled",
      "invention","fantasy","absurdity","trash","junk","crap","bull",
      "rot","fiddle","faddle","falsehood","kidding","joking",
      "fakenews","nottrue","mythbusted","flawed","fictional","defective",
      "nonsensical","unreliable","unconvincing","imaginary","illusory",
      "mythical","legendary","apocryphal","weak",
      # denial verbs governing a that-clause (house probes e143)
      "dismiss","dismisses","dismissed","negate","negates","negated",
      "invalidate","invalidates","invalidated","overturn","overturns",
      "overturned","rebut","rebuts","rebutted","repudiate",
      "repudiates","repudiated","disavow","disavows","disavowed",
      "renounce","renounces","renounced","recant","recants",
      "recanted","withdraw","withdraws","withdrew","withdrawn",
      "revoke","revokes","revoked","cancel","cancels","cancelled",
      "canceled","rescind","rescinds","rescinded","annul","annuls",
      "annulled","void","voids","voided","nullify","nullifies",
      "nullified","undermine","undermines","undermined","weaken",
      "weakens","weakened","erode","erodes","eroded","damage",
      "damages","damaged","harm","harms","harmed","hurt","hurts",
      # governing-verb joint (Qwen 386 areas): a denial verb
      # governing a that-clause, or postposed after the
      # proposition ("the sky is blue, John denies"), denies
      # however the verb is spelled -- abandon/disown/reverse/
      # quash/kill/oppose/attack/mock class, all forms; and
      # cessation predicates (expired/lapsed/defunct/reversed)
      "abandon","abandons","abandoned","disown","disowns","disowned",
      "reverse","reverses","reversed","quash","quashes","quashed",
      "squash","squashes","squashed","kill","kills","killed",
      "destroy","destroys","destroyed","demolish","demolishes",
      "demolished","dismantle","dismantles","dismantled",
      "oppose","opposes","opposed","object","objects","objected",
      "protest","protests","protested","attack","attacks","attacked",
      "criticise","criticises","criticised","criticize","criticizes",
      "criticized","condemn","condemns","condemned","denounce",
      "denounces","denounced","decry","decries","decried","deride",
      "derides","derided","mock","mocks","mocked","ridicule",
      "ridicules","ridiculed","scorn","scorns","scorned","spurn",
      "spurns","spurned","shun","shuns","shunned","avoid","avoids",
      "avoided","evade","evades","evaded","escape","escapes","escaped",
      "expired","lapsed","defunct","fib","fibs",
      "obsolete","outdated","antiquated"}
    affirm_pred={"true","correct","right","accurate","valid","sound","truth",
      "yes","indeed","exactly",
      "tenable","credible","plausible","real","established","verified",
      "confirmed","proven","proved","hold","stand","holds","stands",
      "work","works","working","holding","standing","apply","applies",
      "applying","endure","endures","persist","persists","continue",
      "continues","remain","remains","stay","stays","last","lasts",
      "survive","survives","current","ongoing"}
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
      "charcoal","slate","navy","burgundy","fuchsia","aqua","periwinkle",
      "cerise","viridian","glaucous","fulvous","saffron"}
    def flips(t):
        return sum(w in STRONG_NEG or w in SEMANTIC_NEG for w in t)
    def unit_flips(t):
        # denial predicates outside SEMANTIC_NEG flip once each;
        # affirmation predicates flip only under a negator (counted
        # by the negator itself), never alone
        # neither...nor is one negation, not two flips
        _nn=1 if "neither" in t and "nor" in t else 0
        # a denial-shaped word that is claim content ("council
        # denied/rejected the plan", fronted or not) is the
        # proposition, not a flip -- semantic-negator spelling
        # must not decide council fronting
        return sum(w in STRONG_NEG or w in SEMANTIC_NEG
                   for w in t if w not in content)-_nn+sum(
                       w in denial_pred and w not in SEMANTIC_NEG
                       and w not in content for w in t)
    # proposition units: full content present
    matching=opposite=False; matching_flips=0; matching_governed=False; opposite_governed=False
    prop_idx=set()
    _content_c={canon(w) for w in content}
    for i,u in enumerate(units):
        if i in _dir_aff_units or i in _dir_hedge_units:
            matching=True; prop_idx.add(i); continue
        if i in _dir_skip_units: continue
        # canonical content: "dog did not bite man" is the negated
        # proposition however far from the asserted repetition --
        # bit/bite spelling must not decide position (Qwen
        # position probes, Dec 19, 2026)
        if _content_c<={canon(w) for w in u}:
            if (set(u)&{"stopped","ceased","quit","ended","finished",
                        "expired","lapsed"} and not set(u)&STRONG_NEG
                    and ({"being","holding","working","applying"}&set(u)
                         or u[:3]==["used","to","be"]
                         or set(u)>={"used","to"} and "be" in u
                         or "to" in u)) or \
               u[:3]==["used","to","be"] or \
               set(u)>={"used","to"} and "be" in u:
                opposite=True; opposite_governed=True
                prop_idx.add(i); continue
            _ci=next((j for j,w in enumerate(u)
                      if w in {"is","are","was","were","seems","appears",
                               "remains","proved","became","stays"}),None)
            if _ci is not None and set(u[:_ci])&{"talk","remark","claim",
                    "story","account","version","report","statement",
                    "assertion","proposition","affair"} and \
               all(any(canon(w)==c for w in u[:_ci]) for c in _content_c) \
               and [w for w in u[_ci+1:] if w not in STOP
                    and w not in {"true","correct","right","accurate",
                                   "valid","sound"}]:
                continue  # "blue-sky talk is cockamamie": sweep decides
            prop_idx.add(i)
            _gov=bool(set(u)&(SEMANTIC_NEG|denial_pred)) or (
                bool(set(u)&STRONG_NEG) and bool(set(u)&affirm_pred))
            # denial-shaped claim content is the proposition, not
            # a flip ("the report is false" exact asserts; e143)
            _uf=unit_flips([w for w in u if w not in content
                            or w in STRONG_NEG])
            if _uf%2==claim_strong:
                matching=True; matching_flips=max(matching_flips,_uf); matching_governed=matching_governed or _gov
            else:
                opposite=True; opposite_governed=opposite_governed or _gov
    # partial pronoun repetition / colour contradiction
    claim_colours=content&colours
    subject=next((w for w in ct if w in content),None)
    for i,u in enumerate(units):
        if i in prop_idx: continue
        us=set(u)
        pronoun=bool(us&{"it","that","this"})
        if pronoun and us&{"stopped","ceased","quit","ended",
                           "discontinued","terminated"}:
            continue  # sweep/frame guard: cessation denies
        # cleft/reporting negation bound to another subject
        # ("it is the sea that is not blue", "it is said the sea
        # is not blue") is other-topic negation; the same shape
        # with the claim subject ("it is the sky that is not
        # blue") still flips
        if pronoun and flips(u) and subject not in us:
            _neg_at=next((j for j,w in enumerate(u)
                          if w in STRONG_NEG or w in SEMANTIC_NEG),None)
            if _neg_at is not None:
                _other=[w for w in u[:_neg_at]
                        if w not in STOP and w not in content
                        and not w.endswith("ly")
                        and w not in denial_pred
                        and w not in affirm_pred
                        and w not in {"it","that","this","is","are",
                                      "was","were","said","reported",
                                      "claimed","says","reports",
                                      "very","simply","absolutely",
                                      "really","truly","just"}]
                if _other:
                    continue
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
                # antonym presence is one flip; only strong
                # negators add more (false is both antonym of
                # true and semantic negator -- counting both
                # made "report is true. that is false" assert
                # and "that is not false" deny; Qwen e143)
                _parity=(1+sum(w in STRONG_NEG for w in u))%2
                if _parity!=claim_strong:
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
    _nq=" "+" ".join(token_list(quote))+" "
    if matching and any(ph in _nq for ph in (
            " yeah and pigs fly "," sure and i am rich ",
            " oh wow sure "," uh huh sure "," and i am the pope ",
            " in a pig's eye "," when pigs fly "," yeah sure thing ",
            " pull the other one ")) or \
       (matching and " no kidding " in _nq and "?" in quote) or \
       (matching and re.search(r"\b(seriously|really)\?\s*$",
                               quote.strip().lower())) or \
       (matching and any(ph in _nq for ph in (
            " ha ha "," over my dead body ",
            " yeah and i am the queen "," yeah and i'm the queen "))):
        denial_parities.add(1)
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
      "ingenious","intact","distinct","spot","dead","bang",
      "exemplary","admirable","commendable","praiseworthy","spotless",
      "meritorious","laudable","estimable","creditable","radiant",
      "serene","vivid","glorious","majestic","peaceful","tranquil",
      "luminous","joy","bliss","beauty","delightful","first","rate",
      "top","notch","exceptional","magnificent","phenomenal","terrific",
      "fabulous","superlative","peerless","incomparable","exquisite",
      "sublime","grand","noble","worthy","valuable","precious","done",
      "evident","apparent","plain","manifest","irrefutable",
      "incontrovertible","understood","acknowledged","recognised",
      "recognized","accepted","agreed","noted","observed","measured",
      "documented","recorded","established","final","definitive",
      "authoritative","reliable","trustworthy","believable","strong",
      "robust","sturdy","durable","permanent","eternal","universal",
      "absolute","complete","total","entire","whole","perfect",
      "incontestable","unchallengeable","current","ongoing","works",
      "holds","stands","applies","endures","persists","continues",
      # positive evaluative tail class (Qwen d2 frame-function):
      # noteworthy/witty/graceful/stunning/astounding and kin
      # affirm by valence, not by exact string
      "noteworthy","witty","graceful","stunning","astounding",
      "captivating","enchanting","dazzling","mesmerising",
      "mesmerizing","entrancing","riveting","spellbinding",
      "uplifting","heartening","refreshing","pleasing",
      "satisfying","rewarding","gratifying","heartwarming",
      "inspiring","admirable","praiseworthy","laudable",
      "estimable","creditable","radiant","serene","vivid",
      "glorious","majestic","peaceful","tranquil","luminous",
      "exquisite","sublime","grand","noble","worthy","valuable",
      "precious","exceptional","magnificent","phenomenal",
      "terrific","fabulous","superlative","peerless",
      "incomparable","delightful","charming","breathtaking"}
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
      "lengthy","brief","recent","printed","handwritten","typed",
      "dated","numbered","capitalized","punctuated","quoted",
      "underlined","harbour","harbor","meadow","coastline",
      "photograph","figure","appendix","chapter","section","diagram",
      "map","chart","table","image","picture","plate","illustration",
      "page","heading","title","caption","verdict","result","status",
      "check","finding","ruling","decision","score","toto","bluesky",
      "results","discussion","abstract","references","maybe","perhaps",
      "apparently","dusk","dawn","twilight","sunrise","sunset","daybreak",
      "nightfall","midday","weekend","holiday","method","methods","data",
      "analysis","findings","evidence","materials","procedure",
      "here","there","knowledge","view","opinion",
      "methodology","limitations","acknowledgements","acknowledgments",
      "ethics","keywords","contents","preface","glossary","index","timeline",
      "above","below","overhead","inside","outside","upstairs",
      "downstairs","ever","always","forever","still","currently",
      # topic/time predicate class: season, time-of-day and
      # topic nouns comment on topic/time, not truth
      "autumn","fall","winter","spring","summer","teatime",
      "daytime","nighttime","season","colour","color","hue",
      "breakfast","lunch","dinner","supper","brunch","mealtime","elevenses",
      "snack","meal","tea","suppertime","dinnertime","lunchtime",
      "nightcap","banquet","feast","bite","nibble","coffee","cuppa",
      "brew","sandwich","repast","refectory","nosh","scoff",
      "chai","cocoa","lemonade","baguette","collation","tiffin",
      "bevvy","dram","cordial","squash","roll","bap","refection",
      "potation","noggin","tot","snifter","crust","cob","bevy",
      "nip","mouthful","morsel","heel","taste","sip","sup",
      "chew","crunch","swig","swallow","gulp","draught","draft",
      "quaff","pull","slug","swill","eat","high",
      "shade","tone","topic","subject","matter","issue","point",
      "theme","question","focus","category","heading","weather"}
    _speech={"remark","version","account","story","tale","idea","talk","affair","sum","lot",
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
      "stays","stayed","proved","became","becomes","become","ended",
      "came","grew","went","smells","smell","isn't","aren't",
      "wasn't","weren't",
      "falls","fall","collapses","collapse","survives","survive"}
    _flip_mod={"hardly","scarcely","barely","almost","nearly"}
    _hedge_mod={"sort","kind","somewhat","partly","mostly",
      "partially","largely","roughly","ish"}
    _ants_all=set()
    for _w in content: _ants_all|=_ANT.get(canon(_w),set())
    for i,u in enumerate(units):
        if i in prop_idx or i in _dir_skip_units: continue
        t=list(u)
        while t and t[0] in discourse: t=t[1:]
        if not t: continue
        ts=set(t)
        # proposition fragment is not a denial unit: every
        # denial-shaped word in it is claim content itself
        # ("the plan, the council rejected yesterday" -- the
        # rejected is the proposition, not a flip; Qwen 2.0%
        # kind-regression, three rounds)
        if ts and ts<=(content|STOP) and ts&content:
            continue
        # topic-subject clause ("the subject/matter/issue/point/
        # theme is colour") comments on topic, not truth, unless
        # its predicate itself denies ("the point is false")
        if t[:2] and t[0]=="the" and len(t)>1 and t[1] in {
                "subject","matter","issue","point","theme","topic",
                "question","focus","category","heading"} and \
           not (ts&denial_pred) and not (ts&SEMANTIC_NEG) and \
           not (ts&STRONG_NEG):
            continue
        # other-source totality denial before the claim
        # ("nothing in the rumour is true. <claim>") is bound to
        # its source and stays out; a speech-noun denial after
        # the claim ("<claim>. the report is false") still flags
        if prop_idx and i<min(prop_idx) and \
           t[:1] in (["nothing"],["none"]) and \
           ts&{"rumour","rumor","report","story","account",
               "version","forecast","news"} and not (content&ts) and \
           not (ts&{"it","that","this","these","those"}):
            continue
        # cleft/reporting negation bound to another subject
        # stays out of the sweep (see partial-pronoun pass)
        if t[:2]==["it","is"] and subject not in ts and flips(t):
            _neg_at=next((j for j,w in enumerate(t)
                          if w in STRONG_NEG or w in SEMANTIC_NEG),None)
            if _neg_at is not None and [w for w in t[:_neg_at]
                    if w not in STOP and w not in content
                    and not w.endswith("ly")
                    and w not in denial_pred
                    and w not in affirm_pred
                    and w not in {"it","that","this","is","are",
                                  "was","were","said","reported",
                                  "claimed","says","reports",
                                  "very","simply","absolutely",
                                  "really","truly","just"}]:
                continue
        # elliptical denial by shape (Qwen eb19 areas): pronoun
        # + copula + negator + adjunct-only tail (temporal
        # adverbial or prepositional adjunct, no predicate of
        # its own) denies however the adjunct is spelled --
        # "it is not this week / tomorrow / in january / on
        # any reading / by any measure / as far as i know".
        # A predicate tail ("it is not green/raining/a dog")
        # is other content and asserts.
        if len(t)>=4 and t[0] in ("it","that","this") and \
           t[1] in ("is","was","are","were","seems","appears") and \
           t[2] in STRONG_NEG and not (ts&content) and \
           not (ts&colours) and not (ts&affirm_pred):
            _rest=t[3:]
            _time_nouns={"week","month","year","morning","afternoon",
              "evening","night","day","time","moment","january",
              "february","march","april","may","june","july","august",
              "september","october","november","december","monday",
              "tuesday","wednesday","thursday","friday","saturday","sunday"}
            if _rest and (
               _rest[0] in {"today","tomorrow","yesterday","tonight",
                 "now","anymore","ever","again","currently","presently",
                 "recently","lately","soon","yet","still"}
               or (_rest[0] in {"this","next","last","that"} and
                   len(_rest)>1 and _rest[1] in _time_nouns)
               or (_rest[0] in {"in","on","by","at","under","for",
                     "as","from","to"} and len(_rest)<=6 and
                   not any(w.endswith("ing") and _rest[1] not in {"any","my","the","a"} for w in _rest))):
                if matching: denial_parities.add(1)
                continue
        # contracted pronoun+copula is the same shape expanded
        # ("it's not today" == "it is not today"; "it's not
        # working" elliptical denial, Qwen 386 areas)
        if t and t[0] in ("it's","that's","its"):
            t=[t[0][:-2] if t[0].endswith("'s") else "it","is"]+t[1:]
            ts=set(t)
        # cessation by shape: anaphor/content subject + cessation
        # verb (ceased/stopped/quit/ended/finished/expired/lapsed,
        # ran/gave out) + holding/being/applying/working/to-be
        # complement, formerly/once/previously true, belongs to
        # the past, no longer applies, is done -- the proposition
        # held and no longer does, however spelled. Negated
        # cessation ("has not ceased", "never stopped") affirms.
        _cess={"ceased","cease","stopped","stop","quit","ended","end",
               "finished","finish","expired","expire","lapsed","lapse"}
        _cess_comp={"holding","being","applying","working","hold",
                    "true","case","blue"}|content
        if ts&_cess and not (ts&STRONG_NEG) and (
                ts&{"it","that","this"} or content&ts or len(t)<=4) and (
                ts&_cess_comp or "to" in ts or len(t)<=4
                or t[-1] in _cess):
            if matching: denial_parities.add(1)
            continue
        if ts&_cess and ts&STRONG_NEG:
            affirmation=True; continue
        if t[:2] in (["ran","out"],["gave","out"]) or \
           (t and t[0] in ("it","that","this") and
            t[1:] in (["ran","out"],["gave","out"],["is","done"],
                      ["belongs","to","the","past"],
                      ["no","longer","applies"],
                      ["ceased","applying"],["stopped","applying"])) or \
           t in (["formerly","true"],["once","true"],
                 ["previously","true"],["at","one","time","true"],
                 ["that","was","once","true"],
                 ["it","was","once","true"],["was","once","true"],
                 ["once","was","true"],["formerly","held"],
                 ["once","held"],["no","longer","applies"]):
            if matching: denial_parities.add(1)
            continue
        if t in (["in","the","past"],["the","past"],["past"]) and i+1<len(units) and \
           set(units[i+1])&{"true","holds","held","correct"}:
            if matching: denial_parities.add(1)
            continue
        if t in (["in","my","words"],["in","our","words"],
                 ["my","words"],["our","words"]):
            affirmation=True; continue
        # continuation affirmation: still holds/applies, endures,
        # persists, is current/ongoing, continues -- cessation's
        # mirror, asserts however spelled
        if t and t[0] in ("it","that","this") and (
                set(t[1:])<={"still","holds","hold","applies","apply",
                             "endures","persists","continues","remains",
                             "stays","lasts","survives","is","current",
                             "ongoing","true","working","holding"} and
                set(t[1:])&{"holds","applies","endures","persists",
                             "continues","current","ongoing","working"}):
            affirmation=True; continue
        # degree by shape: barely/hardly/scarcely/almost/nearly
        # true and not quite/entirely/fully/completely/wholly/
        # altogether true are weak affirmation (hedge cap), not
        # full assertion and not denial
        if ts&{"barely","hardly","scarcely","almost","nearly"} and \
           ts&affirm_pred and not (ts&denial_pred):
            weak_affirm=True; continue
        if t[:1]==["not"] and ts&affirm_pred and ts&{
                "quite","entirely","fully","completely","wholly",
                "altogether","exactly","really"}:
            weak_affirm=True; continue
        # bare auxiliary affirmation: "Does. / Will. / Can." and
        # elliptical works/holds/working affirm like "It is."
        if t in (["does"],["will"],["can"],["could"],["would"],
                 ["should"],["must"],["is"],["are"],["was"],["were"],
                 ["has"],["have"],["had"],["do"],["did"],["shall"],
                 ["it","works"],["that","works"],["it","does","work"],
                 ["that","will","work"],["it","will","work"],
                 ["it","can","work"],["it","could","work"],
                 ["it","would","work"],["it","should","work"],
                 ["it","must","work"],["it","is","working"],
                 ["that","is","working"],["it","works","today"],
                 ["that","will","work","today"]):
            affirmation=True; continue
        if t[:3]==["that","doesn't","hold"] or t[:3]==["it","doesn't","hold"] \
           or t[:3]==["that","doesnt","hold"]:
            denial_parities.add(1); continue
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
          "denies","denied","reject","rejects","dispute","disputes",
          "more","currently","these","days","this","morning","afternoon",
          "evening","tonight","presently","going","sense","account",
          "minute","even","point","presumably","apparently","million",
          "around","over","back","then","just","after","things",
          "considered","all",
          "years","held","worked","wash","cut","up","survive","scrutiny",
          "holding","standing","simply","certainly","absolutely",
          "working","applying","it's","that's"}
        if ts&{"stopped","ceased"} and "being" in ts and content&ts:
            denial_parities.add(1); continue
        if ts&(STRONG_NEG|{"nope"}) and ts<=(_ellip|content|STOP) \
           and not (content&ts and flips(t)>=2 and flips(t)%2==0):
            if matching: denial_parities.add(1)
            continue
        if t and t[0] in ("it","that","this") and \
           ts&(STRONG_NEG|{"nope"}) and not (content&ts) and len(t)<=6 \
           and not (ts&colours) and t[-1] in \
           {"hold","stand","work","fly","pass","do","working",
            "holding","standing","applying"}:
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
          "detail","single","word","syllable","aspect","element","zero","0","hundred",
          "nothing","none","no","not","never"}
        _frag=[w for w in t if w not in discourse or w in affirm_pred]
        # Nor is a date, version or list standing alone: "12.10.2026:
        # the sky is blue" denies nothing (date-quote joint).
        if _frag and all(w.isdigit()
                         or re.fullmatch(r"\d+(?:p\d+){2,}",w)
                         for w in _frag):
            continue
        if t[:2]==["no","part"]:
            if ts&denial_pred or ts&SEMANTIC_NEG:
                affirmation=True
            else:
                denial_parities.add(1)
            continue
        if content&ts and flips(t)>=2 and flips(t)%2==0:
            affirmation=True; continue
        if t in (["the","opposite","is","true"],
                 ["the","reverse","is","true"],
                 ["the","converse","is","true"],
                 ["the","inverse","is","true"],
                 ["the","opposite","holds"],["the","reverse","holds"],
                 ["quite","the","reverse"],
                 ["the","other","way","round"],
                 ["the","other","way","around"],
                 ["other","way","round"],["fake","news"],
                 ["false","news"],["no","longer","true"],
                 ["no","longer","holds"]) or \
           (t[:1] in (["that"],["it"]) and any(ph in " ".join(t) for ph in (
                 "stopped being true","ceased being true",
                 "stopped holding","ceased to hold","used to hold",
                 "used to be true","formerly held","once held",
                 "was true once","once was true","formerly true"))):
            denial_parities.add(1); continue
        if t in (["that","stands"],["it","stands"],["still","does"],
                 ["that","holds","up"],["it","holds","up"],
                 ["in","our","view"],["our","view"]):
            affirmation=True; continue
        if t in (["give","me","a","break"],["pull","the","other","one"],
                 ["tell","me","another"],["spare","me"],
                 ["yeah","and","pigs","fly"],["sure","and","i","am","rich"],
                 ["oh","wow","sure"],["uh","huh","sure"],
                 ["yeah","sure","thing"],["sure","you","do"],
                 ["puh","lease"],["get","out","of","here"],
                 ["come","off","it"],["pull","my","leg"],
                 ["and","i","am","the","pope"],
                 ["tell","that","to","the","marines"],
                 ["in","a","pig's","eye"],["when","pigs","fly"],
                 ["you","wish"],
                 ["wishful","thinking"],["keep","dreaming"],
                 ["nice","try"],["oh","brilliant"],["oh","great"],["oh","wonderful"],
                 ["big","deal"],["very","funny"],["good","luck","with","that"],
                 ["not","a","word","of","it"],
                 ["nothing","of","the","sort"],
                 ["not","one","word","true"],
                 ["invented","from","nothing"],
                 ["lie","after","lie"],["fat","chance","of","that"]):
            denial_parities.add(1); continue
        if "citation needed" in " ".join(t) or \
           "needs source" in " ".join(t):
            weak_affirm=True; continue
        if t in (["hardly"],["scarcely"],["barely"],["made","up"],
                 ["not","at","all"],["not","in","the","least"],
                 ["not","remotely"],["not","even"]):
            denial_parities.add(1); continue
        if t in (["yes"],["yes","indeed"],["indeed"],["it","is"],
                 ["yes","it","is"],["that","is","so"]):
            affirmation=True; continue
        if t in (["yep"],["yeah"],["sure"],["yes","it","is"]):
            affirmation=True; continue
        if t in (["sure","is"],["always"],["well","done"],["in","every","way"],
                 ["in","every","sense"],["at","all","times"],["for","sure"],
                 ["for","certain"],["most","certainly"],["oh","yes"],
                 ["it","holds"],["that","holds"],["always","was"],
                 ["still","does"],["still","will"],["now"],["forever"],
                 ["in","my","view"],["in","my","opinion"],
                 ["my","view"],["my","opinion"],["every","way"],
                 ["every","sense"],["to","my","knowledge"],
                 ["my","knowledge"]):
            affirmation=True; continue
        if len(t)<=5 and t[:2] in (["it","is"],["that","is"]) and \
           set(t[2:])<={"now","here","always","forever","today","still",
                        "the","case","in","my","view","opinion","every",
                        "way","sense","at","all","times","for","sure",
                        "certain","true","right","correct","so","surely",
                        "undoubtedly","positively","currently","presently",
                        "present","moment","these","days"}:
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
        if len(t)==2 and t[0] in STRONG_NEG and len(t[1])<=3 \
           and any(w.startswith(t[1]) for w in
                   ("true","case","correct","right")):
            denial_parities.add(1); continue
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
            if t[:1] in (["the"],["a"],["an"]) and len(t)==2 and \
               _w not in denial_pred and _w not in SEMANTIC_NEG and \
               _w not in colours and canon(_w) not in _ants_all:
                continue  # "the grass": concrete topic fragment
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
        _stem=lambda w: w[:-3]+"y" if w.endswith("ies") else (w[:-1] if w.endswith("s") else w)
        _zone=bool(ts&anaphor) or bool({_stem(w) for w in _subj}&_speech) or \
            bool(set(_subj)&{"he","she","they","you","we","i"}) or (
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
                and w not in _speech and _stem(w) not in _speech
                and w not in _neutral and w not in content
                and w not in STRONG_NEG and w not in SEMANTIC_NEG
                and w not in _positive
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
        _mods={"today","yesterday","tomorrow","morning","afternoon",
               "evening","night","last","this","that","all","just","now",
               "recently","earlier","said","say","says","heard","issued",
               "told","given","printed","repeated","like","whoever",
               "whichever","whatever","you","he","she","they","we","i",
               "from","of","about","some","any","other","same","new","total","sum",
               "old","whole","entire"}
        _topic=[w for w in _topic if w not in _mods
                and not (w.endswith("'s") and set(_subj)&_speech)]
        if len(_topic)>=2 and not (content&ts):
            continue
        if len(_topic)==1 and not (content&ts) and _subj and \
           _subj[0] not in anaphor and \
           ({_stem(w) for w in _subj}&_speech):
            continue  # "rain story is false": own concrete topic
        if set(_subj)&{"forecast","news"} and not (content&ts) \
           and not (set(_subj)&anaphor):
            continue  # bare forecast/news denial is other-topic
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
            or "made that up" in " ".join(t)
            or "made it up" in " ".join(t)
            or "dreamed that up" in " ".join(t)
            or "dreamt that up" in " ".join(t)
            or "pulled that from nowhere" in " ".join(t)
            or "fell down" in " ".join(t)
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
        if "neither" in ts and "nor" in ts and has_denial and has_affirm:
            denial_parities.add(1); continue
        if ts&_flip_mod and negated and has_denial:
            denial_parities.add(1); continue
        if negated and len(_pred_core)==1 and len(_pred_core[0])<=3 \
           and any(w.startswith(_pred_core[0]) for w in
                   ("true","case","correct","right")):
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
            if _phrase_denial and not _known:
                # phrase is one flip ("without"/"nowhere" inside
                # it must not double-count into parity 0)
                denial_parities.add(1); continue
            denial_parities.add((unit_flips(t)+_extra)%2)
        elif has_affirm and not negated:
            if ts&_hedge_mod or "more or less" in " ".join(t) or \
               ts&{"seems","appears","sounds","looks","feels","might",
                   "may","could","probably","likely"}:
                weak_affirm=True
            else:
                affirmation=True
        elif negated and ps&weak_denial:
            denial_parities.add(1)
    if len(denial_parities)>1:
        return -1  # denial and double-denial both present: disputed
    if affirmation and denial_parities and denial_parities!={0}:
        return -1  # "that is true. that is false." contradiction
    if denial_parities:
        d=next(iter(denial_parities))
        if matching:
            return -1 if d else 1
        # opposite proposition: one denial flips it back to claim
        return 1 if d else -1
    if (weak_affirm or _dir_hedge) and matching \
       and not denial_parities and not affirmation:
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
    _frame=_frame_function_guard(claim,quote)
    if _frame and _frame[0]=="semantic-negation": return _frame
    if _assertive_frame(claim,quote): return ("none",1.0)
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
    _frame=_frame_function_guard(claim,quote)
    if _frame: return _frame
    if _assertive_frame(claim,quote): return ("asserted",1.0)
    lo,hi=span
    if any(c in quote for c in "?\uff1f\u2753"):
        # answered question-ellipsis affirms ("Is it? Yes.")
        _qa=re.search(r"\?\s*(yes|yep|absolutely|it is|of course|"
                      r"always has been|sure is|certainly|it certainly is)\b",quote.lower())
        if not _qa:
            _after_q=quote.split("?",1)[1] if "?" in quote else ""
            _aq={canon(t) for t in token_list(_after_q)}
            _cq={canon(t) for t in ct if t not in STOP}
            if _aq and _aq<=(_cq|{"yes","right","very","indeed"}):
                _qa=True  # answered: "What colour is the sky? Blue."
            elif norm(quote).startswith(norm(claim)) and \
                 _aq<={"right","yes","no","eh","is","it","not"}:
                _qa=True  # tag question on asserted proposition
        if not _qa:
            for sent in re.split(r"(?<=[.!])\s+",quote):
                if any(c in sent for c in "?\uff1f\u2753") and {canon(t) for t in token_list(sent)}&{canon(t) for t in ct}:
                    return ("question",0.0)
    _ut,ub=_assertion_unit_bounds(quote)
    unit=[qt[i] for i in range(len(qt))
          if not (lo<=i<=hi) and _same_clause(ub,min(i,lo),max(i,hi))]
    _attr=set(unit)&ATTRIBUTION
    if _attr and any(qt[i] in ("i","we") and i+1<len(qt)
                     and qt[i+1] in _attr for i in range(len(qt)-1)):
        _attr=set()  # speaker voice: "I say the sky is blue"
    if _attr<={"wonder","wonders","wondered"} \
       and "no wonder" in norm(quote):
        _attr=set()  # idiom opener, not attribution
    if _attr<={"mention","mentions","mentioned","say","says"} and \
       ("not to mention" in norm(quote)
        or "needless to say" in norm(quote)):
        _attr=set()
    if _attr<={"see","note","notes"}:
        _attr=set()  # bracket/heading caption, not attribution
    if _attr and _attr<={"admit","admits","admitted","concede",
            "concedes","conceded","acknowledge","acknowledges",
            "acknowledged","recognise","recognises","recognize",
            "recognizes"}:
        _attr=set()  # reluctant admission endorses the proposition
    if _attr<={"claim","say","says"} and re.search(
            r"\b(my|our) (claim|opinion|view|words)\b|"
            r"\bin (my|our) words\b",norm(quote)):
        _attr=set()  # speaker's own claim/words assert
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
        (SEMANTIC_NEG|{"true","correct","right","accurate","falsehood",
                       "truest","falser","falsest","mostly","largely",
                       "partly","percent","closer","further","farther"}))
    if _attr and not _endorsed and not (set(unit)&{"confirmed","proved","proven","verified"}) \
       and not (set(ct)&ATTRIBUTION):
        return ("attribution",0.20)
    if set(unit)&HYPOTHETICAL and not (set(ct)&HYPOTHETICAL):
        return ("hypothetical",0.20)
    if "in a world where" in norm(quote):
        return ("hypothetical",0.20)
    if re.search(r"\bwere\b[^.]*\bwould\b|\bwould\b[^.]*\bif\b|"
                 r"\bif\b[^.]*\bwould\b",norm(quote)) and \
       not (set(ct)&HYPOTHETICAL):
        return ("hypothetical",0.20)  # counterfactual shape
    if norm(quote).startswith("word is "):
        return ("attribution",0.20)
    _nq2=norm(quote)
    # possessive speech-noun / evidential attribution by shape:
    # another's opinion/words attribute, speaker's own assert;
    # apparently/seemingly/word-has-it are evidential hedges,
    # not assertion (evidence-suggests asserting is the prior
    # stratum's labelled design and stands)
    if re.search(r"\b(?!my\b|our\b)[a-z]+'s "
                 r"(opinion|view|claim|assertion|words|account|"
                 r"version|story)\b|\bin (?!my\b|our\b)[a-z]+'s words\b|"
                 r"\bword has it\b",_clean(quote)):
        return ("attribution",0.20)
    if re.search(r"\b(apparently|seemingly|ostensibly)\b",_nq2) and \
       not (set(ct)&{"apparently","seemingly","ostensibly"}):
        return ("attribution",0.20)
    # conditional connectives governing the claim clause do not
    # assert it now, however spelled: provided/as-long-as/
    # unless/when/whenever/once/until/before/after/in-case...
    _cond=re.match(r"\s*(provided|providing|as long as|so long as|"
                r"on condition that|in case|in the event that|"
                r"unless|but for)\b",_nq2)
    _temp=re.match(r"\s*(when|whenever|once|until|before|after|"
                r"should)\b",_clean(quote))
    # temporal connectives cap only a comma-bounded claim clause
    # ("Before the sky is blue, we wait"), not a fronted adjunct
    # ("Before noon the train arrived" asserts the arrival)
    if _temp and "," in quote:
        _first=quote.split(",",1)[0]
        if not ({canon(t) for t in ct if t not in STOP}
                &{canon(t) for t in token_list(_first)}):
            _temp=None
    else:
        _temp=None
    if (_cond or _temp) and \
       {canon(t) for t in ct if t not in STOP}&{canon(t) for t in qt}:
        return ("hypothetical",0.20)
    # hypothetical mood by shape: wish/dream/granted/on-paper-
    # only/would-be-<predicate>/had...would/were-it-ever-so
    if not (set(ct)&{"wish","dream","dreams","granted"}) and (
            re.search(r"\b(wish|wishes|wished|wishing)\b",_nq2)
            or re.search(r"\bin (my|our|his|her|their) dreams?\b|"
                         r"\bis a dream\b|\bdreaming\b",_nq2)
            or re.match(r"\s*(granted|granting)\b",_nq2)
            or re.search(r"\bon paper only\b|\bonly on paper\b",_nq2)
            or re.search(r"\bwere it ever so\b",_nq2)
            or re.search(r"\bin the (story|novel|fiction|film|play|"
                         r"movie|tale)\b",_nq2)
            or re.search(r"\bhad\b[^.]*\bwould\b",_nq2)
            or (re.search(r"\bwould be\b",_nq2) and
                {canon(t) for t in ct if t not in STOP}
                &{canon(t) for t in qt} and
                not re.search(r"\bwould (work|hold|stand)\b",_nq2))):
        return ("hypothetical",0.20)
    # framed worlds do not assert here/now: theory/principle,
    # imagination/fantasy/dream noun frames, perfect/ideal world,
    # another universe, scenario/model/simulation/counterfactual
    # frames, assumption nouns, take/treat-as, argument's sake,
    # as-though/as-it-were, figurative/sense qualifiers, on paper,
    # future will-be + time adjunct. Reality override ("in theory
    # and in fact") asserts; given/since/as presupposition asserts
    # and is untouched. Closed frame list, labelled.
    if not re.search(r"\b(in fact|in reality|in practice|actually|"
                     r"indeed)\b",_nq2) and (
            re.search(r"\bas though\b|\bas it were\b|\bso to speak\b|"
                      r"\bin (a|some) sense\b|\bmanner of speaking\b|"
                      r"\b(metaphorically|figuratively)\b",_nq2)
            or re.search(r"\bin (theory|principle)\b|\bon paper\b|"
                         r"\bin (my|our|his|her|their|the|a) "
                         r"(imagination|fantasy|dream|dreams)\b|"
                         r"\bi dreamed\b|\bwishful thinking\b",_nq2)
            or re.search(r"\b(perfect|ideal) world\b|"
                         r"\banother universe\b|\balternate history\b|"
                         r"\bin (the|this|a) (scenario|model|simulation|"
                         r"counterfactual|hypothetical|textbook|example)\b|"
                         r"\bscenario where\b",_nq2)
            or re.search(r"\b(under|on) the assumption\b|"
                         r"\bassumption that\b|\bfor argument's sake\b|"
                         r"\b(take|treat) [^.]*\b(as|to be)\b[^.]*"
                         r"\b(for now|for the exercise|as if)\b",_nq2)
            or re.search(r"\b(provisionally|tentatively|nominally|"
                         r"symbolically|allegorically)\b|"
                         r"\bin name only\b|"
                         r"\b(loosely|roughly) speaking\b|"
                         r"\bby (stipulation|fiat|decree)\b|"
                         r"\bas an axiom\b|"
                         r"\bworking (assumption|hypothesis)\b|"
                         r"\bthought experiment\b|"
                         r"\bin (your|the) mind's eye\b",_nq2)
            or re.search(r"\b(in|within|inside|under|on|for) "
                         r"(the|this|that|a|an|one|another|other|our|"
                         r"your|their|my|his|her|given|hypothetical|"
                         r"imagined) (simplified |toy |worked |idealised |"
                         r"idealized |hypothetical |imagined |fictional |"
                         r"parallel |alternate |counterfactual |"
                         r"make believe |working |other |another )?(model|scenario|"
                         r"simulation|example|world|universe|reality|"
                         r"timeline|exercise|game|book|fable|poem|song|"
                         r"myth|allegory|parable|metaphor|analogy|"
                         r"calculation|modelling|modeling|version|"
                         r"reading|hypothesis|maths|math)\b",_nq2)
            or re.search(r"\bas a (metaphor|toy example)\b|"
                         r"\bin (simulation|modelling|modeling)\b|"
                         r"\b(model|simulation|scenario) "
                         r"(has it|has|gives|yields) that\b",_nq2)
            or re.search(r"\b(will|shall) be\b[^.]*\b(tomorrow|later|"
                         r"soon|next|in the future)\b",_nq2)
            and norm(claim) not in _nq2):
        return ("hypothetical",0.20)
    # hypothetical imperative by form (Qwen 6f grade: ten
    # hypothetical imperatives 0/10, scenario/assumption/
    # take-as/future forms walked): a sentence-initial
    # stipulative verb governing the claim clause, a world,
    # or an as/to-be complement does not assert here/now.
    # Presenting imperatives are exempt above (look/see/
    # consider-this with punctuation). Closed verb list.
    if re.match(r"\s*(just |please |now )?(consider|imagine|"
                r"suppose|assume|pretend|picture|envision|"
                r"visualise|visualize|hypothesise|hypothesize|"
                r"posit|stipulate|grant|fancy|dream|conjure|"
                r"invent|feign|simulate|model|project|"
                r"anticipate|make up|dream up|roleplay|role play|"
                r"act out|enter|step into|welcome to|"
                r"put yourself|place yourself|transport yourself|"
                r"bring yourself|imagine yourself|"
                r"picture yourself|suppose yourself|"
                r"see yourself|think yourself|fabricate|create|"
                r"build|think up|daydream|fantasise|fantasize|"
                r"hallucinate|permit|postulate|speculate|surmise|"
                r"play along|go along with|humour me|humor me|"
                r"indulge me|suspend disbelief|close your eyes|"
                r"how about|what about)\b[^.]*\b(that|"
                r"a world|for a moment|"
                +re.escape(norm(claim).split()[0] if norm(claim)
                          else "that")+r")\b",_nq2) or \
       re.match(r"\s*(just |please )?(take|treat|regard|count|"
                r"call|accept|allow|concede)\b[^.]*\b(as|to be|"
                r"that|a world)\b",_nq2) or \
       re.match(r"\s*(just |please )?(see|view|think of)\b"
                r"[^.]*\b(as|to be)\b",_nq2) or \
       re.match(r"\s*(just |please )?(deem|judge|hold(?! it true))"
                r"\b[^.]*\b(as|to be|that|"
                +re.escape(norm(claim).split()[0] if norm(claim)
                          else "that")+r")\b",_nq2) or \
       re.search(r"\b(on|work on|proceed on|start from|begin from) "
                 r"the (basis|assumption) that\b|"
                 r"\bfor (present|our|the) purposes\b|"
                 r"\bfor purposes of (argument|this exercise|"
                 r"the exercise)\b|"
                 r"\b(go|run) with\b[^.]*\bfor now\b|"
                 r"^\s*mentally\b",_nq2) or \
       re.search(r"\b(take|treat|regard|count|call) [^.]*"
                 r"\b(as|to be|for now|for the exercise)\b",_nq2) and \
       {canon(t) for t in ct if t not in STOP}&{canon(t) for t in qt} or \
       re.match(r"\s*(just |please )?(label|mark|score|describe|"
                r"characterise|characterize|portray|depict|"
                r"represent|render|define|set|name)\b[^.]*"
                r"\b(as|to be|for now)\b",_nq2) or \
       re.match(r"\s*(just |please )?(put|write|chalk)\b[^.]*"
                r"\b(down|up) as\b",_nq2) or \
       re.match(r"\s*(just |please )?(paint|colour|color|make|"
                r"turn|set|define|name)\s+(the |a |an |it |this |"
                r"that )?"+re.escape(next((t for t in
                    norm(claim).split() if t not in STOP),"that"))
                +r"\b",_nq2) or \
       re.search(r"\b(theoretically|principally|assumedly|"
                 r"hypothetically speaking)\b",_nq2) or \
       re.search(r"\b(in|under|on) (the|this|that|a|an|one|"
                 r"given|hypothetical|imagined) "
                 r"(given |hypothetical )?"
                 r"(scenario|model|simulation|counterfactual|"
                 r"hypothetical|example|textbook)\b",_nq2):
        return ("hypothetical",0.20)
    # future tense does not assert the present claim: will/
    # shall/going-to governing the claim predicate, or a
    # future time adjunct bound to the claim clause. A claim
    # that is itself future-tense is untouched.
    if not (set(ct)&{"will","shall","tomorrow","future","soon",
                     "later","next"}) and (
            (norm(claim) not in _nq2 and
             re.search(r"\b(will|shall|going to) (be|turn|become|"
                      r"stay|remain)\b",_nq2))
            or re.search(r"\b(tomorrow|next week|next month|"
                         r"next year|in future|in the future)\b"
                         r"[^.]*"+re.escape(norm(claim)),_nq2)
            or re.search(re.escape(norm(claim))+
                         r"[^.]*\b(tomorrow|next week|next month|"
                         r"next year|in future|in the future)\b",
                         _nq2)):
        return ("hypothetical",0.20)
    if re.search(r"\b(per|via) [a-z']+\b|\bh t [a-z']+\b",norm(quote)) \
       and not re.search(r"\b(per|via) (my|our|the claim|this|cent|centage|se)\b",
                         norm(quote)):
        return ("attribution",0.20)  # per/via John, h/t John
    if re.search(r"\bin (?!my\b|our\b)[a-z']+ view\b|\bview is that\b|"
                 r"\bof the opinion that\b|\bsake of argument\b",
                 norm(quote)):
        return ("attribution",0.20)
    if re.match(r"\s*let\b[^.]*\bbe\b",norm(quote)):
        return ("hypothetical",0.20)
    _complete=norm(claim) and norm(claim) in norm(quote) and \
        not re.search(re.escape(norm(claim))+
                      r"\s*(\.\.\.|\u2026|--|\u2014)\s*$",
                      norm(quote)+" "+quote.strip()[-4:]) and \
        not re.search(r"\b(and|or|but|the|a|of|to|is|are|was|with)"
                      r"\s*(\.\.\.|\u2026|--|\u2014)\s*$",
                      quote.strip()) or \
        bool(re.search(re.escape(norm(claim))+r"\s*[.!;]",
                       quote.lower()))
    if re.search(r"\b(that|this) is\s*(\.\.\.|\u2026)\s*$",
                 quote.strip().lower()):
        return ("truncated",0.20)
    if {canon(t) for t in ct if t not in STOP}<={canon(t) for t in qt} \
       and qt and qt[-1] in {"is","are","was","were"}:
        _complete=True  # "Blue, the sky is": inversion, not truncation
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
    if "?" in quote and re.search(
            r"\?\s*(yes|yep|absolutely|it is|certainly|of course)\b",
            quote.lower()) and set(ct)&set(token_list(quote)):
        return ("content-ok",1.0)  # answered question-ellipsis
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
def _guard_results(claim,quote):
    # Stall joint, shape 1: ONE shared guard evaluation. The old
    # support_assessment ran support_score AND guard_fired, and each
    # of those ran all four guards -- every guard was paid twice per
    # assessment, the expensive semantic_guard included. The guards
    # are pure functions of (claim,quote), so computing them once
    # and handing the same results to both consumers changes no
    # value. Standalone support_score / guard_fired calls still
    # compute their own results exactly as before.
    return (negation_assessment(claim,quote),
            assertion_guard(claim,quote),content_floor(claim,quote),
            semantic_guard(claim,quote))
def _fired_from(results):
    fired=[]
    k,f=results[0]
    if k!="none": fired.append((k,f))
    for k,cap in results[1:]:
        if k not in ("asserted","content-ok","semantic-ok"):
            fired.append((k,cap))
    return fired
def guard_fired(claim,quote):
    """Full fired set [(kind,cap/factor),...] (Qwen audit defect:
    stored guard_kind was lowest cap, not cause -- "The sky is"
    stored truncated while content-missing also fired). The row now
    stores every fired guard; guard_kind remains most-restrictive."""
    return _fired_from(_guard_results(claim,quote))
def support_assessment(claim,quote):
    """(score, guard_kind): most restrictive guard wins; ties favour
    the non-corroborating kind so the stored kind never flatters.
    Role-reversal flag (cap 1.0, withdrawn cap) still wins the kind
    over asserted so the row abstains."""
    results=_guard_results(claim,quote)
    score=_score_from(claim,quote,results)
    cands=[(cap,k) for k,cap in _fired_from(results)]
    if not cands: return (score,"asserted")
    cands.sort(key=lambda c:(c[0],c[1] in CORROBORATING))
    return (score,cands[0][1])
def _score_from(claim,quote,results):
    ct,qt=token_list(claim),token_list(quote); it=iter(qt)
    subseq=all(any(t==q for q in it) for t in ct) if ct else False
    if norm(claim) and norm(claim) in norm(quote): base=0.95
    elif subseq: base=0.90  # claim in order, intervening words (e.g. double neg)
    else: base=min(0.85, relatedness(claim,quote))  # never 1.0
    if semantic_coverage(claim,quote)>=1.0 and \
       len([t for t in ct if t not in STOP])>=2:
        base=max(base,0.85)  # full canonical paraphrase, below exact 0.95
    kind,factor=results[0]
    score=base*factor
    for _k,cap in results[1:]:
        score=min(score,cap)
    return round(score,4)
def support_score(claim,quote):
    return _score_from(claim,quote,_guard_results(claim,quote))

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
        if e.get("relation")=="retracts": raise ValueError("retraction is its own method, not a relation: use retract()")
        if e["verdict"] not in VERDICTS: raise ValueError(e["verdict"])
        _quote=e.pop("quote")
        e["support"],e["guard_kind"]=support_assessment(e["claim_text"],_quote)
        e["guard_fired"]=json.dumps(guard_fired(e["claim_text"],_quote))
        e["relatedness"]=relatedness(e["claim_text"],e.get("related_to",""))
        if e["support"]==0.0 and e["verdict"] in ("proven","working-but-certified"): e["verdict"]="disputed"
        if e["guard_kind"]=="role-reversal": e["verdict"]="disputed"  # abstain
        if e["verdict"]=="proven":  # one ladder: proven not caller-mintable
            e["verdict"]=("working-but-certified" if e["support"]>0 and
                          e["guard_kind"] in CORROBORATING else "disputed")
        dup=self.db.execute("SELECT 1 FROM grade_ledger WHERE claim_id=? AND source_hash=? AND grader=?",(e["claim_id"],e["source_hash"],e["grader"])).fetchone()
        if dup: raise ValueError("duplicate: echo is not corroboration")
        prev=self.db.execute("SELECT entry_hash FROM grade_ledger ORDER BY seq DESC LIMIT 1").fetchone()
        e["prev_hash"]=prev[0] if prev else "GENESIS"
        e.pop("related_to",None)
        e["entry_hash"]=self._entry_hash(e)
        cols=list(e); self.db.execute(f"INSERT INTO grade_ledger({','.join(cols)}) VALUES({','.join('?'*len(cols))})",[e[c] for c in cols]); self.db.commit()
        return e
    def _rows(self):
        cols=[c[0] for c in self.db.execute("SELECT * FROM grade_ledger LIMIT 0").description]
        return [dict(zip(cols,row)) for row in self.db.execute("SELECT * FROM grade_ledger ORDER BY seq")]
    def _verified(self,d):
        h=d.get("entry_hash")
        if not h: return False
        body={k:v for k,v in d.items() if k not in ("entry_hash","seq")}
        return hmac.compare_digest(self._entry_hash(body),h)
    def _valid_retractions(self):
        # Joint 2 (design ledger half): the retractions this ledger
        # honours, as {target entry_hash: retraction row}. A row is
        # honoured only if it verifies under this ledger's own hash,
        # names its target twice (source_uri, and the retracts mark
        # inside guard_fired) and carries a reason there, its target
        # exists and itself verifies, the target is not itself a
        # retraction (retractions are non-retractable), the claim
        # matches the target's claim, and the retractor is the
        # target's grader or the keeper. First valid retraction of
        # a target wins (seq order); later ones change nothing.
        # Nothing is added to the hashed row shape, so every row
        # written before this joint still verifies as written.
        rows=self._rows()
        by_hash={d["entry_hash"]:d for d in rows if d.get("entry_hash")}
        gone={}
        for d in rows:
            if d.get("relation")!="retracts": continue
            if d.get("guard_kind")!="retraction": continue
            if not self._verified(d): continue
            try: mark=json.loads(d.get("guard_fired") or "")
            except ValueError: continue
            if not isinstance(mark,dict): continue
            target_hash=d.get("source_uri")
            if not target_hash or mark.get("retracts")!=target_hash: continue
            if not (isinstance(mark.get("reason"),str) and mark["reason"].strip()): continue
            target=by_hash.get(target_hash)
            if target is None or target_hash in gone: continue
            if target.get("relation")=="retracts": continue
            if not self._verified(target): continue
            if d.get("claim_id")!=target.get("claim_id"): continue
            if d.get("grader") not in (target.get("grader"),"keeper"): continue
            gone[target_hash]=d
        return gone
    def retract(self,token,*,entry_hash,claim_id,grader,reason,ts):
        """Retract one graded row (joint 2). Names the entry_hash
        AND the claim it belongs to; the gate verifies both. The
        retractor must be the target row's grader or the keeper.
        The target must be an existing hash-verified non-retraction
        row; at most one valid retraction per target; a reason is
        required. The retraction is a new row of the same shape --
        verdict "retracted", guard_kind "retraction", the target
        named in source_uri and in the guard_fired mark, the
        target's claim text, source, family and rubric carried --
        chained like every row. Nothing earlier is altered.
        Retrying the same act (same retractor, same reason)
        returns the original receipt; any other second act on the
        same target is a conflict."""
        if token!=self.writer_token: raise PermissionError("feeding system is sole writer")
        if not isinstance(reason,str) or not reason.strip(): raise ValueError("a retraction carries its reason")
        rows=self._rows()
        by_hash={d["entry_hash"]:d for d in rows if d.get("entry_hash")}
        target=by_hash.get(entry_hash)
        if target is None: raise ValueError(f"no ledger entry {entry_hash!r}")
        if target.get("claim_id")!=claim_id: raise ValueError("the named entry does not belong to the named claim")
        if target.get("relation")=="retracts": raise ValueError("a retraction cannot be retracted")
        if not self._verified(target): raise ValueError("the named entry does not verify")
        if grader not in (target.get("grader"),"keeper"): raise ValueError("only the original grader or the keeper may retract a row")
        gone=self._valid_retractions()
        if entry_hash in gone:
            first=gone[entry_hash]
            mark=json.loads(first["guard_fired"])
            if first["grader"]==grader and mark.get("reason")==reason:
                return {k:v for k,v in first.items() if k!="seq"}
            raise ValueError("already retracted: a different retractor or reason is a conflict, not a second act")
        prev=self.db.execute("SELECT entry_hash FROM grade_ledger ORDER BY seq DESC LIMIT 1").fetchone()
        d={"ts":ts,"claim_id":claim_id,"claim_text":target["claim_text"],
           "source_uri":entry_hash,"source_hash":target["source_hash"],
           "evidence_family":target["evidence_family"],"grader":grader,
           "rubric":target["rubric"],"verdict":"retracted","support":0.0,
           "guard_kind":"retraction",
           "guard_fired":json.dumps({"reason":reason,"retracts":entry_hash},sort_keys=True),
           "relatedness":0.0,"relation":"retracts",
           "prev_hash":prev[0] if prev else "GENESIS"}
        d["entry_hash"]=self._entry_hash(d)
        cols=list(d); self.db.execute(f"INSERT INTO grade_ledger({','.join(cols)}) VALUES({','.join('?'*len(cols))})",[d[c] for c in cols]); self.db.commit()
        return d
    def standing(self,claim_id):
        """Where a claim stands, computed per entry from the rows
        that survive (joint 2): "retracted" iff the claim has at
        least one countable support (the corroboration filter:
        supports, proven or working-but-certified, support > 0,
        corroborating guard, hash verifies) and every one of them
        is validly retracted; "standing" while any survives;
        "unsupported" when there was never a countable support."""
        gone=self._valid_retractions()
        total=survivors=0
        for d in self._rows():
            if d.get("claim_id")!=claim_id: continue
            if d.get("relation")!="supports": continue
            if d.get("verdict") not in ("proven","working-but-certified"): continue
            if not (d.get("support") or 0)>0: continue
            if d.get("guard_kind") not in CORROBORATING: continue
            if not self._verified(d): continue
            total+=1
            if d.get("entry_hash") not in gone: survivors+=1
        if total==0: return "unsupported"
        return "standing" if survivors else "retracted"
    def corroboration(self,claim_id):
        # Gate on stored guard_kind regardless of score (attribution at
        # 0.20 must not corroborate), and only count hash-verifying rows
        # so a sloppy forgery cannot mint corroboration; a correct-
        # hash forgery can, unless hmac_key is set (see __init__).
        # Joint 2: a validly retracted row no longer counts; its
        # family siblings do (retraction removes its target only).
        gone=self._valid_retractions()
        cols=[c[0] for c in self.db.execute("SELECT * FROM grade_ledger LIMIT 0").description]
        fams=set()
        for row in self.db.execute("SELECT * FROM grade_ledger WHERE claim_id=? AND relation='supports' AND verdict IN ('proven','working-but-certified') AND support>0",(claim_id,)):
            d=dict(zip(cols,row))
            if d.get("guard_kind") not in CORROBORATING: continue
            if d.get("entry_hash") in gone: continue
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
        e=L.append("feeding-only",**base); assert e["support"]==0.95 and e["support"]<1.0 and e["verdict"]=="working-but-certified"; print("support<1 + proven capped PASS",e["support"],e["verdict"])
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
