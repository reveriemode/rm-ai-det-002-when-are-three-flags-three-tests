"""Intended Usage prose linter, word-Levenshtein edit-band checks, and SE account split firewall."""

from __future__ import annotations

import hashlib
import math
import re

TERMINAL_RE = re.compile(r'[.?!]["\')\]]?$')
DANGLING_COLON_RE = re.compile(r':["\')\]]?\s*$')
URL_RE = re.compile(r"(https?://|www\.|doi\.org/|10\.\d{4,9}/)", re.IGNORECASE)
HTML_TAG_RE = re.compile(r"</?[a-zA-Z][^>]{0,80}>")
MARKDOWN_RE = re.compile(
    r"(^#{1,6}\s|^>\s|\*\*\S|__\S|```|`[^`\n]{1,80}`|\[[^\]]{1,60}\]\([^\)]{1,120}\))",
    re.MULTILINE,
)
LIST_LINE_RE = re.compile(r"^\s*(?:[-*]\s+|\d{1,3}[.)]\s+|\([a-zA-Z0-9]{1,3}\)\s+)", re.MULTILINE)
PAREN_CITE_RE = re.compile(
    r"(\([A-Z][A-Za-z' -]{1,35}(?:et al\.?)?,?\s*(?:18|19|20)\d{2}[a-z]?(?:;\s*[^)]{1,60})*\))"
    r"|(\[\s*\d{1,3}(?:\s*[-,]\s*\d{1,3})*\s*\])"
)


def billing_words(text: str) -> int:
    """Conservative upper word count across whitespace tokens and regex word tokens."""
    return max(len(text.split()), len(re.findall(r"\w+", text)))


def pangram_credits(text: str) -> int:
    """Pangram billing credits: 1 credit per started 100 billing words."""
    bw = billing_words(text)
    return max(1, math.ceil(bw / 100.0)) if bw > 0 else 0


def word_levenshtein_ratio(original: str, edited: str) -> float:
    """Word-level Levenshtein edit distance divided by original word count."""
    a = original.split()
    b = edited.split()
    if not a:
        return 0.0 if not b else 1.0
    m, n = len(a), len(b)
    prev = list(range(n + 1))
    for i in range(1, m + 1):
        curr = [i] + [0] * n
        ai = a[i - 1]
        for j in range(1, n + 1):
            cost = 0 if ai == b[j - 1] else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    return prev[n] / float(m)


def check_edit_band(original: str, edited: str, arm: str) -> dict[str, object]:
    """Verify edit ratio and non-inflation word-count rules for E1, E2, or RB-Rewrite."""
    ratio = word_levenshtein_ratio(original, edited)
    orig_ws = len(original.split())
    edit_ws = len(edited.split())
    orig_bw = billing_words(original)
    edit_bw = billing_words(edited)
    no_length_inflation = (edit_ws <= orig_ws) and (edit_bw <= orig_bw)

    if arm == "E1":
        in_band = 0.15 <= ratio <= 0.25
    elif arm == "E2":
        in_band = 0.25 <= ratio <= 0.40
    elif arm == "RB-Rewrite":
        in_band = ratio > 0.50
    else:
        raise ValueError(f"Unsupported edit arm: {arm}")

    return {
        "arm": arm,
        "word_edit_ratio": ratio,
        "in_band": in_band,
        "no_length_inflation": no_length_inflation,
        "passed": bool(in_band and no_length_inflation),
    }


def lint_running_prose(text: str) -> list[str]:
    """Check Pangram Intended Usage clean running-prose criteria; return violation tags."""
    stripped = text.strip()
    reasons: list[str] = []
    if not stripped:
        return ["empty"]
    if not TERMINAL_RE.search(stripped):
        reasons.append("missing_terminal_punctuation")
    if DANGLING_COLON_RE.search(stripped):
        reasons.append("dangling_colon")
    if URL_RE.search(stripped):
        reasons.append("contains_url_or_doi")
    if HTML_TAG_RE.search(stripped):
        reasons.append("contains_html")
    if MARKDOWN_RE.search(stripped):
        reasons.append("contains_markdown")
    if LIST_LINE_RE.search(stripped):
        reasons.append("contains_list")
    if PAREN_CITE_RE.search(stripped):
        reasons.append("contains_citation")
    return reasons


def se_account_in_even_split(account_id: int | str) -> bool:
    """Deterministic SHA-256 mod-2 partition firewall (RM-AI-DET-002 uses even accounts)."""
    digest = hashlib.sha256(str(account_id).encode("utf-8")).hexdigest()
    return (int(digest, 16) % 2) == 0
