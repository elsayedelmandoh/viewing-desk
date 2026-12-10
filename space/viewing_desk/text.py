"""معالجة النص العربي: تطبيع، تقسيم لكلمات، واستخراج الفلاتر من السؤال."""

import re

ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
_DIACRITICS = re.compile(r"[\u0617-\u061A\u064B-\u0652\u0670\u0640]")
_NORM = {"\u0623": "\u0627", "\u0625": "\u0627", "\u0622": "\u0627", "\u0649": "\u064a", "\u0629": "\u0647"}

STOP = set("""
في من على عن الى إلى مع عند عندكم عندك فيه فين ايه ايش هو هي هم انا احنا ليه ليش ممكن لو تحب حضرتك
الوحدة وحدة وحدات شقة شقق سعر سعره بكام كام جنيه متر هل يوجد توجد موجود متوفر متاح لي ليا معايا ازاي
اذا كان ذلك هذه هذا تلك اللي التي الذي عايز عاوز محتاج ابغى ابحث بدور ادور و او ثم لكن كمان بردو
عندي معايا حاجة حاجه شويه شوية ياريت من فضلك بعد قبل كل ايضا أيضاً عندى
""".split())

AREA_PHRASES = [
    ("التجمع الخامس", "new_cairo"), ("القاهرة الجديدة", "new_cairo"), ("التجمع", "new_cairo"),
    ("الشيخ زايد", "sheikh_zayed"), ("زايد", "sheikh_zayed"),
    ("6 اكتوبر", "october"), ("6 أكتوبر", "october"), ("اكتوبر", "october"), ("أكتوبر", "october"),
    ("المعادي", "maadi"), ("المعادى", "maadi"), ("معادي", "maadi"),
    ("مدينة نصر", "nasr_city"), ("نصر", "nasr_city"),
    ("المقطم", "mokattam"), ("مقطم", "mokattam"),
    ("مصر الجديدة", "heliopolis"), ("هليوبوليس", "heliopolis"),
    ("العين السخنة", "ain_sokhna"), ("السخنة", "ain_sokhna"), ("السخنه", "ain_sokhna"),
    ("الاسكندرية", "alexandria"), ("اسكندرية", "alexandria"),
    ("الرياض", "riyadh"),
]

TYPE_PHRASES = [
    ("تاون هاوس", "townhouse"), ("تاون", "townhouse"), ("بنتهاوس", "penthouse"),
    ("دوبلكس", "duplex"), ("استوديو", "studio"), ("شاليه", "chalet"), ("فيلا", "villa"),
    ("شقة", "apartment"), ("شقه", "apartment"), ("شقق", "apartment"),
    ("مكتب", "office"), ("روف", "roof"),
]

FEATURE_PHRASES = [
    ("حمام سباحة", "pool"), ("مسبح", "pool"), ("سباحة", "pool"),
    ("حديقة", "garden"), ("حديقه", "garden"), ("فيو", "view"), ("منظر", "view"),
    ("جراج", "parking"), ("باركنج", "parking"), ("مفروش", "furnished"),
    ("اسانسير", "elevator"), ("أسانسير", "elevator"), ("مصعد", "elevator"),
    ("بلكونة", "balcony"), ("بلكونه", "balcony"),
]

AREA_LABELS = {
    "new_cairo": "القاهرة الجديدة", "sheikh_zayed": "الشيخ زايد", "october": "6 أكتوبر",
    "maadi": "المعادي", "nasr_city": "مدينة نصر", "mokattam": "المقطم",
    "heliopolis": "مصر الجديدة", "ain_sokhna": "العين السخنة", "alexandria": "الإسكندرية",
    "riyadh": "الرياض",
}

TYPE_LABELS = {
    "apartment": "شقة", "villa": "فيلا", "duplex": "دوبلكس", "studio": "استوديو",
    "townhouse": "تاون هاوس", "chalet": "شاليه", "office": "مكتب", "roof": "روف",
    "penthouse": "بنتهاوس",
}

FEATURE_LABELS = {
    "garden": "حديقة خاصة", "pool": "حمام سباحة", "view": "فيو مفتوح",
    "parking": "جراج", "furnished": "مفروش", "elevator": "أسانسير", "balcony": "بلكونة",
}

