"""Shared lexical analysis and field scoring for native and compat search engines.

The scorer is an offline, corpus-statistical BM25F variant:

* Each field has its own weight ``w_f`` and length-normalization slope
  ``b_f``.  Structured reference fields (symbol/alias/title/tags) use very
  small ``b_f`` values so they are essentially length-independent, while
  ``body`` uses a deliberately high ``b_body`` so long summary cards cannot
  dominate through sheer length.
* Term frequencies are pre-saturated per field and normalized to ``[0, 1)``;
  fields are combined with a DisjunctionMax-style bounded sum so a ``body``
  match can never outrank a ``title``/``alias``/``symbol`` match.
* Corpus statistics use the non-negative Lucene BM25 IDF over the filtered
  visible subset passed to :class:`QueryPlan`.
* CJK text is matched through informative character bigrams weighted by
  their own fragment IDF, with same-field coverage and body proximity checks.
* Code identifiers are indexed and matched both as the original full token
  and as split sub-tokens (camelCase/snake_case/digit boundaries) at a
  discounted weight.
"""

from __future__ import annotations

import math
import re
from collections import Counter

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

# Pre-saturated BM25F field weights and length-normalization slopes.
FIELD_WEIGHTS = {
    "symbol": 4.5,
    "alias_exact": 4.5,
    "alias": 3.6,
    "title": 2.8,
    "description": 1.6,
    "tags": 2.0,
    "constraints": 1.6,
    "body": 1.0,
    "id": 1.4,
}
FIELD_B = {
    "symbol": 0.10,
    "alias_exact": 0.10,
    "alias": 0.15,
    "title": 0.20,
    "description": 0.30,
    "tags": 0.25,
    "constraints": 0.25,
    "body": 0.75,
    "id": 0.15,
}
DEFAULT_AVG_LENGTHS = {
    "symbol": 6.0,
    "alias_exact": 6.0,
    "alias": 8.0,
    "title": 12.0,
    "description": 30.0,
    "tags": 4.0,
    "constraints": 8.0,
    "body": 120.0,
    "id": 5.0,
}
FIELD_TO_TIER = {
    "alias_exact": "alias",
    "alias": "alias",
    "symbol": "symbol",
    "title": "title",
    "tags": "tag",
    "description": "description",
    "constraints": "constraints",
    "id": "id",
    "body": "body",
}
TIER_ORDER = ("alias", "symbol", "title", "tag", "description", "constraints", "id", "body")

# Coverage/gating knobs: unknown query terms must not be drowned out by a
# generic companion word, while a strong domain term can still anchor a match
# when the rest of a natural-language question is paraphrased.
MIN_COVERAGE = 0.35
ANCHOR_MIN_COVERAGE = 0.25
UNKNOWN_IDENTIFIER_RATIO = 0.75
STRONG_TERM_IDF = math.log(6.0) + 0.5
ANCHOR_TERM_IDF = 1.7
BILINGUAL_ANCHOR_COVERAGE_CREDIT = 0.5
CJK_CHAR_WEIGHT = 1.0
CJK_LONG_SCORE_SCALE = 0.75
CJK_LONG_COVERAGE = 0.5
ASCII_PHRASE_BONUS = 5.0
PHRASE_QUALITY_BONUS = 0.20
PHRASE_SCORE_BONUS = 0.80
BM25_K1 = 1.2
DISM_MULT = 0.45
PROFILE_MAX = FIELD_WEIGHTS["alias_exact"]  # 4.5: theoretical alias_exact tier
QUALITY_MULTI_FIELD_MAX = 1.6
EXACT_CASE_MATCH_BOOST = 1.18
CASE_BOOST_FIELDS = frozenset({"alias", "title", "description", "tags", "constraints", "id", "body"})
SUBTOKEN_MATCH_WEIGHT = 0.55
SUBTOKEN_MIN_COVERAGE = 0.5
FIELD_TF_CAP_BODY = 12
FIELD_TF_CAP_STRUCTURED = 2
IDF_FLOOR = 0.15
HIGH_IDF_ANCHOR = 2.2
MISSING_ANCHOR_PENALTY = 0.45

# Body proximity window (characters around the densest cluster of matched
# CJK fragments).  WINDOW is the dense-cluster reference; HARD_SPAN bounds
# how far apart fragments may still cooperate at all.
CJK_BODY_WINDOW_MIN = 20
CJK_BODY_WINDOW_FACTOR = 4
CJK_BODY_HARD_SPAN_MIN = 500
CJK_BODY_HARD_SPAN_FACTOR = 32
CJK_BODY_CLUSTER_RATIO = 0.6

# Normalized score bands: exact full-query matches occupy [0.88, 1.0] and
# lexical matches stay at or below 0.85.
LEXICAL_CEILING = 0.85
EXACT_BAND = {
    "alias": (0.96, 0.04),
    "symbol": (0.94, 0.04),
    "title": (0.91, 0.03),
    "tag": (0.88, 0.03),
}
LEGACY_EXACT_SCORE = {"alias": 100.0, "symbol": 90.0, "title": 70.0, "tag": 65.0}

# An alias shared by this many cards in the filtered candidate set is a
# generic topic tag rather than a card identity; it keeps normal BM25F alias
# scoring but loses the exact-alias top-tier bonus.
GENERIC_ALIAS_DF = 4

