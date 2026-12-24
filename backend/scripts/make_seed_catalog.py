"""Generates data/seed_catalog.json: the fictional seed catalog (second data source).

All brands, products and prices here are FICTIONAL and labelled as seed data.
The catalog deliberately contains the hard cases the brief asks us to handle:
- items with no price or unknown availability   -> "missing information"
- items whose price is older than 7 days        -> "stale information"
- the same model_number from two stores at different prices -> "conflicting information"

Run:  uv run python scripts/make_seed_catalog.py
"""

import json
import random
from pathlib import Path

random.seed(42)  # same output every run
STORES = ["NovaMart", "SouqTech", "AmmanDigital"]
CURRENCY_BY_STORE = {"NovaMart": "USD", "SouqTech": "SAR", "AmmanDigital": "JOD"}
USD_RATE = {"USD": 1.0, "SAR": 3.75, "JOD": 0.709}

# (brand, model name, base USD price, specs)
CATALOG = {
    "laptop": [
        ("Zentek", "AirBook 14", 899, {"ram_gb": 16, "storage_gb": 512, "cpu": "Z7", "screen_in": 14, "weight_kg": 1.3}),
        ("Zentek", "AirBook 16", 1199, {"ram_gb": 16, "storage_gb": 1024, "cpu": "Z7", "screen_in": 16, "weight_kg": 1.8}),
        ("Orion", "Strike G15", 1349, {"ram_gb": 32, "storage_gb": 1024, "cpu": "O9", "gpu": "RX-70", "screen_in": 15.6, "weight_kg": 2.4}),
        ("Orion", "Strike G17", 1799, {"ram_gb": 32, "storage_gb": 2048, "cpu": "O9", "gpu": "RX-80", "screen_in": 17.3, "weight_kg": 2.9}),
        ("Lumio", "WorkPad 13", 649, {"ram_gb": 8, "storage_gb": 256, "cpu": "L5", "screen_in": 13.3, "weight_kg": 1.2}),
        ("Lumio", "WorkPad 15", 749, {"ram_gb": 16, "storage_gb": 512, "cpu": "L5", "screen_in": 15.6, "weight_kg": 1.7}),
        ("Kestrel", "Student 14", 429, {"ram_gb": 8, "storage_gb": 256, "cpu": "K3", "screen_in": 14, "weight_kg": 1.5}),
        ("Kestrel", "Creator 16", 1599, {"ram_gb": 32, "storage_gb": 1024, "cpu": "K9", "gpu": "RX-70", "screen_in": 16, "weight_kg": 2.1}),
    ],
    "phone": [
        ("Zentek", "Z Phone 12", 799, {"storage_gb": 256, "ram_gb": 8, "camera_mp": 50, "battery_mah": 4800, "screen_in": 6.4}),
        ("Zentek", "Z Phone 12 Pro", 1099, {"storage_gb": 512, "ram_gb": 12, "camera_mp": 200, "battery_mah": 5000, "screen_in": 6.8}),
        ("Lumio", "Lumi A5", 299, {"storage_gb": 128, "ram_gb": 6, "camera_mp": 48, "battery_mah": 5000, "screen_in": 6.5}),
        ("Lumio", "Lumi A7", 399, {"storage_gb": 256, "ram_gb": 8, "camera_mp": 64, "battery_mah": 5000, "screen_in": 6.6}),
        ("Orion", "Pulse X", 649, {"storage_gb": 256, "ram_gb": 12, "camera_mp": 50, "battery_mah": 5500, "screen_in": 6.7}),
        ("Kestrel", "K Mini", 199, {"storage_gb": 64, "ram_gb": 4, "camera_mp": 13, "battery_mah": 4000, "screen_in": 6.1}),
        ("Kestrel", "K Max", 549, {"storage_gb": 256, "ram_gb": 8, "camera_mp": 108, "battery_mah": 6000, "screen_in": 6.9}),
    ],
    "headphones": [
        ("Sonora", "Quiet 700", 349, {"type": "over-ear", "anc": True, "battery_h": 30, "wireless": True}),
        ("Sonora", "Buds Pro", 199, {"type": "in-ear", "anc": True, "battery_h": 8, "wireless": True}),
        ("Sonora", "Buds Lite", 79, {"type": "in-ear", "anc": False, "battery_h": 6, "wireless": True}),
        ("Orion", "Studio M", 149, {"type": "over-ear", "anc": False, "battery_h": 0, "wireless": False}),
        ("Lumio", "Travel ANC", 129, {"type": "over-ear", "anc": True, "battery_h": 40, "wireless": True}),
        ("Kestrel", "Sport Fit", 59, {"type": "in-ear", "anc": False, "battery_h": 9, "wireless": True}),
    ],
    "monitor": [
        ("Vista", "View 24", 179, {"screen_in": 24, "resolution": "1920x1080", "refresh_hz": 75, "panel": "IPS"}),
        ("Vista", "View 27 QHD", 299, {"screen_in": 27, "resolution": "2560x1440", "refresh_hz": 144, "panel": "IPS"}),
        ("Vista", "View 32 4K", 499, {"screen_in": 32, "resolution": "3840x2160", "refresh_hz": 60, "panel": "VA"}),
        ("Orion", "Arena 27", 399, {"screen_in": 27, "resolution": "2560x1440", "refresh_hz": 240, "panel": "OLED"}),
        ("Lumio", "Office 24", 139, {"screen_in": 24, "resolution": "1920x1080", "refresh_hz": 60, "panel": "IPS"}),
    ],
    "tablet": [
        ("Zentek", "Slate 11", 599, {"storage_gb": 128, "screen_in": 11, "stylus": True, "cellular": False}),
        ("Zentek", "Slate 13", 899, {"storage_gb": 256, "screen_in": 13, "stylus": True, "cellular": True}),
        ("Lumio", "Tab 10", 229, {"storage_gb": 64, "screen_in": 10.1, "stylus": False, "cellular": False}),
        ("Kestrel", "Kids Tab 8", 119, {"storage_gb": 32, "screen_in": 8, "stylus": False, "cellular": False}),
    ],
}


