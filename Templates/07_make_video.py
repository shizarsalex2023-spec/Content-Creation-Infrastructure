#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
07_make_video.py - تجميع صور + تعليق صوتي + ترجمة في فيديو MP4.

محتاج: FFmpeg متثبّت وفي الـ PATH (بيدخل معاه ffprobe).

التشغيل:
    python Templates/07_make_video.py --images output/cards --audio output/voice_clean.wav --sync --out output/final.mp4
    python Templates/07_make_video.py --images output/cards --seconds 5 --out output/silent.mp4
    python Templates/07_make_video.py --images output/cards --audio voice.wav --subs out.srt --out final.mp4

--sync معناها: قسّم مدة الصوت على عدد الصور، كل صورة تقعد قد إيه.
من غير --sync، كل صورة بتقعد --seconds (افتراضي 4 ثواني).
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp", ".bmp")


def run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        print("FFmpeg وقف بخطأ. آخر السطور:")
        print("\n".join((proc.stderr or "").strip().splitlines()[-12:]))
        sys.exit(4)
    return proc


def audio_duration(path):
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float((proc.stdout or "").strip())
    except ValueError:
        return 0.0


def escape_filter_path(p):
    s = str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    return s


def main():
    ap = argparse.ArgumentParser(description="تجميع فيديو من صور وصوت")
    ap.add_argument("--images", help="مجلد الصور (بيترتب بالاسم)")
    ap.add_argument("--image", action="append", default=[], help="صورة محددة بالترتيب")
    ap.add_argument("--audio", default=None, help="ملف التعليق الصوتي")
    ap.add_argument("--subs", default=None, help="ملف ترجمة srt/ass للحرق")
    ap.add_argument("--out", default="output/final.mp4", help="ملف الفيديو الناتج")
    ap.add_argument("--seconds", type=float, default=4.0, help="مدة كل صورة لو مفيش --sync")
    ap.add_argument("--sync", action="store_true", help="وزّع مدة الصوت على الصور")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()

    for cmd in ("ffmpeg", "ffprobe"):
        if not shutil.which(cmd):
            print(cmd + " مش موجود في الـ PATH. شوف docs/02-تثبيت-الأدوات.md")
            return 2

    images = [Path(p) for p in args.image]
    if not images and args.images:
        folder = Path(args.images)
        if not folder.is_dir():
            print("المجلد مش موجود: " + str(folder))
            return 3
        images = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMAGE_EXT)
    if not images:
        print("مفيش صور. استخدم --images مجلد أو --image ملف.")
        return 3
    for p in images:
        if not p.exists():
            print("الصورة مش موجودة: " + str(p))
            return 3

    per_image = args.seconds
    if args.audio:
        if not Path(args.audio).exists():
            print("ملف الصوت مش موجود: " + str(args.audio))
            return 3
        if args.sync:
            dur = audio_duration(args.audio)
            if dur <= 0:
                print("مقدرتش أقرا مدة الصوت. شيل --sync واستخدم --seconds.")
                return 4
            per_image = dur / len(images)
            print("مدة الصوت: {0:.1f} ثانية ÷ {1} صورة = {2:.1f} ثانية للصورة".format(
                dur, len(images), per_image))

    tmpdir = Path(tempfile.mkdtemp(prefix="towerwars-vid-"))
    list_file = tmpdir / "images.txt"
    lines = []
    for p in images:
        lines.append("file '{0}'".format(p.resolve().as_posix()))
        lines.append("duration {0:.3f}".format(per_image))
    lines.append("file '{0}'".format(images[-1].resolve().as_posix()))
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    w, h = args.width, args.height
    vf = (
        "scale={w}:{h}:force_original_aspect_ratio=decrease,"
        "pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x0E0E10,"
        "setsar=1,fps={fps}"
    ).format(w=w, h=h, fps=args.fps)
    if args.subs:
        if not Path(args.subs).exists():
            print("ملف الترجمة مش موجود: " + str(args.subs))
            return 3
        vf += ",subtitles='" + escape_filter_path(Path(args.subs).resolve()) + "'"

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file)]
    if args.audio:
        cmd += ["-i", str(args.audio)]
    cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p"]
    if args.audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(out)]

    print("بيجمّع " + str(len(images)) + " صورة...")
    run(cmd)

    if not out.exists():
        print("مفيش ملف ناتج.")
        return 5

    dur = audio_duration(out) if shutil.which("ffprobe") else 0
    print("تم: " + str(out))
    print("الحجم: " + str(round(out.stat().st_size / (1024 * 1024), 2)) + " ميجابايت")
    if dur:
        print("المدة: {0:.1f} ثانية".format(dur))
    return 0


if __name__ == "__main__":
    sys.exit(main())
