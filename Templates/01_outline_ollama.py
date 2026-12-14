#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01_outline_ollama.py - فكرة وسكريبت فيديو من موضوع، بموديل شغّال على جهازك.

محتاج: Ollama شغّال (https://ollama.com/download) وموديل منزّل مرة واحدة:
       ollama pull qwen2.5

لو Ollama مش شغّال، السكربت بيحفظ البرومبت في ملف، وتقدر تلصقه في أي أداة محادثة
وتكمل من غير ما يضيع الوقت.

التشغيل:
    python Templates/01_outline_ollama.py "إزالة الخلفية بالذكاء الاصطناعي"
    python Templates/01_outline_ollama.py "موضوع الفيديو" --model qwen2.5 --minutes 2
    python Templates/01_outline_ollama.py "موضوع" --out output/my-video/script.md
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "http://127.0.0.1:11434"

PROMPT = """أنت كاتب سكريبتات محتوى بالعربي المصري.

الموضوع: {topic}
مدة الفيديو المستهدفة: {minutes} دقيقة (حوالي {words} كلمة).

اكتب بالترتيب:
1) ٣ عناوين مقترحة للفيديو.
2) هوك في أول ٥ ثواني يخلي المشاهد يكمّل.
3) المشاهد: كل مشهد سطر واحد، وفيه الفكرة + اللي بيظهر على الشاشة.
4) خاتمة قصيرة ودعوة للتفاعل.

اكتب بلغة بسيطة، جمل قصيرة، من غير حشو ولا مقدمات."""


def post_json(path, payload, timeout=180):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API + path, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_json(path, timeout=10):
    with urllib.request.urlopen(API + path, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def pick_model(preferred):
    if preferred:
        return preferred
    try:
        tags = get_json("/api/tags")
    except Exception:
        return None
    models = [m.get("name") for m in tags.get("models", []) if m.get("name")]
    return models[0] if models else None


def main():
    ap = argparse.ArgumentParser(description="فكرة وسكريبت فيديو من موضوع")
    ap.add_argument("topic", help="موضوع الفيديو")
    ap.add_argument("--model", default=None, help="اسم الموديل (افتراضي: أول موديل متثبّت)")
    ap.add_argument("--minutes", type=float, default=1.5, help="مدة الفيديو بالدقايق")
    ap.add_argument("--out", default="output/script.md", help="مسار ملف الناتج")
    args = ap.parse_args()

    words = int(args.minutes * 140)
    prompt = PROMPT.format(topic=args.topic, minutes=args.minutes, words=words)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    model = pick_model(args.model)
    if not model:
        fallback = out.with_name("prompt.txt")
        fallback.write_text(prompt, encoding="utf-8")
        print("Ollama مش شغّال على 127.0.0.1:11434.")
        print("البرومبت اتحفظ في: " + str(fallback))
        print("ثبّت وشغّل Ollama من https://ollama.com/download ثم:")
        print("    ollama pull qwen2.5")
        print("أو الصق نص الملف في أي أداة محادثة وكمّل.")
        return 2

    print("الموديل: " + model)
    print("بيكتب... (ممكن ياخد من دقيقة لدقيقتين على حسب الجهاز)")
    try:
        res = post_json("/api/generate", {"model": model, "prompt": prompt, "stream": False})
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        print("Ollama رفض الطلب: " + str(e.code) + " " + body)
        print("لو الموديل مش موجود: ollama pull " + model)
        return 3
    except Exception as e:
        print("مشكلة في الاتصال بـ Ollama: " + str(e))
        return 3

    text = (res.get("response") or "").strip()
    if not text:
        print("رد فاضي من الموديل. جرّب موديل تاني: --model qwen2.5")
        return 4

    header = "# سكريبت: {0}\n\n_الموديل: {1} — المدة المستهدفة: {2} دقيقة_\n\n".format(
        args.topic, model, args.minutes
    )
    out.write_text(header + text + "\n", encoding="utf-8")
    print("تم. الملف: " + str(out))
    print("")
    print(text[:800] + ("..." if len(text) > 800 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