PRUNE_TOP_FLOOR = 0.15
PRUNE_TOP5_FLOOR = 0.28
PRUNE_MID_FLOOR = 0.68
PRUNE_DEEP_FLOOR = 0.85
PRUNE_SINGLE_FLOOR = 0.12
PRUNE_CLIFF_RATIO = 0.52
PRUNE_CLIFF_TOP_CAP = 0.50
ABS_MIN_SCORE = 0.09
CJK_PHRASE_BONUS = 0.15

_MD_LINK_TARGET_RE = re.compile(r"\]\([^)\n]+\)")
_EVIDENCE_PATH_RE = re.compile(r"sources/(?:evidence|observations|snapshots)/[^\s`'\"<>()]+")
_CODE_TOKEN_RE = re.compile(r"[A-Za-z0-9_+./:-]+")
_CAMEL_SPLIT_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_DIGIT_SPLIT_RE = re.compile(r"(?<=[A-Za-z])(?=[0-9])|(?<=[0-9])(?=[A-Za-z])")
_IDENT_SPLIT_RE = re.compile(r"::|[./_\-]+")


def _clean_body_for_match(body: str) -> str:
    """Strip markdown link URLs and evidence path slugs while keeping visible prose."""
    if not body:
        return ""
    if "](" in body:
        body = _MD_LINK_TARGET_RE.sub("]()", body)
    if "sources/" in body:
        body = _EVIDENCE_PATH_RE.sub("", body)
    return body


def field_token_length(text: str) -> float:
    """Approximate BM25 field length: 1 per ASCII token, 1 per CJK character."""
    if not text:
        return 0.0
    length = 0.0
    for tok in TEXT_TOKEN_RE.findall(text):
        if ASCII_TOKEN_RE.match(tok):
            length += 1.0
        else:
            length += float(len(tok))
    return length


def split_code_identifier(raw: str) -> list[str]:
    """Return the full lowercased identifier plus split sub-tokens.

    Boundaries: camelCase, snake_case, ``::``, ``.``, ``/``, ``-`` and
    letter<->digit transitions.  Sub-tokens shorter than two characters and
    pure numeric parts are discarded (e.g. ``c``/``500`` from ``C500``).
    """
    if not raw or not str(raw).strip():
        return []
    original = str(raw).strip()
    full = original.casefold()
    out: list[str] = [full]
    seen: set[str] = {full}
    for part in _IDENT_SPLIT_RE.split(original):
        if not part:
            continue
        for camel in _CAMEL_SPLIT_RE.split(part):
            camel_low = camel.casefold()
            if len(camel_low) >= 2 and any(ch.isalpha() for ch in camel_low) and camel_low not in seen:
                seen.add(camel_low)
                out.append(camel_low)
            for piece in _DIGIT_SPLIT_RE.split(camel):
                low = piece.casefold()
                if len(low) < 2:
                    continue
                if not any(ch.isalpha() for ch in low):
                    continue
                if low not in seen:
                    seen.add(low)
                    out.append(low)
    return out


def expand_code_subtokens(text: str) -> str:
    """Space-joined split sub-tokens for every identifier-like token in text."""
    if not text:
        return ""
    out: list[str] = []
    seen: set[str] = set()
    for tok in _CODE_TOKEN_RE.findall(text):
        parts = split_code_identifier(tok)
        if len(parts) <= 1:
            continue
        for part in parts[1:]:
            if part not in seen:
                seen.add(part)
                out.append(part)
        # Compound snake_case identifiers also expose their trailing two-part
        # sub-identifier (e.g. enable_memory_saver -> memory_saver).
        if "_" in tok:
            pieces = [piece for piece in tok.split("_") if piece]
            if len(pieces) >= 2:
                suffix = (pieces[-2] + "_" + pieces[-1]).casefold()
                if len(suffix) >= 3 and any(ch.isalpha() for ch in suffix) and suffix not in seen:
                    seen.add(suffix)
                    out.append(suffix)
    return " ".join(out)


def _numeric_unit_token(term: str) -> bool:
    """Measurement token like 450W / 250W / 64KiB (not a code identifier)."""
    return bool(re.fullmatch(r"\d+(?:\.\d+)?[a-z]{1,3}", term or ""))


def _numeric_unit_spaced(term: str) -> str | None:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)([a-z]{1,3})", term or "")
    return f"{match.group(1)} {match.group(2)}" if match else None


def _count_term(term: str, text: str, *, cjk: bool, cap: int = 12) -> int:
    if not term or not text:
        return 0
    if cjk:
        return min(cap, text.count(term))
    term = term.lower()
    count = 0
    start = 0
    n = len(text)
    m = len(term)
    while count < cap:
        idx = text.find(term, start)
        if idx < 0:
            break
        before = text[idx - 1] if idx > 0 else ""
        after = text[idx + m] if idx + m < n else ""
        if not _is_ident_char(before) and not _is_ident_char(after):
            count += 1
        start = idx + 1
    return count


def _field_tf(term: str, text: str, key: str, *, cjk: bool) -> float:
    cap = FIELD_TF_CAP_BODY if key == "body" else FIELD_TF_CAP_STRUCTURED
    return float(max(1, _count_term(term, text, cjk=cjk, cap=cap)))


