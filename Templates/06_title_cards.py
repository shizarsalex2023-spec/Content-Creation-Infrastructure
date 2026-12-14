#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
06_title_cards.py - كروت عنوان بالعربي بمقاس 1920x1080.

محتاج: pip install pillow
       (لو الجهاز فيه libraqm، العربي بيتشكّل صح لوحده. لو مش موجود:
        pip install arabic-reshaper python-bidi)

التشغيل:
    python Templates/06_title_cards.py --line "الفيديو الأول" --line "إزالة الخلفية" --out-dir output/cards
    python Templates/06_title_cards.py --lines-file titles.txt --sub "AI Empire Studio" --out-dir output/cards
    python Templates/06_title_cards.py --line "عنوان" --font C:\\Windows\\Fonts\\arialbd.ttf

كل سطر بيطلع كارت PNG لوحده، مرقّم بالترتيب.

ملاحظة عن الخطوط: خطوط Noto العربية فيها حروف عربي بس. لو السطر فيه حروف
إنجليزي كمان، القالب بيحوّل السطر ده لخط بيدعم الاتنين تلقائيًا (DejaVu / Arial).
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, features
except ImportError:
    print("مكتبة Pillow مش متثبّتة.")
    print("ثبّتها بالأمر: pip install pillow")
    sys.exit(2)

HAS_RAQM = features.check("raqm")

# خطوط بتدعم العربي
ARABIC_FONTS = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

# خطوط بتدعم العربي والإنجليزي مع بعض
MIXED_FONTS = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
]


def first_existing(paths):
    for p in paths:
        if Path(p).exists():
            return p
    return None


def is_arabic_only(font_path):
    name = Path(font_path).name.lower()
    return "arabic" in name or "kufi" in name or "naskh" in name


def has_latin(text):
    return any("a" <= ch.lower() <= "z" for ch in text)


def font_for(text, primary, mixed):
    """السطر اللي فيه إنجليزي محتاج خط بيدعم الاتنين، وإلا الحروف تطلع مربعات."""
    if has_latin(text) and is_arabic_only(primary) and mixed:
        return mixed
    return primary


def shape(text):
    """لو libraqm مش موجود، بنشكّل العربي بمكتبتين خارجيتين لو موجودين."""
    if HAS_RAQM:
        return text
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except ImportError:
        return text


def measure(draw, text, font):
    kwargs = {"direction": "rtl", "language": "ar"} if HAS_RAQM else {}
    try:
        return draw.textlength(text, font=font, **kwargs)
    except TypeError:
        return draw.textlength(text, font=font)


def draw_text(draw, xy, text, font, fill, anchor):
    kwargs = {"direction": "rtl", "language": "ar"} if HAS_RAQM else {}
    try:
        draw.text(xy, text, font=font, fill=fill, anchor=anchor, **kwargs)
    except TypeError:
        draw.text(xy, text, font=font, fill=fill, anchor=anchor)


def wrap(draw, text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for w in words:
        trial = (current + " " + w).strip()
        if measure(draw, trial, font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines


def make_card(title, sub, footer, font_path, mixed_path, size, bg, accent, out_path):
    w, h = size
    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, w, 10], fill=accent)

    title_font = ImageFont.truetype(font_for(title, font_path, mixed_path), int(h * 0.105))
    sub_font = ImageFont.truetype(font_for(sub, font_path, mixed_path), int(h * 0.038))
    foot_font = ImageFont.truetype(font_for(footer, font_path, mixed_path), int(h * 0.028))

    lines = wrap(draw, shape(title), title_font, int(w * 0.82))[:4]
    line_h = int(h * 0.145)
    total = line_h * len(lines)
    y = (h - total) // 2 - (int(h * 0.03) if sub else 0)

    for ln in lines:
        draw_text(draw, (w // 2, y), ln, title_font, "#FFFFFF", "ma")
        y += line_h

    draw.rectangle([w // 2 - 90, y + 12, w // 2 + 90, y + 18], fill=accent)

    if sub:
        draw_text(draw, (w // 2, y + 55), shape(sub), sub_font, accent, "ma")

    if footer:
        draw_text(draw, (w - 60, h - 60), shape(footer), foot_font, "#6E6E76", "ra")

    img.save(out_path, "PNG")
    return out_path


def main():
    ap = argparse.ArgumentParser(description="كروت عنوان بالعربي")
    ap.add_argument("--line", action="append", default=[], help="سطر عنوان (يتكرر)")
    ap.add_argument("--lines-file", help="ملف فيه عنوان في كل سطر")
    ap.add_argument("--sub", default="", help="سطر فرعي تحت العنوان")
    ap.add_argument("--footer", default="", help="نص صغير تحت على اليمين")
    ap.add_argument("--out-dir", default="output/cards", help="مجلد الكروت")
    ap.add_argument("--font", default=None, help="مسار خط .ttf (اختياري)")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--bg", default="#0E0E10", help="لون الخلفية")
    ap.add_argument("--accent", default="#D4AF37", help="لون الشريط (ذهبي افتراضي)")
    args = ap.parse_args()

    titles = list(args.line)
    if args.lines_file:
        text = Path(args.lines_file).read_text(encoding="utf-8")
        titles += [t.strip() for t in text.splitlines() if t.strip()]
    if not titles:
        print("محتاج عنوان واحد على الأقل: --line \"العنوان\"")
        return 3

    font_path = args.font or first_existing(ARABIC_FONTS)
    if not font_path:
        print("مفيش خط متاح. حدد خط بمسار صريح: --font C:\\Windows\\Fonts\\arial.ttf")
        return 4
    mixed_path = args.font or first_existing(MIXED_FONTS)

    if not HAS_RAQM:
        try:
            import arabic_reshaper  # noqa: F401
            from bidi.algorithm import get_display  # noqa: F401
        except ImportError:
            print("تنبيه: دعم تشكيل الحروف العربية مش متاح (libraqm مش موجود،")
            print("ومكتبتي arabic-reshaper و python-bidi مش متثبتين).")
            print("الحروف العربية ممكن تطلع متقطعة. الحل:")
            print("    pip install arabic-reshaper python-bidi")
            print("")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for i, title in enumerate(titles, start=1):
        path = out_dir / "card_{0:02d}.png".format(i)
        make_card(title, args.sub, args.footer, font_path, mixed_path,
                  (args.width, args.height), args.bg, args.accent, path)
        print("تم: " + str(path))

    print("")
    print("الخطوة اللي بعدها: 07_make_video.py عشان تجمّع الكروت مع الصوت.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
