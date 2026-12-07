# Kyiv suburbs from orbit: built-up growth 2018–2026

A team student project on the topic "Ukraine from orbit". Using Sentinel-2 satellite images, we track how built-up land and green areas changed in two Kyiv suburbs: Borshchahivka and Irpin – Bucha.

![Irpin – Bucha, 2018 vs 2026](images/before_after_irpin_bucha.jpg)

## Questions
- How much did built-up area grow in 2018–2026?
- Where does it grow faster?
- How much green land turned into buildings?

## Key results
- Built-up share of the frame: Borshchahivka 31–38 %, Irpin – Bucha 10–13 %.
- Built-up growth 2018–2026: Irpin – Bucha +3.08 km² (+23 %), Borshchahivka +0.92 km² (+7 %).
- In percent of frame area both zones grew almost equally (+2.3 pp vs +2.2 pp), which is within the method's noise.
- Green land that became built-up (2017–2026): Borshchahivka 2.98 km² (49.9 % of lost green), Irpin – Bucha 2.50 km² (22.4 %).

![Built-up area by year](images/buildup_km2.png)

![Built-up growth vs previous year](images/growth_by_year.png)

![Green land that became built-up](images/green_to_built.jpg)

<details>
<summary>More images</summary>

![Borshchahivka, 2018 vs 2026](images/before_after_borshchahivka.jpg)

![New built-up areas 2018→2026](images/new_buildup_contours.jpg)

</details>

## Data
Sentinel-2 L2A, True Color layer, from [Copernicus Browser](https://browser.dataspace.copernicus.eu/). One cloud-free image per year for 2017–2026, 10 per zone, at 10 m/pixel. 2017 is left out of the built-up analysis: its strong colour shift makes the mask unusable.

- Full image set: [Google Drive](https://drive.google.com/drive/folders/1LpgTxbY1ceLyx1CpjHOQ82lAsfKKunIy?usp=drive_link)
- Per-image info (date, cloud cover, status): `metadata.csv`
- This repo includes a small sample in `data/`: 4 prepared images per zone (2018, 2022, 2024, 2026) and the raw 2018 image of each zone.

Contains modified Copernicus Sentinel data (2017–2026).

## Method
1. `prepare.py` brings every image to 10 m/pixel, crops empty edges with one box per zone, and rejects images with more than 2 % cloud.
2. `harmonize` matches each image's colour histogram to 2024, so years are comparable.
3. `built_mask` and `green_mask` select built-up and green pixels by HSV thresholds plus morphological cleaning.
4. Area = pixel count × 100 m². Growth is compared year to year and as a linear trend.

## Repository structure
| File | What it does |
|---|---|
| `Main.ipynb` | Full report: data, masks, checks, results, conclusion |
| `prepare.py` | Resamples images to 10 m/pixel, crops empty edges, measures cloud cover |
| `helpers.py` | `load_zone`, `harmonize`, `built_mask`, `green_mask`, `px_to_km2` |
| `metadata.csv` | Date, cloud cover and status of every image |
| `data/` | Sample images (`raw/` and `prepared/` per zone) |
| `images/` | Figures used in this README |

## How to run
```bash
pip install -r requirements.txt jupyter
jupyter notebook Main.ipynb
```

On the sample data the notebook runs end to end, with fewer years in the tables and plots. For the full results, download `data/` from Google Drive and replace the sample folder.

Quick check without the notebook:
```python
import helpers

zone = helpers.harmonize(helpers.load_zone("irpin_bucha"))
for date, img in zone:
    print(date, round(helpers.px_to_km2((helpers.built_mask(img) > 0).sum()), 2), "km² built-up")
```

`prepare.py` needs all raw images of a zone, because the crop box is computed from every year.

## Limitations
- `harmonize` aligns colours to 2024 and may slightly understate growth.
- Differences between consecutive years within ±2 pp are noise.
- The mask sometimes takes dry or bare soil, sand and construction sites for buildings, and misses houses under trees.
- 10 m resolution shows built-up areas, not single houses.

## Team
- Yuliana Panchuk: data and preparation (`prepare.py`, Stage 1)
- Sofia Lesiuk: built-up mask (2.1)
- Kateryna Kyrychenko: green mask and change map (2.2)
- Vladyslava Bondarenko: analysis and plots (Stage 3)
- Bohdan Krekhovetskyi: text, mask checks, `Main.ipynb`