def _sat_norm(tf: float, field_len: float, avg_len: float, b: float) -> float:
    """Pre-saturated, normalized BM25 term-frequency factor in [0, 1)."""
    if tf <= 0:
        return 0.0
    avg = max(1.0, float(avg_len))
    denom = tf + BM25_K1 * (1.0 - b + b * (float(field_len) / avg))
    if denom <= 0:
        return 0.0
    return min(1.0, tf / denom)


def prune_ranked_scores(
    items: list,
    score_fn,
    *,
    exact_fn=None,
    single_unit: bool = False,
) -> list:
    """Absolute floor + adaptive relative cutoff + score-cliff pruning."""
    if not items:
        return items
    filtered = []
    for item in items:
        if exact_fn is not None and exact_fn(item):
            filtered.append(item)
            continue
        if float(score_fn(item)) < ABS_MIN_SCORE:
            continue
        filtered.append(item)
    items = filtered
    if len(items) <= 2:
        return items
    # Anchor relative threshold to the top non-exact lexical score so exact
    # alias/symbol hits (0.95-1.0) do not artificially crush rank #2-#5.
    ref_top = 0.0
    for item in items:
        if exact_fn is not None and exact_fn(item):
            continue
        ref_top = float(score_fn(item))
        break
    if ref_top <= 0.0:
        ref_top = float(score_fn(items[0]))
    if ref_top <= 0.0:
        return items
    kept = []
    prev_lex = ref_top
    lex_idx = 0
    for item in items:
        if exact_fn is not None and exact_fn(item):
            kept.append(item)
            continue
        score = float(score_fn(item))
        if score < ABS_MIN_SCORE:
            break
        if lex_idx == 0:
            kept.append(item)
            prev_lex = score
            lex_idx = 1
            continue
        if single_unit:
            if lex_idx >= 5 and score < PRUNE_SINGLE_FLOOR * ref_top:
                break
        else:
            if lex_idx < 2:
                floor = PRUNE_TOP_FLOOR
            elif lex_idx < 5:
                floor = PRUNE_TOP5_FLOOR
            elif lex_idx < 10:
                floor = PRUNE_MID_FLOOR
            else:
                floor = PRUNE_DEEP_FLOOR
            if score < floor * ref_top:
                break
            if (
                lex_idx >= 3
                and prev_lex > 0.0
                and (score / prev_lex) < PRUNE_CLIFF_RATIO
                and score < PRUNE_CLIFF_TOP_CAP * ref_top
            ):
                break
        kept.append(item)
        prev_lex = score
        lex_idx += 1
    return kept


def _is_ident_char(ch: str) -> bool:
    return bool(ch) and ch.isascii() and (ch.isalnum() or ch == "_")


def _ascii_term_present_cased(raw_term: str, cased_text: str) -> bool:
    if not raw_term or not cased_text:
        return False
    start = 0
    n = len(cased_text)
    m = len(raw_term)
    while True:
        idx = cased_text.find(raw_term, start)
        if idx < 0:
            return False
        before = cased_text[idx - 1] if idx > 0 else ""
        after = cased_text[idx + m] if idx + m < n else ""
        if not _is_ident_char(before) and not _is_ident_char(after):
            return True
        start = idx + 1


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
    return any(ch in raw for ch in "_:/.-")


class AsciiUnit:
    __slots__ = ("term", "raw", "weight", "scale", "identifier_like", "unknown", "sub_terms")

    def __init__(
        self,
        term: str,
        weight: float,
        identifier_like_flag: bool,
        unknown: bool = False,
        sub_terms=(),
        raw: str = "",
    ):
        self.term = term
        self.raw = raw or term
        self.weight = weight
        self.scale = weight
        self.identifier_like = identifier_like_flag
        self.unknown = unknown
        self.sub_terms = list(sub_terms)


class CjkUnit:
    __slots__ = ("kind", "text", "weight", "scale", "fragments", "effective", "frag_idf_total")

    def __init__(
        self,
        kind: str,
        text: str,
        weight: float,
        fragments=(),
        effective=None,
        scale: float | None = None,
    ):
        self.kind = kind
        self.text = text
        self.weight = weight
        self.scale = weight if scale is None else scale
        self.fragments = list(fragments)
        self.effective = effective or set()
        self.frag_idf_total = sum(float(f[2]) for f in self.fragments)


def is_high_idf_anchor(unit: AsciiUnit) -> bool:
    """Known ALL-CAPS underscore identifier (env-var style) with high IDF.

    Such tokens are distinctive query anchors: a candidate matching the rest
    of the query but missing every anchor is penalized so generic companion
    terms cannot outrank an anchor-matching card.
    """
    raw = unit.raw or ""
    return (
        not unit.unknown
        and unit.identifier_like
        and unit.weight >= HIGH_IDF_ANCHOR
        and "_" in raw
        and any(ch.isupper() for ch in raw)
    )


def idf_from_df(df: int, total: int) -> float:
    """Non-negative Lucene BM25 IDF with a strictly positive floor."""
    if total <= 0:
        return 1.0
    raw = math.log(1.0 + (total - df + 0.5) / (df + 0.5))
    return max(IDF_FLOOR, raw)


