# Viewing Desk — مكتب استعلامات المعاينة

A photo-aware property enquiry desk for estate agencies, in Arabic. A buyer sends a question with a photo of a property, the assistant says in one line what the photo shows, matches the question against the agency's listings, answers with the matching units and their source, and can book a viewing slot. When nothing matches it says so and offers to widen the search instead of inventing a unit.

**Live demo:** https://elsayedelmandoh-viewing-desk.static.hf.space

> الوحدات اللي هنا بيانات تجريبية للعرض — حط وحداتك إنت مكانها.
>
> The 25 listings and their images are sample data. You replace them with your own inventory and the desk matches against whatever you load.

## Table of Contents
- [Overview](#overview)
- [Key Features](#key-features)
- [How it answers](#how-it-answers)
- [Screenshots](#screenshots)
- [Evaluation](#evaluation)
- [Setup](#setup)
- [Usage](#usage)
- [Deployment](#deployment)
- [Limitations](#limitations)
- [Contributing](#contributing)
- [Author](#author)

## Overview

Agencies get enquiries as photos plus a sentence: a screenshot from a listing site, a photo taken on a viewing, a picture a buyer liked. The desk takes that pair, reads the picture with a deterministic image analyser, and answers from the agency's own sample inventory.

The product speaks Arabic only: the interface, the assistant's answers, the listing data and the evaluation set are Arabic. The code, file names and this README are English.

What is in the box:

- `app.py` — Gradio interface (the Hugging Face Space entry point)
- `viewing_desk/` — the engine: `vision.py` (photo reading), `text.py` (Arabic question parsing), `engine.py` (matching, answering, booking), `i18n.py` (Arabic strings)
- `data/listings.json` — 25 synthetic listings with generated placeholder images
- `scripts/make_data.py`, `scripts/make_eval.py` — regenerate the sample and the test set
- `eval/` — 25 Arabic test cases and the runner that produced the numbers below
- `tests/` — pytest suite (14 tests)

## Key Features

- **Photo in, one line out.** The photo is measured (palette, brightness, sky, greenery, colour layout) and described in one Arabic sentence, for example `منظر داخلي: جدران وأرضية بلون بيج ودرجات خشب دافئة، إضاءة متوسطة`.
- **Matches against the inventory.** Photo similarity is combined with an Arabic text match over the listings, so "شقة 3 غرف في التجمع الخامس في حدود 7 مليون" returns the New Cairo apartments under 7M.
- **Answers carry their source.** Every answer lists the listing ID and the street the unit came from.
- **It abstains.** When the filters remove everything ("شقة في الرياض"), when the photo is a chart or a card rather than a property, or when the photo is not close to any listing, the desk says so and offers to widen the search.
- **Books a viewing.** It offers four slots for the matched unit and returns a confirmation line with a reference. No calendar is written and nothing is sent anywhere.
- **CPU only, no model download.** The image side is plain numpy and Pillow measurements, so the demo runs in seconds on a free Space with no GPU and no weights.

## How it answers

1. **Parse the question** — Arabic numbers and scale words (`مليون`, `مليونين`, `ألف`), comparators (`تحت`, `في حدود`, `أكثر من`), bedrooms, bathrooms, size, area, property type and features.
2. **Read the photo** — a 10×10 grid of brightness-normalised cell colours plus a 27-bin colour mix, whitened against the listing photos; plus sky, greenery, brightness and edge measurements for the one-line description.
3. **Score** — `0.55 × photo similarity + 0.45 × text match` for listings that have a photo, a neutral photo score for listings without one, and hard filters for the parsed constraints.
4. **Answer or abstain** — top match must clear a score threshold and, when a photo was supplied, at least one listing photo must be genuinely close. Otherwise the desk refuses and offers to widen.
5. **Book** — deterministic slots per listing, and a confirmation with a reference.

## Screenshots

All four screenshots are of the live Space, running the engine in the visitor's browser.

**Arabic question with a photo.** The sample photo VD-201 (a villa in Sheikh Zayed) plus `فيلا في الشيخ زايد فيها حمام سباحة`: the desk describes the photo in one line, returns the matched unit with the street it came from, and offers four viewing slots.

![Arabic question with a photo: the photo description, the matched unit VD-201, its source, and four viewing slots](docs/images/viewing-desk-answer.png)

**Booking a slot.** Choosing slot 1 returns a confirmation with a reference (`VD-6A46BA`) and a line saying what the booking does not do: no calendar entry, nothing sent to an agency.

![Booking confirmation in Arabic with reference VD-6A46BA](docs/images/viewing-desk-booking.png)

**An English question with the same photo.** The parser is Arabic only, so nothing is read from the English text: the photo alone decides and the unit comes back at 0.55 instead of 0.97.

![An English question with a photo, answered from the photo alone at 0.55](docs/images/viewing-desk-english.png)

**When nothing matches, it refuses.** `شقة في الرياض` is an area that is not in the inventory: the desk says nothing matches, names the filter that removed everything (the area), offers to widen the search, and the booking control stays empty. No unit is invented.

![Abstention in Arabic: no match, the area filter named, an offer to widen the search](docs/images/viewing-desk-abstain.png)

## Evaluation

25 Arabic cases: 15 answerable (each with a photo of the listing, some with brightness, crop or JPEG changes) and 10 deliberately out of scope (missing area, too many bedrooms, price below the cheapest unit, a chart and a card instead of a property photo, photos that are not in the sample).

Reproduce it, no GPU and no model download:

```bash
git clone https://github.com/elsayedelmandoh/viewing-desk.git
cd viewing-desk
pip install -r requirements.txt
python eval/run_eval.py
```

The runner prints the case-by-case table and a summary; the numbers below are that summary, last run on 11 December 2026.

| metric | n | value |
| --- | --- | --- |
| accuracy@1 on answerable | 15 | **1.00** (15/15) |
| accuracy@3 on answerable | 15 | **1.00** (15/15) |
| answered rate on answerable | 15 | 1.00 |
| abstention rate on out-of-scope | 10 | **0.90** (9/10) |
| wrong answers on out-of-scope | 10 | 1 |

The one miss is `o09`: a photo of a bathroom that is not in the sample, with "عايز حاجة زي كده في التجمع الخامس". The colour layout of that picture sits close to one listing photo, so the desk answered instead of refusing. A perfect score on 15 answerable cases also says less than it looks: the sample photos are generated art with distinct palettes, and real phone photos will be harder. The full case table is in `eval/results.md`.

## Setup

Requires Python 3.10+ and no GPU.

```bash
git clone https://github.com/elsayedelmandoh/viewing-desk.git
cd viewing-desk
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Regenerate the sample data and the test set (already committed, only needed after changing the generator):

```bash
python scripts/make_data.py
python scripts/make_eval.py
```

## Usage

Run the demo:

```bash
python app.py          # http://localhost:7860
```

Run the evaluation and the tests:


A photo-aware property enquiry desk for estate agencies, in Arabic. A buyer sends a question with a photo of a property, the assistant says in one line what the photo shows, matches the question against the agency's listings, answers with the matching units and their source, and can book a viewing slot. When nothing matches it says so and offers to widen the search instead of inventing a unit.

**Live demo:** https://elsayedelmandoh-viewing-desk.static.hf.space

> الوحدات اللي هنا بيانات تجريبية للعرض — حط وحداتك إنت مكانها.
>
> The 25 listings and their images are sample data. You replace them with your own inventory and the desk matches against whatever you load.

## Table of Contents
- [Overview](#overview)
- [Key Features](#key-features)
- [How it answers](#how-it-answers)
- [Screenshots](#screenshots)
- [Evaluation](#evaluation)
- [Setup](#setup)
- [Usage](#usage)
- [Deployment](#deployment)
- [Limitations](#limitations)
- [Contributing](#contributing)
- [Author](#author)

## Overview

Agencies get enquiries as photos plus a sentence: a screenshot from a listing site, a photo taken on a viewing, a picture a buyer liked. The desk takes that pair, reads the picture with a deterministic image analyser, and answers from the agency's own sample inventory.

The product speaks Arabic only: the interface, the assistant's answers, the listing data and the evaluation set are Arabic. The code, file names and this README are English.

What is in the box:

- `app.py` — Gradio interface (the Hugging Face Space entry point)
- `viewing_desk/` — the engine: `vision.py` (photo reading), `text.py` (Arabic question parsing), `engine.py` (matching, answering, booking), `i18n.py` (Arabic strings)
- `data/listings.json` — 25 synthetic listings with generated placeholder images
- `scripts/make_data.py`, `scripts/make_eval.py` — regenerate the sample and the test set
- `eval/` — 25 Arabic test cases and the runner that produced the numbers below
- `tests/` — pytest suite (14 tests)

## Key Features

- **Photo in, one line out.** The photo is measured (palette, brightness, sky, greenery, colour layout) and described in one Arabic sentence, for example `منظر داخلي: جدران وأرضية بلون بيج ودرجات خشب دافئة، إضاءة متوسطة`.
- **Matches against the inventory.** Photo similarity is combined with an Arabic text match over the listings, so "شقة 3 غرف في التجمع الخامس في حدود 7 مليون" returns the New Cairo apartments under 7M.
- **Answers carry their source.** Every answer lists the listing ID and the street the unit came from.
- **It abstains.** When the filters remove everything ("شقة في الرياض"), when the photo is a chart or a card rather than a property, or when the photo is not close to any listing, the desk says so and offers to widen the search.
- **Books a viewing.** It offers four slots for the matched unit and returns a confirmation line with a reference. No calendar is written and nothing is sent anywhere.
- **CPU only, no model download.** The image side is plain numpy and Pillow measurements, so the demo runs in seconds on a free Space with no GPU and no weights.

## How it answers

1. **Parse the question** — Arabic numbers and scale words (`مليون`, `مليونين`, `ألف`), comparators (`تحت`, `في حدود`, `أكثر من`), bedrooms, bathrooms, size, area, property type and features.
2. **Read the photo** — a 10×10 grid of brightness-normalised cell colours plus a 27-bin colour mix, whitened against the listing photos; plus sky, greenery, brightness and edge measurements for the one-line description.
3. **Score** — `0.55 × photo similarity + 0.45 × text match` for listings that have a photo, a neutral photo score for listings without one, and hard filters for the parsed constraints.
4. **Answer or abstain** — top match must clear a score threshold and, when a photo was supplied, at least one listing photo must be genuinely close. Otherwise the desk refuses and offers to widen.
5. **Book** — deterministic slots per listing, and a confirmation with a reference.

## Screenshots

All four screenshots are of the live Space, running the engine in the visitor's browser.

**Arabic question with a photo.** The sample photo VD-201 (a villa in Sheikh Zayed) plus `فيلا في الشيخ زايد فيها حمام سباحة`: the desk describes the photo in one line, returns the matched unit with the street it came from, and offers four viewing slots.

![Arabic question with a photo: the photo description, the matched unit VD-201, its source, and four viewing slots](docs/images/viewing-desk-answer.png)

**Booking a slot.** Choosing slot 1 returns a confirmation with a reference (`VD-8FF8C1`) and a line saying what the booking does not do: no calendar entry, nothing sent to an agency.

![Booking confirmation in Arabic with reference VD-8FF8C1](docs/images/viewing-desk-booking.png)

**An English question with the same photo.** The parser is Arabic only, so nothing is read from the English text: the photo alone decides and the unit comes back at 0.55 instead of 0.97.

![An English question with a photo, answered from the photo alone at 0.55](docs/images/viewing-desk-english.png)

**When nothing matches, it refuses.** `شقة في الرياض` is an area that is not in the inventory: the desk says nothing matches, names the filter that removed everything (the area), offers to widen the search, and the booking control stays empty. No unit is invented.

![Abstention in Arabic: no match, the area filter named, an offer to widen the search](docs/images/viewing-desk-abstain.png)

## Evaluation

25 Arabic cases: 15 answerable (each with a photo of the listing, some with brightness, crop or JPEG changes) and 10 deliberately out of scope (missing area, too many bedrooms, price below the cheapest unit, a chart and a card instead of a property photo, photos that are not in the sample).

Reproduce it, no GPU and no model download:

```bash
git clone https://github.com/elsayedelmandoh/viewing-desk.git
cd viewing-desk
pip install -r requirements.txt
python eval/run_eval.py
```

The runner prints the case-by-case table and a summary; the numbers below are that summary, last run on 11 December 2026.

| metric | n | value |
| --- | --- | --- |
| accuracy@1 on answerable | 15 | **1.00** (15/15) |
| accuracy@3 on answerable | 15 | **1.00** (15/15) |
| answered rate on answerable | 15 | 1.00 |
| abstention rate on out-of-scope | 10 | **0.90** (9/10) |
| wrong answers on out-of-scope | 10 | 1 |

The one miss is `o09`: a photo of a bathroom that is not in the sample, with "عايز حاجة زي كده في التجمع الخامس". The colour layout of that picture sits close to one listing photo, so the desk answered instead of refusing. A perfect score on 15 answerable cases also says less than it looks: the sample photos are generated art with distinct palettes, and real phone photos will be harder. The full case table is in `eval/results.md`.

## Setup

Requires Python 3.10+ and no GPU.

```bash
git clone https://github.com/elsayedelmandoh/viewing-desk.git
cd viewing-desk
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Regenerate the sample data and the test set (already committed, only needed after changing the generator):

```bash
python scripts/make_data.py
python scripts/make_eval.py
```

## Usage

Run the demo:

```bash
python app.py          # http://localhost:7860
```

Run the evaluation and the tests:

```bash
python eval/run_eval.py
python -m pytest -q tests
```

Use the engine directly:

```python
from viewing_desk import engine

desk = engine.ViewingDesk()
res = desk.ask("فيلا في الشيخ زايد فيها حمام سباحة", image="data/images/VD-201.png")
print(res.answer)
print(desk.book("VD-201", 1)["message"])
```

## Deployment

The public demo is a **static Hugging Face Space**: the browser downloads Pyodide, loads numpy and Pillow, and runs the same `viewing_desk` package from this repository. There is no server, no container and no GPU, so the Space stays free to host and nothing leaves the visitor's browser.

- Space: https://huggingface.co/spaces/elsayedelmandoh/viewing-desk (source in `space/`)
- To update it, change `viewing_desk/` here, copy the package into `space/viewing_desk/`, and push `space/` to the Space repository.

If you would rather host the Gradio interface on your own machine or server, `python app.py` is the whole deployment; put it behind any reverse proxy and set the port with `server_port` in `app.py`.

## Limitations

- The image side compares colour and layout, not semantics. It tells an interior from an exterior and finds the listing photo that looks like the query photo; it does not recognise "kitchen" or "balcony". A photo whose palette matches a listing photo can be pulled toward it, which is the one failure in the evaluation.
- The inventory is 25 synthetic units. There is no database, no CRM and no calendar integration in this demo.
- Booking is a demo confirmation: nothing is written to a calendar and nothing is sent to anyone.
- Arabic only. An English question is not parsed: with no photo it gets a clean Arabic answer that offers to widen the search and asks for the question in Arabic; with a photo the photo alone decides, so it can return the unit whose picture matches (0.55 in the English screenshot above).
- Odd input is handled: an empty question, a photo with no question, a corrupt or unsupported image file, and a question about an area that is not in the sample all return a written answer rather than an error.

## Contributing

Issues and pull requests are welcome. Keep the sample data synthetic, keep the tests passing (`python -m pytest -q tests`), and run `python eval/run_eval.py` before changing the matching thresholds — the numbers in this README come from it.

## Author

**Elsayed Elmandoh** — AI Engineer

- Website: https://elsayedelmandoh.github.io/
- GitHub: https://github.com/elsayedelmandoh
- LinkedIn: https://www.linkedin.com/in/elsayed-elmandoh-b5849a1b8/
- Email: elsayedelmandoh7@gmail.com
