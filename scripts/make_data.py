"""بناء العينة التجريبية: 25 وحدة وصورها التوضيحية.

كل البيانات مُختلقة للعرض فقط: لا شركة حقيقية ولا عميل ولا وحدة حقيقية.
التشغيل: python scripts/make_data.py
"""

import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
IMAGES = os.path.join(DATA, "images")
os.makedirs(IMAGES, exist_ok=True)

# id, area, street, type, beds, baths, sqm, price, floor, finishing, status, features, has_photo, scene
ROWS = [
    ("VD-101", "new_cairo", "التجمع الخامس، شارع التسعين الشمالي", "apartment", 3, 2, 165, 6_400_000, 4, "semi-finished", "available", ["elevator", "balcony", "parking"], True, "interior"),
    ("VD-102", "new_cairo", "التجمع الخامس، شارع التسعين الجنوبي", "apartment", 2, 1, 110, 4_300_000, 2, "finished", "available", ["elevator", "balcony"], True, "interior"),
    ("VD-103", "new_cairo", "التجمع الخامس، بيت الوطن", "duplex", 4, 3, 240, 11_800_000, 1, "finished", "available", ["garden", "parking"], True, "interior"),
    ("VD-104", "new_cairo", "التجمع الأول، البنفسج", "apartment", 3, 2, 145, 5_100_000, 3, "semi-finished", "reserved", ["elevator"], False, None),
    ("VD-105", "new_cairo", "التجمع الخامس، اللوتس", "studio", 1, 1, 62, 2_600_000, 1, "furnished", "available", ["furnished", "elevator"], True, "interior"),
    ("VD-106", "new_cairo", "التجمع الخامس، النرجس", "townhouse", 4, 3, 265, 14_500_000, 0, "finished", "available", ["garden", "parking", "view"], True, "exterior"),
    ("VD-107", "new_cairo", "التجمع الثالث، بوابة الشروق", "apartment", 3, 2, 150, 4_950_000, 5, "finished", "available", ["elevator", "balcony", "parking"], False, None),
    ("VD-108", "new_cairo", "التجمع الخامس، داون تاون", "office", 0, 1, 90, 3_900_000, 2, "finished", "available", ["elevator", "parking"], True, "interior"),
    ("VD-201", "sheikh_zayed", "بيفرلي هيلز، المرحلة الثانية", "villa", 5, 4, 420, 18_000_000, 0, "finished", "available", ["garden", "pool", "parking", "view"], True, "exterior"),
    ("VD-202", "sheikh_zayed", "وست تاون", "apartment", 3, 2, 155, 5_800_000, 3, "semi-finished", "available", ["elevator", "balcony"], True, "interior"),
    ("VD-203", "sheikh_zayed", "زايد 2000", "duplex", 4, 3, 230, 9_700_000, 1, "finished", "available", ["garden", "parking"], False, None),
    ("VD-204", "sheikh_zayed", "الباتيو 5", "apartment", 2, 2, 118, 4_600_000, 2, "furnished", "available", ["furnished", "elevator", "balcony"], True, "interior"),
    ("VD-205", "sheikh_zayed", "جرين هيلز", "villa", 6, 5, 520, 24_000_000, 0, "finished", "sold", ["garden", "pool", "parking"], False, None),
    ("VD-301", "october", "دريم لاند، المرحلة الثانية", "villa", 4, 3, 340, 12_500_000, 0, "finished", "available", ["garden", "parking", "view"], True, "exterior"),
    ("VD-302", "october", "بالم هيلز أكتوبر", "apartment", 3, 2, 140, 4_100_000, 3, "semi-finished", "available", ["elevator", "balcony"], True, "interior"),
    ("VD-303", "october", "حدائق أكتوبر", "apartment", 2, 1, 95, 2_900_000, 1, "finished", "available", ["elevator"], False, None),
    ("VD-401", "maadi", "دجلة، شارع 9", "apartment", 3, 2, 160, 6_900_000, 2, "finished", "available", ["balcony", "elevator"], True, "interior"),
    ("VD-402", "maadi", "سرايات المعادي", "villa", 4, 3, 300, 15_500_000, 0, "finished", "available", ["garden", "parking"], False, None),
    ("VD-501", "nasr_city", "عباس العقاد", "apartment", 3, 2, 130, 3_700_000, 6, "finished", "available", ["elevator", "balcony"], True, "interior"),
    ("VD-502", "nasr_city", "الحي السابع", "apartment", 2, 1, 100, 2_800_000, 3, "semi-finished", "available", ["elevator"], False, None),
    ("VD-601", "mokattam", "هضبة المقطم", "apartment", 3, 2, 125, 3_200_000, 4, "finished", "available", ["elevator", "view"], True, "interior"),
    ("VD-701", "heliopolis", "كوربة", "apartment", 2, 1, 105, 3_400_000, 3, "furnished", "available", ["furnished", "elevator"], False, None),
    ("VD-702", "heliopolis", "شيراتون ريزيدنس", "penthouse", 4, 3, 210, 8_400_000, 8, "finished", "available", ["view", "parking", "balcony"], True, "exterior"),
    ("VD-801", "ain_sokhna", "ستيلا دي ماري", "chalet", 2, 1, 85, 3_100_000, 1, "furnished", "available", ["furnished", "pool", "view"], True, "exterior"),
    ("VD-802", "ain_sokhna", "لافيستا كاسكادا", "chalet", 3, 2, 120, 4_800_000, 1, "furnished", "available", ["pool", "view", "furnished"], False, None),
]

