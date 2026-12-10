"""مكتب الاستعلامات: يقرأ الصورة، يطابق وحدات العينة، يجاوب، ويحجز معاينة."""

import hashlib
import json
import math
import os
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from . import i18n, text, vision

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA = os.path.join(ROOT, "data", "listings.json")

# أرقام الضبط، اتحددت مرة واحدة على مجموعة الاختبار وبعدها ثابتة.
W_IMAGE = 0.55
W_TEXT = 0.45
MIN_SCORE = 0.45
MIN_IMAGE = 0.28
SLOT_HOURS = (11, 13, 16, 18)
AR_DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]


@dataclass
class Match:
    listing: dict
    score: float
    image_score: float | None
    text_score: float

    @property
    def id(self):
        return self.listing["id"]


@dataclass
class EnquiryResult:
    photo_line: str | None
    matches: list = field(default_factory=list)
    abstained: bool = False
    reason: str = ""
    dropped_filters: list = field(default_factory=list)
    slots: list = field(default_factory=list)
    answer: str = ""
    nearest: list = field(default_factory=list)
    image_error: bool = False
    question: str = ""


class ViewingDesk:
    def __init__(self, data_path=DEFAULT_DATA):
        self.root = os.path.dirname(os.path.dirname(os.path.abspath(data_path)))
        with open(data_path, encoding="utf-8") as fh:
            payload = json.load(fh)
        self.listings = payload["listings"]
        self.by_id = {item["id"]: item for item in self.listings}
        photo_paths = {}
        for item in self.listings:
            if item.get("image"):
                path = os.path.join(self.root, "data", item["image"])
                if os.path.exists(path):
                    photo_paths[item["id"]] = path
        self.descriptor = vision.Descriptor([vision.raw_descriptor(p) for p in photo_paths.values()])
        self.signatures = {lid: self.descriptor.transform(p) for lid, p in photo_paths.items()}
        self.doc_tokens = {
            item["id"]: set(text.tokens(" ".join([
                item["title"], item["street"], item["type_ar"], item["area_ar"],
                i18n.finishing_word(item["finishing"]), i18n.status_word(item["status"]),
                " ".join(item["features_ar"]),
            ])))
            for item in self.listings
        }
        df = {}
        for toks in self.doc_tokens.values():
            for tok in toks:
                df[tok] = df.get(tok, 0) + 1
        n = len(self.doc_tokens)
        self.idf = {tok: math.log((n + 1) / (cnt + 1)) + 1.0 for tok, cnt in df.items()}

    # ---- حساب الدرجات ---------------------------------------------------
    def _text_score(self, q_tokens, listing_id):
        if not q_tokens:
            return 0.0
        doc = self.doc_tokens[listing_id]
        total = sum(self.idf.get(tok, 1.0) for tok in set(q_tokens))
        if not total:
            return 0.0
        hit = sum(self.idf.get(tok, 1.0) for tok in set(q_tokens) & doc)
        return hit / total

    def _failed_filter(self, item, cons):
        if "max_price" in cons and item["price_egp"] > cons["max_price"]:
            return "price"
        if "min_price" in cons and item["price_egp"] < cons["min_price"]:
            return "price"
        if "bedrooms" in cons and item["bedrooms"] < cons["bedrooms"]:
            return "bedrooms"
        if "bathrooms" in cons and item["bathrooms"] < cons["bathrooms"]:
            return "bathrooms"
        if "min_size" in cons and item["size_sqm"] < cons["min_size"]:
            return "size"
        if "area" in cons and item["area"] not in cons["area"]:
            return "area"
        if "type" in cons and item["type"] not in cons["type"]:
            return "type"
        if "features" in cons and not set(cons["features"]).issubset(set(item["features"])):
            return "features"
        return None

    # ---- نقطة الدخول ----------------------------------------------------
    def ask(self, question, image=None, widen=False):
        question = (question or "").strip()
        cons = text.extract_constraints(question)
        if widen:
            for key in ("max_price", "min_price", "min_size", "bedrooms", "bathrooms"):
                cons.pop(key, None)
        q_tokens = text.tokens(question)

        photo_line = None
        img_vec = None
        photo_is_property = True
        image_error = False
        if image is not None:
            try:
                photo_line = vision.describe(image)
                photo_is_property = vision.looks_like_property(image)
                img_vec = self.descriptor.transform(image)
            except Exception:
                # صورة تالفة أو صيغة مش مدعومة: نكمل بالسؤال بدل ما نقع
                image_error = True
                photo_line = None
                img_vec = None

        dropped = {}
        candidates = []
        for item in self.listings:
            failed = self._failed_filter(item, cons)
            if failed:
                dropped[failed] = dropped.get(failed, 0) + 1
                continue
            candidates.append(item)

        scored = []
        for item in candidates:
            tscore = self._text_score(q_tokens, item["id"])
            iscore = None
            if img_vec is not None and item["id"] in self.signatures:
                raw = self.descriptor.cosine(img_vec, self.signatures[item["id"]])
                iscore = max(0.0, min(1.0, raw))
            if img_vec is None:
                score = tscore
            elif iscore is not None:
                score = W_IMAGE * iscore + W_TEXT * tscore
            else:
                # وحدة بدون صورة: الصورة غير معروفة، فبتاخد درجة محايدة بدل صفر
                score = W_IMAGE * 0.5 + W_TEXT * tscore
            scored.append(Match(item, round(score, 4),
                                None if iscore is None else round(iscore, 4), round(tscore, 4)))
        scored.sort(key=lambda m: m.score, reverse=True)

        result = EnquiryResult(photo_line=photo_line)
        result.image_error = image_error
        result.question = question
        result.nearest = scored[:3]

        if not candidates:
            result.abstained = True
            result.dropped_filters = sorted(dropped)
            result.reason = "filters"
        elif not photo_is_property:
            result.abstained = True
            result.reason = "not_a_property"
        else:
            best = scored[0]
            photo_sims = [m.image_score for m in scored if m.image_score is not None]
            best_photo = max(photo_sims) if photo_sims else None
            # لو الصورة مرفقة ومفيش ولا وحدة قريبة منها، مانجاوبش على أساس النص لوحده
            if best_photo is not None and best_photo < MIN_IMAGE:
                result.abstained = True
                result.reason = "low_confidence"
            elif best.score < MIN_SCORE or (best.image_score is not None and best.image_score < MIN_IMAGE):
                result.abstained = True
                result.reason = "low_confidence"
            else:
                result.matches = [m for m in scored if m.score >= max(MIN_SCORE, best.score - 0.12)][:3]
                result.slots = self.slots(result.matches[0].id)
        result.answer = self._render(result)
        return result

    # ---- الصياغة --------------------------------------------------------
    def _unit_line(self, m):
        item = m.listing
        floor_text = "أرضي" if item["floor"] == 0 else f"الدور {item['floor']}"
        return (f"**{item['id']}** — {item['title']}، {item['street']}، {item['bedrooms']} غرف، "
                f"{item['bathrooms']} حمام، {item['size_sqm']} م2، {floor_text}، "
                f"{i18n.finishing_word(item['finishing'])}، {i18n.status_word(item['status'])}، "
                f"{item['price_egp']:,} جنيه (تطابق {m.score:.2f})")

    def _render(self, res):
        if res.image_error:
            lines = [i18n.t("image_error")]
        else:
            lines = [f"{i18n.t('photo')}: {res.photo_line}" if res.photo_line else i18n.t("no_photo")]
        if res.abstained:
            lines.append(i18n.t("no_match"))
            if res.reason == "filters":
                names = "، ".join(i18n.filter_word(f) for f in res.dropped_filters)
                lines.append(i18n.t("filtered_all", filters=names))
            else:
                lines.append(i18n.t("low"))
            lines.append(i18n.t("widen"))
            if not text.has_arabic(res.question):
                lines.append(i18n.t("non_arabic"))
            if res.nearest:
                lines.append("")
                lines.append(f"{i18n.t('closest')}:")
                for m in res.nearest:
                    lines.append(f"- {self._unit_line(m)}")
            return "\n".join(lines)

        lines.append("")
        lines.append(f"{i18n.t('matches')}:")
        for m in res.matches:
            lines.append(f"- {self._unit_line(m)}")
            lines.append(f"  {i18n.t('source')}: {m.listing['id']} — {m.listing['street']}")
        top = res.matches[0].listing
        lines.append("")
        lines.append(f"{i18n.t('slots', unit=top['id'])}:")
        for slot in res.slots:
            lines.append(f"{slot['index']}. {self._slot_label(slot)}")
        lines.append(i18n.t("book_hint"))
        return "\n".join(lines)

    def _slot_label(self, slot):
        dt = datetime.fromisoformat(slot["starts_at"])
        hour12 = dt.hour % 12 or 12
        part = "صباحًا" if dt.hour < 12 else "مساءً"
        return f"{AR_DAYS[dt.weekday()]} {dt.day}/{dt.month} — {hour12}:{dt.strftime('%M')} {part}"

    # ---- الحجز ----------------------------------------------------------
    def slots(self, listing_id, count=4, start=None):
        seed = int(hashlib.sha1(listing_id.encode()).hexdigest()[:8], 16)
        base = start or date.today() + timedelta(days=1)
        offsets = [1 + seed % 2, 2 + seed % 3, 3 + seed % 2, 5]
        out = []
        for i in range(count):
            hour = SLOT_HOURS[(seed + i) % len(SLOT_HOURS)]
            dt = datetime.combine(base + timedelta(days=offsets[i % len(offsets)]), datetime.min.time())
            out.append({"index": i + 1, "starts_at": dt.replace(hour=hour).isoformat(timespec="minutes")})
        out.sort(key=lambda s: s["starts_at"])
        for i, slot in enumerate(out, 1):
            slot["index"] = i
        return out

    def book(self, listing_id, slot_index):
        if listing_id not in self.by_id:
            return {"ok": False, "message": i18n.t("no_listing")}
        slot = next((s for s in self.slots(listing_id) if s["index"] == int(slot_index)), None)
        if not slot:
            return {"ok": False, "message": i18n.t("bad_slot")}
        ref = "VD-" + hashlib.sha1(f"{listing_id}-{slot['starts_at']}".encode()).hexdigest()[:6].upper()
        message = i18n.t("booked", unit=listing_id, slot=self._slot_label(slot), ref=ref)
        return {"ok": True, "ref": ref, "listing_id": listing_id, "slot": slot,
                "message": message + "\n" + i18n.t("demo_note")}
