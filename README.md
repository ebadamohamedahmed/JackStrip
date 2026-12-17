<p align="center">
  <img src="branding/jackstrip_wordmark_dark.png" alt="JackStrip — Patchbay Label Studio" width="560">
</p>

<p align="center"><b>Design and print patchbay designation strips that line up with the jacks — at true size.</b><br>
Express PRO · V9.7 · Ebada Broadcast Edition · Windows</p>

---

![JackStrip main window](docs/screenshots/main_window.png)

## What it does
JackStrip lays out the label strips of audio and video patchbays jack-by-jack, lets you type, merge,
colour-group and style each label, and prints them on A4 at **100 % actual size** with cut lines,
so the strip drops straight into the panel's designation window.

Built for broadcast work: OB vans, MCRs and studio jackfields.

## Features
- **Printer calibration** — print a 200 × 150 mm ruler page, enter what you measure, and every later print on that
  printer is corrected in X and Y (stored per printer; PDFs stay exact 1:1).
- **Confidence level on every template** — ✅ Manufacturer data · 📏 Measured (with who/how/when) · ⚠️ Estimated ·
  ✏️ Modified. Shown in the model list, on screen and on the printout; printing warns before using unverified dimensions.
- **Accurate printing** — label cells follow the real jack pitch, centre gaps and side margins; a 10 cm
  calibration line is printed on every page; long panels are split into left/right halves that each fit
  their own cut line.
- **Templates** — factory templates (TT/Bantam, BNC, Mini-WECO, 12G) plus your own custom panels;
  13 Canare models with **manufacturer-published dimensions** (see below).
- **Editing** — per-label text, font, size (auto-fit or points), bold/italic, top colour bar, one- or
  two-line labels, merge/split (never across a centre gap), up to 20 bays per project.
- **Live preview** — rack-style front view with hover tooltips, overflow warnings (red dashed) and
  a dimension read-out.
- **Excel round-trip** — export/import all bays and parameters (`.xlsx`).
- **Projects** — `.jackstrip` files (JSON). Older `.patchcad` projects still open.
- **Portable EXE** — single file, branded splash while it starts.

| Splash | Print preview | Printer calibration |
|---|---|---|
| ![Splash](docs/screenshots/splash.png) | ![Print preview](docs/screenshots/print_preview.png) | ![Calibration](docs/screenshots/calibration.png) |

## Manufacturer-verified templates
Values printed by the manufacturer in **Canare Catalog 27E – Panels and Patchbays**, 75 Ω video patchbay table
([PDF](https://canare.co.jp/en/catalog/docs/27E/Canare27E_Patchbays.pdf)). Column P was confirmed as jack
centre-to-centre pitch on Canare's own 32MD drawing. Label cell width = P and side margin = (strip − channels × P) / 2
are derived. Hover a model in the app to see its source.

| Model | Channels | Pitch P (mm) | Designation strip (mm) |
|---|---|---|---|
| Canare 20DV 1RU/2RU - 20ch WECO | 20 | 20 | 426 × 6.2 |
| Canare 24DV 1RU - 24ch WECO | 24 | 17 | 426 × 6.2 |
| Canare 24DV-2U - 24ch WECO | 24 | 17 | 420 × 18.4 |
| Canare 26DV 1RU - 26ch WECO | 26 | 16 | 426 × 6.2 |
| Canare 26DV-2U - 26ch WECO | 26 | 16 | 420 × 18.4 |
| Canare 32MD-ST 1RU - 32ch Mini-WECO | 32 | 12.7 | 426 × 6.2 |
| Canare 32MD-ST-2U - 32ch Mini-WECO | 32 | 12.7 | 420 × 18.4 |
| Canare 32SVK-ST 1RU - 32ch 12G | 32 | 12.7 | 426 × 6.2 |
| Canare 32SVK-ST-1.5U - 32ch 12G | 32 | 12.7 | 426.5 × 16.7 |
| Canare 32MCKA-ST 1RU - 32ch 12G Micro | 32 | 13.05 | 426 × 8.5 |
| Canare 32MCKA-ST 1.5RU/2RU - 32ch 12G Micro | 32 | 13.05 | 426.5 × 16.7 |
| Canare 48MCK-H 1RU - 48ch 12G Micro | 48 | 8.7 | 426 × 6.2 |
| Canare 48MC 1RU - 48ch Micro DIN | 48 | 8.7 | 426 × 8.5 |

## Run from source
```bat
pip install -r requirements.txt
python main.py
```
or double-click `run_from_source.bat`.

## Build the portable EXE
```bat
build_exe.bat
```
Produces `dist\JackStrip_V9.7.exe` (PyInstaller, single file, icon and splash from `assets/`).
If the bootloader splash can't be built on your Python, the script rebuilds without it automatically.

## Tests
```bat
pip install -r requirements-dev.txt
python -m pytest tests -q
```
Headless checks for span repair, merge rules, project/Excel loading and printed geometry in millimetres.

## Printing tips
- Print with **Actual size / 100 %**, never "Fit to page".
- Calibrate each printer once (**📐 Calibrate**), then check the 100 mm line on the first print.
- Cut along the dashed outline.

## Project layout
```
main.py               application
JackStrip.spec        PyInstaller recipe        build_exe.bat / run_from_source.bat
assets/               icon.ico, splash.png      branding/  logo, wordmarks, brand sheet, BRAND.md
docs/screenshots/     README images             tests/     smoke tests
```

## بالعربية
<div dir="rtl">

**JackStrip** برنامج لتصميم وطباعة شرائط التسمية (Designation Strips) للوحات الـ Patchbay في الصوت والفيديو،
بحيث تنطبق كل خانة على الجاك الخاص بها تماماً عند الطباعة بالمقاس الحقيقي 100%.
صُمّم لبيئة البث: عربات النقل الخارجي (OB)، وغرف التحكم الرئيسية (MCR)، والاستوديوهات.

- **معايرة الطابعة:** صفحة مسطرة 200×150 مم، تقيسها وتُدخل القياس، فتُصحَّح كل طباعة لاحقة على نفس الطابعة.
- **درجة الثقة لكل قالب:** ✅ بيانات المصنّع · 📏 مقاس (مع المصدر) · ⚠️ تقديري · ✏️ معدّل، مع تحذير قبل طباعة أبعاد غير مؤكدة.
- **طباعة دقيقة:** الخانات تتبع خطوة الجاكات الفعلية والفجوة الوسطى والهوامش، مع خط معايرة 10 سم في كل صفحة.
- **قوالب موثّقة:** 13 موديلاً من Canare بأبعاد منشورة من الشركة المصنّعة، إضافة إلى قوالبك الخاصة.
- **تحرير سهل:** نص وخط ولون ودمج وتقسيم لكل ملصق، حتى 20 لوحة في المشروع الواحد.
- **Excel:** تصدير واستيراد كامل للبيانات.
- **نسخة محمولة:** ملف EXE واحد مع شاشة تحميل.

**للتشغيل من الكود:** `pip install -r requirements.txt` ثم `python main.py`
**لبناء ملف EXE:** شغّل `build_exe.bat`، وسيظهر الملف في مجلد `dist`.
**عند الطباعة:** اختر Actual size / 100% وليس Fit to page، ثم قِس خط المعايرة.

</div>

## Name
Formerly **PatchCAD Express PRO**. Renamed to JackStrip in December 2026 to avoid confusion with the
commercial PatchCAD software; this project is not affiliated with it.

## Author
**Ebada Mohamed** — senior TV broadcast engineer (OB / DSNG).
