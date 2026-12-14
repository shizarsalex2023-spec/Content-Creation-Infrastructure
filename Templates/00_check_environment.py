#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
00_check_environment.py - يقولك إيه المتثبّت على جهازك وإيه الناقص.

التشغيل:
    python Templates/00_check_environment.py

مش محتاج أي مكتبة خارجية. بيشتغل ببايثون العادي.
"""

import importlib.util
import shutil
import socket
import sys

OK = "[ok]"
NO = "[--]"
WARN = "[!!]"


def has_cmd(name):
    return shutil.which(name)


def has_mod(name):
    return importlib.util.find_spec(name) is not None


def port_open(host, port, timeout=0.4):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def line(mark, name, note):
    print("  {0} {1:<26} {2}".format(mark, name, note))


def main():
    print("")
    print("فحص البيئة - Content-Creation-Infrastructure")
    print("=" * 62)

    print("\nالأساسيات:")
    v = sys.version_info
    if v >= (3, 9):
        line(OK, "Python", "{0}.{1}.{2}".format(v[0], v[1], v[2]))
    else:
        line(NO, "Python", "{0}.{1} - محتاج 3.9 أو أحدث".format(v[0], v[1]))

    for cmd in ("ffmpeg", "ffprobe"):
        p = has_cmd(cmd)
        line(OK if p else NO, cmd, p if p else "مش موجود - شوف docs/02-تثبيت-الأدوات.md")

    print("\nالأدوات الخارجية:")
    ollama_bin = has_cmd("ollama")
    running = port_open("127.0.0.1", 11434)
    if ollama_bin or running:
        line(OK, "Ollama", "شغّال" if running else "متثبّت بس مش شغّال (افتحه الأول)")
    else:
        line(NO, "Ollama", "مش موجود - https://ollama.com/download")

    piper_bin = has_cmd("piper")
    piper_mod = has_mod("piper")
    if piper_bin or piper_mod:
        line(OK, "Piper", piper_bin or "متثبّت كمكتبة بايثون")
    else:
        line(NO, "Piper", "مش موجود - pip install piper-tts")

    print("\nمكتبات بايثون (اختيارية، على حسب اللي هتستخدمه):")
    mods = [
        ("faster_whisper", "تحويل الكلام لنص", "pip install faster-whisper"),
        ("pysubs2", "تنسيق الترجمة", "pip install pysubs2"),
        ("PIL", "رسم وكروت صور", "pip install pillow"),
        ("rembg", "إزالة الخلفية", "pip install rembg onnxruntime"),
        ("ddgs", "بحث ويب", "pip install ddgs"),
        ("markitdown", "تحويل مستندات لنص", "pip install markitdown"),
        ("moviepy", "مونتاج بالكود", "pip install moviepy"),
    ]
    for mod, what, how in mods:
        line(OK if has_mod(mod) else NO, mod, what if has_mod(mod) else what + " - " + how)

    print("\nدعم العربية في الصور:")
    try:
        from PIL import features
        if features.check("raqm"):
            line(OK, "libraqm", "موجود - الكتابة العربية بتتشكّل صح")
        else:
            line(WARN, "libraqm", "مش موجود - القالب 06 هيحتاج arabic-reshaper و python-bidi")
    except ImportError:
        line(NO, "Pillow", "مش متثبّت - pip install pillow")

    print("\nالخلاصة:")
    missing_core = [c for c in ("ffmpeg", "ffprobe") if not has_cmd(c)]
    if missing_core:
        print("  ابدأ بتثبيت FFmpeg، من غيره مفيش صوت ولا فيديو.")
    else:
        print("  الأساسيات جاهزة. تقدر تشغّل القوالب 03 و 06 و 07 على طول.")
    print("  لتفاصيل التثبيت: docs/02-تثبيت-الأدوات.md")
    print("")


if __name__ == "__main__":
    main()
