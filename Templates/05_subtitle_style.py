#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
05_subtitle_style.py - تنسيق الترجمة (خط، حجم، لون، مكان) وتحويلها لـ ASS.

محتاج: pip install pysubs2

التشغيل:
    python Templates/05_subtitle_style.py output/voice.srt output/voice.ass
    python Templates/05_subtitle_style.py in.srt out.ass --size 44 --margin 70
    python Templates/05_subtitle_style.py in.srt out.ass --shift 0.5

ملاحظة: الخط لازم يكون متثبّت على الجهاز اللي هيعمل الحرق (FFmpeg بيدوّر عليه
باسمه في خطوط النظام). على ويندوز، "Arial" أو "Tahoma" متوفرين ويدعموا العربي.
"""

import argparse
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description="تنسيق الترجمة")
    ap.add_argument("input", help="ملف ترجمة (srt أو ass)")
    ap.add_argument("output", help="ملف الناتج (.ass أفضل للحرق)")
    ap.add_argument("--font", default="Arial", help="اسم الخط (افتراضي Arial)")
    ap.add_argument("--size", type=int, default=40, help="حجم الخط (افتراضي 40)")
    ap.add_argument("--margin", type=int, default=60, help="المسافة من تحت بالبكسل")
    ap.add_argument("--color", default="FFFFFF", help="لون النص HEX (افتراضي أبيض FFFFFF)")
    ap.add_argument("--shift", type=float, default=0.0,
                    help="تقديم أو تأخير الترجمة بالثواني (سالب = تقديم)")
    ap.add_argument("--rtl", action="store_true", help="اتجاه من اليمين لليسار (للعربي)")
    ap.add_argument("--width", type=int, default=1920, help="عرض الفيديو (لضبط مقاس الخط)")
    ap.add_argument("--height", type=int, default=1080, help="ارتفاع الفيديو")
    args = ap.parse_args()

    try:
        import pysubs2
    except ImportError:
        print("مكتبة pysubs2 مش متثبّتة.")
        print("ثبّتها بالأمر: pip install pysubs2")
        return 2

    src = Path(args.input)
    if not src.exists():
        print("ملف الترجمة مش موجود: " + str(src))
        return 3

    subs = pysubs2.load(str(src), encoding="utf-8")

    hex_color = args.color.lstrip("#")
    if len(hex_color) != 6:
        print("اللون لازم يكون 6 خانات HEX زي FFFFFF")
        return 4
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)

    # مهم: من غير تحديد مقاس الفيديو، بعض الملفات بتفترض 384x288 وبالتالي الخط
    # بيتكبّر أكتر من اللازم وقت الحرق. بنثبّت المقاس على مقاس الفيديو الحقيقي.
    if isinstance(subs.info, dict):
        subs.info["PlayResX"] = str(args.width)
        subs.info["PlayResY"] = str(args.height)
    else:
        subs.info.play_res_x = args.width
        subs.info.play_res_y = args.height

    style = subs.styles.get("Default") or pysubs2.SSAStyle()
    style.fontname = args.font
    style.fontsize = args.size
    style.primarycolor = pysubs2.Color(r, g, b, 0)
    style.outlinecolor = pysubs2.Color(0, 0, 0, 0)
    style.backcolor = pysubs2.Color(0, 0, 0, 128)
    style.borderstyle = 1
    style.outline = 3
    style.shadow = 0
    style.alignment = pysubs2.Alignment.BOTTOM_CENTER
    style.marginv = args.margin
    subs.styles["Default"] = style

    if args.shift:
        subs.shift(s=args.shift)

    if args.rtl:
        # ASS مفيش فيه خاصية اتجاه، بنحط علامة RLM في أول كل سطر عشان المحرك يعرف
        for ev in subs:
            if ev.text and not ev.text.startswith("\u200f"):
                ev.text = "\u200f" + ev.text

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    subs.save(str(out))

    print("عدد الأسطر: " + str(len(subs)))
    print("تم: " + str(out))
    print("مقاس الخط ده بالبكسل على فيديو {0}x{1}.".format(args.width, args.height))
    print("لو هتحرقها بـ FFmpeg، الفلتر: subtitles=" + out.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