class QueryPlan:
    """Tokenize a query and compute corpus-relative IDF weights once."""

    def __init__(
        self,
        query: str,
        texts: list[str] | None = None,
        *,
        field_docs: list[dict] | None = None,
        field_lengths: list[dict[str, float]] | None = None,
    ):
        self.raw_query = query.strip()
        self.query = self.raw_query.lower()
        self.texts = texts
        self.total_cards = len(texts) if texts is not None else 0
        self._df_cache: dict[str, int] = {}
        self.ascii_units: list[AsciiUnit] = []
        self.cjk_units: list[CjkUnit] = []
        self.ascii_phrases: list[tuple[str, float]] = []
        self.avg_lengths = self._compute_avg_lengths(field_docs, field_lengths)
        self._build()
        self.unit_count = len(self.ascii_units) + len(self.cjk_units)
        self.is_single_short = (
            self.unit_count == 1
            and (not self.cjk_units or self.cjk_units[0].kind == "short")
        )
        self.total_weight = (
            sum(u.weight for u in self.ascii_units)
            + sum(u.weight for u in self.cjk_units)
        )
        self.s_max = (
            sum(u.scale for u in self.ascii_units)
            + sum(u.scale for u in self.cjk_units)
            + sum(PHRASE_QUALITY_BONUS * pweight for _, pweight in self.ascii_phrases)
        )

    def _compute_avg_lengths(self, field_docs, field_lengths=None) -> dict[str, float]:
        if field_lengths is not None:
            lengths = list(field_lengths)
            count = len(lengths)
            if not count:
                return dict(DEFAULT_AVG_LENGTHS)
            out: dict[str, float] = {}
            for field in FIELD_ORDER:
                total = 0.0
                for doc in lengths:
                    if isinstance(doc, dict):
                        total += float(doc.get(field, 0.0))
                avg = total / count
                out[field] = max(1.0, avg) if avg > 0 else DEFAULT_AVG_LENGTHS[field]
            return out
        if not field_docs:
            return dict(DEFAULT_AVG_LENGTHS)
        docs = list(field_docs)
        count = len(docs)
        out: dict[str, float] = {}
        for field in FIELD_ORDER:
            total = 0.0
            for doc in docs:
                if isinstance(doc, dict):
                    total += field_token_length(str(doc.get(field) or ""))
            avg = total / count if count else 0.0
            out[field] = max(1.0, avg) if avg > 0 else DEFAULT_AVG_LENGTHS[field]
        return out

    def normalize(self, raw_score: float) -> float:
        if self.s_max <= 0:
            return 0.0
        return max(0.0, min(1.0, float(raw_score) / self.s_max))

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
    def _expand_ascii(self, raw: str) -> list[str]:
        """Split slash lists and unknown hyphen compounds into searchable parts."""
        # Slash-separated lists (W8A8/W4A8, xcore/PCIe/NVLink, C++/PyTorch);
        # keep A/A style single-letter pairs intact.
        if "/" in raw:
            parts = raw.split("/")
            if len(parts) > 1 and all(len(p) >= 2 and ASCII_TOKEN_RE.match(p) for p in parts):
                out: list[str] = []
                for part in parts:
                    out.extend(self._expand_single_raw(part))
                return out
        return self._expand_single_raw(raw)

    def _expand_single_raw(self, raw: str) -> list[str]:
        # Hyphenated identifiers stay as one full-token unit; their parts are
        # available as discounted sub-tokens (and an unknown full identifier
        # still triggers the unknown-identifier rejection).
        return [raw]

    def _add_ascii(self, raw: str) -> None:
        for part in self._expand_ascii(raw):
            term = part.lower()
            if not term or term in {u.term for u in self.ascii_units}:
                continue
            unknown = self.texts is not None and self.df(term) == 0
            pieces = split_code_identifier(part)
            subs = [p for p in pieces[1:] if p != term]
            ident = identifier_like(part)
            self.ascii_units.append(AsciiUnit(term, self.idf(term), ident, unknown, subs, raw=part))

    def _analyze_cjk(self, tok: str) -> None:
        if cjk_ignored_token(tok):
            return
        if len(tok) == 2:
            weight = self.idf(tok, cjk=True) if self.texts is not None else 2.0 * CJK_CHAR_WEIGHT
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
        self.cjk_units.append(
            CjkUnit(
                "long", tok, weight, fragments, effective,
                scale=weight * CJK_LONG_SCORE_SCALE,
            )
        )

    def _build(self) -> None:
        for raw in TEXT_TOKEN_RE.findall(self.raw_query):
            if ASCII_TOKEN_RE.match(raw):
                self._add_ascii(raw)
            else:
                self._analyze_cjk(raw)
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
                        part.lower()
                        for part in (prev_raw, raw)
                        for part in self._expand_ascii(part)
                    }
                    pweight = sum(
                        unit.weight for unit in self.ascii_units if unit.term in terms
                    )
                    if pweight > 0:
                        self.ascii_phrases.append((phrase, pweight))
            prev_raw = raw
            prev_end = match.end()


# ---------------------------------------------------------------------------
# Field matching and scoring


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