AREA_AR = {
    "new_cairo": "القاهرة الجديدة", "sheikh_zayed": "الشيخ زايد", "october": "6 أكتوبر",
    "maadi": "المعادي", "nasr_city": "مدينة نصر", "mokattam": "المقطم",
    "heliopolis": "مصر الجديدة", "ain_sokhna": "العين السخنة",
}
TYPE_AR = {
    "apartment": "شقة", "villa": "فيلا", "duplex": "دوبلكس", "studio": "استوديو",
    "townhouse": "تاون هاوس", "chalet": "شاليه", "office": "مكتب", "penthouse": "بنتهاوس",
}
FEAT_AR = {"garden": "حديقة خاصة", "pool": "حمام سباحة", "view": "فيو مفتوح", "parking": "جراج",
           "furnished": "مفروش", "elevator": "أسانسير", "balcony": "بلكونة"}
FIN_AR = {"finished": "تشطيب كامل", "semi-finished": "نصف تشطيب", "furnished": "مفروشة"}
STATUS_AR = {"available": "متاحة", "reserved": "محجوزة", "sold": "مباعة"}


def build_listings():
    out = []
    for (lid, area, street, ptype, beds, baths, sqm, price, floor, fin, status, feats, has_photo, scene) in ROWS:
        feats_ar = "، ".join(FEAT_AR[f] for f in feats)
        title = f"{TYPE_AR[ptype]} في {AREA_AR[area]}"
        floor_text = "أرضي" if floor == 0 else f"الدور {floor}"
        desc = (f"{title}، {street}، {beds} غرف و{baths} حمام، {sqm} متر مربع، {floor_text}، "
                f"{FIN_AR[fin]}، {feats_ar}. السعر {price:,} جنيه. الحالة {STATUS_AR[status]}.")
        out.append({
            "id": lid,
            "title": title,
            "area": area,
            "area_ar": AREA_AR[area],
            "street": street,
            "type": ptype,
            "type_ar": TYPE_AR[ptype],
            "bedrooms": beds,
            "bathrooms": baths,
            "size_sqm": sqm,
            "price_egp": price,
            "floor": floor,
            "finishing": fin,
            "status": status,
            "features": feats,
            "features_ar": [FEAT_AR[f] for f in feats],
            "image": f"images/{lid}.png" if has_photo else None,
            "scene": scene,
            "description": desc,
        })
    return out


def scene_palette(lid):
    h = sum((i + 1) * ord(c) for i, c in enumerate(lid))
    wall = (150 + h % 60, 140 + (h * 3) % 55, 120 + (h * 7) % 50)
    floor = (90 + (h * 5) % 60, 70 + (h * 2) % 50, 55 + (h * 11) % 40)
    accent = (60 + (h * 13) % 120, 80 + (h * 17) % 110, 90 + (h * 19) % 100)
    return wall, floor, accent


