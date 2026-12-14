"""Foundation shade inclusivity analysis.

Data: The Pudding, "The Naked Truth" foundation-names dataset (2021),
republished by TidyTuesday 2021-03-30 as allShades.csv.
Each row is one swatch from a Sephora or Ulta foundation product, with an
HSL lightness value from 0 (black) to 1 (white).

Usage:  python analysis.py path/to/allShades.csv  [out_dir]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DEEP = 0.45     # lightness below this = "deep" shade
LIGHT = 0.75    # lightness at or above this = "light" shade
MIN_SHADES = 40 # brands need at least this many distinct shades to be ranked

src = Path(sys.argv[1] if len(sys.argv) > 1 else "allShades.csv")
out = Path(sys.argv[2] if len(sys.argv) > 2 else "output")
out.mkdir(parents=True, exist_ok=True)

raw = pd.read_csv(src)

# ---- Clean ---------------------------------------------------------------
# A brand often sells the same swatch in several products; count each colour once per brand.
shades = raw.drop_duplicates(["brand", "hex"])[["brand", "product", "hex", "lightness"]]
counts = shades.brand.value_counts()
kept = counts[counts >= MIN_SHADES].index
s = shades[shades.brand.isin(kept)].copy()
s["band"] = pd.cut(s.lightness, [0, DEEP, LIGHT, 1.01], right=False,
                   labels=["deep", "medium", "light"])
s.sort_values(["brand", "lightness"]).to_csv(out / "shades_clean.csv", index=False)

# ---- Per-brand summary ---------------------------------------------------
g = s.groupby("brand").lightness
summary = pd.DataFrame({
    "shades": g.size(),
    "median_lightness": g.median(),
    "p10": g.quantile(0.10),
    "p90": g.quantile(0.90),
    "deepest": g.min(),
    "lightest": g.max(),
    "pct_deep": g.apply(lambda x: (x < DEEP).mean() * 100),
    "pct_light": g.apply(lambda x: (x >= LIGHT).mean() * 100),
}).sort_values("pct_deep").round(3)
summary.to_csv(out / "brand_summary.csv")

# ---- Granularity: how far apart are neighbouring shades? -----------------
# Within each product (10+ shades), sort by lightness and measure the step to the next shade.
per_product = raw.drop_duplicates(["brand", "product", "hex"])
steps = []
for _, grp in per_product.groupby(["brand", "product"]):
    L = np.sort(grp.lightness.values)
    if len(L) < 10:
        continue
    mids, gaps = (L[1:] + L[:-1]) / 2, np.diff(L)
    steps += list(zip(mids, gaps))
steps = pd.DataFrame(steps, columns=["mid", "gap"])
steps["band"] = pd.cut(steps.mid, [0, DEEP, LIGHT, 1.01], right=False,
                       labels=["deep", "medium", "light"])
gap_by_band = steps.groupby("band", observed=True).gap.median()

prod = per_product.groupby(["brand", "product"]).lightness.agg(["size", "min"])
prod = prod[prod["size"] >= 10]

print(f"Distinct brand-shades: {len(shades):,} from {shades.brand.nunique()} brands")
print(f"Ranked brands (>= {MIN_SHADES} shades): {len(kept)}, {len(s):,} shades")
print(f"All shades deep / light: {(shades.lightness < DEEP).mean():.1%} / {(shades.lightness >= LIGHT).mean():.1%}")
print("Median step between neighbouring shades:\n", gap_by_band.round(4))
print(f"Products (10+ shades) with no deep shade: {(prod['min'] >= DEEP).mean():.0%} of {len(prod)}")

# ---- Charts --------------------------------------------------------------
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#999",
                     "axes.labelcolor": "#444", "xtick.color": "#666", "ytick.color": "#444"})
order = summary.sort_values("median_lightness").index  # darkest median at top

# 1. Every shade, every brand, in its own colour
fig, ax = plt.subplots(figsize=(9, 0.24 * len(order) + 1.2))
for i, b in enumerate(order):
    sub = s[s.brand == b]
    jitter = np.random.default_rng(i).uniform(-0.28, 0.28, len(sub))
    ax.scatter(sub.lightness, i + jitter, c=sub.hex, s=14, edgecolors="none")
ax.axvspan(0, DEEP, color="#f2f2f2", zorder=0)
ax.set_yticks(range(len(order)), order, fontsize=8)
ax.set_ylim(len(order) - 0.5, -0.5)
ax.set_xlim(0.1, 1)
ax.set_xlabel("Swatch lightness  (deeper ←  → lighter)")
ax.set_title("Every foundation shade, by brand (shaded area = deep shades)", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(out / "1_shade_ranges.png", dpi=200); plt.close(fig)

# 2. Share of each brand's range that is deep
bar = summary.sort_values("pct_deep")
fig, ax = plt.subplots(figsize=(8, 0.24 * len(bar) + 1.2))
ax.barh(bar.index, bar.pct_deep, color="#7a4a2e", height=0.7)
ax.set_xlabel(f"% of shades that are deep (lightness < {DEEP})")
ax.tick_params(axis="y", labelsize=8)
ax.set_title("Which brands skew light", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(out / "2_pct_deep.png", dpi=200); plt.close(fig)

# 3. Distribution of all shades vs. step size
fig, ax = plt.subplots(figsize=(8, 4))
bins = np.arange(0.1, 1.0001, 0.05)
n, edges, patches = ax.hist(shades.lightness, bins=bins, edgecolor="white")
for p, left in zip(patches, edges[:-1]):
    # colour each bar by the average colour of the real swatches in that bin
    inbin = shades[(shades.lightness >= left) & (shades.lightness < left + 0.05)]
    if len(inbin):
        rgb = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in inbin.hex]).mean(0) / 255
        p.set_facecolor(rgb)
ax.axvline(DEEP, color="#555", lw=1, ls="--")
ax.set_xlabel("Swatch lightness"); ax.set_ylabel("Number of shades")
ax.set_title("All shades across all brands", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(out / "3_distribution.png", dpi=200); plt.close(fig)
