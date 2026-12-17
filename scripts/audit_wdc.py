"""Reproducible raw dataset audit for WDC Products (50pair benchmark).

Reads directly from data/raw/50pair.zip without modifying the original archive.
Outputs detailed findings to stdout and reports/audit_summary.txt.
"""

from __future__ import annotations

import gzip
import json
import re
import statistics
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIP_PATH = ROOT / "data" / "raw" / "50pair.zip"
OUT_PATH = ROOT / "reports" / "audit_summary.txt"

TARGET_SPLITS = [
    "wdcproducts50cc50rnd000un_train_small.json.gz",
    "wdcproducts50cc50rnd000un_train_medium.json.gz",
    "wdcproducts50cc50rnd000un_train_large.json.gz",
    "wdcproducts50cc50rnd000un_valid_small.json.gz",
    "wdcproducts50cc50rnd000un_valid_medium.json.gz",
    "wdcproducts50cc50rnd000un_valid_large.json.gz",
    "wdcproducts50cc50rnd000un_gs.json.gz",
    "wdcproducts50cc50rnd050un_gs.json.gz",
    "wdcproducts50cc50rnd100un_gs.json.gz",
]

DOMAIN_RULES = [
    (
        "Electronics, PC & Networking",
        re.compile(
            r"\b(laptop|notebook|ssd|hdd|nvme|ram|ddr[345]|cpu|ryzen|intel|core\s*i[3579]|"
            r"gpu|rtx|gtx|motherboard|router|switch|tp-link|netgear|cisco|usb|hdmi|"
            r"monitor|keyboard|mouse|headset|webcam|printer|toner|cartridge|sdxc|microsd|"
            r"flash\s*drive|nas|server|rack|ethernet|wifi|wireless|bluetooth|adapter|cable)\b",
            re.I,
        ),
    ),
    (
        "Mobile, Audio & Cameras",
        re.compile(
            r"\b(iphone|samsung\s*galaxy|smartphone|tablet|ipad|earbuds|airpods|headphone|"
            r"speaker|soundbar|camera|dslr|mirrorless|lens|nikon|canon|sony|gopro|tripod|"
            r"smartwatch|garmin|fitbit|charger|powerbank|mah)\b",
            re.I,
        ),
    ),
    (
        "Home, Kitchen & Appliances",
        re.compile(
            r"\b(coffee|espresso|blender|toaster|microwave|vacuum|dyson|refrigerator|"
            r"washer|dryer|kettle|iron|mattress|pillow|sofa|chair|desk|lamp|bulb|led|"
            r"kitchen|cookware|pan|pot|knife|filter|humidifier|fan|heater)\b",
            re.I,
        ),
    ),
    (
        "Tools, Hardware & Industrial",
        re.compile(
            r"\b(drill|saw|wrench|screwdriver|makita|dewalt|bosch|milwaukee|hammer|"
            r"plier|multimeter|volt|watt|battery\s*pack|generator|compressor|ladder|bolt)\b",
            re.I,
        ),
    ),
    (
        "Fashion, Footwear & Accessories",
        re.compile(
            r"\b(shirt|t-shirt|jacket|jeans|dress|shoes|sneakers|boots|nike|adidas|"
            r"puma|watch|sunglasses|backpack|handbag|wallet|leather|cotton|hoodie)\b",
            re.I,
        ),
    ),
    (
        "Beauty, Health & Grocery",
        re.compile(
            r"\b(shampoo|cream|serum|perfume|cologne|lotion|toothpaste|soap|vitamin|"
            r"supplement|protein|whey|tea|chocolate|snack|oil|skincare|makeup|razor)\b",
            re.I,
        ),
    ),
    (
        "Toys, Games & Media",
        re.compile(
            r"\b(lego|nintendo|playstation|ps[45]|xbox|board\s*game|puzzle|toy|doll|"
            r"action\s*figure|vinyl|blu-ray|dvd|book|hardcover|paperback)\b",
            re.I,
        ),
    ),
]

