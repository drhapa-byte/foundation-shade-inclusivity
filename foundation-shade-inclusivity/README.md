# Who gets left in the shade? Foundation shade inclusivity analysis

A short data story on how foundation shade ranges spread from light to deep across beauty brands, and which brands skew light.

![Every foundation shade, by brand](output/1_shade_ranges.png)

## Key findings

- Of 6,421 distinct shades from 107 brands sold at Sephora and Ulta, only **16% are deep** (lightness below 0.45), while **27% are light** (0.75 and above).
- Deep shades are spaced about **1.8× further apart** than medium or light shades within a product, so close matches are harder to find at the deep end.
- **20%** of products with 10+ shades have **no deep shade at all**.
- Most deep-heavy ranges: Juvia's Place (44%), Anastasia Beverly Hills (41%), Morphe (41%).
- Most light-skewed: Charlotte Tilbury (0%), Guerlain (0%), Dior (2%).
- Fenty Beauty sits mid-pack at 15% deep: a wide range is not the same as one weighted toward deep skin.

## Data

[The Pudding](https://pudding.cool/2021/03/foundation-names/)'s foundation-names dataset (2021), republished by [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2021/2021-03-30) on 2021-03-30 (`allShades.csv`). Each row is one swatch from a Sephora or Ulta foundation product, with an HSL lightness value from 0 (black) to 1 (white).

Data collected by Ofunne Amaka and Amber Thomas for The Pudding.

## How to run

```bash
pip install -r requirements.txt
python analysis.py data/allShades.csv output
```

This writes to `output/`:

| File | What it is |
|---|---|
| `1_shade_ranges.png` | Every shade per brand, dots in their real swatch color |
| `2_pct_deep.png` | Share of each brand's shades that are deep |
| `3_distribution.png` | All shades by lightness |
| `brand_summary.csv` | Per-brand shade count, median lightness, deepest/lightest, % deep, % light |
| `shades_clean.csv` | Deduplicated shades for ranked brands |

`export_for_page.py` produces the smaller data files used by the interactive version of the story.

## Method

- Each color is counted once per brand (brands often sell the same swatch in several products).
- Brand rankings include only brands with at least 40 distinct shades.
- "Deep" = lightness < 0.45; "light" = lightness ≥ 0.75. These cutoffs are choices; moving them changes the percentages but the brand order stays broadly similar.
- Step size = lightness difference between neighboring shades within a product (products with 10+ shades).

## Caveats

- Lightness comes from retailer swatch images, so it reflects photography and screen color, not a lab measurement of the product.
- The data is a 2021 snapshot; many brands have changed their ranges since.
- Only products sold at Sephora and Ulta are included.
