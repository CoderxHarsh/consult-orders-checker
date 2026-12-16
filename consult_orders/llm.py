"""Optional LLM extractor (Groq, OpenAI-compatible API). Used only if GROQ_API_KEY is set.

The LLM handles phrasing the rules miss, but its output always goes through
grounding.check(), so an item it invents is dropped.
"""
import json
import os
import urllib.request

from .catalog import all_items
from .extract import Item

PROMPT = """You read an Indian OPD consult transcript (Hinglish). List ONLY the tests and
medicines the doctor advises in this visit (not ones ruled out, stopped, or done earlier).
Use these codes only: {codes}
Reply as JSON: {{"items": [{{"code": "...", "evidence": "<exact doctor sentence>", "dose": "", "frequency": ""}}]}}

Transcript:
{transcript}"""


def extract_with_llm(transcript: str, model: str = "llama-3.3-70b-versatile"):
    key = os.environ["GROQ_API_KEY"]
    catalog = {code: (kind, name) for kind, code, name, _ in all_items()}
    codes = ", ".join(f"{c} ({n})" for c, (_, n) in catalog.items())
    body = json.dumps({
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": PROMPT.format(codes=codes, transcript=transcript)}],
    }).encode()
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions", data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        content = json.load(resp)["choices"][0]["message"]["content"]
    items = []
    for raw in json.loads(content).get("items", []):
        kind, name = catalog.get(raw.get("code"), ("unknown", raw.get("code", "?")))
        items.append(Item(kind, raw.get("code", "?"), name, raw.get("evidence", ""), 0,
                          raw.get("dose", ""), raw.get("frequency", "")))
    return items
