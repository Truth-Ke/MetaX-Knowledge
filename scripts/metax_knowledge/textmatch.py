"""Shared lexical analysis and field scoring for native and compat search engines.

The helper is deliberately offline and corpus-statistical: query terms are
weighted by inverse document frequency over the indexed cards, CJK text is
matched through informative character fragments, and a minimum matched-weight
coverage prevents a single generic token (e.g. a language name or an unknown
identifier's companion word) from returning the whole corpus.
"""

from __future__ import annotations

import math
import re

TEXT_TOKEN_RE = re.compile(r"[A-Za-z0-9_+./:-]+|[\u4e00-\u9fff]+")
ASCII_TOKEN_RE = re.compile(r"^[A-Za-z0-9_+./:-]+$")
CJK_HARD_STOP = frozenset("的了吗呢吧啊呀么")
CJK_SOFT_STOP = frozenset(
    "是在和与及或而且并也都就还又很更最这那其之等个些一下上中里到从向给让使由按以于对把被将有无不可要会请什怎哪谁何为如"
)
CJK_STOPWORDS = frozenset({
    "什么", "怎么", "如何", "为何", "怎样", "怎么办", "哪些", "哪个", "哪里",
    "是否", "能否", "可否", "请问", "一下", "我们", "你们", "它们", "这个",
    "那个", "这些", "那些", "以及", "或者", "但是", "因为", "所以", "如果",
    "然后", "现在", "已经", "还是", "其中", "为什么", "有多少", "有没有",
    "是什么", "什么意思", "怎么回事", "怎么样", "多少", "几个", "介绍", "说明",
})

FIELD_ORDER = (
    "symbol", "alias_exact", "alias", "title", "description",
    "tags", "constraints", "body", "id",
)
# Coverage/gating knobs: unknown query terms must not be drowned out by a
# generic companion word, while a strong domain term can still anchor a match
# when the rest of a natural-language question is paraphrased.
MIN_COVERAGE = 0.35
UNKNOWN_IDENTIFIER_RATIO = 0.75
STRONG_TERM_IDF = math.log(6.0) + 0.5
ANCHOR_TERM_IDF = 1.7
CJK_CHAR_WEIGHT = 1.0
CJK_LONG_SCORE_SCALE = 0.75
ASCII_PHRASE_BONUS = 5.0


def _is_ident_char(ch: str) -> bool:
    return bool(ch) and ch.isascii() and (ch.isalnum() or ch == "_")


def ascii_term_present(term: str, text: str) -> bool:
    """Boundary-aware ASCII token match (identifier chars block partial hits)."""
    if not term or not text:
        return False
    term = term.lower()
    start = 0
    n = len(text)
    m = len(term)
    while True:
        idx = text.find(term, start)
        if idx < 0:
            return False
        before = text[idx - 1] if idx > 0 else ""
        after = text[idx + m] if idx + m < n else ""
        if not _is_ident_char(before) and not _is_ident_char(after):
            return True
        start = idx + 1


def cjk_ignored_token(tok: str) -> bool:
    if len(tok) == 1 or tok in CJK_STOPWORDS:
        return True
    if len(tok) == 2 and (
        any(ch in CJK_HARD_STOP for ch in tok) or all(ch in CJK_SOFT_STOP for ch in tok)
    ):
        return True
    return False


def cjk_fragments(tok: str) -> list[tuple[int, str]]:
    """Overlapping informative 2-char fragments with offsets (len >= 3)."""
    if len(tok) < 3:
        return []
    out: list[tuple[int, str]] = []
    seen: set[str] = set()
    for offset in range(len(tok) - 1):
        frag = tok[offset:offset + 2]
        if frag in seen or frag in CJK_STOPWORDS:
            continue
        if any(ch in CJK_HARD_STOP for ch in frag) or all(ch in CJK_SOFT_STOP for ch in frag):
            continue
        seen.add(frag)
        out.append((offset, frag))
    return out


def identifier_like(raw: str) -> bool:
    """Code/name-like token: mixed case or identifier punctuation."""
    if any(ch.isupper() for ch in raw):
        return True
    return any(ch in raw for ch in "_:/.")


class AsciiUnit:
    __slots__ = ("term", "weight", "identifier_like", "unknown")

    def __init__(self, term: str, weight: float, identifier_like_flag: bool, unknown: bool = False):
        self.term = term
        self.weight = weight
        self.identifier_like = identifier_like_flag
        self.unknown = unknown


class CjkUnit:
    __slots__ = ("kind", "text", "weight", "fragments", "effective")

    def __init__(self, kind: str, text: str, weight: float, fragments=(), effective=None):
        self.kind = kind
        self.text = text
        self.weight = weight
        self.fragments = list(fragments)
        self.effective = effective or set()


def idf_from_df(df: int, total: int) -> float:
    if total <= 0:
        return 1.0
    return max(0.5, math.log((total + 1.0) / (df + 1.0)) + 0.5)


