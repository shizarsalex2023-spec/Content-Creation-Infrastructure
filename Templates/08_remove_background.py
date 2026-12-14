#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
08_remove_background.py - إزالة خلفية صورة.

محتاج: pip install rembg onnxruntime
       أول تشغيل بينزّل موديل صغير مرة واحدة.

التشغيل:
    python Templates/08_remove_background.py photo.jpg
    python Templates/08_remove_background.py photo.jpg --out output/photo_cut.png
    python Templates/08_remove_background.py images_folder --out-dir output/cut

الناتج PNG بخلفية شفافة.
"""

import argparse
import sys
from pathlib import Path

IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")


def main():
    ap = argparse.ArgumentParser(description="إزالة خلفية صورة")
    ap.add_argument("input", help="ملف صورة أو مجلد صور")
    ap.add_argument("--out", default=None, help="ملف الناتج (لصورة واحدة)")
    ap.add_argument("--out-dir", default="output/cut", help="مجلد الناتج")
    args = ap.parse_args()

    try:
        from rembg import remove
        from PIL import Image
    except ImportError:
        print("مكتبة rembg مش متثبّتة.")
        print("ثبّتها بالأمر: pip install rembg onnxruntime")
        return 2

    src = Path(args.input)
    if not src.exists():
        print("المسار مش موجود: " + str(src))
        return 3

    if src.is_dir():
        files = sorted(p for p in src.iterdir() if p.suffix.lower() in IMAGE_EXT)
        out_dir = Path(args.out_dir)
    else:
        files = [src]
        out_dir = Path(args.out).parent if args.out else Path(args.out_dir)
    if not files:
        print("مفيش صور في المسار ده.")
        return 3
    out_dir.mkdir(parents=True, exist_ok=True)

    for f in files:
        if args.out and not src.is_dir():
            target = Path(args.out)
        else:
            target = out_dir / (f.stem + "_cut.png")
        print("بيشتغل على: " + f.name)
        result = remove(Image.open(f))
        result.save(target, "PNG")
        print("تم: " + str(target))

    return 0


if __name__ == "__main__":
    sys.exit(main())
