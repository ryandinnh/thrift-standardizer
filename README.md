# Thrift Standardizer

Standardize scraped listings from **Grailed**, **Poshmark**, and **Depop** into a unified Grailed-style schema.

## Why
Your scrapers produce slightly different JSON shapes. This tool normalizes them so your app can consume a single, consistent format.

## Features
- Uppercases sizes (`m` → `M`).
- Cleans **Poshmark** image URLs by removing the `s_` small-image suffix.
- Backfills **Depop** `item_name` from `formatted_name` when missing.
- Adds a `Source` field (`grailed`, `poshmark`, `depop`).
- Accepts **arrays**, **single objects**, or **export wrappers** with an `items` array.

## Input → Output
**Input**: Any combination of the three sources in JSON files. Each file may be:
- A JSON array of listings, or
- A single JSON listing object, or
- A dict wrapper like:
  ```json
  {
    "export_date": "2025-09-01",
    "total_items": 123,
    "items": [ ... ]
  }
  ```

**Output**: A single JSON array of normalized listings.

### Output Schema (per item)
```json
{
  "item_name": "Gap hoodie",
  "item_link": "https://...",
  "item_price": "$14",
  "discounted_price": "$18",
  "item_size": "M",
  "item_images": ["https://..."],
  "Source": "grailed"
}
```

## Quickstart

```bash
# Clone and run
python standardize_listings.py \
  --grailed sample_data/grailed.json \
  --poshmark sample_data/poshmark.json \
  --depop sample_data/depop.json \
  -o merged.json
```

You’ll see counts like:
```
Loaded: grailed=2 poshmark=2 depop=2
Wrote 6 items to merged.json
```

## Sample Data
Small examples live in `sample_data/`. They include the export wrapper to mirror real dumps.

## Testing
```bash
python -m pytest -q
```

## License
MIT © 2025 Ryan Dinh