MODEL_PATTERN = re.compile(r"\b(?=[A-Z0-9-]*[A-Z])(?=[A-Z0-9-]*\d)[A-Z0-9][A-Z0-9-]{2,}\b")
UNIT_PATTERN = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:gb|tb|mb|kb|g|gm|grams?|kg|mg|ml|l|ltr|oz|lb|lbs|"
    r"pack|pcs|pc|pieces?|ct|count|w|watt|v|volt|mah|ah|inch|in|mm|cm|m|hz|khz|mhz|ghz|mbps|gbps)\b",
    re.I,
)
PACK_PATTERN = re.compile(r"\b(?:pack\s*of\s*\d+|\d+\s*(?:pack|pcs|pieces|ct|count)|x\s*\d+)\b", re.I)


def is_missing(val: object) -> bool:
    if val is None:
        return True
    if isinstance(val, str):
        s = val.strip().lower()
        return s == "" or s in {"null", "none", "nan", "n/a", "na"}
    return False


def parse_price(val: object) -> float | None:
    if is_missing(val):
        return None
    s = str(val).strip().replace(",", "")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m:
        return None
    try:
        return float(m.group(0))
    except ValueError:
        return None


def load_split(zf: zipfile.ZipFile, member: str) -> list[dict]:
    with zf.open(member) as raw:
        with gzip.open(raw, "rt", encoding="utf-8") as gz:
            return [json.loads(line) for line in gz]


def pct(num: int, den: int) -> str:
    return f"{(100.0 * num / den):.2f}%" if den else "0.00%"


