"""Grounding check: every advised item must be backed by the transcript.

This matters most when an LLM does the extraction. LLMs sometimes add a test
or medicine that "usually goes with" the diagnosis but was never said.
We keep an item only if:
  1. its evidence quote appears word-for-word in a doctor turn, and
  2. that quote contains one of the item's spoken aliases.
"""
from .catalog import all_items
from .extract import doctor_sentences

_ALIASES = {code: aliases for _, code, _, aliases in all_items()}


def _norm(text: str) -> str:
    return " ".join(text.lower().split())


def check(items, transcript: str):
    """Split items into (grounded, rejected). rejected entries carry a reason."""
    doctor_text = _norm(" ".join(s for _, s in doctor_sentences(transcript)))
    grounded, rejected = [], []
    for item in items:
        quote = _norm(item.evidence)
        aliases = _ALIASES.get(item.code, [item.name.lower()])
        if not quote or quote not in doctor_text:
            rejected.append((item, "evidence quote not found in what the doctor said"))
        elif not any(a in quote for a in aliases):
            rejected.append((item, "quote does not mention this item"))
        else:
            grounded.append(item)
    return grounded, rejected
