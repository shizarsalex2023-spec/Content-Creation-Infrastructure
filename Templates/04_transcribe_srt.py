#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
04_transcribe_srt.py - تحويل صوت أو فيديو لنص + ملف ترجمة SRT.

محتاج: pip install faster-whisper
       أول تشغيل بينزّل الموديل (مئات الميجابايت) مرة واحدة.

التشغيل:
    python Templates/04_transcribe_srt.py voice.wav
    python Templates/04_transcribe_srt.py voice.wav --language ar --model medium
    python Templates/04_transcribe_srt.py video.mp4 --out-dir output/my-video

بيطلع ملفين: نفس الاسم .srt (ترجمة بتوقيت) و .txt (نص متواصل).
"""

import argparse
import sys
from pathlib import Path


def stamp(seconds):
    total_ms = int(round(seconds * 1000))
    h, rem = divmod(total_ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return "{0:02d}:{1:02d}:{2:02d},{3:03d}".format(h, m, s, ms)


def main():
    ap = argparse.ArgumentParser(description="تحويل الكلام لنص + SRT")
    ap.add_argument("media", help="ملف صوت أو فيديو")
    ap.add_argument("--model", default="small",
                    help="حجم الموديل: tiny / base / small / medium / large-v3 (افتراضي small)")
    ap.add_argument("--language", default=None,
                    help="لغة التسجيل (ar للعربي). لو سبتها فاضية بيكتشف لوحده")
    ap.add_argument("--out-dir", default="output", help="مجلد الناتج")
    args = ap.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("مكتبة faster-whisper مش متثبّتة.")
        print("ثبّتها بالأمر: pip install faster-whisper")
        return 2

    src = Path(args.media)
    if not src.exists():
        print("الملف مش موجود: " + str(src))
        return 3

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("بيحمّل موديل " + args.model + " (أول مرة بس بينزّله)...")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    print("بيحوّل الكلام لنص...")
    segments, info = model.transcribe(
        str(src), language=args.language, vad_filter=True, beam_size=5
    )

    lines = []
    srt = []
    for i, seg in enumerate(segments, start=1):
        text = seg.text.strip()
        if not text:
            continue
        lines.append(text)
        srt.append(
            "{0}\n{1} --> {2}\n{3}\n".format(
                i, stamp(seg.start), stamp(seg.end), text
            )
        )

    if not srt:
        print("مفيش كلام اتعرّف عليه في الملف.")
        return 4

    srt_path = out_dir / (src.stem + ".srt")
    txt_path = out_dir / (src.stem + ".txt")
    srt_path.write_text("\n".join(srt), encoding="utf-8")
    txt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("اللغة: " + str(info.language) + " (ثقة " + str(round(info.language_probability, 2)) + ")")
    print("عدد الجمل: " + str(len(srt)))
    print("تم: " + str(srt_path))
    print("تم: " + str(txt_path))
    print("الخطوة اللي بعدها: تنسيق الترجمة بـ 05_subtitle_style.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