class QueryPlan:
    """Tokenize a query and compute corpus-relative IDF weights once."""

    def __init__(self, query: str, texts: list[str] | None = None):
        self.raw_query = query.strip()
        self.query = self.raw_query.lower()
        self.texts = texts
        self.total_cards = len(texts) if texts is not None else 0
        self._df_cache: dict[str, int] = {}
        self.ascii_units: list[AsciiUnit] = []
        self.cjk_units: list[CjkUnit] = []
        self.ascii_phrases: list[tuple[str, float]] = []
        self._build()

    # -- corpus statistics -------------------------------------------------
    def df(self, term: str, *, cjk: bool = False) -> int:
        key = ("c" if cjk else "a") + ":" + term
        if key in self._df_cache:
            return self._df_cache[key]
        if self.texts is None:
            value = 0
        elif cjk:
            value = sum(1 for text in self.texts if term in text)
        else:
            value = sum(1 for text in self.texts if ascii_term_present(term, text))
        self._df_cache[key] = value
        return value

    def idf(self, term: str, *, cjk: bool = False) -> float:
        if self.texts is None:
            return 1.0
        return idf_from_df(self.df(term, cjk=cjk), self.total_cards)

    # -- query analysis ----------------------------------------------------
    def _expand_ascii(self, raw: str) -> list[tuple[str, bool]]:
        """Split slash lists and unknown hyphen compounds into searchable terms."""
        # Slash-separated lists (W8A8/W4A8, xcore/PCIe/NVLink, C++/PyTorch);
        # keep A/A style single-letter pairs intact.
        if "/" in raw:
            parts = raw.split("/")
            if len(parts) > 1 and all(len(p) >= 2 and ASCII_TOKEN_RE.match(p) for p in parts):
                out: list[tuple[str, bool]] = []
                for part in parts:
                    out.extend(self._expand_single(part))
                return out
        return self._expand_single(raw)

    def _expand_single(self, raw: str) -> list[tuple[str, bool]]:
        low = raw.lower()
        if "-" in raw and self.df(low) == 0:
            parts = raw.split("-")
            if len(parts) > 1 and all(len(p) >= 2 and ASCII_TOKEN_RE.match(p) for p in parts):
                return [(p.lower(), identifier_like(p)) for p in parts]
        return [(low, identifier_like(raw))]

    def _add_ascii(self, raw: str) -> None:
        for term, ident in self._expand_ascii(raw):
            if not term or term in {u.term for u in self.ascii_units}:
                continue
            unknown = self.texts is not None and self.df(term) == 0
            self.ascii_units.append(AsciiUnit(term, self.idf(term), ident, unknown))

    def _analyze_cjk(self, tok: str) -> None:
        if cjk_ignored_token(tok):
            return
        if len(tok) == 2:
            weight = 2.0 * CJK_CHAR_WEIGHT
            self.cjk_units.append(CjkUnit("short", tok, weight))
            return
        frags = cjk_fragments(tok)
        if not frags:
            return
        effective: set[int] = set()
        fragments: list[tuple[int, str, float]] = []
        for offset, frag in frags:
            effective.update((offset, offset + 1))
            fragments.append((offset, frag, self.idf(frag, cjk=True)))
        # Uniform per-character coverage weight avoids letting accidental
        # cross-word fragments with a rare surface form dominate coverage.
        weight = float(len(effective)) * CJK_CHAR_WEIGHT
        self.cjk_units.append(CjkUnit("long", tok, weight, fragments, effective))

    def _build(self) -> None:
        for raw in TEXT_TOKEN_RE.findall(self.raw_query):
            if ASCII_TOKEN_RE.match(raw):
                self._add_ascii(raw)
            else:
                self._analyze_cjk(raw)
        self.total_weight = (
            sum(u.weight for u in self.ascii_units)
            + sum(u.weight for u in self.cjk_units)
        )
        seen: set[str] = set()
        prev_raw = None
        prev_end = None
        for match in TEXT_TOKEN_RE.finditer(self.raw_query):
            raw = match.group(0)
            if not ASCII_TOKEN_RE.match(raw):
                prev_raw = None
                prev_end = None
                continue
            if (
                prev_raw is not None
                and prev_end is not None
                and self.raw_query[prev_end:match.start()].isspace()
            ):
                phrase = f"{prev_raw.lower()} {raw.lower()}"
                if phrase not in seen:
                    seen.add(phrase)
                    terms = {
                        term.lower()
                        for part in (prev_raw, raw)
                        for term, _ident in self._expand_ascii(part)
                    }
                    pweight = sum(
                        unit.weight for unit in self.ascii_units if unit.term in terms
                    )
                    if pweight > 0:
                        self.ascii_phrases.append((phrase, pweight))
            prev_raw = raw
            prev_end = match.end()