def _ascii_field_matches(
    term: str,
    fields: dict[str, str],
    *,
    raw_term: str | None = None,
) -> dict[str, tuple[float, float]]:
    """Map field -> (tf, factor) for raw (1.0) and sub-token (0.55) matches.

    ``alias_exact`` and ``symbol`` are line-oriented reference fields: raw
    matching requires the full line to equal the term; partial identifier and
    natural-word matches flow through the discounted ``*_sub`` fields.
    A mixed/upper-case query token that matches original casing in a metadata
    field receives a small case-preserving identifier boost.
    """
    matches: dict[str, tuple[float, float]] = {}
    if not term:
        return matches
    wants_case = bool(raw_term) and any(ch.isupper() for ch in raw_term)
    for key in FIELD_ORDER:
        text = fields.get(key)
        if text:
            if key in ("alias_exact", "symbol"):
                lines = [line for line in text.split("\n") if line.strip()]
                exact_hits = sum(1 for line in lines if line.strip() == term)
                if exact_hits:
                    matches[key] = (float(max(1, min(FIELD_TF_CAP_STRUCTURED, exact_hits))), 1.0)
                    continue
            elif ascii_term_present(term, text) or (
                _numeric_unit_spaced(term) is not None
                and ascii_term_present(_numeric_unit_spaced(term), text)
            ):
                factor = 1.0
                if wants_case and key in CASE_BOOST_FIELDS:
                    cased = fields.get(key + "_cased")
                    if cased and _ascii_term_present_cased(raw_term or term, cased):
                        factor = EXACT_CASE_MATCH_BOOST
                if ascii_term_present(term, text):
                    tf = _field_tf(term, text, key, cjk=False)
                else:
                    spaced = _numeric_unit_spaced(term)
                    tf = _field_tf(spaced, text, key, cjk=False)
                matches[key] = (tf, factor)
                continue
        sub_text = fields.get(key + "_sub")
        if sub_text and ascii_term_present(term, sub_text):
            matches[key] = (_field_tf(term, sub_text, key, cjk=False), SUBTOKEN_MATCH_WEIGHT)
    return matches


def _cjk_field_hits(term: str, text: str, key: str) -> bool:
    if not text or not term:
        return False
    if key in ("alias_exact", "symbol"):
        return ("\n" + term + "\n") in ("\n" + text + "\n")
    return term in text


def _cjk_field_matches(term: str, fields: dict[str, str], *, body_factor: float = 1.0) -> dict[str, tuple[float, float]]:
    matches: dict[str, tuple[float, float]] = {}
    if not term:
        return matches
    for key in FIELD_ORDER:
        text = fields.get(key)
        if not text:
            continue
        if _cjk_field_hits(term, text, key):
            tf = _field_tf(term, text, key, cjk=True)
            factor = body_factor if key == "body" else 1.0
            matches[key] = (float(tf), factor)
    return matches


def _combined_field_score(
    matches: dict[str, tuple[float, float]],
    fields: dict[str, str],
    plan: QueryPlan,
) -> tuple[float, str | None, set[str]]:
    """DisjunctionMax-friendly bounded sum over matched fields."""
    if not matches:
        return 0.0, None, set()
    vals: list[tuple[float, str]] = []
    for key in FIELD_ORDER:
        if key not in matches:
            continue
        tf, factor = matches[key]
        text = fields.get(key) or ""
        avg = plan.avg_lengths.get(key, DEFAULT_AVG_LENGTHS.get(key, 1.0))
        sat = _sat_norm(tf, field_token_length(text), avg, FIELD_B[key])
        val = FIELD_WEIGHTS[key] * sat * factor
        if val > 0:
            vals.append((val, key))
    if not vals:
        return 0.0, None, set()
    vals.sort(key=lambda item: (-item[0], FIELD_ORDER.index(item[1])))
    top = vals[0][0]
    rest = sum(v for v, _ in vals[1:])
    return top + DISM_MULT * rest, vals[0][1], {key for _, key in vals}


def _tier_basis_from_fields(field_keys) -> set[str]:
    return {FIELD_TO_TIER[f] for f in field_keys if f in FIELD_TO_TIER}


def alias_cardinality(alias_lists) -> dict[str, int]:
    """Count cards per normalized alias across the filtered candidate set."""
    df: Counter = Counter()
    for aliases in alias_lists:
        seen = {str(a).strip().casefold() for a in (aliases or []) if str(a).strip()}
        for alias in seen:
            df[alias] += 1
    return df


def exact_match_kind(
    query: str,
    fields: dict[str, str],
    *,
    alias_df: dict[str, int] | None = None,
) -> str | None:
    """Detect full-query exact alias/symbol/title/tag matches."""
    q = (query or "").strip().casefold()
    if not q:
        return None
    tokens = TEXT_TOKEN_RE.findall(q)
    if tokens and not any(
        ASCII_TOKEN_RE.match(tok) or not cjk_ignored_token(tok) for tok in tokens
    ):
        return None
    alias_lines = fields.get("alias_exact") or ""
    if any(q == line.strip() for line in alias_lines.split("\n") if line.strip()):
        df = alias_df.get(q, 1) if alias_df is not None else 1
        if df < GENERIC_ALIAS_DF:
            return "alias"
    symbol_lines = fields.get("symbol") or ""
    if any(q == line.strip() for line in symbol_lines.split("\n") if line.strip()):
        return "symbol"
    if q == (fields.get("title") or "").strip():
        return "title"
    tag_tokens = set((fields.get("tags") or "").split())
    if q in tag_tokens:
        return "tag"
    return None


