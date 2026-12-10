"""يبني مجموعة الاختبار: 25 حالة عربية، منها حالات قابلة للإجابة وحالات خارج النطاق.

التشغيل: python scripts/make_eval.py
"""

import io
import json
import os

from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "data", "images")
OUT = os.path.join(ROOT, "eval", "images")
os.makedirs(OUT, exist_ok=True)

# (case id, listing photo, variant, question, expected id or None, kind, note)
CASES = [
    ("c01", "VD-101", "bright", "عايز شقة 3 غرف في التجمع الخامس في حدود 7 مليون", "VD-101", "answerable", "صورة مطابقة + سعر"),
    ("c02", "VD-102", "crop", "شقة غرفتين في التجمع الخامس", "VD-102", "answerable", "قص 6% من الأطراف"),
    ("c03", "VD-103", "jpeg", "دوبلكس في التجمع الخامس فيه حديقة", "VD-103", "answerable", "ضغط JPEG"),
    ("c04", "VD-105", "dark", "استوديو مفروش في التجمع الخامس", "VD-105", "answerable", "إضاءة أقل 12%"),
    ("c05", "VD-106", "plain", "تاون هاوس في التجمع الخامس بحديقة", "VD-106", "answerable", "صورة كما هي"),
    ("c06", "VD-201", "bright", "فيلا في الشيخ زايد فيها حمام سباحة", "VD-201", "answerable", "إضاءة أعلى 12%"),
    ("c07", "VD-202", "crop", "شقة 3 غرف في الشيخ زايد", "VD-202", "answerable", "قص 6%"),
    ("c08", "VD-204", "jpeg", "شقة مفروشة في الشيخ زايد", "VD-204", "answerable", "ضغط JPEG"),
    ("c09", "VD-301", "plain", "فيلا في 6 أكتوبر", "VD-301", "answerable", "صورة كما هي"),
    ("c10", "VD-302", "dark", "شقة في أكتوبر في حدود 5 مليون", "VD-302", "answerable", "إضاءة أقل"),
    ("c11", "VD-401", "plain", "شقة في المعادي", "VD-401", "answerable", "صورة كما هي"),
    ("c12", "VD-501", "bright", "شقة في مدينة نصر", "VD-501", "answerable", "إضاءة أعلى"),
    ("c13", "VD-601", "crop", "شقة بفيو في المقطم", "VD-601", "answerable", "قص 6%"),
    ("c14", "VD-702", "plain", "بنتهاوس في مصر الجديدة", "VD-702", "answerable", "صورة كما هي"),
    ("c15", "VD-801", "jpeg", "شاليه مفروش في العين السخنة", "VD-801", "answerable", "ضغط JPEG"),
    ("o01", "VD-101", "plain", "عايز شقة 5 غرف في التجمع الخامس", None, "out_of_scope", "مفيش 5 غرف في العينة"),
    ("o02", "VD-201", "plain", "عايز فيلا في العين السخنة", None, "out_of_scope", "مفيش فيلا في السخنة"),
    ("o03", None, "chart", "عندكم شقق في التجمع الخامس؟", None, "out_of_scope", "صورة مش عقار: رسم بياني"),
    ("o04", None, "card", "عندكم شقق في المعادي؟", None, "out_of_scope", "صورة مش عقار: كارت بسيط"),
    ("o05", "VD-801", "plain", "شاليه في الرياض", None, "out_of_scope", "الرياض مش في العينة"),
    ("o06", "VD-101", "plain", "عايز شقة في حدود مليونين", None, "out_of_scope", "أرخص وحدة 2.6 مليون"),
    ("o07", "VD-302", "plain", "عايز شقة 4 غرف في أكتوبر", None, "out_of_scope", "مفيش 4 غرف في أكتوبر"),
    ("o08", "VD-401", "plain", "شقة 4 غرف في المعادي", None, "out_of_scope", "مفيش 4 غرف في المعادي"),
    ("o09", None, "bath", "عايز حاجة زي كده في التجمع الخامس", None, "out_of_scope", "صورة مش من العينة: حمام"),
    ("o10", None, "night", "فيه حاجة زي دي في الشيخ زايد؟", None, "out_of_scope", "صورة مش من العينة: منظر ليلي"),
]


