"""يشغّل مجموعة الاختبار ويطبع الأرقام الحقيقية.

التشغيل: python eval/run_eval.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from viewing_desk import engine  # noqa: E402


def main():
    desk = engine.ViewingDesk()
    cases = [json.loads(line) for line in open(os.path.join(ROOT, "eval", "cases.jsonl"), encoding="utf-8")]

    rows = []
    answerable = out_of_scope = 0
    hit1 = hit3 = answered = abstained = 0
    for case in cases:
        res = desk.ask(case["question"], image=os.path.join(ROOT, case["image"]))
        ids = [m.id for m in res.matches]
        top = ids[0] if ids else None
        if case["kind"] == "answerable":
            answerable += 1
            answered += 0 if res.abstained else 1
            hit1 += 1 if top == case["expected"] else 0
            hit3 += 1 if case["expected"] in ids else 0
            ok = top == case["expected"]
        else:
            out_of_scope += 1
            abstained += 1 if res.abstained else 0
            ok = res.abstained
        rows.append({
            "id": case["id"],
            "kind": case["kind"],
            "question": case["question"],
            "expected": case["expected"],
            "predicted": top,
            "abstained": res.abstained,
            "reason": res.reason,
            "score": round(res.matches[0].score, 3) if res.matches else None,
            "ok": ok,
        })

    summary = {
        "cases": len(cases),
        "answerable": answerable,
        "out_of_scope": out_of_scope,
        "accuracy_at_1": round(hit1 / answerable, 3),
        "accuracy_at_3": round(hit3 / answerable, 3),
        "answered_rate_on_answerable": round(answered / answerable, 3),
        "abstention_rate_on_out_of_scope": round(abstained / out_of_scope, 3),
        "wrong_answers_on_out_of_scope": out_of_scope - abstained,
    }

    print(f"{'case':5} {'kind':13} {'ok':3} {'expected':9} {'predicted':9} {'score':6} reason")
    for r in rows:
        print(f"{r['id']:5} {r['kind']:13} {'Y' if r['ok'] else 'N':3} "
              f"{str(r['expected'] or '-'):9} {str(r['predicted'] or '-'):9} "
              f"{str(r['score'] if r['score'] is not None else '-'):6} {r['reason']}")
    print()
    for key, value in summary.items():
        print(f"{key}: {value}")

    with open(os.path.join(ROOT, "eval", "results.json"), "w", encoding="utf-8") as fh:
        json.dump({"summary": summary, "rows": rows}, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, "eval", "results.md"), "w", encoding="utf-8") as fh:
        fh.write("| case | kind | question | expected | predicted | score | abstained |\n")
        fh.write("| --- | --- | --- | --- | --- | --- | --- |\n")
        for r in rows:
            fh.write(f"| {r['id']} | {r['kind']} | {r['question']} | {r['expected'] or '-'} | "
                     f"{r['predicted'] or '-'} | {r['score'] if r['score'] is not None else '-'} | "
                     f"{'yes' if r['abstained'] else 'no'} |\n")
        fh.write("\n")
        for key, value in summary.items():
            fh.write(f"- {key}: {value}\n")
    return summary


if __name__ == "__main__":
    main()
