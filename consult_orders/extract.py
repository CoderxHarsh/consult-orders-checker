"""Rule-based extraction of advised tests and medicines from a Hinglish transcript.

Approach, in three steps:
1. Split the transcript into turns and keep only what the doctor says.
2. Find catalog items (by spoken alias) in each doctor sentence.
3. Decide if the sentence *advises* the item, or only mentions it
   (negated: "zarurat nahi", stopped: "band kar do", or past: "pehle karwaya tha").

Every extracted item keeps the exact sentence it came from (the evidence),
so a human or the grounding check can verify it.
"""
import re
from dataclasses import dataclass, asdict

from .catalog import all_items

# Phrases that turn a mention into "not advised". Checked before advice cues.
NEGATION_CUES = [
    "zarurat nahi", "zaroorat nahi", "need nahi", "mat karwa", "mat lo", "mat lena",
    "nahi chahiye", "nahi karwana", "band kar", "stop kar", "skip kar", "not needed",
]
PAST_CUES = [
    "pehle karwaya", "already karwaya", "pichhle mahine", "last month", "report normal",
    "report aa gayi", "le rahe the", "le chuke",
]
ADVICE_CUES = [
    "karwa lo", "karwa lena", "karwa lijiye", "karwaiye", "karwana hai", "karwa dijiye",
    "le lo", "le lena", "le lijiye", "lijiye", "lena hai", "lete rehna", "start kar",
    "shuru kar", "likh raha", "likh rahi", "likh deta", "de raha", "de rahi",
    "continue", "jaari rakh", "advise", "get done", "take",
]

DOSE_RE = re.compile(r"\b(\d+(?:\.\d+)?\s?(?:mg|ml|k|iu))\b", re.I)
FREQ_RE = re.compile(r"\b([01]-[01]-[01]|od|bd|tds|sos|din mein (?:ek|do|teen) baar|raat ko|subah)\b", re.I)


@dataclass
class Item:
    kind: str          # "test" or "medicine"
    code: str          # billing code from the catalog
    name: str
    evidence: str      # exact doctor sentence from the transcript
    line: int          # 1-based transcript line number
    dose: str = ""
    frequency: str = ""

    def to_dict(self):
        return asdict(self)


def doctor_sentences(transcript: str):
    """Yield (line_no, sentence) for every sentence spoken by the doctor."""
    for line_no, raw in enumerate(transcript.splitlines(), start=1):
        speaker, sep, text = raw.partition(":")
        if not sep or speaker.strip().lower() not in {"doctor", "dr", "d"}:
            continue
        for sentence in re.split(r"(?<=[.?!])\s+", text.strip()):
            if sentence:
                yield line_no, sentence


def _has_alias(sentence_lc: str, alias: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", sentence_lc) is not None


def classify(sentence: str) -> str:
    """Return 'advised', 'negated', 'past' or 'mention' for one sentence."""
    s = sentence.lower()
    if any(c in s for c in NEGATION_CUES):
        return "negated"
    if any(c in s for c in PAST_CUES):
        return "past"
    if any(c in s for c in ADVICE_CUES):
        return "advised"
    return "mention"


def clauses(sentence: str):
    """Split a sentence into clauses, so "CBC karwa lo, X-ray ki zarurat nahi" gives two."""
    return [c.strip() for c in re.split(r"[,;]|\b(?:lekin|but|aur)\b", sentence) if c and c.strip()]


def clause_labels(sentence: str):
    """Label each clause. A clause with no cue of its own takes the label of the rest of
    the sentence (minus negated/past clauses): "Dolo 650, din mein teen baar le lijiye"."""
    parts = clauses(sentence)
    labels = [classify(c) for c in parts]
    rest = " ".join(c for c, l in zip(parts, labels) if l not in ("negated", "past"))
    fallback = classify(rest)
    return [(c, fallback if l == "mention" else l) for c, l in zip(parts, labels)]


def extract(transcript: str):
    """Return (advised_items, skipped) where skipped explains mentions we did not count."""
    advised, skipped, seen = [], [], set()
    for line_no, sentence in doctor_sentences(transcript):
        for clause, label in clause_labels(sentence):
            _extract_clause(clause, label, sentence, line_no, advised, skipped, seen)
    return advised, skipped


def _extract_clause(clause, label, sentence, line_no, advised, skipped, seen):
        s = clause.lower()
        for kind, code, name, aliases in all_items():
            if not any(_has_alias(s, a) for a in aliases):
                continue
            if label != "advised":
                skipped.append({"code": code, "name": name, "reason": label, "evidence": sentence})
                continue
            if code in seen:
                continue
            seen.add(code)
            dose = DOSE_RE.search(sentence) if kind == "medicine" else None
            freq = FREQ_RE.search(sentence) if kind == "medicine" else None
            advised.append(Item(kind, code, name, sentence, line_no,
                                dose.group(1) if dose else "", freq.group(1) if freq else ""))
