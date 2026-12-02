"""Generate SYNTHETIC sample data in the Part 1 CSV format.

THIS IS NOT ZEPTO DATA. Zepto's bot check blocked the real crawl (see HALF_PAGE.md).
Every product, brand, price, rank and store id here is invented by a seeded random
generator, so the file shows the format and shape only. Brands are made up.
Run: python zepto/synthetic/make_sample.py   (writes sample_synthetic_part1.csv next to this file)
"""
import csv, random, os
from datetime import datetime, timezone

random.seed(20261202)
LOCALITIES = {  # invented store ids, one per address
    "Koramangala 5th Block, 560095": "SYN-ST-01",
    "Whitefield (ITPL Main Road), 560066": "SYN-ST-02",
    "Yelahanka New Town, 560064": "SYN-ST-03",
}
KEYWORDS = {
    "protein bar": ("Protein Bar", 45, 120), "peanut butter": ("Peanut Butter", 90, 340),
    "greek yogurt": ("Greek Yogurt", 35, 110), "cold coffee": ("Cold Coffee", 40, 130),
    "energy drink": ("Energy Drink", 90, 140), "dark chocolate": ("Dark Chocolate", 80, 260),
    "muesli": ("Muesli", 150, 420), "ice cream": ("Ice Cream", 30, 380),
    "chips": ("Potato Chips", 10, 90), "paneer": ("Paneer", 85, 190),
}
BRANDS = ["Brandalpha", "Northfield Foods", "Greenleaf Co", "Kestrel Nutrition", "Maple Lane",
          "Pinecrest", "Sunvale", "Urbanbite", "Oakhill Dairy", "Zenith Pantry", "Lumo Snacks"]
FLAVOURS = ["Classic", "Chocolate", "Almond", "Berry", "Salted", "Original", "Crunchy", "Light"]
SIZES = ["50 g", "100 g", "200 g", "250 g", "500 g", "1 L"]
COLS = ["locality", "keyword", "position", "product", "brand", "sponsored", "price", "in stock",
        "units available", "store_id", "crawled_at", "synthetic"]

rows = []
t0 = datetime(2026, 12, 2, 6, 0, 0, tzinfo=timezone.utc)
for li, (loc, sid) in enumerate(LOCALITIES.items()):
    for ki, (kw, (noun, lo, hi)) in enumerate(KEYWORDS.items()):
        n = random.randint(6, 10)
        spons = set(random.sample(range(1, 5), random.randint(1, 2)))
        for pos in range(1, n + 1):
            brand = random.choice(BRANDS)
            name = f"{brand} {random.choice(FLAVOURS)} {noun} {random.choice(SIZES)}"
            price = round(random.uniform(lo, hi))
            instock = random.random() > 0.08
            units = random.randint(2, 40) if instock and random.random() < 0.6 else ""
            if not instock:
                units = 0
            ts = t0.replace(minute=(li * 10 + ki) % 60, second=(pos * 7) % 60)
            rows.append([loc, kw, pos, name, brand, "yes" if pos in spons else "no", price,
                         "yes" if instock else "no", units, sid, ts.isoformat(), "yes"])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_synthetic_part1.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(COLS); w.writerows(rows)
print(f"wrote {len(rows)} SYNTHETIC rows to {out}")
