"""اختبارات سريعة للمحرك (pytest)."""

import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from viewing_desk import engine, text, vision  # noqa: E402

DESK = engine.ViewingDesk()


def test_listings_load():
    assert len(DESK.listings) == 25
    assert sum(1 for item in DESK.listings if item["image"]) == 16


def test_price_parsing():
    assert text.parse_price("عايز شقة في حدود 7 مليون") == (7_000_000, None)
    assert text.parse_price("عايز شقة في حدود مليونين") == (2_000_000, None)
    assert text.parse_price("تحت 4 مليون") == (4_000_000, None)
    assert text.parse_price("فوق 10 مليون") == (None, 10_000_000)


def test_constraints():
    cons = text.extract_constraints("عايز شقة 3 غرف في التجمع الخامس فيها جراج في حدود 7 مليون")
    assert cons["bedrooms"] == 3
    assert cons["area"] == ["new_cairo"]
    assert cons["type"] == ["apartment"]
    assert cons["features"] == ["parking"]
    assert cons["max_price"] == 7_000_000


def test_photo_match():
    res = DESK.ask("عايز شقة 3 غرف في التجمع الخامس", image=os.path.join(ROOT, "data/images/VD-101.png"))
    assert not res.abstained
    assert res.matches[0].id == "VD-101"
    assert "VD-101" in res.answer
    assert res.photo_line


def test_answer_without_photo():
    res = DESK.ask("فيلا في الشيخ زايد فيها حمام سباحة")
    assert not res.abstained
    assert res.matches[0].id == "VD-201"


def test_abstain_when_area_absent():
    res = DESK.ask("شقة في الرياض")
    assert res.abstained
    assert res.reason == "filters"
    assert "أوسّع البحث" in res.answer


def test_abstain_on_flat_graphic():
    res = DESK.ask("عندكم شقق في المعادي؟", image=os.path.join(ROOT, "eval/images/o03.png"))
    assert res.abstained


def test_booking():
    slots = DESK.slots("VD-101")
    assert len(slots) == 4
    booked = DESK.book("VD-101", 1)
    assert booked["ok"] and booked["ref"].startswith("VD-")
    assert "VD-101" in booked["message"]
    assert DESK.book("VD-101", 99)["ok"] is False


def test_vision_description():
    line = vision.describe(os.path.join(ROOT, "data/images/VD-201.png"))
    assert "منظر خارجي" in line
    line = vision.describe(os.path.join(ROOT, "data/images/VD-101.png"))
    assert "منظر داخلي" in line


def test_empty_question_is_clean():
    res = DESK.ask("")
    assert res.abstained
    assert res.answer.strip()


def test_english_question_falls_through_cleanly():
    res = DESK.ask("do you have any apartments in New Cairo under 7 million")
    assert res.abstained
    assert "بالعربي" in res.answer


def test_broken_image_does_not_crash(tmp_path):
    bad = tmp_path / "bad.png"
    bad.write_bytes(b"not really an image")
    res = DESK.ask("عايز شقة في التجمع الخامس", image=str(bad))
    assert res.image_error
    assert res.matches, "لازم يجاوب من السؤال لوحده"


def test_widen_drops_price_limit():
    strict = DESK.ask("عايز شقة 3 غرف في التجمع الخامس في حدود 3 مليون")
    assert strict.abstained and strict.reason == "filters"
    wide = DESK.ask("عايز شقة 3 غرف في التجمع الخامس في حدود 3 مليون", widen=True)
    assert not wide.abstained


def test_no_real_client_data():
    with open(os.path.join(ROOT, "data", "listings.json"), encoding="utf-8") as fh:
        blob = fh.read()
    assert "عينة تجريبية" in blob
    for word in ("@", "http"):
        assert word not in blob
