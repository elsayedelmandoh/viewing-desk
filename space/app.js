const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";
const MODULES = ["__init__.py", "i18n.py", "text.py", "vision.py", "engine.py"];

const EXAMPLES = [
  "عايز شقة 3 غرف في التجمع الخامس في حدود 7 مليون",
  "فيلا في الشيخ زايد فيها حمام سباحة",
  "شاليه مفروش في العين السخنة",
  "شقة في الرياض",
];

let pyodide = null;
let ready = false;
let selectedImage = null;
let currentListing = null;

const $ = (id) => document.getElementById(id);

function setStatus(text) {
  $("status").textContent = text;
}

function escapeHtml(text) {
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function renderAnswer(text) {
  const lines = escapeHtml(text).split("\n");
  const html = lines.map((line) => {
    let out = line.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    if (out.startsWith("- ")) return `<p class="line unit">${out.slice(2)}</p>`;
    if (/^\s+المصدر:/.test(out)) return `<p class="line muted">${out.trim()}</p>`;
    if (out.trim() === "") return "";
    return `<p class="line">${out}</p>`;
  });
  return html.join("");
}

async function boot() {
  try {
    setStatus("جاري تحميل بايثون في المتصفح...");
    pyodide = await loadPyodide({ indexURL: PYODIDE_URL });

    setStatus("جاري تحميل numpy و Pillow...");
    await pyodide.loadPackage(["numpy", "pillow"]);

    setStatus("جاري تحميل كود المكتب والبيانات...");
    pyodide.FS.mkdirTree("/home/pyodide/viewing_desk");
    pyodide.FS.mkdirTree("/home/pyodide/data/images");

    for (const name of MODULES) {
      const src = await (await fetch(`viewing_desk/${name}`)).text();
      pyodide.FS.writeFile(`/home/pyodide/viewing_desk/${name}`, src);
    }

    const listingsText = await (await fetch("data/listings.json")).text();
    pyodide.FS.writeFile("/home/pyodide/data/listings.json", listingsText);
    const listings = JSON.parse(listingsText).listings;

    for (const item of listings) {
      if (!item.image) continue;
      const buf = await (await fetch(`data/${item.image}`)).arrayBuffer();
      pyodide.FS.writeFile(`/home/pyodide/data/${item.image}`, new Uint8Array(buf));
    }

    setStatus("جاري تجهيز الوحدات...");
    await pyodide.runPythonAsync(`
import sys
sys.path.insert(0, "/home/pyodide")
from viewing_desk import engine
desk = engine.ViewingDesk("/home/pyodide/data/listings.json")
`);

    ready = true;
    $("send").disabled = false;
    $("widen").disabled = false;
    setStatus("جاهز. ارفع صورة واسأل، أو اختار صورة من صور العينة.");
    buildThumbs(listings);
  } catch (err) {
    console.error(err);
    setStatus("حصلت مشكلة في تحميل المحرك: " + err.message);
  }
}

function buildThumbs(listings) {
  const box = $("thumbs");
  listings.filter((item) => item.image).forEach((item) => {
    const img = document.createElement("img");
    img.src = `data/${item.image}`;
    img.alt = item.id;
    img.title = `${item.id} — ${item.street}`;
    img.onclick = async () => {
      const blob = await (await fetch(`data/${item.image}`)).blob();
      selectedImage = blob;
      $("photoName").textContent = `${item.id} (صورة من العينة)`;
      document.querySelectorAll(".thumbs img").forEach((el) => el.classList.remove("selected"));
      img.classList.add("selected");
    };
    box.appendChild(img);
  });
}

async function ask(widen) {
  if (!ready) return;
  const question = $("q").value.trim();
  if (!question && !selectedImage) {
    $("answer").innerHTML = '<p class="line muted">اكتب سؤالك الأول، أو اختار صورة من العينة.</p>';
    return;
  }
  $("send").disabled = true;
  $("widen").disabled = true;
  setStatus("بفكر...");
  try {
    pyodide.globals.set("Q", question);
    pyodide.globals.set("WIDEN", widen ? "1" : "");
    pyodide.globals.set("HAS_IMG", selectedImage ? "1" : "");
    if (selectedImage) {
      const bytes = new Uint8Array(await selectedImage.arrayBuffer());
      pyodide.FS.writeFile("/home/pyodide/q.img", bytes);
    }
    const payload = await pyodide.runPythonAsync(`
import json
from PIL import Image
img = Image.open("/home/pyodide/q.img") if HAS_IMG else None
res = desk.ask(Q, image=img, widen=bool(WIDEN))
json.dumps({
    "answer": res.answer,
    "abstained": res.abstained,
    "listing_id": res.matches[0].id if res.matches else None,
    "slots": [{"index": s["index"], "label": desk._slot_label(s)} for s in res.slots],
}, ensure_ascii=False)
`);
    const data = JSON.parse(payload);
    $("answer").innerHTML = renderAnswer(data.answer);
    currentListing = data.listing_id;
    fillSlots(data.slots);
    setStatus("جاهز.");
  } catch (err) {
    console.error(err);
    setStatus("حصل خطأ: " + err.message);
  } finally {
    $("send").disabled = false;
    $("widen").disabled = false;
  }
}

function fillSlots(slots) {
  const select = $("slot");
  select.innerHTML = "";
  if (!slots || slots.length === 0) {
    select.disabled = true;
    $("book").disabled = true;
    select.innerHTML = '<option value="">مفيش مواعيد متاحة</option>';
    return;
  }
  const head = document.createElement("option");
  head.value = "";
  head.textContent = "اختار موعد المعاينة";
  select.appendChild(head);
  slots.forEach((slot) => {
    const opt = document.createElement("option");
    opt.value = String(slot.index);
    opt.textContent = `${slot.index} — ${slot.label}`;
    select.appendChild(opt);
  });
  select.disabled = false;
  $("book").disabled = false;
}

async function book() {
  const index = $("slot").value;
  $("confirm").textContent = "";
  if (!index) {
    $("confirm").textContent = "اختار موعد من القائمة الأول.";
    return;
  }
  if (!currentListing) {
    $("confirm").textContent = "مفيش وحدة مطابقة تحجز لها معاينة.";
    return;
  }
  pyodide.globals.set("LID", currentListing);
  pyodide.globals.set("IDX", parseInt(index, 10));
  const message = await pyodide.runPythonAsync(`
import json
json.dumps(desk.book(LID, IDX)["message"], ensure_ascii=False)
`);
  $("confirm").textContent = JSON.parse(message);
}

function buildChips() {
  const box = $("chips");
  EXAMPLES.forEach((text) => {
    const chip = document.createElement("button");
    chip.className = "chip";
    chip.type = "button";
    chip.textContent = text;
    chip.onclick = () => { $("q").value = text; };
    box.appendChild(chip);
  });
}

$("photo").addEventListener("change", (event) => {
  const file = event.target.files[0];
  if (!file) return;
  selectedImage = file;
  $("photoName").textContent = file.name;
  document.querySelectorAll(".thumbs img").forEach((el) => el.classList.remove("selected"));
});

$("send").addEventListener("click", () => ask(false));
$("widen").addEventListener("click", () => ask(true));
$("book").addEventListener("click", book);

buildChips();
boot();
