#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
02_tts_piper.py - تحويل نص لتعليق صوتي WAV.

محتاج:
  1) pip install piper-tts
  2) ملف صوت (.onnx + .onnx.json) من https://huggingface.co/rhasspy/piper-voices
     مثال عربي: مجلد ar/ar_JO/kareem/medium فيه ar_JO-kareem-medium.onnx و .onnx.json

التشغيل:
    python Templates/02_tts_piper.py --text "أهلاً بيك" --voice C:\\voices\\ar_JO-kareem-medium.onnx --out voice.wav
    python Templates/02_tts_piper.py --text-file output/script.txt --voice ... --out voice.wav

ملاحظة: السكربت بيحاول الأمر piper، ولو مش موجود بيحاول python -m piper.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def find_piper():
    exe = shutil.which("piper")
    if exe:
        return [exe]
    # حزمة piper-tts بتوفر موديول اسمه piper
    try:
        import piper  # noqa: F401
    except ImportError:
        return None
    return [sys.executable, "-m", "piper"]


def main():
    ap = argparse.ArgumentParser(description="تحويل نص لصوت بـ Piper")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="النص مباشرة")
    src.add_argument("--text-file", help="ملف نصي (UTF-8)")
    ap.add_argument("--voice", required=True, help="مسار ملف .onnx بتاع الصوت")
    ap.add_argument("--out", default="output/voice.wav", help="ملف الصوت الناتج")
    args = ap.parse_args()

    piper = find_piper()
    if not piper:
        print("Piper مش متثبّت.")
        print("ثبّته بالأمر: pip install piper-tts")
        print("ونزّل صوت من: https://huggingface.co/rhasspy/piper-voices")
        return 2

    voice = Path(args.voice)
    if not voice.exists():
        print("ملف الصوت مش موجود: " + str(voice))
        print("نزّل ملف .onnx وملف .onnx.json بنفس الاسم وحطهم في نفس المجلد.")
        return 3
    if not voice.with_suffix(voice.suffix + ".json").exists() and not Path(str(voice) + ".json").exists():
        print("تنبيه: ملف الإعدادات " + voice.name + ".json مش موجود جنب الصوت.")
        print("Piper محتاج الملفين. نزّله من نفس صفحة الأصوات.")

    text = args.text
    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8")

    text = " ".join(text.split())
    if not text:
        print("النص فاضي.")
        return 4

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    cmd = piper + ["-m", str(voice), "-f", str(out)]
    print("بيشتغل: " + " ".join(cmd))
    proc = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True)
    if proc.returncode != 0:
        err = (proc.stderr or b"").decode("utf-8", "replace").strip()
        print("Piper وقف بخطأ:")
        print(err[:1200])
        print("")
        print("لو الرسالة عن خيار مش معروف، جرّب تحديث الحزمة: pip install -U piper-tts")
        return 5

    if not out.exists():
        print("الأمر خلص من غير ما يطلع ملف. راجع إعدادات الصوت.")
        return 6

    size = out.stat().st_size
    print("تم: " + str(out) + " (" + str(round(size / 1024, 1)) + " كيلوبايت)")
    print("الخطوة اللي بعدها: تنضيف الصوت بـ 03_audio_cleanup.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
