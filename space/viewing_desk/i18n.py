"""نصوص الواجهة والإجابات. المنتج عربي بالكامل."""

AR = {
    "photo": "الصورة",
    "no_photo": "لم تُرفق صورة، فطابقت السؤال فقط.",
    "matches": "الوحدات المطابقة",
    "no_match": "لا توجد وحدة في العينة تطابق طلبك، وأفضل أن أقولها بصراحة بدل اختراع وحدة.",
    "widen": "تحب أوسّع البحث؟ أقدر أشيل حد السعر أو المساحة، أو أدور في منطقة قريبة.",
    "filtered_all": "كل الوحدات خرجت بسبب: {filters}.",
    "low": "لا توجد وحدة قريبة كفاية من الصورة والسؤال للإجابة بأمان.",
    "closest": "أقرب وحدات في العينة، للاسترشاد فقط",
    "slots": "مواعيد معاينة الوحدة {unit}",
    "book_hint": "اكتب رقم الموعد لحجز المعاينة.",
    "booked": "تم حجز المعاينة: وحدة {unit}، {slot}. رقم التأكيد {ref}.",
    "demo_note": "الحجز بيرجع سطر تأكيد بس: مفيش موعد اتكتب في أي تقويم ومفيش رسالة اتبعتت لأي جهة.",
    "bad_slot": "الرقم ده مش في القائمة. اختر رقم من المواعيد المعروضة.",
    "no_listing": "لا توجد وحدة للحجز: مفيش نتيجة مطابقة.",
    "source": "المصدر",
    "score": "درجة التطابق",
    "image_error": "مش قادر أقرا الصورة دي (الملف تالف أو الصيغة مش مدعومة)، فهجاوب من السؤال لوحده.",
    "non_arabic": "ملاحظة: المكتب بيجاوب بالعربي، فلو تحب اكتب سؤالك بالعربي وأنا أدور تاني.",
    "price": "السعر",
    "status": "الحالة",
    "beds": "غرف",
    "baths": "حمام",
    "floor": "الدور",
    "size": "المساحة",
    "finishing": "التشطيب",
    "filter_price": "السعر",
    "filter_bedrooms": "عدد الغرف",
    "filter_bathrooms": "عدد الحمامات",
    "filter_size": "المساحة",
    "filter_area": "المنطقة",
    "filter_type": "نوع الوحدة",
    "filter_features": "المميزات",
}

STATUS_AR = {"available": "متاحة", "reserved": "محجوزة", "sold": "مباعة"}
FINISH_AR = {"finished": "تشطيب كامل", "semi-finished": "نصف تشطيب", "furnished": "مفروشة"}


def t(key, **kw):
    s = AR.get(key, key)
    return s.format(**kw) if kw else s


def status_word(value):
    return STATUS_AR.get(value, value)


def finishing_word(value):
    return FINISH_AR.get(value, value)


def filter_word(key):
    return AR.get("filter_" + key, key)
