"""Lexical observation of organs in free text.

The observer answers one question per organ: does the text say the organ exists, say it does
not, or say nothing? It is deliberately simple and deterministic: whole-word term matching, a
bounded negation window inside one clause, and a small list of aspiration cues ("planned",
"needs", "on the roadmap"). It reads the text only. It does not inspect code, run anything, or
estimate probabilities, so every result is lexical evidence and is reported as uncalibrated.

Statuses
    PRESENT           a term occurs without a negating or aspirational cue
    ABSENT_CONFIRMED  every occurrence is negated ("no sandbox") or aspirational ("planned")
    CONFLICTING       the text both asserts and negates the organ; reported, not resolved
    MISSING           no term occurs; this is absence of evidence, not evidence of absence
    NOT_APPLICABLE    the organ's ``applies_if`` terms never occur
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Union

from semantic_compiler.expansion.organs.model import Organ

STATUSES = ("PRESENT", "ABSENT_CONFIRMED", "CONFLICTING", "MISSING", "NOT_APPLICABLE")

_LOOKBACK = 8
_LOOKAHEAD_NEG = 4
_LOOKAHEAD_ASPIRE = 5
_EXCERPT_CHARS = 160

_CONTRAST = frozenset({"but", "however", "although", "though", "whereas", "except", "while"})
_NEG_PRE = frozenset({
    "no", "not", "without", "lacks", "lack", "lacking", "lacked", "missing", "absent",
    "never", "none", "nor", "neither", "cannot", "zero", "omits", "omitted", "skips", "skipped",
    "disabled", "removed", "dropped",
})
_NEG_POST = frozenset({
    "missing", "absent", "lacking", "none", "unavailable", "disabled", "unimplemented", "not", "never",
})
_NOT_NEGATING_NEXT = frozenset({"optional", "only", "just", "limited", "merely"})
_ASPIRE_PRE = frozenset({"planned", "todo", "tbd", "roadmap", "backlog"})
# "needs a sandbox" says the system lacks one; "writes need human approval" states a rule. Only the
# first form (a determiner or comparative right after the verb) counts as aspiration.
_NEEDS = frozenset({"need", "needs", "needed"})
_NEEDS_THEN = frozenset({"a", "an", "some", "proper", "better", "real", "stronger", "more"})
# Non-committal modals: neither assert nor deny the organ, so they are ignored.
_NEUTRAL_PRE = frozenset({"should", "ideally"})
# "approval is not required for read-only tools" is conditional, not a statement of absence.
_NEUTRAL_AFTER_NOT = frozenset({"required", "necessary", "applicable", "relevant"})
_ASPIRE_PRE_BIGRAMS = frozenset({
    ("will", "add"), ("will", "implement"), ("will", "introduce"),
    ("to", "add"), ("to", "implement"), ("to", "introduce"), ("to", "build"), ("future", "work"),
})
_ASPIRE_POST = frozenset({"planned", "todo", "tbd", "roadmap", "backlog", "needed", "pending"})

_APOSTROPHES = str.maketrans({"’": "'", "‘": "'"})
_SENTENCE_SPLIT = re.compile(r"(?<=[.;!?])\s+|\n+")
_TOKEN = re.compile(r"[a-z0-9]+|,")
_TERM_TOKEN = re.compile(r"[a-z0-9]+\*?")


def _normalize(text: str) -> str:
    t = text.lower().translate(_APOSTROPHES)
    t = t.replace("can't", "can not").replace("won't", "will not").replace("cannot", "can not")
    t = re.sub(r"n't\b", " not", t)
    return re.sub(r"[-_/]", " ", t)


def _base(token: str) -> str:
    """Crude plural fold applied to terms and text alike, so it only has to be consistent."""
    if len(token) > 4 and token.endswith(("xes", "ches", "shes", "sses")):
        return token[:-2]
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


@dataclass(frozen=True)
class _Sentence:
    original: str
    tokens: tuple[str, ...]
    bases: tuple[str, ...]
    index: dict[str, tuple[int, ...]]


@dataclass(frozen=True)
class Prepared:
    sentences: tuple[_Sentence, ...]


def prepare(text: str) -> Prepared:
    """Split into sentences and tokens once so many organs can be checked cheaply."""
    sentences = []
    for original in _SENTENCE_SPLIT.split(text.strip()):
        if not original.strip():
            continue
        tokens = tuple(_TOKEN.findall(_normalize(original)))
        bases = tuple(_base(t) for t in tokens)
        positions: dict[str, list[int]] = {}
        for i, b in enumerate(bases):
            positions.setdefault(b, []).append(i)
        sentences.append(_Sentence(original.strip(), tokens, bases, {k: tuple(v) for k, v in positions.items()}))
    return Prepared(tuple(sentences))


@lru_cache(maxsize=4096)
def _compile_term(term: str) -> tuple[tuple[str, bool], ...]:
    """(token, is_prefix) pairs; plural-folded unless the token is a prefix pattern."""
    out = []
    for raw in _TERM_TOKEN.findall(_normalize(term)):
        if raw.endswith("*"):
            out.append((raw[:-1], True))
        else:
            out.append((_base(raw), False))
    return tuple(out)


def _find(sentence: _Sentence, term: str) -> list[tuple[int, int]]:
    spec = _compile_term(term)
    n = len(spec)
    if n == 0:
        return []
    first, first_prefix = spec[0]
    if first_prefix:
        starts = [i for i, t in enumerate(sentence.tokens) if t.startswith(first)]
    else:
        starts = list(sentence.index.get(first, ()))
    hits = []
    for i in starts:
        if i + n > len(sentence.tokens):
            continue
        ok = True
        for j in range(1, n):
            token, prefix = spec[j]
            actual = sentence.tokens[i + j]
            if actual == "," or not (actual.startswith(token) if prefix else sentence.bases[i + j] == token):
                ok = False
                break
        if ok:
            hits.append((i, i + n))
    return hits


def _classify(sentence: _Sentence, start: int, end: int) -> tuple[str, str]:
    """Return ("present" | "negated" | "aspirational" | "neutral", cue) for the match at [start, end)."""
    toks = sentence.tokens
    seen = 0
    i = start - 1
    while i >= 0 and seen < _LOOKBACK:
        tok = toks[i]
        i -= 1
        if tok == ",":
            continue
        seen += 1
        if tok in _CONTRAST:
            break
        if tok == "not" and i + 2 < len(toks) and toks[i + 2] == "only":
            continue  # "not only X but also Y" asserts X
        if tok in _NEG_PRE:
            return "negated", tok
        if tok in _NEUTRAL_PRE:
            return "neutral", tok
        if tok in _ASPIRE_PRE:
            return "aspirational", tok
        if tok in _NEEDS and i + 2 < len(toks) and toks[i + 2] in _NEEDS_THEN:
            return "aspirational", tok
        if i >= 0 and (toks[i], tok) in _ASPIRE_PRE_BIGRAMS:
            return "aspirational", f"{toks[i]} {tok}"
    for offset in range(1, _LOOKAHEAD_ASPIRE + 1):
        j = end + offset - 1
        if j >= len(toks) or toks[j] == ",":
            break
        tok = toks[j]
        if offset <= _LOOKAHEAD_NEG and tok in _NEG_POST:
            nxt = toks[j + 1] if j + 1 < len(toks) else ""
            if tok == "not" and nxt in _NEUTRAL_AFTER_NOT:
                return "neutral", "not " + nxt
            if not (tok == "not" and nxt in _NOT_NEGATING_NEXT):
                return "negated", tok
        if tok in _ASPIRE_POST:
            return "aspirational", tok
    return "present", ""


def term_occurs(prepared: Prepared, terms: tuple[str, ...]) -> list[str]:
    """Terms that occur anywhere, ignoring negation. Used for routing and applicability."""
    return [t for t in terms if any(_find(s, t) for s in prepared.sentences)]


def observe_organ(text: Union[str, Prepared], organ: Organ) -> dict:
    """Observe one organ in ``text`` (a string, or the result of :func:`prepare`)."""
    prepared = prepare(text) if isinstance(text, str) else text
    if organ.applies_if and not term_occurs(prepared, organ.applies_if):
        return {"status": "NOT_APPLICABLE", "matched_evidence": [], "cues": [], "excerpt": ""}

    present: list[tuple[str, str]] = []     # (term, excerpt)
    negated: list[tuple[str, str, str]] = []  # (term, cue, excerpt)
    aspirational: list[tuple[str, str, str]] = []
    for sentence in prepared.sentences:
        for term in organ.evidence_any:
            for start, end in _find(sentence, term):
                kind, cue = _classify(sentence, start, end)
                excerpt = sentence.original[:_EXCERPT_CHARS]
                if kind == "neutral":
                    continue
                if kind == "present":
                    present.append((term, excerpt))
                elif kind == "negated":
                    negated.append((term, cue, excerpt))
                else:
                    aspirational.append((term, cue, excerpt))

    if present and negated:
        status = "CONFLICTING"
        terms = sorted({t for t, _ in present} | {t for t, _, _ in negated})
        cues = sorted({c for _, c, _ in negated})
        excerpt = negated[0][2]
    elif present:
        status, terms, cues, excerpt = "PRESENT", sorted({t for t, _ in present}), [], present[0][1]
    elif negated or aspirational:
        status = "ABSENT_CONFIRMED"
        hits = negated + aspirational
        terms = sorted({t for t, _, _ in hits})
        cues = sorted({c for _, c, _ in hits})
        excerpt = hits[0][2]
    else:
        status, terms, cues, excerpt = "MISSING", [], [], ""
    return {"status": status, "matched_evidence": terms, "cues": cues, "excerpt": excerpt}