def draw_interior(d, w, h, pal, seed):
    wall, floor, accent = pal
    d.rectangle([0, 0, w, int(h * 0.62)], fill=wall)
    d.rectangle([0, int(h * 0.62), w, h], fill=floor)
    # window: position, size and sky tone vary per listing
    wx = int(w * (0.06 + (seed * 7 % 5) * 0.09))
    wy = int(h * (0.08 + (seed * 3 % 4) * 0.05))
    ww = int(w * (0.22 + (seed % 3) * 0.08))
    wh = int(h * (0.22 + (seed % 4) * 0.06))
    sky = [(176, 206, 232), (150, 190, 225), (205, 220, 235), (120, 170, 210)][seed % 4]
    d.rectangle([wx, wy, wx + ww, wy + wh], fill=sky)
    d.rectangle([wx, wy, wx + ww, wy + wh], outline=(245, 245, 245), width=5)
    if seed % 2:
        d.line([wx + ww // 2, wy, wx + ww // 2, wy + wh], fill=(245, 245, 245), width=5)
    else:
        d.line([wx, wy + wh // 2, wx + ww, wy + wh // 2], fill=(245, 245, 245), width=5)
    # furniture: a sofa block on one side, its size and colour vary
    if seed % 3 == 0:
        fx0, fx1 = int(w * 0.60), int(w * 0.94)
        d.rectangle([fx0, int(h * 0.44), fx1, int(h * 0.72)], fill=accent)
        d.rectangle([fx0, int(h * 0.40), fx1, int(h * 0.48)], fill=tuple(min(255, c + 30) for c in accent))
    elif seed % 3 == 1:
        d.rectangle([int(w * 0.55), int(h * 0.50), int(w * 0.86), int(h * 0.78)], fill=accent)
        d.rectangle([int(w * 0.58), int(h * 0.34), int(w * 0.83), int(h * 0.50)], fill=tuple(max(0, c - 30) for c in accent))
    else:
        d.rectangle([int(w * 0.30), int(h * 0.46), int(w * 0.78), int(h * 0.70)], fill=accent)
        d.rectangle([int(w * 0.30), int(h * 0.42), int(w * 0.78), int(h * 0.48)], fill=tuple(min(255, c + 20) for c in accent))
    # rug, lamp, plant
    d.ellipse([int(w * (0.08 + (seed % 4) * 0.06)), int(h * 0.74), int(w * 0.52), int(h * 0.95)],
              fill=tuple(max(0, c - 40) for c in floor))
    lx = int(w * (0.88 if seed % 2 else 0.14))
    d.line([lx, int(h * 0.28), lx, int(h * 0.60)], fill=(70, 70, 70), width=3)
    d.ellipse([lx - int(w * 0.045), int(h * 0.22), lx + int(w * 0.045), int(h * 0.30)], fill=(250, 236, 190))
    if seed % 2 == 0:
        px, py = int(w * 0.94), int(h * 0.86)
        d.rectangle([px - 16, py - 34, px + 16, py], fill=(150, 105, 70))
        d.ellipse([px - 40, py - 95, px + 40, py - 25], fill=(70, 120, 60))


def draw_exterior(d, w, h, pal, seed):
    wall, floor, accent = pal
    sky = [(160, 200, 235), (135, 185, 230), (190, 215, 235), (110, 165, 215)][seed % 4]
    ground = [(120, 140, 105), (150, 140, 100), (110, 130, 115), (170, 160, 130)][seed % 4]
    d.rectangle([0, 0, w, int(h * 0.55)], fill=sky)
    d.rectangle([0, int(h * 0.55), w, h], fill=ground)
    bx0 = int(w * (0.04 + (seed % 5) * 0.06))
    bw = int(w * (0.44 + (seed % 4) * 0.10))
    by0 = int(h * (0.12 + (seed % 3) * 0.06))
    bx1, by1 = bx0 + bw, int(h * 0.82)
    d.rectangle([bx0, by0, bx1, by1], fill=wall)
    cols = 2 + seed % 4
    rows = 2 + seed % 3
    for r in range(rows):
        for c in range(cols):
            x = bx0 + int((c + 0.25) * bw / cols)
            y = by0 + int((r + 0.25) * (by1 - by0) / rows)
            ww = int(bw / cols * 0.5)
            wh = int((by1 - by0) / rows * 0.45)
            d.rectangle([x, y, x + ww, y + wh], fill=(90, 120, 150) if (r + c + seed) % 2 else (242, 246, 250))
    if seed % 3 == 0:
        d.rectangle([bx0 + int(bw * 0.1), by1 - int(h * 0.16), bx0 + int(bw * 0.35), by1], fill=(120, 90, 65))
    d.rectangle([bx0 - int(w * 0.04), by1 - 8, bx1 + int(w * 0.04), by1], fill=floor)
    tx = int(w * (0.86 if seed % 2 else 0.12))
    d.rectangle([tx - 6, int(h * 0.60), tx + 6, h], fill=(95, 70, 45))
    d.ellipse([tx - 52, int(h * 0.42), tx + 52, int(h * 0.70)], fill=(80 + seed * 5 % 40, 125, 65))
    if seed % 2:
        d.rectangle([int(w * 0.02), int(h * 0.80), int(w * 0.30), int(h * 0.86)], fill=(200, 200, 205))


def make_images(listings):
    made = []
    for idx, item in enumerate(listings):
        if not item["image"]:
            continue
        w, h = 640, 420
        img = Image.new("RGB", (w, h), (255, 255, 255))
        d = ImageDraw.Draw(img)
        pal = scene_palette(item["id"])
        if item["scene"] == "exterior":
            draw_exterior(d, w, h, pal, idx)
        else:
            draw_interior(d, w, h, pal, idx)
        d.text((14, h - 24), "SAMPLE PLACEHOLDER", fill=(245, 245, 245))
        img.save(os.path.join(IMAGES, f"{item['id']}.png"))
        made.append(item["id"])
    return made


def main():
    listings = build_listings()
    with open(os.path.join(DATA, "listings.json"), "w", encoding="utf-8") as fh:
        json.dump({"source": "عينة تجريبية مُختلقة للعرض، لا شركة ولا عميل حقيقي",
                   "currency": "EGP", "listings": listings}, fh, ensure_ascii=False, indent=2)
    made = make_images(listings)
    print(f"{len(listings)} listings written, {len(made)} placeholder images")


if __name__ == "__main__":
    main()