def variant(path, kind):
    img = Image.open(path).convert("RGB")
    if kind == "bright":
        return ImageEnhance.Brightness(img).enhance(1.12)
    if kind == "dark":
        return ImageEnhance.Brightness(img).enhance(0.88)
    if kind == "crop":
        w, h = img.size
        return img.crop((int(w * 0.06), int(h * 0.06), int(w * 0.94), int(h * 0.94)))
    if kind == "jpeg":
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=60)
        buf.seek(0)
        return Image.open(buf).convert("RGB")
    return img


def make_chart(path):
    from PIL import ImageDraw
    img = Image.new("RGB", (640, 420), (245, 246, 248))
    d = ImageDraw.Draw(img)
    for i in range(8):
        h = 40 + (i * 47) % 220
        d.rectangle([60 + i * 62, 340 - h, 108 + i * 62, 340], fill=(60 + i * 18, 95, 155))
    d.line([50, 340, 600, 340], fill=(60, 60, 60), width=3)
    img.save(path)


def make_card(path):
    from PIL import ImageDraw
    img = Image.new("RGB", (640, 420), (28, 32, 44))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([120, 90, 520, 330], radius=24, fill=(38, 44, 60))
    d.ellipse([160, 130, 260, 230], fill=(240, 180, 90))
    d.rectangle([290, 150, 470, 170], fill=(210, 214, 222))
    d.rectangle([290, 195, 440, 212], fill=(150, 156, 170))
    img.save(path)


def make_bath(path):
    from PIL import ImageDraw
    img = Image.new("RGB", (640, 420), (222, 236, 242))
    d = ImageDraw.Draw(img)
    for r in range(6):
        for c in range(9):
            d.rectangle([c * 72, r * 70, c * 72 + 68, r * 70 + 66],
                        fill=(196 - (r * 6) % 24, 226, 238) if (r + c) % 2 else (168, 208, 226))
    d.rectangle([60, 300, 260, 400], fill=(250, 250, 252))
    d.ellipse([300, 250, 520, 390], fill=(252, 252, 254))
    d.ellipse([330, 275, 490, 360], fill=(210, 226, 236))
    img.save(path)


def make_night(path):
    from PIL import ImageDraw
    img = Image.new("RGB", (640, 420), (18, 22, 44))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 300], fill=(14, 18, 38))
    d.rectangle([80, 120, 420, 400], fill=(30, 34, 52))
    for r in range(4):
        for c in range(5):
            lit = (r * 5 + c) % 3 != 0
            d.rectangle([100 + c * 62, 140 + r * 62, 140 + c * 62, 180 + r * 62],
                        fill=(240, 210, 130) if lit else (24, 28, 42))
    d.rectangle([0, 400, 640, 420], fill=(40, 44, 56))
    img.save(path)


def main():
    cases = []
    for (cid, photo, kind, question, expected, label, note) in CASES:
        out = os.path.join(OUT, f"{cid}.png")
        if kind == "chart":
            make_chart(out)
        elif kind == "card":
            make_card(out)
        elif kind == "bath":
            make_bath(out)
        elif kind == "night":
            make_night(out)
        else:
            variant(os.path.join(IMAGES, f"{photo}.png"), kind).save(out)
        cases.append({
            "id": cid,
            "question": question,
            "image": f"eval/images/{cid}.png",
            "expected": expected,
            "kind": label,
            "note": note,
        })
    with open(os.path.join(ROOT, "eval", "cases.jsonl"), "w", encoding="utf-8") as fh:
        for case in cases:
            fh.write(json.dumps(case, ensure_ascii=False) + "\n")
    print(f"{len(cases)} cases written to eval/cases.jsonl")


if __name__ == "__main__":
    main()