_SCALE = {"مليون": 1_000_000, "مليونين": 2_000_000, "الف": 1_000, "ألف": 1_000, "k": 1_000}
_NUM = r"(\d+(?:[.,]\d+)?)\s*(مليونين|مليون|الف|ألف|k)?"


def normalize(text):
    t = (text or "").lower()
    t = _DIACRITICS.sub("", t)
    for src, dst in _NORM.items():
        t = t.replace(src, dst)
    t = re.sub(r"[\u0660-\u0669]", lambda m: str(ord(m.group()) - 0x0660), t)
    t = re.sub(r"\s+", " ", t)
    return t


def tokens(text):
    raw = re.findall(r"[a-z0-9]+|[\u0600-\u06FF]+", normalize(text))
    out = []
    for tok in raw:
        if tok in STOP or len(tok) < 2:
            continue
        if tok.startswith("ال") and len(tok) > 4:
            tok = tok[2:]
        out.append(tok)
    return out


def _to_egp(num, scale):
    value = float(num.replace(",", ""))
    if scale == "مليونين":
        return int(round(value * 2_000_000))
    return int(round(value * _SCALE.get(scale, 1)))


def parse_price(text):
    """يرجّع (أقصى سعر، أقل سعر) من السؤال، وأي منهما قد يكون None."""
    t = normalize(text)
    ceiling = floor = None
    for m in re.finditer(_NUM, t):
        if not m.group(1):
            continue
        value = _to_egp(m.group(1), m.group(2))
        before = t[max(0, m.start() - 30):m.start()]
        after = t[m.end():m.end() + 16]
        up = any(w in before for w in ("تحت", "اقل", "لحد", "حدود", "ميزانيت", "ميزانيه", "في حدود", "بحد اقصى", "مش اكتر من", "مش أكثر من"))
        up = up or any(w in after for w in ("اقل", "تحت", "بالكتير"))
        down = any(w in before for w in ("فوق", "اكتر من", "أكثر من", "ابتداء", "يبدأ", "من غير"))
        if up:
            ceiling = value if ceiling is None else min(ceiling, value)
        elif down:
            floor = value if floor is None else max(floor, value)
    if ceiling is None and floor is None:
        m = re.search(r"(?:في حدود|تحت|اقل من|أقل من|بحد اقصى|بحد أقصى|ميزانيتي|ميزانيتى)\s*(مليونين|مليون|نص مليون)", t)
        if m:
            return {"مليونين": 2_000_000, "مليون": 1_000_000, "نص مليون": 500_000}[m.group(1)], None
        m = re.search(_NUM, t)
        if m and m.group(2) in ("مليون", "مليونين"):
            ceiling = _to_egp(m.group(1), m.group(2))
    return ceiling, floor


def _int_after(text, patterns):
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return int(float(m.group(1)))
    return None


def extract_constraints(question):
    q = normalize(question)
    cons = {}
    ceiling, floor = parse_price(question)
    if ceiling:
        cons["max_price"] = ceiling
    if floor:
        cons["min_price"] = floor

    beds = _int_after(q, [r"(\d+)\s*(?:غرف|غرفه|غرفة|اوض|أوض|سرير)"])
    if beds:
        cons["bedrooms"] = beds
    baths = _int_after(q, [r"(\d+)\s*(?:حمام|حمامات)"])
    if baths:
        cons["bathrooms"] = baths
    size = _int_after(q, [r"(\d+)\s*(?:متر|م2|م٢|م مربع)"])
    if size:
        cons["min_size"] = size

    areas = sorted({key for phrase, key in AREA_PHRASES if phrase in q})
    if areas:
        cons["area"] = areas
    types = sorted({key for phrase, key in TYPE_PHRASES if phrase in q})
    if types:
        cons["type"] = types
    feats = sorted({key for phrase, key in FEATURE_PHRASES if phrase in q})
    if feats:
        cons["features"] = feats
    return cons


def is_booking_request(text):
    t = normalize(text)
    return any(w in t for w in ("احجز", "حجز", "معاينة", "معاينه", "موعد", "ميعاد", "زيارة", "اشوف الوحدة"))


def wants_widen(text):
    t = normalize(text)
    return any(w in t for w in ("وسع", "أوسع", "اوسع", "وسّع", "شيل الحد", "من غير حد", "ايوه وسع"))


def has_arabic(value):
    """هل النص فيه حروف عربية؟"""
    return bool(re.search(r"[\u0600-\u06FF]", value or ""))