def _field_hits(term: str, fields: dict[str, str], *, cjk: bool) -> list[str]:
    hits: list[str] = []
    for key in FIELD_ORDER:
        text = fields.get(key)
        if not text:
            continue
        if key in ("alias_exact", "symbol"):
            if term and ("\n" + term + "\n") in ("\n" + text + "\n"):
                hits.append(key)
        elif cjk:
            if term in text:
                hits.append(key)
        elif ascii_term_present(term, text):
            hits.append(key)
    return hits


def _field_score(keys: list[str]) -> float:
    # Field evidence tiers, avoiding double counting equivalent compact fields.
    key_set = set(keys)
    score = 0.0
    if key_set & {"symbol", "alias_exact", "alias"}:
        score += 18.0
    if "title" in key_set:
        score += 10.0
    if key_set & {"description", "body", "tags"}:
        score += 4.0
    if "constraints" in key_set:
        score += 4.0
    if "id" in key_set:
        score += 3.0
    return score


def score_fields(plan: QueryPlan, fields: dict[str, str]) -> tuple[float, str | None]:
    """Score one card (pre-lowercased fields) against a prepared query plan."""
    if plan.total_weight <= 0:
        return 0.0, None
    raw_score = 0.0
    matched_weight = 0.0
    matched_ascii_weight = 0.0
    matched_cjk_weight = 0.0
    title_hit = False
    matched_ascii: set[str] = set()
    strong_ascii = False
    anchor_ascii = False
    title_units = 0

    for unit in plan.ascii_units:
        hits = _field_hits(unit.term, fields, cjk=False)
        if not hits:
            continue
        matched_ascii.add(unit.term)
        matched_ascii_weight += unit.weight
        matched_weight += unit.weight
        if unit.weight >= STRONG_TERM_IDF:
            strong_ascii = True
        if unit.weight >= ANCHOR_TERM_IDF and any(
            key in hits for key in ("symbol", "alias_exact", "alias", "title")
        ):
            anchor_ascii = True
        raw_score += unit.weight * _field_score(hits)
        if "title" in hits:
            title_hit = True
            title_units += 1

    unmatched_unknown_weight = sum(
        unit.weight
        for unit in plan.ascii_units
        if unit.unknown and unit.term not in matched_ascii
    )
    if unmatched_unknown_weight > 0 and matched_ascii_weight < UNKNOWN_IDENTIFIER_RATIO * unmatched_unknown_weight:
        return 0.0, None
    has_unknown_identifier = any(
        unit.identifier_like and unit.unknown for unit in plan.ascii_units
    )

    for unit in plan.cjk_units:
        if unit.kind == "short":
            hits = _field_hits(unit.text, fields, cjk=True)
            if not hits:
                continue
            matched_weight += unit.weight
            matched_cjk_weight += unit.weight
            raw_score += unit.weight * _field_score(hits)
            if "title" in hits:
                title_hit = True
                title_units += 1
            continue
        matched_chars: set[int] = set()
        char_quality: dict[int, float] = {}
        desc_fragments = 0
        unit_title_hit = False
        phrase_hits = _field_hits(unit.text, fields, cjk=True)
        for offset, frag, _weight in unit.fragments:
            hits = _field_hits(frag, fields, cjk=True)
            if not hits:
                continue
            if "description" in hits:
                desc_fragments += 1
            quality = _field_score(hits)
            matched_chars.update((offset, offset + 1))
            for pos in (offset, offset + 1):
                if pos not in char_quality or quality > char_quality[pos]:
                    char_quality[pos] = quality
            if "title" in hits:
                title_hit = True
                unit_title_hit = True
        if not matched_chars:
            continue
        if len(matched_chars) * 2 < len(unit.effective):
            continue
        unit_matched_weight = float(len(matched_chars)) * CJK_CHAR_WEIGHT
        matched_weight += unit_matched_weight
        matched_cjk_weight += unit_matched_weight
        raw_score += sum(char_quality.get(pos, 0.0) for pos in matched_chars) * CJK_CHAR_WEIGHT * CJK_LONG_SCORE_SCALE
        raw_score += 1.5 * desc_fragments
        if phrase_hits:
            raw_score += _field_score(phrase_hits)
        if unit_title_hit:
            title_units += 1

    for phrase, pweight in plan.ascii_phrases:
        if _field_hits(phrase, fields, cjk=False):
            raw_score += ASCII_PHRASE_BONUS * pweight

    if raw_score <= 0 or matched_weight <= 0:
        return 0.0, None
    if has_unknown_identifier and plan.cjk_units and matched_cjk_weight <= 0:
        return 0.0, None
    coverage = matched_weight / plan.total_weight
    if coverage < MIN_COVERAGE and not ((strong_ascii or anchor_ascii) and coverage > 0):
        return 0.0, None
    raw_score += 6.0 * title_units
    score = (raw_score / plan.total_weight) * (0.5 + 0.5 * coverage)
    return score, ("title" if title_hit else "body")
