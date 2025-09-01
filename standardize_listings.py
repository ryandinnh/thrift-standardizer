#!/usr/bin/env python3
"""
Standardize scraped listings (Grailed, Poshmark, Depop) into a Grailed-style schema.

Output schema (per item):
{
  "item_name": str,
  "item_link": str,
  "item_price": str,           # keep as string (e.g., "$14")
  "discounted_price": str,     # "" when unavailable
  "item_size": str,            # uppercased
  "item_images": [str, ...],   # cleaned URLs (Poshmark: remove `s_` small-image prefix)
  "Source": "grailed" | "poshmark" | "depop"
}

Usage:
  python standardize_listings.py --grailed sample_data/grailed.json --poshmark sample_data/poshmark.json --depop sample_data/depop.json -o merged.json
  (Any of the three inputs can be omitted. Outputs merged_standardized.json by default.)
"""

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


def load_json(path: Optional[str]) -> List[Dict[str, Any]]:
    if not path:
        return []
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    data = json.loads(p.read_text(encoding="utf-8"))

    # Unwrap export wrappers: {"export_date": "...", "total_items": N, "items": [ ... ]}
    if isinstance(data, dict) and "items" in data and isinstance(data["items"], list):
        data = data["items"]

    if isinstance(data, dict):
        # Allow a single-object file; normalize to list
        data = [data]

    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON array or object (optionally with an 'items' array) in {path}")
    return data


def to_upper_size(s: Optional[str]) -> str:
    if not s:
        return ""
    return s.strip().upper()


_POSH_SMALL_PREFIX = re.compile(r"(/)s_([^/]+)$", re.IGNORECASE)

def clean_poshmark_image(url: str) -> str:
    """
    Poshmark thumbnails often look like .../s_<filename>.jpg
    Replace trailing '/s_<file>' with '/<file>' to get a larger asset.
    """
    url = url.strip()
    return _POSH_SMALL_PREFIX.sub(r"/\2", url)


def clean_images(urls: Optional[Iterable[str]], source: str) -> List[str]:
    if not urls:
        return []
    out: List[str] = []
    for u in urls:
        if not isinstance(u, str):
            continue
        u = u.strip()
        if not u:
            continue
        if source == "poshmark":
            u = clean_poshmark_image(u)
        out.append(u)
    # de-dup preserving order
    seen = set()
    deduped = []
    for u in out:
        if u not in seen:
            seen.add(u)
            deduped.append(u)
    return deduped


def std_grailed(item: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "item_name": (item.get("item_name") or "").strip(),
        "item_link": (item.get("item_link") or "").strip(),
        "item_price": (item.get("item_price") or "").strip(),
        "discounted_price": (item.get("discounted_price") or "").strip(),
        "item_size": to_upper_size(item.get("item_size")),
        "item_images": clean_images(item.get("item_images"), "grailed"),
        "Source": "grailed",
    }


def std_poshmark(item: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "item_name": (item.get("item_name") or "").strip(),
        "item_link": (item.get("item_link") or "").strip(),
        "item_price": (item.get("item_price") or "").strip(),
        "discounted_price": (item.get("discounted_price") or "").strip(),
        "item_size": to_upper_size(item.get("item_size")),
        "item_images": clean_images(item.get("item_images"), "poshmark"),
        "Source": "poshmark",
    }


def std_depop(item: Dict[str, Any]) -> Dict[str, Any]:
    # Fill item_name from formatted_name when missing/empty
    name = (item.get("item_name") or "").strip()
    if not name:
        name = (item.get("formatted_name") or "").strip()
    return {
        "item_name": name,
        "item_link": (item.get("item_link") or "").strip(),
        "item_price": (item.get("item_price") or "").strip(),
        "discounted_price": (item.get("discounted_price") or "").strip(),
        "item_size": to_upper_size(item.get("item_size")),
        "item_images": clean_images(item.get("item_images"), "depop"),
        "Source": "depop",
    }


def standardize(
    grailed, poshmark, depop
) -> list[dict]:
    out: list[dict] = []
    for it in grailed:
        out.append(std_grailed(it))
    for it in poshmark:
        out.append(std_poshmark(it))
    for it in depop:
        out.append(std_depop(it))
    return out


def main():
    ap = argparse.ArgumentParser(description="Standardize listings to Grailed-style schema.")
    ap.add_argument("--grailed", help="Path to grailed JSON (array/object or wrapped with 'items').")
    ap.add_argument("--poshmark", help="Path to poshmark JSON (array/object or wrapped with 'items').")
    ap.add_argument("--depop", help="Path to depop JSON (array/object or wrapped with 'items').")
    ap.add_argument("-o", "--out", default="merged_standardized.json", help="Output JSON file.")
    args = ap.parse_args()

    grailed = load_json(args.grailed)
    poshmark = load_json(args.poshmark)
    depop = load_json(args.depop)

    print(f"Loaded: grailed={len(grailed)} poshmark={len(poshmark)} depop={len(depop)}")

    merged = standardize(grailed, poshmark, depop)

    # Optional: basic validation / filtering (drop items missing required fields)
    required = ("item_name", "item_link", "item_price")
    filtered = [
        m for m in merged
        if all(isinstance(m.get(k), str) and m.get(k).strip() for k in required)
    ]

    Path(args.out).write_text(json.dumps(filtered, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(filtered)} items to {args.out}")


if __name__ == "__main__":
    main()
