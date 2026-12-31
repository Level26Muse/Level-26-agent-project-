#!/usr/bin/env python3
"""Bee: a gatherer cell.

One job: take a task card (a question + where to look), gather from
that one source, and report findings. Every finding carries its
provenance: which bee, which root, which route (source), and the
bee's estimate/outcome history (the raw material measured_fidelity
reads — a bee never declares its own fidelity, and never judges its
own finding's truth).

Membrane: a bee may read ONLY the sources named in its `sources`
set, and may write ONLY through the claim sink, only as candidate
claims. A task card naming a source outside the membrane is refused.
A bee holds no other write path; if it dies, nothing else dies.

v1 fix pass (2026-12-31, Grok break-check — see RESULT-V2.md):
- Roots are validated at construction (validate_root): no control,
  surrogate, or private-use characters, no Braille blank — invisible
  spelling variants must not split one root into several (Break 8).
- `root` and `sources` are read-only properties: the membrane cannot
  be widened by assignment after construction (Break 11).
- Finding is frozen, and carries the card's stop signal (Break 11,
  TaskCard.stop wiring).
- gather() validates what it files: a value must be a finite number
  or None, and history is normalised through swarm_math._history_rows
  — the same reader the bird aggregates with — so a malformed history
  (3-tuples, bare strings, dict-shaped entries) is refused HERE, at
  gather time, instead of crashing the bird's batch later
  (Breaks 2, 5, 9). History's truth is still the caller's custody;
  what is enforced here is its shape.
"""
from __future__ import annotations

import math
import unicodedata
from dataclasses import dataclass

import swarm_math

# Characters that must never appear in a root: control, surrogate and
# private-use characters are invisible or unassigned, and U+2800
# (Braille pattern blank) renders as a space while folding as a
# letter. Any of them lets one root wear several spellings.
_REFUSED_CATEGORIES = ("Cc", "Cs", "Co")
_REFUSED_CHARS = ("⠀",)  # U+2800 BRAILLE PATTERN BLANK


def validate_root(root):
    """Validate a root for the swarm's entry points. Returns the root.
    Raises ValueError on a non-string, blank, mark-only, or
    invisible-character root. Spelling policy beyond that (hyphen vs
    underscore vs space, homoglyph letters) stays with the house fold
    in swarm_math._root_keys: distinct spellings are distinct roots
    unless the fold groups them."""
    if not isinstance(root, str) or not root.strip():
        raise ValueError("root must be non-empty text")
    for ch in root:
        if unicodedata.category(ch) in _REFUSED_CATEGORIES or ch in _REFUSED_CHARS:
            raise ValueError(
                f"root {root!r} contains a refused invisible character "
                f"U+{ord(ch):04X} ({unicodedata.category(ch)})")
    swarm_math._root_keys(root)  # house fold validity (blank/mark-only roots)
    return root


@dataclass(frozen=True)
class TaskCard:
    question: str
    source: str                      # where to look (a source name)
    stop: bool = False               # True = this card raises a stop signal:
                                     # findings gathered under it carry the
                                     # signal, and the bird counts the bee's
                                     # root as a stop root for the batch


@dataclass(frozen=True)
class Finding:
    question: str
    text: str
    bee: str
    root: str
    route: str                       # source the finding came by
    value: float | None = None       # numeric estimate, if the source gives one
    history: tuple = ()              # (estimate, observed) pairs, this bee's route record
    stop: bool = False               # gathered under a stop card: dissent with teeth

    def as_claim(self):
        return {
            "kind": "bee-finding",
            "question": self.question,
            "text": self.text,
            "value": self.value,
            "stop": self.stop,
            "provenance": {
                "bee": self.bee,
                "root": self.root,
                "route": self.route,
                "history": [list(p) for p in self.history],
            },
        }


class Bee:
    def __init__(self, name, root, sources, gather_fn, sink=None):
        """gather_fn: callable(source_name, question) -> iterable of
        dicts with keys text, optional value, optional history.
        It is the bee's only read path; `sources` is its membrane."""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("a bee needs a non-blank name")
        self.name = name
        self._root = validate_root(root)
        self._sources = frozenset(sources)    # membrane: readable sources
        self._gather_fn = gather_fn
        self._sink = sink                     # membrane: the only write path

    @property
    def root(self):
        return self._root

    @property
    def sources(self):
        return self._sources

    def gather(self, card):
        """Run one task card. Returns a list of Findings. If this bee
        was built with a sink, each finding is also filed there as a
        candidate claim. Raises PermissionError outside the membrane,
        and ValueError on a malformed raw finding (bad value, bad
        history) — refused here rather than filed to crash a batch."""
        if card.source not in self._sources:
            raise PermissionError(
                f"bee {self.name}: source {card.source!r} is outside "
                f"its membrane {sorted(self._sources)}")
        findings = []
        for raw in self._gather_fn(card.source, card.question):
            value = raw.get("value")
            if value is not None:
                if isinstance(value, bool) or not isinstance(value, (int, float)) \
                        or not math.isfinite(float(value)):
                    raise ValueError(
                        f"bee {self.name}: finding value must be a finite "
                        f"number or None, got {value!r}")
                value = float(value)
            # Normalise through the same reader the bird aggregates
            # with: dict entries, lists and tuples all land as
            # (float, float) pairs; anything else is refused now.
            history = tuple(swarm_math._history_rows(
                list(raw.get("history", ()))))
            finding = Finding(
                question=card.question,
                text=raw["text"],
                bee=self.name,
                root=self._root,
                route=card.source,
                value=value,
                history=history,
                stop=bool(card.stop),
            )
            findings.append(finding)
            if self._sink is not None:
                self._sink.file_candidate(finding.as_claim())
        return findings
