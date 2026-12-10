"""Deterministic image analysis (Arabic descriptions).

No neural network and no model download: the desk reads a photo with plain
numpy/PIL measurements (palette, brightness, sky, greenery, edge detail) and
turns them into one line of description plus a brightness-invariant visual
signature that listings can be compared against. It runs on a CPU in
milliseconds, which is what makes the demo cheap to host and the results easy
to explain.
"""

import io

import numpy as np
from PIL import Image

SIZE = 96


def load(image):
    """Accept a path, bytes, file-like object or PIL image and return a 96x96 RGB array."""
    if isinstance(image, np.ndarray):
        arr = image
    else:
        if isinstance(image, (bytes, bytearray)):
            image = io.BytesIO(image)
        img = Image.open(image) if not isinstance(image, Image.Image) else image
        img = img.convert("RGB").resize((SIZE, SIZE), Image.BILINEAR)
        arr = np.asarray(img, dtype=np.float32) / 255.0
    return arr


def _chroma(arr):
    total = arr.sum(axis=2, keepdims=True) + 1e-6
    return arr / total


def analyse(image):
    arr = load(image)
    h, w, _ = arr.shape
    lum = arr.mean(axis=2)
    chroma = _chroma(arr)

    top = arr[: h // 4]
    bottom = arr[3 * h // 4:]
    sky_px = (top[:, :, 2] > 0.55) & (top[:, :, 2] > top[:, :, 0] + 0.04) & (top.mean(axis=2) > 0.62)
    sky = float(sky_px.mean())

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    greenery = float(((g > r + 0.05) & (g > b + 0.03) & (lum > 0.12)).mean())
    warm = float((r.mean() - b.mean()))
    sat = float((arr.max(axis=2) - arr.min(axis=2)).mean())

    q = (arr * 8).astype(np.int32).clip(0, 7)
    qidx = q[:, :, 0] * 64 + q[:, :, 1] * 8 + q[:, :, 2]
    qcounts = np.bincount(qidx.ravel(), minlength=512)
    modal = float(qcounts.max() / qcounts.sum())

    gy, gx = np.gradient(lum)
    edges = float(np.sqrt(gx ** 2 + gy ** 2).mean())

    flat = arr.reshape(-1, 3)
    quant = (flat * 3).astype(np.int32).clip(0, 2)
    idx = quant[:, 0] * 9 + quant[:, 1] * 3 + quant[:, 2]
    counts = np.bincount(idx, minlength=27).astype(np.float32)
    counts /= counts.sum()

    return {
        "brightness": float(lum.mean()),
        "contrast": float(lum.std()),
        "sky": sky,
        "greenery": greenery,
        "warmth": warm,
        "saturation": sat,
        "edges": edges,
        "modal": modal,
        "top_lum": float(top.mean()),
        "bottom_lum": float(bottom.mean()),
        "chroma_mean": chroma.reshape(-1, 3).mean(axis=0).tolist(),
        "palette": counts.tolist(),
        "aspect": round(w / h, 3),
    }


def raw_descriptor(image):
    """A colour-layout descriptor: a 10x10 grid of brightness-normalised cell colours
    plus a 27-bin colour mix. Colour layout survives brightness changes and small
    crops, which is what a phone photo does to a listing photo."""
    arr = load(image)
    h, w, _ = arr.shape
    bright = float(arr.mean()) + 1e-6
    cells = []
    for i in range(10):
        for j in range(10):
            cell = arr[i * h // 10:(i + 1) * h // 10, j * w // 10:(j + 1) * w // 10]
            cells.extend((cell.reshape(-1, 3).mean(axis=0) / bright).tolist())
    flat = arr.reshape(-1, 3)
    quant = (flat * 3).astype(np.int32).clip(0, 2)
    idx = quant[:, 0] * 9 + quant[:, 1] * 3 + quant[:, 2]
    hist = np.bincount(idx, minlength=27).astype(np.float32)
    hist /= hist.sum() + 1e-6
    return np.concatenate([np.asarray(cells, dtype=np.float32), hist * 2.0])


class Descriptor:
    """Whitened colour-layout vectors. Fit once on the listing photos, then reused."""

    def __init__(self, vectors=None):
        self.mean = None
        self.std = None
        if vectors:
            self.fit(vectors)

    def fit(self, vectors):
        stack = np.vstack(vectors)
        self.mean = stack.mean(axis=0)
        self.std = stack.std(axis=0) + 1e-3
        return self

    def transform(self, image):
        vec = raw_descriptor(image)
        if self.mean is not None:
            vec = (vec - self.mean) / self.std
        norm = np.linalg.norm(vec) + 1e-6
        return vec / norm

    def cosine(self, a, b):
        return float(np.dot(a, b))


def _palette_word(f):
    if f["brightness"] > 0.78 and f["saturation"] < 0.12:
        return "أبيض"
    if f["greenery"] > 0.3:
        return "أخضر"
    if f["sky"] > 0.3:
        return "أزرق سماوي"
    if f["warmth"] > 0.06:
        return "بيج ودرجات خشب دافئة"
    if f["warmth"] < -0.03:
        return "رمادي بارد"
    return "رمادي محايد"


def _light_word(f):
    if f["brightness"] > 0.7:
        return "إضاءة نهار قوية"
    if f["brightness"] > 0.45:
        return "إضاءة متوسطة"
    return "إضاءة خافتة"


def describe(image):
    """سطر واحد يوصف ما يظهر في الصورة."""
    f = analyse(image)
    palette = _palette_word(f)
    light = _light_word(f)
    if f["sky"] > 0.3:
        return f"منظر خارجي: سماء أعلى الصورة، مبنى وأرضية بلون {palette}، {light}."
    if f["greenery"] > 0.32:
        return f"مشهد خارجي أخضر: مساحات نبات تغطي أغلب الصورة، {light}، محيط بلون {palette}."
    if f["modal"] > 0.58 and f["edges"] < 0.03:
        return "رسم أو شاشة بسيطة: أغلب الإطار لون واحد، ولا تظهر غرفة ولا واجهة."
    return (f"منظر داخلي: جدران وأرضية بلون {palette}، {light}، "
            f"تفاصيل السطح بتباين {f['contrast']:.2f}.")


def looks_like_property(image):
    """False for flat graphics (charts, logos, solid cards) where one colour owns the frame."""
    f = analyse(image)
    if f["sky"] > 0.2 or f["greenery"] > 0.15:
        return True
    return not (f["modal"] > 0.58 and f["edges"] < 0.03)
