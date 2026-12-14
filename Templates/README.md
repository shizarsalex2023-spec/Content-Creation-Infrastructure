# القوالب الجاهزة

كل ملف هنا بيشتغل بأمر واحد، ومكتوب فوقه في أول تعليق: بيعمل إيه، ومحتاج إيه، وإزاي تشغّله.

القوالب بتكتب مخرجاتها في مجلد `output/` في جذر المستودع. المجلد ده مستثنى من الرفع، فمفيش فيديوهات أو ملفات صوت بتتحط في المستودع.

---

## الجدول السريع

| # | القالب | بيعمل إيه | محتاج إيه | الناتج |
|---|---|---|---|---|
| 00 | `00_check_environment.py` | يفحص الجهاز ويقولك الناقص | بايثون بس | تقرير على الشاشة |
| 01 | `01_outline_ollama.py` | فكرة وسكريبت فيديو من موضوع | Ollama + موديل | `output/script.md` |
| 02 | `02_tts_piper.py` | نص ← تعليق صوتي | Piper + ملف صوت | `output/voice.wav` |
| 03 | `03_audio_cleanup.py` | تنضيف الصوت ورفع مستواه | FFmpeg | WAV نضيف |
| 04 | `04_transcribe_srt.py` | كلام ← نص + ترجمة | faster-whisper | `.srt` و `.txt` |
| 05 | `05_subtitle_style.py` | تنسيق الترجمة | pysubs2 | `.ass` جاهز للحرق |
| 06 | `06_title_cards.py` | كروت عنوان بالعربي | Pillow | صور 1920×1080 |
| 07 | `07_make_video.py` | صور + صوت + ترجمة ← فيديو | FFmpeg | `output/final.mp4` |
| 08 | `08_remove_background.py` | يشيل خلفية صورة | rembg | PNG شفاف |

---

## أول حاجة تعملها

```
python Templates/00_check_environment.py
```

بيقولك إيه المتثبّت وإيه الناقص، وإيه اللي تقدر تشغّله على طول.

---

## المسار الكامل لفيديو واحد

```bash
# 1) السكريبت
python Templates/01_outline_ollama.py "موضوع الفيديو" --out output/my-video/script.md

# 2) الصوت
python Templates/02_tts_piper.py --text-file output/my-video/script.md --voice C:\voices\ar_JO-kareem-medium.onnx --out output/my-video/voice_raw.wav

# 3) تنضيف الصوت
python Templates/03_audio_cleanup.py output/my-video/voice_raw.wav output/my-video/voice_clean.wav

# 4) الترجمة
python Templates/04_transcribe_srt.py output/my-video/voice_clean.wav --language ar --out-dir output/my-video

# 5) تنسيق الترجمة
python Templates/05_subtitle_style.py output/my-video/voice_clean.srt output/my-video/subs.ass

# 6) كروت العنوان
python Templates/06_title_cards.py --line "العنوان الأول" --line "النقطة التانية" --out-dir output/my-video/cards

# 7) الفيديو النهائي
python Templates/07_make_video.py --images output/my-video/cards --audio output/my-video/voice_clean.wav --sync --subs output/my-video/subs.ass --out output/my-video/final.mp4
```

---

## تفاصيل كل قالب

### 00_check_environment.py
بيفحص: بايثون، FFmpeg، Ollama، Piper، مكتبات بايثون، ودعم العربي في الصور. مش محتاج أي تثبيت.

### 01_outline_ollama.py
بيبعت الموضوع لموديل شغّال على جهازك. لو Ollama مش شغّال، بيحفظ البرومبت في ملف جنب المسار اللي حددته، وتقدر تلصقه في أي أداة محادثة وتكمّل.
- `--model` اختياري. لو سيبته فاضي، بياخد أول موديل متثبّت عندك.
- `--minutes` مدة الفيديو بالدقايق (بتحدد طول السكريبت).

### 02_tts_piper.py
بيحوّل نص لـ WAV. لازم تحدد ملف الصوت `.onnx` (وملفه `.json` جنبه). الصوت بيتنزّل مرة واحدة من صفحة أصوات Piper.
- بيقبل `--text` مباشرة أو `--text-file` لملف نصي.

### 03_audio_cleanup.py
بيعمل تلات حاجات مرة واحدة: يشيل الترددات الواطية، يشيل ضوضاء خفيفة، ويظبّط المستوى على -16 LUFS.
- `--lufs -14` لليوتيوب، `--lufs -16` للبودكاست.
- لو لسه فيه دوشة: `--noise -15`.

### 04_transcribe_srt.py
بيطلع ترجمة بتوقيت + نص متواصل. بيشتغل على المعالج العادي (من غير كارت شاشة).
- `--model small` سريع، `--model medium` أدق وأبطأ.
- `--language ar` للعربي (أسرع وأدق من الاكتشاف التلقائي).

### 05_subtitle_style.py
بيظبّط الخط والحجم واللون والمكان، ويطلع ملف `.ass`.
- الخط لازم يكون متثبّت على الجهاز اللي هيعمل الحرق.
- `--shift 0.5` تأخير نص ثانية، `--shift -0.5` تقديم.

### 06_title_cards.py
بيكتب العنوان على خلفية داكنة بشريط ذهبي، مقاس 1920×1080.
- سطر لكل كارت: `--line` يتكرر، أو `--lines-file` ملف فيه عنوان في كل سطر.
- العربي بيتشكّل صح لو الجهاز فيه `libraqm`. لو لأ، القالب بيقولك تنزّل `arabic-reshaper` و `python-bidi`.

### 07_make_video.py
بيجمّع صور + صوت (+ ترجمة محروقة) في MP4 جاهز للنشر.
- `--sync` توزّع مدة الصوت على الصور بالتساوي.
- من غير `--sync`، كل صورة بتقعد `--seconds` (افتراضي 4).
- المقاس الافتراضي 1920×1080 و 30 إطار.

### 08_remove_background.py
بيشيل خلفية صورة أو مجلد صور ويطلع PNG شفاف. أول تشغيل بينزّل موديل صغير.

---

## حاجات مهمة

- **أي أداة ناقصة، القالب بيقولك اسم الحزمة وأمر التثبيت** بدل ما يقع بخطأ غامض.
- **كل المخرجات في `output/`**، والمجلد ده مش بيترفع على المستودع.
- **الملفات دي مكتوبة لبايثون 3.9 أو أحدث.** مفيش فيها مكتبات غريبة.