def compose_normalized_score(
    s_lex: float,
    exact_kind: str | None = None,
    verification_mult: float = 1.0,
) -> float:
    """Fuse lexical score and exact tier into [0, 1] with an exact-score band."""
    s_lex = max(0.0, min(1.0, float(s_lex)))
    mult = max(0.0, float(verification_mult))
    if exact_kind in EXACT_BAND:
        base, width = EXACT_BAND[exact_kind]
        factor = 1.0 if exact_kind in ("alias", "symbol") else mult
        return max(0.0, min(1.0, base + width * min(1.0, s_lex * factor)))
    return max(0.0, min(1.0, LEXICAL_CEILING * min(1.0, s_lex * mult)))


def _body_cjk_coverage(unit: CjkUnit, body: str) -> tuple[dict, float, float]:
    """Return body fragment coverage, proximity factor, and hard-span status.

    Returns ``(info, proximity_factor, max_cluster_chars)`` where ``info``
    contains ``chars`` (allowed covered token offsets), ``qualifies``,
    ``matched_fragments`` and ``phrase``.
    """
    effective = unit.effective
    eff_len = max(1, len(effective))
    threshold = (eff_len + 1) // 2  # ceil(50%)
    window = max(CJK_BODY_WINDOW_MIN, CJK_BODY_WINDOW_FACTOR * len(unit.text))
    hard_span = max(CJK_BODY_HARD_SPAN_MIN, CJK_BODY_HARD_SPAN_FACTOR * len(unit.text))
    phrase_present = unit.text in body
    occurrences: list[tuple[int, int, str, float]] = []
    matched_frags: list[tuple[int, str, float]] = []
    for offset, frag, frag_idf in unit.fragments:
        start = 0
        found = False
        while True:
            idx = body.find(frag, start)
            if idx < 0:
                break
            found = True
            occurrences.append((idx, offset, frag, frag_idf))
            start = idx + 1
        if found:
            matched_frags.append((offset, frag, frag_idf))
    if phrase_present:
        chars = set(effective)
        return (
            {
                "qualifies": True,
                "chars": chars,
                "phrase": True,
                "matched_fragments": matched_frags,
                "total_cov": len(chars),
                "cluster_cov": len(chars),
            },
            1.0,
            len(chars),
        )
    if not occurrences:
        return {"qualifies": False, "chars": set(), "phrase": False, "matched_fragments": [], "total_cov": 0, "cluster_cov": 0}, 1.0, 0

    def window_chars(start: int, width: int) -> set[int]:
        chars: set[int] = set()
        for pos, off, _frag, _idf in occurrences:
            if start <= pos <= start + width:
                chars.update((off, off + 1))
        return chars & effective

    all_chars: set[int] = set()
    for _pos, off, _frag, _idf in occurrences:
        all_chars.update((off, off + 1))
    all_chars &= effective
    total_cov = len(all_chars)
    span = max(pos for pos, *_ in occurrences) - min(pos for pos, *_ in occurrences) if len(occurrences) > 1 else 0

    best_window: set[int] = set()
    for pos, *_ in occurrences:
        cand = window_chars(pos, window)
        if len(cand) > len(best_window):
            best_window = cand
    cluster_cov = len(best_window)

    best_hard: set[int] = set()
    for pos, *_ in occurrences:
        cand = window_chars(pos, hard_span)
        if len(cand) > len(best_hard):
            best_hard = cand
    hard_cov = len(best_hard)

    qualifies = total_cov >= threshold
    if qualifies and span > hard_span:
        # Fragments spread across a very large body must still allow a dense
        # hard-span cluster to carry the match; this rejects accidental
        # bigrams thousands of characters apart.
        if hard_cov < threshold or hard_cov < CJK_BODY_CLUSTER_RATIO * total_cov:
            qualifies = False
    prox_ratio = (cluster_cov / total_cov) if total_cov else 0.0
    prox_factor = 0.5 + 0.5 * max(0.0, min(1.0, prox_ratio))
    allowed_chars = best_hard if (qualifies and span > hard_span) else all_chars
    return (
        {
            "qualifies": qualifies,
            "chars": allowed_chars,
            "phrase": False,
            "matched_fragments": matched_frags,
            "total_cov": total_cov,
            "cluster_cov": cluster_cov,
            "span": span,
        },
        prox_factor if span > hard_span else 1.0,
        max(cluster_cov, total_cov),
    )


