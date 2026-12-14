"""Export the files the data-story page reads (run after analysis.py's cleaning logic)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
DEEP, LIGHT = 0.45, 0.75
raw = pd.read_csv(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(exist_ok=True)
code = Path(__file__).read_text()
# 1) every distinct shade per brand
raw.drop_duplicates(["brand", "hex"])[["brand", "product", "hex", "lightness"]].round({"lightness": 4}) \
   .to_csv(out / "shades.csv", index=False)
# 2) per product range + step sizes between neighbouring shades
pp = raw.drop_duplicates(["brand", "product", "hex"])
prods, steps = [], []
for (b, p), g in pp.groupby(["brand", "product"]):
    L = np.sort(g.lightness.values)
    if len(L) < 10: continue
    prods.append({"brand": b, "product": p, "shades": int(len(L)),
                  "deepest": round(float(L[0]), 4), "lightest": round(float(L[-1]), 4)})
    for m, gp in zip((L[1:] + L[:-1]) / 2, np.diff(L)):
        steps.append(("deep" if m < DEEP else "light" if m >= LIGHT else "medium", gp))
st = pd.DataFrame(steps, columns=["band", "gap"])
srows = [{"band": b, "median_step": round(float(st[st.band == b].gap.median()), 4), "steps": int((st.band == b).sum())}
         for b in ["deep", "medium", "light"]]
meta = [{"label": "export_for_page.py", "value": code, "type": "code", "lang": "python"}, {"label": "Input", "value": "allShades.csv"}]
json.dump({"rows": prods, "meta": meta}, open(out / "products.json", "w"))
json.dump({"rows": srows, "meta": meta}, open(out / "shade_steps.json", "w"))
print(len(prods), srows)
