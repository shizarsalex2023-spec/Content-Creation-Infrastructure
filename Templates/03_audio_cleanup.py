#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03_audio_cleanup.py - تنضيف الصوت ورفع مستواه لمستوى النشر.

بيعمل تلات حاجات في مرة واحدة:
  1) يشيل الترددات الواطية (دوشة الميكروفون).
  2) يشيل ضوضاء الخلفية الخفيفة.
  3) يظبّط مستوى الصوت على معيار النشر (-16 LUFS لليوتيوب والسوشيال).

محتاج: FFmpeg متثبّت وفي الـ PATH.

التشغيل:
    python Templates/03_audio_cleanup.py voice_raw.wav voice_clean.wav
    python Templates/03_audio_cleanup.py in.wav out.wav --lufs -14 --noise -20
    python Templates/03_audio_cleanup.py in.mp3 out.wav --stereo
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description="تنضيف الصوت بـ FFmpeg")
    ap.add_argument("input", help="ملف الصوت الأصلي")
    ap.add_argument("output", help="ملف الصوت الناتج (ينصح بـ .wav)")
    ap.add_argument("--lufs", type=float, default=-16.0,
                    help="مستوى الصوت المستهدف (يوتيوب: -14، بودكاست: -16، افتراضي -16)")
    ap.add_argument("--noise", type=float, default=-25.0,
                    help="قوة شيل الضوضاء (من -80 لـ -10، الافتراضي -25)")
    ap.add_argument("--stereo", action="store_true", help="يسيب الصوت ستيريو بدل مونو")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        print("FFmpeg مش موجود في الـ PATH.")
        print("شوف docs/02-تثبيت-الأدوات.md، القسم رقم 2.")
        return 2

    src = Path(args.input)
    if not src.exists():
        print("ملف الصوت مش موجود: " + str(src))
        return 3

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    filters = "highpass=f=70,afftdn=nf={0},loudnorm=I={1}:TP=-1.5:LRA=11".format(
        args.noise, args.lufs
    )
    channels = "2" if args.stereo else "1"

    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-af", filters,
        "-ar", "48000", "-ac", channels,
        "-c:a", "pcm_s16le",
        str(out),
    ]

    print("بيشتغل: ffmpeg -i " + src.name + " -af \"" + filters + "\" ...")
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        print("FFmpeg وقف بخطأ. آخر السطور:")
        print("\n".join((proc.stderr or "").strip().splitlines()[-8:]))
        return 4

    if not out.exists():
        print("مفيش ملف ناتج. راجع الرسالة اللي فوق.")
        return 5

    print("تم: " + str(out) + " (" + str(round(out.stat().st_size / 1024, 1)) + " كيلوبايت)")
    print("لو الصوت لسه فيه دوشة واضحة، جرّب --noise -15")
    return 0


if __name__ == "__main__":
    sys.exit(main())
