"""Score the extractor against hand-labelled gold orders for the synthetic consults."""
import json
from pathlib import Path

from consult_orders import extract, grounding

data = Path(__file__).parent / "data"
gold = json.loads((data / "gold.json").read_text())
tp = fp = fn = 0
for visit, g in gold.items():
    transcript = (data / g["file"]).read_text(encoding="utf-8")
    items, _ = extract.extract(transcript)
    items, _ = grounding.check(items, transcript)
    got, want = {i.code for i in items}, set(g["advised"])
    tp, fp, fn = tp + len(got & want), fp + len(got - want), fn + len(want - got)
    print(f"{visit}: missed={sorted(want - got)} extra={sorted(got - want)}")
p, r = tp / (tp + fp), tp / (tp + fn)
print(f"precision={p:.2f} recall={r:.2f} (tp={tp} fp={fp} fn={fn})")
