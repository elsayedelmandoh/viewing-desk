"""واجهة مكتب الاستعلامات (Gradio) - نسخة تجريبية عربية بالكامل."""

import gradio as gr

from viewing_desk import engine

_MAJOR = int(gr.__version__.split(".")[0])


desk = engine.ViewingDesk()

CSS = """
.gradio-container { direction: rtl; }
.gradio-container textarea, .gradio-container input { direction: rtl; text-align: right; }
.gradio-container .prose { direction: rtl; text-align: right; }
footer { display: none !important; }
"""

EXAMPLES = [
    ["عايز شقة 3 غرف في التجمع الخامس في حدود 7 مليون"],
    ["فيلا في الشيخ زايد فيها حمام سباحة"],
    ["شاليه في العين السخنة مفروش في حدود 5 مليون"],
    ["شقة في الرياض بحديقة"],
]

WELCOME = (
    "**مكتب استعلامات المعاينة** — عينة تجريبية لشركة عقارات.\n\n"
    "ارفع صورة وحدة واسأل عنها بالعربي، وأنا أقولك الصورة بتوضح إيه، وأجيب الوحدات "
    "المطابقة من الـ25 وحدة اللي في العينة، وأقدر أحجزلك معاينة.\n\n"
    "كل البيانات والصور مُختلقة للعرض فقط: لا شركة ولا عميل ولا وحدة حقيقية."
)


def _slots_markdown(res):
    if not res.slots:
        return ""
    return "\n".join(f"{s['index']}. {desk._slot_label(s)}" for s in res.slots)


def ask(question, image):
    question = (question or "").strip()
    if not question and image is None:
        return WELCOME, gr.update(choices=[], value=None), {}
    if not question:
        question = "عايز وحدة زي اللي في الصورة"
    try:
        res = desk.ask(question, image=image)
    except Exception:
        return "حصل خطأ غير متوقع وأنا بقرا السؤال. جرّب تاني، ولو المشكلة كررت ابعتلي الصورة لوحدها.", gr.update(choices=[], value=None), {}
    state = {}
    choices = []
    if res.matches:
        top = res.matches[0].id
        state = {"listing_id": top}
        choices = [f"{s['index']} — {desk._slot_label(s)}" for s in res.slots]
    return res.answer, gr.update(choices=choices, value=None), state


def widen(question, image):
    question = (question or "").strip() or "عايز وحدة زي اللي في الصورة"
    try:
        res = desk.ask(question, image=image, widen=True)
    except Exception:
        return "حصل خطأ غير متوقع وأنا بوسّع البحث. جرّب تاني.", gr.update(choices=[], value=None), {}
    state = {"listing_id": res.matches[0].id} if res.matches else {}
    choices = [f"{s['index']} — {desk._slot_label(s)}" for s in res.slots]
    return res.answer, gr.update(choices=choices, value=None), state


def book(slot_choice, state):
    if not slot_choice:
        return "اختر موعد من القائمة الأول."
    if not state or "listing_id" not in state:
        return "مفيش وحدة مطابقة تحجز لها معاينة. اسأل عن وحدة الأول."
    try:
        index = int(str(slot_choice).split("—")[0].strip())
        return desk.book(state["listing_id"], index)["message"]
    except Exception:
        return "مش قادر أحجز الموعد ده. اختار موعد تاني من القائمة."


_blocks_kwargs = {} if _MAJOR >= 6 else {"css": CSS}

with gr.Blocks(title="مكتب استعلامات المعاينة", **_blocks_kwargs) as demo:
    gr.Markdown("# مكتب استعلامات المعاينة\nعينة تجريبية عربية: 25 وحدة وصور توضيحية، لا بيانات حقيقية.")
    state = gr.State({})
    with gr.Row():
        with gr.Column(scale=1):
            image = gr.Image(label="صورة الوحدة (اختياري)", type="pil", height=240)
            question = gr.Textbox(label="سؤالك", placeholder="مثال: عايز شقة 3 غرف في التجمع الخامس في حدود 7 مليون", lines=3)
            with gr.Row():
                send = gr.Button("ابعت السؤال", variant="primary")
                broaden = gr.Button("وسّع البحث")
            gr.Examples(examples=EXAMPLES, inputs=[question], label="أمثلة")
        with gr.Column(scale=2):
            answer = gr.Markdown(WELCOME)
            slot = gr.Dropdown(label="مواعيد المعاينة المتاحة", choices=[])
            book_btn = gr.Button("احجز المعاينة")
            confirmation = gr.Markdown("")

    send.click(ask, inputs=[question, image], outputs=[answer, slot, state])
    question.submit(ask, inputs=[question, image], outputs=[answer, slot, state])
    broaden.click(widen, inputs=[question, image], outputs=[answer, slot, state])
    book_btn.click(book, inputs=[slot, state], outputs=[confirmation])

    gr.Markdown(
        "---\n"
        "نسخة تجريبية: الصور رسومات توضيحية، والبيانات مُختلقة. الحجز لا يكتب في أي تقويم "
        "ولا يرسل أي شيء لأي شركة."
    )

if __name__ == "__main__":
    launch_kwargs = {"css": CSS} if _MAJOR >= 6 else {}
    demo.launch(server_name="0.0.0.0", server_port=7860, **launch_kwargs)
