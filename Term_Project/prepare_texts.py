"""
Load the three versions of L'Étranger (Camus's French original, Gilbert 1946,
Smith 2012), keep only the narrative, and split it into parts and chapters.

The chapter boundaries for the two English translations are the ones
identified and validated in the midpoint Data Exploration (.qmd).
"""
from pathlib import Path
import re

RAW = Path(__file__).resolve().parent.parent / "Data Exploration" / "Raw texts"

FILES = {
    "Camus": next(RAW.glob("L'e*tranger -- Camus, Albert -- Collection Folio, 2*")),
    "Gilbert": next(RAW.glob("The Stranger -- Camus Albert -- Stuart Gilbert translation*")),
    "Smith": next(RAW.glob("The Outsider*")),
}

# 1-indexed line numbers of chapter headings (same convention as in R)
CHAPTER_LINES = {
    "Camus":   [275, 443, 485, 577, 647, 719, 883, 975, 1031, 1149, 1233],
    "Smith":   [98, 165, 196, 233, 260, 287, 352, 389, 436, 491, 524],
    "Gilbert": None,   # found automatically: lines that are only a Roman numeral
}
# last line of the narrative (inclusive)
END_LINE = {"Camus": 1291, "Smith": 579, "Gilbert": 1088}

ROMAN = {"I", "II", "III", "IV", "V", "VI"}
RUNNING_HEADERS = {"Première partie", "Deuxième partie",
                   "L’étranger.", "Roman (1942)", "L’étranger. Roman (1942)",
                   "Part Two", "PART TWO"}   # part titles that sit at the end of Part One, chapter VI


def read_lines(path):
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:          # Gilbert's file is CP1252
        text = raw.decode("cp1252")
    return text.splitlines()


def chapter_starts(name, lines):
    if CHAPTER_LINES[name] is not None:
        return CHAPTER_LINES[name]
    return [i + 1 for i, l in enumerate(lines) if l.strip() in ROMAN]


def clean(text):
    text = text.replace("Retour à la table des matières", "")   # e-book navigation links
    text = text.replace("­", "")                    # soft hyphens
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)    # words hyphenated across lines
    text = text.replace("’", "'").replace("‘", "'")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def load_chapters():
    """Return a list of dicts: text, part, chapter, chapter_order, raw text."""
    rows = []
    for name, path in FILES.items():
        lines = read_lines(path)
        starts = chapter_starts(name, lines)
        assert len(starts) == 11, f"{name}: found {len(starts)} chapter headings"
        ends = [s - 1 for s in starts[1:]] + [END_LINE[name]]
        for k, (s, e) in enumerate(zip(starts, ends)):
            body = [l for l in lines[s:e]            # skip the heading line itself
                    if l.strip() and l.strip() not in RUNNING_HEADERS]
            rows.append({
                "text": name,
                "part": 1 if k < 6 else 2,
                "chapter": k + 1 if k < 6 else k - 5,
                "chapter_order": k + 1,
                "content": clean("\n".join(body)),
            })
    return rows


# A light sentence splitter used for the ±1-sentence context windows.
# (spaCy is used later for NER; this keeps extraction fast and identical
# across the three languages.)
_SENT = re.compile(r"(?<=[.!?…])[»\"']?\s+(?=[«\"'\-—–]?\s*[A-ZÀ-ÖØ-Þ])")

def split_sentences(text):
    return [s.strip() for s in _SENT.split(text) if s.strip()]


# The concept: FEEL
CONCEPT_PATTERNS = {
    # English: feel, feels, felt, feeling(s)
    #   ("felt hat" is the fabric, not the verb, so it is excluded)
    "en": re.compile(r"\b(feel|feels|felt|feeling|feelings)\b(?!\s+hat)", re.I),
    # French: sentir / ressentir (all forms), éprouver, and the noun
    # sentiment(s), which matches the English noun "feeling(s)"
    # ("sens" only after a subject/reflexive pronoun: on its own it is
    #  almost always the noun "sens" = meaning/direction)
    "fr": re.compile(r"(?:(?<=\bje )|(?<=\bne )|(?<=\bme )|(?<=\bte ))(?:res)?sens\b|\b((?:res)?sen(?:t|tir|tais|tait|tions|tiez|taient|ti|tie|tis|ties|tit|tîmes|tirent|tirai|tirais|tirait|te|tent|tant)|éprouv\w*|sentiments?)\b", re.I),
}
LANG = {"Camus": "fr", "Gilbert": "en", "Smith": "en"}


def extract_occurrences(window=1):
    """One row per occurrence of the concept, with a ±`window` sentence context."""
    out = []
    for ch in load_chapters():
        sents = split_sentences(ch["content"])
        pat = CONCEPT_PATTERNS[LANG[ch["text"]]]
        for i, s in enumerate(sents):
            for m in pat.finditer(s):
                lo, hi = max(0, i - window), min(len(sents), i + window + 1)
                # character position of the target word inside the context
                offset = len(" ".join(sents[lo:i])) + (1 if i > lo else 0)
                out.append({
                    "text": ch["text"], "part": ch["part"], "chapter": ch["chapter"],
                    "chapter_order": ch["chapter_order"], "sentence_id": i,
                    "form": m.group(0).lower(), "sentence": s,
                    "context": " ".join(sents[lo:hi]),
                    "start": offset + m.start(), "end": offset + m.end(),
                })
    return out


if __name__ == "__main__":
    import collections
    chs = load_chapters()
    for c in chs:
        if c["chapter"] == 1:
            print(c["text"], c["part"], "|", c["content"][:90])
    occ = extract_occurrences()
    print(collections.Counter((o["text"], o["part"]) for o in occ))
    print(collections.Counter((o["text"], o["form"]) for o in occ).most_common(30))