def build() -> list[dict]:
    items, n = [], 0
    for category, products in CATALOG.items():
        for brand, model, usd, specs in products:
            model_number = f"{brand[:3].upper()}-{model.replace(' ', '').upper()}"
            # Most products appear in 1 store; every third one in 2 stores (duplicates to merge).
            stores = random.sample(STORES, 2 if n % 3 == 0 else 1)
            for store in stores:
                n += 1
                cur = CURRENCY_BY_STORE[store]
                # Small store-to-store price differences (up to +-6%) create real conflicts.
                price = round(usd * USD_RATE[cur] * random.uniform(0.94, 1.06), 2)
                age_days = random.choice([0, 1, 2, 3, 5, 12, 30])  # 12 and 30 days = stale
                item = {
                    "id": f"seed-{n:03d}",
                    "name": f"{brand} {model}",
                    "brand": brand,
                    "category": category,
                    "price": price,
                    "currency": cur,
                    "availability": random.choice(["in_stock", "in_stock", "in_stock", "out_of_stock"]),
                    "url": f"https://example.com/seed/{store.lower()}/{model_number.lower()}",
                    # An age, not a date: db.py turns it into a date when the app starts,
                    # so the catalog always has both fresh and stale prices.
                    "price_age_days": age_days,
                    "specs": specs,
                    "model_number": model_number,
                }
                # Missing information cases.
                if n % 11 == 0:
                    item["price"] = None
                if n % 13 == 0:
                    item["availability"] = None
                items.append(item)
    return items


if __name__ == "__main__":
    out = Path(__file__).parent.parent / "data" / "seed_catalog.json"
    items = build()
    out.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(items)} items to {out}")