def main() -> None:
    lines: list[str] = []

    def log(msg: str = "") -> None:
        print(msg)
        lines.append(msg)

    with zipfile.ZipFile(ZIP_PATH) as zf:
        log("=== 1. SPLIT INVENTORY & LABEL BALANCE ===")
        splits_data: dict[str, list[dict]] = {}
        for name in TARGET_SPLITS:
            rows = load_split(zf, name)
            splits_data[name] = rows
            pos = sum(1 for r in rows if r.get("label") == 1)
            neg = sum(1 for r in rows if r.get("label") == 0)
            hn = sum(1 for r in rows if r.get("is_hard_negative") is True)
            log(
                f"{name:45s} | rows={len(rows):6d} | pos={pos:5d} ({pct(pos, len(rows))}) "
                f"| neg={neg:5d} ({pct(neg, len(rows))}) | hard_neg={hn:5d}"
            )

        # Primary deep-dive targets: train_large, valid_large, and the 3 gold standards
        focus_names = [
            "wdcproducts50cc50rnd000un_train_large.json.gz",
            "wdcproducts50cc50rnd000un_valid_large.json.gz",
            "wdcproducts50cc50rnd000un_gs.json.gz",
            "wdcproducts50cc50rnd050un_gs.json.gz",
            "wdcproducts50cc50rnd100un_gs.json.gz",
        ]

        log("\n=== 2. IDENTIFIER & CLUSTER OVERLAP ACROSS OFFICIAL SPLITS ===")
        split_ids: dict[str, set[int]] = {}
        split_clusters: dict[str, set[int]] = {}
        split_pairs: dict[str, set[tuple[int, int]]] = {}
        for name in focus_names:
            rows = splits_data[name]
            ids = set()
            clusters = set()
            pairs = set()
            for r in rows:
                ids.add(r["id_left"])
                ids.add(r["id_right"])
                clusters.add(r["cluster_id_left"])
                clusters.add(r["cluster_id_right"])
                a, b = sorted((r["id_left"], r["id_right"]))
                pairs.add((a, b))
            split_ids[name] = ids
            split_clusters[name] = clusters
            split_pairs[name] = pairs
            log(f"{name:45s} | unique_ids={len(ids):5d} | unique_clusters={len(clusters):5d} | unique_pairs={len(pairs):5d}")

        train_name = focus_names[0]
        for other in focus_names[1:]:
            id_ov = len(split_ids[train_name] & split_ids[other])
            cl_ov = len(split_clusters[train_name] & split_clusters[other])
            pr_ov = len(split_pairs[train_name] & split_pairs[other])
            log(
                f"Overlap train_large vs {other:40s} -> "
                f"id_overlap={id_ov} ({pct(id_ov, len(split_ids[other]))}), "
                f"cluster_overlap={cl_ov} ({pct(cl_ov, len(split_clusters[other]))}), "
                f"pair_overlap={pr_ov}"
            )

        # Check within-split duplicate pairs
        for name in focus_names:
            rows = splits_data[name]
            log(f"Within {name:42s} -> rows={len(rows)}, unique_undirected_pairs={len(split_pairs[name])}")

        # Deep dive on train_large
        train_rows = splits_data[train_name]
        log("\n=== 3. MISSINGNESS ANALYSIS (train_large) ===")
        attrs = ["title", "description", "brand", "price", "priceCurrency"]

        # Unique products in train_large
        unique_products: dict[int, dict] = {}
        for r in train_rows:
            for side in ("left", "right"):
                pid = r[f"id_{side}"]
                if pid not in unique_products:
                    unique_products[pid] = {
                        "id": pid,
                        "cluster_id": r[f"cluster_id_{side}"],
                        "title": r[f"title_{side}"],
                        "description": r[f"description_{side}"],
                        "brand": r[f"brand_{side}"],
                        "price": r[f"price_{side}"],
                        "priceCurrency": r[f"priceCurrency_{side}"],
                    }

        log(f"Unique products in train_large: {len(unique_products)}")
        for a in attrs:
            miss = sum(1 for p in unique_products.values() if is_missing(p[a]))
            log(f"  Product-level missing {a:14s}: {miss:5d} / {len(unique_products)} ({pct(miss, len(unique_products))})")

        log("Pair-level availability in train_large:")
        for a in attrs:
            both = sum(1 for r in train_rows if not is_missing(r[f"{a}_left"]) and not is_missing(r[f"{a}_right"]))
            one = sum(
                1
                for r in train_rows
                if is_missing(r[f"{a}_left"]) != is_missing(r[f"{a}_right"])
            )
            neither = len(train_rows) - both - one
            log(
                f"  Pair {a:14s}: both_present={both:5d} ({pct(both, len(train_rows))}) | "
                f"one_present={one:5d} ({pct(one, len(train_rows))}) | "
                f"both_missing={neither:5d} ({pct(neither, len(train_rows))})"
            )

        log("\n=== 4. PRICE & CURRENCY CONSISTENCY (train_large) ===")
        curr_counts = Counter(
            str(p["priceCurrency"]).strip()
            for p in unique_products.values()
            if not is_missing(p["priceCurrency"])
        )
        log("Top 15 currencies (unique products):")
        for c, n in curr_counts.most_common(15):
            log(f"  {c:10s}: {n:5d} ({pct(n, len(unique_products))})")

        parsed_prices = [parse_price(p["price"]) for p in unique_products.values() if not is_missing(p["price"])]
        unparseable = sum(1 for x in parsed_prices if x is None)
        valid_prices = [x for x in parsed_prices if x is not None]
        zero_or_neg = sum(1 for x in valid_prices if x <= 0)
        gt_100k = sum(1 for x in valid_prices if x > 100_000)
        log(
            f"Non-null price strings={len(parsed_prices)}, unparseable={unparseable}, "
            f"<=0={zero_or_neg}, >100,000={gt_100k}, "
            f"min={min(valid_prices):.2f}, median={statistics.median(valid_prices):.2f}, max={max(valid_prices):.2f}"
        )

        # Matching pairs price comparison
        pos_rows = [r for r in train_rows if r["label"] == 1]
        pos_both_price = 0
        pos_same_curr = 0
        pos_same_curr_rel_diffs: list[float] = []
        pos_diff_curr_rel_diffs: list[float] = []
        for r in pos_rows:
            p1 = parse_price(r["price_left"])
            p2 = parse_price(r["price_right"])
            c1 = None if is_missing(r["priceCurrency_left"]) else str(r["priceCurrency_left"]).strip().upper()
            c2 = None if is_missing(r["priceCurrency_right"]) else str(r["priceCurrency_right"]).strip().upper()
            if p1 is not None and p2 is not None and p1 > 0 and p2 > 0:
                pos_both_price += 1
                rel = abs(p1 - p2) / max(p1, p2)
                if c1 and c2 and c1 == c2:
                    pos_same_curr += 1
                    pos_same_curr_rel_diffs.append(rel)
                elif c1 and c2 and c1 != c2:
                    pos_diff_curr_rel_diffs.append(rel)
        log(
            f"Matching pairs (label=1, n={len(pos_rows)}): both valid >0 prices={pos_both_price} ({pct(pos_both_price, len(pos_rows))}), "
            f"same currency={pos_same_curr} ({pct(pos_same_curr, len(pos_rows))}), "
            f"different currency={len(pos_diff_curr_rel_diffs)}"
        )
        if pos_same_curr_rel_diffs:
            log(
                f"  Same-currency matching pairs rel_price_diff: "
                f"median={statistics.median(pos_same_curr_rel_diffs):.3f}, "
                f"p90={sorted(pos_same_curr_rel_diffs)[int(0.9 * len(pos_same_curr_rel_diffs))]:.3f}, "
                f">0.50 count={sum(1 for x in pos_same_curr_rel_diffs if x > 0.50)}"
            )

        log("\n=== 5. PRODUCT DOMAIN / CATEGORY PROFILING (unique products in train_large) ===")
        domain_counts: Counter[str] = Counter()
        for p in unique_products.values():
            text = f"{p['title'] or ''} {p['description'] or ''}"
            matched = False
            for dname, pat in DOMAIN_RULES:
                if pat.search(text):
                    domain_counts[dname] += 1
                    matched = True
                    break
            if not matched:
                domain_counts["Other / Uncategorized"] += 1
        for dname, n in domain_counts.most_common():
            log(f"  {dname:35s}: {n:5d} ({pct(n, len(unique_products))})")

        log("\n=== 6. MODEL NUMBERS, UNITS & PACKAGE QUANTITIES COVERAGE (unique products) ===")
        has_model = 0
        has_unit = 0
        has_pack = 0
        unit_examples: Counter[str] = Counter()
        for p in unique_products.values():
            title = str(p["title"] or "")
            desc = str(p["description"] or "")
            full = f"{title} {desc}"
            if MODEL_PATTERN.search(title):
                has_model += 1
            units = UNIT_PATTERN.findall(full)
            if units:
                has_unit += 1
                for u in units[:5]:
                    unit_tok = re.sub(r"[\d.,\s]+", "", u.lower())
                    unit_examples[unit_tok] += 1
            if PACK_PATTERN.search(full):
                has_pack += 1
        log(f"  Title has alphanumeric model token : {has_model:5d} / {len(unique_products)} ({pct(has_model, len(unique_products))})")
        log(f"  Title/desc has measurement unit    : {has_unit:5d} / {len(unique_products)} ({pct(has_unit, len(unique_products))})")
        log(f"  Title/desc has pack/quantity cue   : {has_pack:5d} / {len(unique_products)} ({pct(has_pack, len(unique_products))})")
        log(f"  Top 15 unit tokens: {unit_examples.most_common(15)}")

        log("\n=== 7. REPRESENTATIVE RAW PAIRS (train_large) ===")
        samples = {
            "MATCH (label=1, both have price/brand)": [
                r
                for r in train_rows
                if r["label"] == 1
                and not is_missing(r["brand_left"])
                and not is_missing(r["brand_right"])
                and not is_missing(r["price_left"])
                and not is_missing(r["price_right"])
            ][:2],
            "MATCH (label=1, missing brand or price)": [
                r
                for r in train_rows
                if r["label"] == 1 and (is_missing(r["brand_left"]) or is_missing(r["price_right"]))
            ][:2],
            "HARD NEGATIVE (label=0, is_hard_negative=True)": [
                r for r in train_rows if r["label"] == 0 and r.get("is_hard_negative") is True
            ][:3],
            "EASY NEGATIVE (label=0, is_hard_negative=False)": [
                r for r in train_rows if r["label"] == 0 and r.get("is_hard_negative") is False
            ][:2],
        }
        for label_desc, items in samples.items():
            log(f"\n--- {label_desc} ---")
            for idx, r in enumerate(items, 1):
                log(
                    f"[{idx}] pair_id={r['pair_id']} | label={r['label']} | hard_neg={r.get('is_hard_negative')} | "
                    f"clusters=({r['cluster_id_left']}, {r['cluster_id_right']})"
                )
                log(
                    f"  LEFT : title={r['title_left']!r} | brand={r['brand_left']!r} | "
                    f"price={r['price_left']!r} {r['priceCurrency_left']!r}"
                )
                log(
                    f"  RIGHT: title={r['title_right']!r} | brand={r['brand_right']!r} | "
                    f"price={r['price_right']!r} {r['priceCurrency_right']!r}"
                )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSaved full audit output to {OUT_PATH}")


if __name__ == "__main__":
    main()