def score_fields_detailed(plan: QueryPlan, fields: dict[str, str]) -> tuple[float, str | None, list[str]]:
    """Score one card (pre-lowercased fields) against a prepared query plan.

    Returns ``(raw_bm25f_score, match_level, match_basis)``.
    """
    if plan.total_weight <= 0:
        return 0.0, None, []
    raw_body = fields.get("body")
    if raw_body and ("](" in raw_body or "sources/" in raw_body):
        fields = dict(fields)
        fields["body"] = _clean_body_for_match(raw_body)

    raw_score = 0.0
    matched_weight = 0.0
    matched_ascii_weight = 0.0
    matched_cjk_weight = 0.0
    matched_units = 0
    matched_ascii: set[str] = set()
    anchor_terms = {
        unit.term for unit in plan.ascii_units if is_high_idf_anchor(unit)
    }
    has_high_idf_anchor = plan.unit_count >= 2 and bool(anchor_terms)
    matched_high_idf = False
    tiers: set[str] = set()
    anchor_structural = False   # unit_count <= 2: symbol/alias_exact/alias/title/id
    anchor_strong = False       # unit_count >= 3: alias_exact/symbol/title only
    anchor_credit = 0.0         # bilingual fallback credit for structural anchors

    # Phase 1: ASCII raw (full-token) matches and unknown-identifier guard.
    ascii_raw: dict[int, dict[str, tuple[float, float]]] = {}
    for idx, unit in enumerate(plan.ascii_units):
        matches = _ascii_field_matches(unit.term, fields, raw_term=unit.raw)
        ascii_raw[idx] = matches
        if matches:
            matched_ascii.add(unit.term)
            matched_ascii_weight += unit.weight
            matched_weight += unit.weight
            matched_units += 1
            if unit.term in anchor_terms:
                matched_high_idf = True
    unmatched_unknown_weight = sum(
        unit.weight
        for unit in plan.ascii_units
        if unit.unknown and not _numeric_unit_token(unit.term) and unit.term not in matched_ascii
    )
    if unmatched_unknown_weight > 0 and matched_ascii_weight < UNKNOWN_IDENTIFIER_RATIO * unmatched_unknown_weight:
        return 0.0, None, []
    has_unknown_identifier = any(
        unit.identifier_like and unit.unknown and not _numeric_unit_token(unit.term)
        for unit in plan.ascii_units
    )

    # Phase 2: ASCII field scoring, sub-token fallback for known identifiers.
    for idx, unit in enumerate(plan.ascii_units):
        matches = ascii_raw.get(idx) or {}
        if matches:
            combined, _top, hit_fields = _combined_field_score(matches, fields, plan)
            quality = min(QUALITY_MULTI_FIELD_MAX, combined / PROFILE_MAX)
            raw_score += unit.weight * quality
            tiers.update(_tier_basis_from_fields(hit_fields))
            if unit.weight >= ANCHOR_TERM_IDF:
                if hit_fields & {"symbol", "alias_exact", "alias", "title", "id"}:
                    anchor_structural = True
                if hit_fields & {"symbol", "alias_exact", "title"}:
                    anchor_strong = True
                    if plan.cjk_units:
                        anchor_credit = max(
                            anchor_credit,
                            unit.weight * BILINGUAL_ANCHOR_COVERAGE_CREDIT,
                        )
            continue
        if not unit.sub_terms or unit.unknown or plan.texts is None:
            continue
        sub_total = 0.0
        sub_matched = 0.0
        sub_quality_num = 0.0
        sub_hit_tiers: set[str] = set()
        for sub in unit.sub_terms:
            sub_idf = plan.idf(sub)
            sub_total += sub_idf
            sub_matches = _ascii_field_matches(sub, fields)
            if not sub_matches:
                continue
            combined, _top, hit_fields = _combined_field_score(sub_matches, fields, plan)
            quality = min(QUALITY_MULTI_FIELD_MAX, combined / PROFILE_MAX)
            sub_matched += sub_idf
            sub_quality_num += sub_idf * quality
            sub_hit_tiers.update(_tier_basis_from_fields(hit_fields))
        if sub_total <= 0 or sub_matched <= 0:
            continue
        sub_cov = sub_matched / sub_total
        if sub_cov < SUBTOKEN_MIN_COVERAGE:
            continue
        avg_quality = sub_quality_num / sub_matched
        raw_score += unit.weight * SUBTOKEN_MATCH_WEIGHT * sub_cov * avg_quality
        matched_weight += unit.weight * SUBTOKEN_MATCH_WEIGHT * sub_cov
        matched_units += 1
        tiers.update(sub_hit_tiers)
        if unit.weight >= ANCHOR_TERM_IDF and sub_hit_tiers & {"alias", "symbol", "title"}:
            anchor_strong = True
            anchor_structural = True

    # Phase 3: CJK short (2-char) and long tokens.
    for unit in plan.cjk_units:
        if unit.kind == "short":
            matches = _cjk_field_matches(unit.text, fields)
            if not matches:
                continue
            matched_units += 1
            matched_weight += unit.weight
            matched_cjk_weight += unit.weight
            combined, _top, hit_fields = _combined_field_score(matches, fields, plan)
            quality = min(QUALITY_MULTI_FIELD_MAX, combined / PROFILE_MAX)
            raw_score += unit.weight * quality
            tiers.update(_tier_basis_from_fields(hit_fields))
            if unit.weight >= ANCHOR_TERM_IDF:
                if hit_fields & {"symbol", "alias_exact", "alias", "title", "id"}:
                    anchor_structural = True
                if hit_fields & {"symbol", "alias_exact", "title"}:
                    anchor_strong = True
                    if plan.cjk_units:
                        anchor_credit = max(
                            anchor_credit,
                            unit.weight * BILINGUAL_ANCHOR_COVERAGE_CREDIT,
                        )
            continue

        effective = unit.effective
        if not effective:
            continue
        threshold = (len(effective) + 1) // 2
        qualifying_fields: dict[str, set[int]] = {}
        field_proximity: dict[str, float] = {}
        phrase_fields: set[str] = set()
        # Non-body fields: phrase or same-field fragment coverage.
        for key in FIELD_ORDER:
            if key == "body":
                continue
            text = fields.get(key)
            if not text:
                continue
            if _cjk_field_hits(unit.text, text, key):
                qualifying_fields[key] = set(effective)
                phrase_fields.add(key)
                field_proximity[key] = 1.0
                continue
            matched_chars: set[int] = set()
            for offset, frag, _frag_idf in unit.fragments:
                if _cjk_field_hits(frag, text, key):
                    matched_chars.update((offset, offset + 1))
            matched_chars &= effective
            if len(matched_chars) >= threshold:
                qualifying_fields[key] = matched_chars
                field_proximity[key] = 1.0
        # Body field: proximity-aware coverage.
        body_text = fields.get("body") or ""
        body_prox = 1.0
        if body_text:
            body_info, body_prox, _ = _body_cjk_coverage(unit, body_text)
            if body_info["qualifies"]:
                qualifying_fields["body"] = body_info["chars"]
                if body_info["phrase"]:
                    phrase_fields.add("body")
                body_prox = body_prox if body_info["total_cov"] > 0 else 1.0
            else:
                body_prox = 1.0
        if not qualifying_fields:
            continue

        # Preserve fragment IDF: each matched fragment is weighted by its
        # actual IDF share relative to the unit's total fragment IDF, and the
        # strongest matched fragment quality sets the unit ceiling so matching
        # additional low-tier body fragments never dilutes an existing match.
        total_frag_idf = unit.frag_idf_total
        max_frag_quality = 0.0
        matched_idf_share = 0.0
        frag_tiers: set[str] = set()
        matched_frags_any = False
        for offset, frag, frag_idf in unit.fragments:
            matches = _cjk_field_matches(frag, fields, body_factor=body_prox)
            if not matches:
                continue
            matched_frags_any = True
            combined, _top, hit_fields = _combined_field_score(matches, fields, plan)
            frag_quality = min(QUALITY_MULTI_FIELD_MAX, combined / PROFILE_MAX)
            share = (frag_idf / total_frag_idf) if total_frag_idf > 0 else 1.0
            matched_idf_share += share
            if frag_quality > max_frag_quality:
                max_frag_quality = frag_quality
            frag_tiers.update(_tier_basis_from_fields(hit_fields))
        quality_num = max_frag_quality * (0.5 + 0.5 * min(1.0, matched_idf_share))
        phrase_quality = 0.0
        if phrase_fields:
            matches = _cjk_field_matches(unit.text, fields, body_factor=body_prox)
            if matches:
                combined, _top, hit_fields = _combined_field_score(matches, fields, plan)
                phrase_quality = min(QUALITY_MULTI_FIELD_MAX, combined / PROFILE_MAX)
                frag_tiers.update(_tier_basis_from_fields(hit_fields))
        best_field_cov = max(len(chars) for chars in qualifying_fields.values())
        char_coverage_ratio = best_field_cov / max(1, len(effective))
        quality = max(quality_num * char_coverage_ratio, phrase_quality)
        if not matched_frags_any and phrase_quality <= 0.0:
            continue
        if phrase_fields:
            raw_score += CJK_PHRASE_BONUS * unit.weight * phrase_quality

        matched_units += 1
        unit_matched_weight = float(best_field_cov) * CJK_CHAR_WEIGHT
        matched_weight += unit_matched_weight
        matched_cjk_weight += unit_matched_weight
        raw_score += unit.scale * quality
        tiers.update(frag_tiers)
        if phrase_fields & {"symbol", "alias_exact", "title"}:
            anchor_strong = True
            anchor_structural = True
        elif phrase_fields & {"alias", "id"}:
            anchor_structural = True

    # ASCII phrase adjacency bonus.
    for phrase, pweight in plan.ascii_phrases:
        matches = _ascii_field_matches(phrase, fields)
        if not matches:
            continue
        combined, _top, hit_fields = _combined_field_score(matches, fields, plan)
        phrase_quality = min(QUALITY_MULTI_FIELD_MAX, combined / PROFILE_MAX)
        phrase_bonus = (
            PHRASE_SCORE_BONUS
            if hit_fields & {"symbol", "alias_exact", "alias", "title"}
            else PHRASE_QUALITY_BONUS
        )
        raw_score += phrase_bonus * pweight * phrase_quality
        tiers.update(_tier_basis_from_fields(hit_fields))

    if raw_score <= 0 or matched_weight <= 0:
        return 0.0, None, []
    if has_unknown_identifier and plan.cjk_units and matched_cjk_weight <= 0:
        return 0.0, None, []

    coverage = matched_weight / plan.total_weight if plan.total_weight > 0 else 0.0
    if coverage < MIN_COVERAGE:
        fallback = False
        if plan.unit_count <= 2 and coverage > 0 and anchor_structural:
            fallback = True
        elif plan.unit_count >= 3 and anchor_strong:
            fallback_coverage = (
                (matched_weight + anchor_credit) / plan.total_weight
                if plan.total_weight > 0
                else 0.0
            )
            if fallback_coverage >= ANCHOR_MIN_COVERAGE:
                fallback = True
        if not fallback:
            return 0.0, None, []

    if has_high_idf_anchor and not matched_high_idf:
        raw_score *= MISSING_ANCHOR_PENALTY

    level = next((tier for tier in TIER_ORDER if tier in tiers), "body")
    basis = [tier for tier in TIER_ORDER if tier in tiers]
    return raw_score, level, basis


def score_fields(plan: QueryPlan, fields: dict[str, str]) -> tuple[float, str | None]:
    """Backward-compatible 2-tuple wrapper around :func:`score_fields_detailed`."""
    score, level, _basis = score_fields_detailed(plan, fields)
    return score, level
