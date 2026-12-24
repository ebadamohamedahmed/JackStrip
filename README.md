<p align="center">
  <img src="branding/jackstrip_wordmark_dark.png" alt="JackStrip — Patchbay Label Studio" width="560">
</p>

<p align="center"><b>Design and print patchbay designation strips that line up with the jacks — at true size.</b><br>
PRO · V9.18 · Ebada Broadcast Edition · Windows</p>

<p align="center">
  <a href="https://github.com/ebadamohamedahmed/JackStrip/releases/latest"><b>⬇ Download for Windows</b></a> ·
  <a href="https://github.com/ebadamohamedahmed/JackStrip/issues/new?template=panel_request.yml">Request a panel</a> ·
  <a href="https://github.com/ebadamohamedahmed/JackStrip/issues/new?template=bug_report.yml">Report a problem</a> ·
  <a href="#بالعربية">العربية</a>
</p>

---

![JackStrip main window](docs/screenshots/main_window.png)

## What it does
JackStrip lays out the label strips of audio and video patchbays jack-by-jack, lets you type, merge,
colour-group and style each label, and prints them on A4 or A3 at **100 % actual size** with cut lines,
so the strip drops straight into the panel's designation window.

Built for broadcast work: OB vans, MCRs and studio jackfields.

## Download and first strip
1. Get `JackStrip_V….exe` from the [latest release](https://github.com/ebadamohamedahmed/JackStrip/releases/latest). It is one file: no installer, no Python.
2. Choose your panel under **Panel model** and type the names on the labels.
3. Run **📐 Calibrate** once for your printer.
4. Print **one test strip** at **Actual size / 100 %**, check the 100 mm line and hold the strip against the panel.
   Print the rest when it lines up.

**Windows may show "Windows protected your PC".** The EXE is not code-signed, so SmartScreen does not know its publisher.
Download it only from the releases page above and compare its SHA-256 with the `.sha256` file next to it:
```powershell
Get-FileHash .\JackStrip_V9.18.exe
```
If the two values are the same, choose **More info → Run anyway**. If they differ, delete the file. You can also
[run it from source](#run-from-source).

## Features
- **Printer calibration** — print a 200 × 150 mm ruler page, enter what you measure, and every later print on that
  printer is corrected in X and Y (stored per printer; PDFs stay exact 1:1).
- **Confidence level on every template** — ✅ Manufacturer data · 📏 Measured (with who/how/when) · ⚠️ Estimated ·
  ✏️ Modified. Shown in the model list, on screen and on the printout; printing warns before using unverified dimensions.
- **Accurate printing** — label cells follow the real jack pitch, centre gaps and side margins; a 10 cm
  calibration line is printed on every page; long panels are split into left/right halves that each fit
  their own cut line.
- **Templates** — factory templates (TT/Bantam, BNC, Mini-WECO, 12G) plus your own custom panels;
  **186 models with manufacturer dimensions** — Canare patchbays and jack panels, Canford MUSA, BNC, XLR, RJ45, fibre and tailboard panels, Mosses & Mitchell B-gauge / bantam, Bittree TT / Mini-WECo / keystone, Neutrik / Rean, AVP, Argosy, CommScope, Hubbell (see below), plus Neutrik NYS-SPP-L1, Switchcraft StudioPatch 9625 and TT EZ NORM measured on the makers' drawings.
- **Template library kept next to the program** — your custom templates are found however the app is started
  (double-clicked project, shortcut, other folder); the previous library is kept as `.bak` on every save.
- **Editing** — per-label text, font, size (auto-fit or points), bold/italic, top colour bar, one- or
  two-line labels, merge/split (never across a centre gap), up to 20 bays per project.
- **Live preview** — rack-style front view with hover tooltips, overflow warnings (red dashed) and
  a dimension read-out.
- **Find a panel by product code** — **🔎 Find panel** (Ctrl+F): type `48-4741`, `AV-C224E1`, or words such as `bantam 2x48`. 1906 product codes
  of Bittree, Hubbell, Canford, Mosses & Mitchell, AVP and Argosy lead to the right template, and a Canford code also sets the number of rows of that product.
- **Wiring schedule** — **📋 Wiring** (Ctrl+W): signal, cable number, device and notes for every jack, automatic cable numbers, copy / paste with
  Excel, and a formatted Excel schedule with From / To columns. Saved in the project, never printed on the strips.
- **Search by type** — the first word can be a letter: **V** video, **A** audio, **N** network / data, **F** fibre, **I** intercom, **P** power (your own panels).
  `V 2x32`, `A bantam`, `N rj45`, or use the buttons in **🔎 Find panel**. The model list shows the letter next to every panel.
- **English and Arabic interface, dark and light theme** — **🌐** in the top bar. Prints and files do not depend on it.
- **Fast label entry** — Enter for the next label, Shift + click for a range, **🔢 Fill** (Ctrl+L) for series such as `CAM ##` or a list of names,
  and paste straight from Excel.
- **Safe projects** — recent projects, one-click save, and recovery of unsaved work after a crash or power cut.
- **Undo / redo** — Ctrl+Z / Ctrl+Y for every edit, 200 steps.
- **Zoom** — 100 to 400 % (Ctrl + mouse wheel, − / +) for panels with many jacks; print sizes stay the same.
- **Excel round-trip** — export/import all bays and parameters (`.xlsx`).
- **Projects** — `.jackstrip` files (JSON).
- **Portable EXE** — single file, branded splash while it starts.

| Splash | Print preview | Printer calibration |
|---|---|---|
| ![Splash](docs/screenshots/splash.png) | ![Print preview](docs/screenshots/print_preview.png) | ![Calibration](docs/screenshots/calibration.png) |

![Wiring schedule](docs/screenshots/wiring.png)

![Find panel by type](docs/screenshots/find_panel.png)

## Manufacturer-verified templates
Only dimensions from the manufacturer's own documents, templates or software are used. Hover a model in the app to see its exact source.

### Canare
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

Unloaded jack panels, same catalogue ("Unloaded jack panels" table): MJ2-M48CK-1U (48 ch, P 8.7, 426 × 6.2),
VJ2-V20/V24/V26-1U (P 20 / 17 / 16, 426 × 6.2), VJ2-V24/V26-2U (P 17 / 16, 420 × 18.4),
MJ2-M32-1U / -1.5U / -2U (P 12.7; 426 × 6.2 / 426.5 × 16.7 / 420 × 18.4).

### Canford MUSA 3G HD
Pitch as printed in Canford's own designation-strip template for each panel (product page on canford.co.uk);
strip paper from Canford *Designation strips – Snap-on* (1U: 5.0 mm high, 432 mm, or 444 mm for 32-way;
2U: 7.5 mm high, 432 mm). One strip per connector row.

| Model in JackStrip | Jacks/row | Pitch (mm) | Strip (mm) | Canford template |
|---|---|---|---|---|
| Canford MUSA 3G HD 1U 2x20 (48-4314/4315) | 20 | 16.68 | 432 × 5.0 | 138 |
| Canford MUSA 3G HD 1U 2x24 (48-4318/4319) | 24 | 16.68 | 432 × 5.0 | 140 |
| Canford MUSA 3G HD 1U 2x32 / microMUSA (48-4381/4383) | 32 | 13.8 | 444 × 5.0 | 142 |
| Canford MUSA 3G HD 2U 2x20 (48-4344/4345) | 20 | 16.68 | 432 × 7.5 | 150 |
| Canford MUSA 3G HD 2U 2x24 (48-4348/4349) | 24 | 16.68 | 432 × 7.5 | 152 |
| Canford microMUSA 12G UHD 1U 2x24 (48-4501) | 24 | 18.4 | 444 × 5.0 | 179 |

Read from Canford's own DWG designation-strip templates (strip outline, jack-centre lines and "TYP." pitch dimension):

| Model in JackStrip | Jacks/row | Rows | Pitch (mm) | Centre space | Strip (mm) | Canford template |
|---|---|---|---|---|---|---|
| Canford B-Gauge jackfield 1U 2x20 mono-pitch (45-4210) | 20 | 2 | 16.68 | – | 432.6 × 5.0 | 138 |
| Canford Bantam jackfield 1U 2x48 mono-pitch, centre-space (45-4150) | 48 | 2 | 8.7 | +5.09 mm (13.79 c/c) | 432.6 × 8.0 | 176 |
| Canford 4.1mm connection panel 32-way PA1/114 | 32 | 1 | 12.7 | – | 432.6 × 8.0 | 181 |
| Canford MUSA 3G HD 2U 3x16, two-way / monitoring (48-4370) | 16 | 3 | 16.68 | – | 432.6 × 8.0 | 148 |
| Canford termination panel 1U 1x12 9-pin D-sub ¹ | 12 | 1 | 37.5 | – | 432.6 × 8.0 | 154 |

¹ The end jacks sit 10.05 mm from the strip ends — closer than half the 37.5 mm pitch — so the side margin is
negative (−8.7 mm) and the labels are 20.1 mm wide, keeping the end labels on the strip.


Not added on purpose: Canford 3U 4x24 (strip count not published), Canare 32MD-ST-4U
(32 × 13.5 mm exceeds its 431.8 mm strip). ADC does not publish
designation-strip dimensions in text form, so it is not included yet — measure yours and save it as 📏 Measured.

### Canford termination, connection and tailboard panels
Read from the DWG strip templates linked on Canford's product pages: strip outline, jack-centre lines and the printed pitch. One template
serves many products; the code is an example. The drawings show one strip: a panel with more rows than listed needs another bay.

| Model in JackStrip | Jacks/row | Rows | Pitch (mm) | First jack (mm) | Strip (mm) | Canford template |
|---|---|---|---|---|---|---|
| Canford BNC panel 12-way, 37.55 mm (48-4751, 48-4791) | 12 | 1 | 37.545 | 9.8 | 432.6 × 8 | 101 |
| Canford BNC / DIN 1.0/2.3 / Micro BNC panel 16-way, 27.53 mm (48-4741) | 16 | 2 | 27.53 | 9.8 | 432.6 × 8 | 102 |
| Canford BNC / DIN 1.0/2.3 / Micro BNC panel 20-way, 21.74 mm (48-4742) | 20 | 2 | 21.74 | 9.8 | 432.6 × 8 | 103 |
| Canford BNC / DIN 1.0/2.3 / Micro BNC panel 24-way, 17.96 mm (48-4014) | 24 | 2 | 17.957 | 9.8 | 432.6 × 8 | 104 |
| Canford BNC 12G panel 1U 2x24, 18.13 mm (48-4743) | 24 | 2 | 18.13 | 7.8 | 432.6 × 8 | 163 |
| Canford BNC 12G panel 2U angled 2x24, 18.05 mm (48-4794) | 24 | 2 | 18.055 | 8.775 | 432.6 × 8 | 164 |
| Canford DIN 1.0/2.3 / Micro BNC panel 1U 2x32 (48-3106) | 32 | 2 | 13.325 | 9.8 | 432.6 × 8 | 177 |
| Canford DIN 1.0/2.3 / Micro BNC panel 1U 2x48 (48-3108) | 48 | 2 | 9.03 | 4.095 | 432.6 × 8 | 178 |
| Canford microMUSA 12G UHD 1U 2x48 (48-4511) | 48 | 2 | 9.11 | 7.97 | 444.1 × 5 | 180 |
| Canford B-Gauge jackfield 1U 2x24 mono-pitch (45-4220) | 24 | 2 | 16.68 | 24.48 | 432.6 × 5 | 140 |
| Canford B-Gauge jackfield 1U 2x26 mono-pitch (45-4230) | 26 | 2 | 16.68 | 7.8 | 432.6 × 5 | 141 |
| Canford MUSA 3G HD 1U 2x26 (48-4320/4321) | 26 | 2 | 16.68 | 7.8 | 432.6 × 5 | 141 |
| Canford XLR / universal panel 16-way, 27 mm (45-3300) | 16 | 1 | 27 | 13.8 | 432.6 × 8 | 114 |
| Canford universal connection panel 8-way (45-3355) | 8 | 1 | 57.857 | 13.8 | 432.6 × 8 | 112 |
| Canford universal connection panel 12-way (45-3365) | 12 | 1 | 36.818 | 13.8 | 432.6 × 8 | 113 |
| Canford universal connection panel, half rack 7-way (45-3370) | 7 | 1 | 27 | 14.5 | 191 × 8 | 115 |
| Canford RJ45 PRO patch panel 1x8 (45-3440) | 8 | 1 | 17.4 (middle 168.2) | 80 | 432.6 × 8 | 158 |
| Canford RJ45 PRO patch panel 1x16 (45-3444) | 16 | 1 | 17.4 (middle 98.6) | 45.2 | 432.6 × 8 | 159 |
| Canford RJ45 PRO patch panel 1x24 (45-3448) | 24 | 1 | 17.4 (middle 29) | 10.4 | 432.6 × 8 | 160 |
| Canford Ethercon termination panel 1x8 (46-551) | 8 | 1 | 27 | 121.8 | 432.6 × 8 | 167 |
| Canford Keystone connection panel 1x8 (44-3795) | 8 | 1 | 56.5 | 18.55 | 432.6 × 8 | 128 |
| Canford Keystone connection panel 1x16 (44-3793) | 16 | 1 | 26.5 | 17.55 | 432.6 × 8 | 129 |
| Canford Keystone connection panel 1x24 (44-3791) | 24 | 1 | 18 | 9.3 | 432.6 × 8 | 130 |
| Canford opticalCON panel 8-way (46-3480) | 8 | 1 | 55 | 23.8 | 432.6 × 8 | 184 |
| Canford opticalCON panel 12-way (46-3481) | 12 | 1 | 35 | 23.8 | 432.6 × 8 | 185 |
| Canford opticalCON / fibre panel 16-way, 26.5 mm (46-3482) | 16 | 1 | 26.5 | 17.55 | 432.6 × 8 | 122 |
| Canford fibre panel LC duplex 20-way (46-3671) | 20 | 1 | 21 | 16.8 | 432.6 × 8 | 123 |
| Canford fibre panel LC duplex 24-way (46-3674) | 24 | 1 | 17.25 | 17.925 | 432.6 × 8 | 124 |
| Canford fibre panel SC simplex 16-way (46-3587) | 16 | 1 | 26.45 | 17.925 | 432.6 × 8 | 126 |
| Canford fibre panel ST 20-way (46-3511) | 20 | 1 | 20.882 | 17.925 | 432.6 × 8 | 127 |
| Canford tailboard panel 2U 2-way (47-9165) | 2 | 1 | 186 | 123.3 | 432.6 × 8 | 105 |
| Canford tailboard panel 2U 4-way (47-8586) | 4 | 1 | 124 | 30.3 | 432.6 × 8 | 107 |
| Canford tailboard panel 2U 5-way (47-8587) | 5 | 1 | 93 | 30.3 | 432.6 × 8 | 108 |
| Canford tailboard panel 2U 6-way (47-8588) | 6 | 1 | 74.4 | 30.3 | 432.6 × 8 | 109 |
| Canford tailboard panel 2U 7-way (47-8589) | 7 | 1 | 62 | 30.3 | 432.6 × 8 | 110 |
| Canford tailboard panel 2U 8-way (47-9551) | 8 | 1 | 53.143 | 30.3 | 432.6 × 8 | 111 |
| Canford DVI feedthrough panel 1U 4-way (45-3521) | 4 | 1 | 121.333 | 34.3 | 432.6 × 8 | 165 |
| Canford DVI feedthrough panel 1U 6-way (45-3524) | 6 | 1 | 72.8 | 34.3 | 432.6 × 8 | 166 |

Not added: template 153 (bantam stereo 45-4160: the group gap is 12.3 mm in the drawing but 12.1 mm on the web page) and 106 (3-way
tailboard, 186 mm pitch: half of the strip is too long for A4).

### Mosses & Mitchell
Read from the DWG strip templates that Canford publishes for these jackfields (`9cMMslidein`, `9dMMsnapon`, `1bbgauge` on the 45-xxx
product pages of canford.co.uk): dimensioned strip outline and jack-centre lines. **Check which strip your panel has** — the same panel
with a slide-in or a snap-on strip has a different distance from the strip end to the first jack.

| Panel (in JackStrip: name + strip type) | Jacks/row | Pitch (mm) | Across the centre (mm) | First jack, slide-in / snap-on / 8 mm strip | Canford codes 45-… |
|---|---|---|---|---|---|
| B-gauge 2x20 | 20 | 20.89 | – | 19.05 / 20.55 / 17.85 | 020, 056; 8 mm: 120 to 820 |
| B-gauge 2x24 | 24 | 17.26 | – | 19.01 / 20.51 / 17.81 | 024, 057, 202; 8 mm: 124 to 824 |
| B-gauge 2x26 | 26 | 15.88 | – | 19.00 / 20.50 / 17.80 | 026, 058; 8 mm: 126 to 826 |
| B-gauge 2x32 | 32 | 13.00 | – | 16.00 / 17.50 / – | 025, 059 |
| Bantam 40-way, centre divide | 40 | 10.44 | 16.57 | 8.37 / 12.37 / – | 140, 240 |
| Bantam 48-way mono, centre divide | 48 | 8.66 | 16.35 | 7.73 / 11.73 / – | 148, 248, 748, 763, 768, 793 |
| Bantam 2x48 mono, continuous | 48 | 8.70 | – | 10.55 / 14.55 / – | 247, 747, 764, 767, 794 |
| Bantam 2x48 stereo, centre divide | 48 | 8.00 / 9.38 | 16.45 | 7.58 / 11.58 / – | 201, 249, 749, 761, 769, 791 |

Strips: slide-in 435 × 6.5 mm (B-gauge) or 430 × 9.4 mm (bantam); snap-on 438 × 6.0 mm; 8 mm strip 432.6 × 8.0 mm.

### Bittree
Pitch and printed label height from Bittree's own **Designation Strip Template** (.docx, linked on each product page
on bittree.com). The Word tables use fixed column widths in twips (1/1440 in): pitch = jack columns ÷ jacks.
Strip length from the Bittree designation-strip product page (DS250-10 / DS800-10 / DS800-10SA / DS870-10 = 16.56 in,
DS800-04 = 9 in, DS430-10 = 16.9 in), which also lists the patchbays each strip fits.

| Model in JackStrip | Jacks/row | Rows | Pitch (mm) | Strip (mm) | Bittree template |
|---|---|---|---|---|---|
| Bittree 968 / PS96DB25i 2x48 TT 1RU (DS250-10) | 48 | 2 | 8.509, middle 14.224 | 420.624 × 5.59 | TT96S-DS250-10 |
| Bittree 968 / 969 / PS96DB25F 2x48 TT 1.5RU (DS800-10) | 48 | 2 | 8.509, middle 14.224 | 420.624 × 17.27 | TT96H-DS800-10 |
| Bittree 968 2x48 TT 2RU (DS870-10) | 48 | 2 | 8.509, middle 14.224 | 420.624 × 19.05 | TT96T-DS870-10 |
| Bittree 969 2x48 TT 2RU front-selectable (DS800-10SA) | 48 | 2 | 8.509, middle 14.224 | 420.624 × 17.27 | TT96T-DS800-10 |
| Bittree PS48DB25F 2x24 TT desktop (DS800-04) | 24 | 2 | 8.5078 | 228.6 × 17.27 | TT48H-DS-PS4825 |
| Bittree Mini-WECo 1x32 1RU (DS800-10) | 32 | 1 | 13.081 | 420.624 × 17.27 | MW32S-DS800-10 |
| Bittree Mini-WECo 2x32 1RU (DS250-10) | 32 | 2 | 13.081 | 420.624 × 5.59 | MW64S-DS250-10 |
| Bittree Mini-WECo 2x32 1.5RU (DS800-10) | 32 | 2 | 13.081 | 420.624 × 17.27 | MW64H-DS800-10 |
| Bittree Mini-WECo 2x32 2RU (DS870-10) | 32 | 2 | 13.081 | 420.624 × 19.05 | MW64T-DS870-10 |
| Bittree Mini-WECo 3x32 2RU (DS430-10) | 32 | 3 | 13.081 | 429.26 × 9.4 | MW96T-DS430-10 |
| Bittree Keystone 1x24 1RU (DS430-10) | 24 | 1 | 17.78 | 429.26 × 9.4 | DSKP124BS-DS430-10 |
| Bittree XLR bulkhead / PS16DB25QX 1x16 1RU (DS380-10) ² | 16 | 1 | 26.67 | 420.624 × 7.11 | SBC16S-DS380-10 |

² Bittree's end cells are shorter than the 26.67 mm pitch: side margin −3.05 mm, labels 20.5 mm wide.

**From Bittree's panel drawings** (34 DWG files on the product pages, every jack position read from the drawing). The drawings also corrected the
2x48 TT and Mini-WECo rows above: Bittree's Word templates do not show the distance between the two halves of a strip.

| Model in JackStrip | Jacks/row | Rows | Pitch (mm) | First jack (mm) | Strip (mm) | Drawing |
|---|---|---|---|---|---|---|
| Bittree 968 2x48 TT stereo-spaced 1RU (DS250-10) | 48 | 2 | 7.92 / 9.40, middle 12.7 | 5.49 | 420.624 × 5.59 | B96DCFNIBSE3S2OU12B |
| Bittree 968 2x48 TT stereo-spaced 1.5RU (DS800-10) | 48 | 2 | 7.92 / 9.40, middle 12.7 | 5.49 | 420.624 × 17.27 | B96DCFNIBHE3S2OU12B |
| Bittree 968 2x48 TT stereo-spaced 2RU (DS870-10) | 48 | 2 | 7.92 / 9.40, middle 12.7 | 5.49 | 420.624 × 19.05 | B96DCFNIBTE3S2OU12B |
| Bittree 488 long-frame 2x24 1RU (DS250-10) | 24 | 2 | 15.875 | 27.75 | 420.624 × 5.59 | B48DCFNIBSE3M2OU12L |
| Bittree 489 long-frame 2x24 1.5RU (DS580-10SA) | 24 | 2 | 15.875 | 27.75 | 420.624 × 12.7 | B48DCFNSSHE3M2OU12L |
| Bittree 489 long-frame 2x24 2RU (DS800-10SA) | 24 | 2 | 15.875 | 27.75 | 420.624 × 17.78 | B48DCFNPBTE3M2OU12L |
| Bittree WECO E-series 2x24 / Mini-Triax 2x24 2RU (DS870-10) | 24 | 2 | 15.875 | 27.75 | 420.624 × 18.44 | CVP0115 / CVP3507 / CVP3508 / EB48T-2WTHD |
| Bittree WECO 2x12 1RU (DS250-10) | 12 | 2 | 31.75 | 34.92 | 420.624 × 5.59 | B212S-2WTHD |
| Bittree WECO 2x12 2RU (DS870-10) | 12 | 2 | 31.75 | 35.69 | 420.624 × 18.44 | B212T-2WTHD |
| Bittree WECO 3x24 2RU (DS430-10) | 24 | 3 | 15.875 | 32.07 | 429.26 × 9.4 | B72T-2WNXHD |
| Bittree Micro-Video 2x48 1RU (DS430-10) | 48 | 2 | 8.89 | 5.71 | 429.26 × 9.27 | B96S-2MVTHD |
| Bittree Micro-Video 2x48 1.5RU (16.9 in strip) | 48 | 2 | 8.89 | 5.71 | 429.26 × 18.44 | B96H-2MVTHD |
| Bittree 12G+ Micro-Video 2x48 2RU (16.9 in strip) | 48 | 2 | 8.509, middle 13.06 | 12.39 | 429.26 × 18.44 | S96T-2MVTDK |
| Bittree 12G+ Micro-Video 2x32 2RU (16.9 in strip) | 32 | 2 | 13.0048 | 13.06 | 429.26 × 18.44 | S64T-2MVTBK |
| Bittree 12G+ BNC / F bulkhead 1x16 1RU (DS580-10) | 16 | 1 | 25.4 | 19.84 | 420.675 × 10.41 | BH-B116A1B12 / CP0326 |
| Bittree 12G+ BNC bulkhead 2x16 2RU (DS580-10) | 16 | 2 | 25.4 | 19.81 | 420.624 × 12.7 | BH-B216A2B12 |
| Bittree 12G+ BNC bulkhead 1x24 1RU (DS580-20) | 24 | 1 | 18.288 | 15.75 | 452.12 × 10.16 | BH-B124A1B12 |
| Bittree 12G+ BNC bulkhead 2x24 2RU (DS580-20) | 24 | 2 | 18.288 | 15.75 | 452.12 × 10.16 | BH-B224A2B12 |
| Bittree 12G+ DIN 1.0/2.3 / Micro BNC bulkhead 2x48 1RU (DS430-15) | 48 | 2 | 9.017 | 5.27 | 434.34 × 9.52 | BH-B248A2B12D / BH-B248A2B12M |
| Bittree F connector bulkhead 1x12 1RU (DS580-10) | 12 | 1 | 31.75 | 35.71 | 420.675 × 10.41 | CP0331 |
| Bittree CAP0271 TT monitor patchbay 1x32 + MON 1RU (DS800-10) | 33 | 1 | 12.446, last 19.69 | 7.39 | 420.624 × 18.41 | CAP0271 |
| Bittree B24 ARTIST intercom 2x24 TT 2RU, 3 strips (DS580-10SA) | 24 | 3 | 18.034 | 2.79 | 420.624 × 10.92 | B24-ARTIST-E3-AD (PDF) |

Not added: BNC 1x32 (no strip on the drawing), GigE panels other than DSGIGE124D (no strip on the drawing), combination panels, and panels whose template is "Coming Soon".

### Neutrik / Rean
Read from the panel definition files (`.ppd`) shipped with Neutrik's own label program **Patchlabel 1.0** (files dated
1999–2000): jack positions, strip length and strip height in mm. The file format is undocumented, so the field meanings are
inferred. The data is old — compare a printed strip with your panel before labelling.

| Model in JackStrip | Jacks/row | Rows | Pitch (mm) | Strip (mm) | Neutrik file |
|---|---|---|---|---|---|
| Neutrik / Rean LA48-70 2x24 | 24 | 2 | 17.8 | 444 × 7.6 | LA48-70 Re'an.ppd |
| Neutrik / Rean RPM48 2x24 | 24 | 2 | 18.0 | 444 × 4.3 | RPM48 Re'an.ppd |
| Neutrik NPPA-TT-32 2x16 | 16 | 2 | 27.0 | 444 × 9.1 | NPPA-TT-32.ppd |

**Irregular panels** — JackStrip stores the position of every jack, so the space before the first jack, in the middle and
between groups is printed as it is on the panel:

| Model in JackStrip | Jacks/row | Jack distances (mm) | First / last jack from strip ends (mm) | Strip (mm) | Neutrik file |
|---|---|---|---|---|---|
| Neutrik NPPA-TT 2x48 | 48 | 7.9 / 9.3, middle 17.7 | 16.83 / 15.27 | 444 × 9.1 | NPPA-TT.ppd |
| Neutrik / Rean XPM96 2x48 | 48 | 8.0 / 9.3, middle 17.0 | 2.2 / 2.2 ³ | 418 × 6.8 | XPM96 Re'an.ppd |
| Neutrik NPP-TT 2x48 | 48 | 7.9 / 9.4 / 10.4, middle 11.8 | 2.93 / 2.9 ³ | 420 × 5.3 | NPP-TT.ppd |
| Neutrik NPP-TB 2x24 | 24 | 17.3 / 18.3, middle 19.6 | 6.9 / 6.9 ³ | 420 × 5.3 | NPP-TB.ppd |
| Neutrik / Rean MA96 2x48 | 48 | 8.0 / 9.0, 12.0 between groups of 8 | 15.03 / 15.0 | 444 × 9.0 | MA96 Re'an.ppd |
| Neutrik / Rean NYS-SPP 2x24 (China) | 24 | 18.0 – 18.1 | 11.64 / 17.4 | 444 × 5.5 | NYS-SPP China.ppd |

³ The end jacks sit closer to the strip ends than half a label, so the first and last labels are cut at the strip end.

### AVP
Pitch, strip length, strip height and first-jack distance are printed on AVP's own **Designation Layout Drawings** (DXF, linked on
the product pages of avpbroadcast.com), in inches. The strips have two 3.17 mm screw holes, 4.6 mm from the ends.

| Model in JackStrip | Jacks/row | Rows | Pitch (mm) | Strip (mm) | AVP drawing |
|---|---|---|---|---|---|
| AVP WECO / longframe 2x24 1RU (E1) | 24 | 2 | 15.875 | 444.5 × 6.65 | 224E1-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x24 1.5RU (E15) | 24 | 2 | 15.875 | 444.5 × 14.43 | 224E15-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x24 2RU (E2) | 24 | 2 | 15.875 | 444.5 × 21.79 | 224E2-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x26 1RU (E1) | 26 | 2 | 15.875 | 444.5 × 6.65 | 226E1-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x26 1.5RU (E15) | 26 | 2 | 15.875 | 444.5 × 14.43 | 226E15-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x26 2RU (E2) | 26 | 2 | 15.875 | 444.5 × 21.79 | 226E2-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x28 1RU (E1) | 28 | 2 | 15.875 | 452.12 × 6.65 | 228E1-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x28 1.5RU (E15) | 28 | 2 | 15.875 | 452.12 × 14.43 | 228E15-C-AJMUV-TJMUV-DD |
| AVP WECO / longframe 2x28 2RU (E2) | 28 | 2 | 15.875 | 452.12 × 21.79 | 228E2-C-AJMUV-TJMUV-DD |
| AVP Mini-WECO 3x32 2RU (AV-D332E2) | 32 | 3 | 12.7 | 444.5 × 16 | 332E2-D-AV-DD |
| AVP Micro video 2x48 1RU (AV-K248E1) | 48 | 2 | 8.636 | 444.5 × 10.16 | 248E1-K-AV |
| AVP Micro video 2x48 1.5RU (AV-K248E15) | 48 | 2 | 8.636 | 444.5 × 20.57 | 248E15-K-AV-DD |
| AVP Bantam 2x48 1RU (AP/TP-B248E1) | 48 | 2 | 8.636 | 431.8 × 8.64 | 248E1-B-AP-TP-DD |
| AVP Bantam 2x48 2RU (AP/TP-B248E2) | 48 | 2 | 8.3312 | 422.25 × 21.79 | 248E2-B-AP-TP-DD |
| AVP Longframe RPT 2x24 2RU (AP/TP-A224E2) | 24 | 2 | 15.875 | 422.25 × 21.59 | AP-A224E2 |

**From the AVP catalogue AMS25 v1.1** ("Designation Layouts" pages, values printed in inches). In every layout first position and pitch add up
to the printed strip length within 0.2 mm. The "even spaced" RPT bantam panels are not added: the catalogue and AVP's own DXF print different
first-jack distances for them.

| Model in JackStrip | Per row | Rows | Pitch (mm) | First position (mm) | Strip (mm) |
|---|---|---|---|---|---|
| AVP Mini-WECO 2x32 1RU (AV-D232E1) | 32 | 2 | 12.7 | 25.40 | 444.5 × 8.33 |
| AVP Mini-WECO 2x32 1.5RU (AV-D232E15) | 32 | 2 | 12.7 | 25.40 | 444.5 × 16.1 |
| AVP Mini-WECO 2x32 2RU (AV-D232E2) | 32 | 2 | 12.7 | 25.40 | 444.5 × 21.95 |
| AVP Mini-WECO 2x34 1RU (AV-D234E1) | 34 | 2 | 12.7 | 12.70 | 444.5 × 8.33 |
| AVP Mini-WECO 2x34 1.5RU (AV-D234E15) | 34 | 2 | 12.7 | 12.70 | 444.5 × 16.1 |
| AVP Mini-WECO 2x34 2RU (AV-D234E2) | 34 | 2 | 12.7 | 12.70 | 444.5 × 21.95 |
| AVP Micro video 2x48 2RU (AV-K248E2) | 48 | 2 | 8.636 | 19.30 | 444.5 × 25.4 |
| AVP RGB jackfield 2x8 circuits 2RU (VJF-RGB-2) | 8 | 2 | 52.07 | 33.66 | 431.8 × 14.43 |
| AVP Longframe RPT 2x24 1RU (AP-A224E1) | 24 | 2 | 15.875 | 33.34 | 431.8 × 6.65 |
| AVP Longframe RPT 2x26 1RU (AP-A226E1) | 26 | 2 | 15.875 | 17.46 | 431.8 × 6.65 |
| AVP Longframe RPT 2x24 1.5RU (AP-A224E15) | 24 | 2 | 15.875 | 33.34 | 431.8 × 14.43 |
| AVP Longframe RPT 2x26 1.5RU (AP-A226E15) | 26 | 2 | 15.875 | 17.46 | 431.8 × 14.43 |
| AVP Longframe RPT 2x26 2RU (AP-A226E2) | 26 | 2 | 15.875 | 12.69 | 422.25 × 21.95 |
| AVP Bantam 2x48 stereo-spaced 1RU (AP-B248S1) | 48 | 2 | 7.92 / 9.40 | 12.72 | 431.8 × 8.64 |
| AVP Bantam 2x48 stereo-spaced 1.5RU (AP-B248S15) | 48 | 2 | 7.92 / 9.40 | 12.72 | 431.8 × 16.1 |
| AVP Bantam 2x48 stereo-spaced 2RU (AP-B248S2) | 48 | 2 | 7.92 / 9.40 | 7.95 | 422.25 × 21.95 |
| AVP Bantam 2x48 stereo-spaced 1RU, 444.5 mm strip (AM/AU-B248S1) | 48 | 2 | 7.92 / 9.40 | 19.07 | 444.5 × 8.64 |
| AVP Bantam 2x48 stereo-spaced 1.5RU, 444.5 mm strip (AM/AU-B248S15) | 48 | 2 | 7.92 / 9.40 | 19.07 | 444.5 × 16.1 |
| AVP Bantam 2x48 stereo-spaced 2RU, 444.5 mm strip (AM/AU-B248S2) | 48 | 2 | 7.92 / 9.40 | 19.07 | 444.5 × 21.95 |
| AVP Morph Bantam 2x48 even-spaced 1RU (AM-B248E1) | 48 | 2 | 8.636 | 19.30 | 444.5 × 8.64 |
| AVP Morph Bantam 2x48 even-spaced 1.5RU (AM-B248E15) | 48 | 2 | 8.636 | 19.30 | 444.5 × 16.1 |
| AVP Morph Bantam 2x48 even-spaced 2RU (AM-B248E2) | 48 | 2 | 8.636 | 19.30 | 444.5 × 21.95 |
| AVP Datapatch RS422 1x16 1RU (JR-16) | 16 | 1 | 26.772 | 15.11 | 431.8 × 14.43 |
| AVP Datapatch RS422 2x16 2RU (JR-32) | 16 | 2 | 26.568 | 11.86 | 422.25 × 20.32 |
| AVP Datapatch RS422 2x24 2RU (JR-48) | 24 | 2 | 17.323 | 11.91 | 422.25 × 20.32 |
| AVP Universal bulkhead 1x12 1RU (WK-U112E1) | 12 | 1 | 36.525 | 15.01 | 431.8 × 10.49 |
| AVP Universal bulkhead 2x12 2RU / 3RU (WK-U212E2/E3) | 12 | 2 | 36.525 | 15.01 | 431.8 × 10.49 |
| AVP Universal bulkhead 1x16 1RU (WK-U116E1) | 16 | 1 | 27 | 13.40 | 431.8 × 10.49 |
| AVP Universal bulkhead 2x16 2RU / 3RU (WK-U216E2/E3) | 16 | 2 | 27 | 13.40 | 431.8 × 10.49 |
| AVP Modular bulkhead 1x6 2RU (WK-MSB106E2) | 6 | 1 | 67.31 | 50.50 | 437.54 × 10.49 |

### Argosy
Dimensions printed on the **Designation Strip** PDFs linked on argosycable.com. The 434 mm strips are on the drawing "BNC Term", linked from
F-type panel 100540; measure the strip of an older Argosy panel before printing.

| Model in JackStrip | Per row | Rows | Pitch (mm) | First position (mm) | Strip (mm) |
|---|---|---|---|---|---|
| Argosy BNC / F termination panel 1x16, 434 mm strip | 16 | 1 | 27 | 14.50 | 434 × 8 |
| Argosy BNC / F termination panel 1x20, 434 mm strip | 20 | 1 | 21.68 | 11.04 | 434 × 8 |
| Argosy BNC / F termination panel 1x24, 434 mm strip (100540) | 24 | 1 | 18 | 10.00 | 434 × 8 |
| Argosy B-gauge audio jackfield 2x32 1U (103944) | 32 | 2 | 13.198 | 14.43 | 438 × 6 |

### CommScope and Hubbell
Label size printed on CommScope's own Word label templates (commscope.com/resources/labeling-templates), cell widths from the same files.
Hubbell: cell width and exact row height of its Word templates (hubbell.com, Premise Wiring, Labeling).
One label covers 6 ports. The distance between two labels is not published, so use one bay per label.

| Model in JackStrip | Per label | Cells (mm) | Label (mm) |
|---|---|---|---|
| CommScope M2400 / M4800 modular panel, 6-port label | 6 | 18.98, end cells 17.94 | 111.76 × 6.35 |
| CommScope SYSTIMAX 360 MFTP / HFTP shielded panel, 6-port label | 6 | 17.27, end cells 14.99 | 99.06 × 6.35 |
| Hubbell HP / HPJ series RJ45 panel, 6-port label (HPLBL4800 / HPJLBL4800) | 6 | 15.875 | 95.25 × 9.525 |

### Switchcraft
| Model in JackStrip | Per strip | Pitch (mm) | Strip (mm) | Drawing |
|---|---|---|---|---|
| Switchcraft 1400 / 2600 series 1/4 in jack panel, 13-way marking strip | 13 | 15.875 | 206.4 × 5.59, two strips per row of 26 | `DS301X` rev A |

## Measured on manufacturer drawings (📏)
The maker's drawing was used, but some values are not printed as numbers, so these are marked 📏 Measured, not ✅.
Print one test strip and compare it with the panel first.

| Model in JackStrip | Jacks/row | Rows | Pitch (mm) | Strip (mm) | First / last jack from strip ends (mm) | Source |
|---|---|---|---|---|---|---|
| Neutrik NYS-SPP-L1 2x24 | 24 | 2 | 18.0 | 430.45 × 6.0 | 10.24 / 6.21 | Neutrik DXF `nys-spp-l1-2` |
| Switchcraft StudioPatch 9625 – left half | 24 | 2 | 8.634 | 209.6 × 6.1 | 6.7 / 4.3 | drawing `9625_CD` + Switchcraft strip template |
| Switchcraft StudioPatch 9625 – right half | 24 | 2 | 8.634 | 209.6 × 6.1 | 4.3 / 6.7 | drawing `9625_CD` + Switchcraft strip template |
| Switchcraft TT EZ NORM 2x48 1.5RU | 48 | 2 | 8.636, middle 16.0 | 425.7 × 15.9 | 6.2 / 6.2 | drawings `DS368`, `DS372` |
| Switchcraft TT EZ NORM 2x48 2RU | 48 | 2 | 8.636, middle 16.0 | 425.7 × 26.5 | 6.2 / 6.2 | drawings `DS371`, `DS373` |
| Bittree DSGIGE124D RJ45 1x24 (4 x 6) 1RU | 24 | 1 | about 15.25, 32.4 between groups | 420.624 × 10.41 | 9.25 / 9.38 | Bittree `DSGIGE124D.dwg` |

The 9625 has separate strips for each half, so use one bay for J01–J24 and one for J25–J48.

## Your panel is not listed?
[Request it](https://github.com/ebadamohamedahmed/JackStrip/issues/new?template=panel_request.yml) with a datasheet link or caliper measurements, or add it yourself with
**➕ Add panel**. Measured panels are marked 📏 with who measured them and how; ✅ is only for manufacturer data.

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

Produces `dist\JackStrip_V9.18.exe` (PyInstaller, single file, icon and splash from `assets/`).
If the bootloader splash can't be built on your Python, the script rebuilds without it automatically.

**Two editions, one source.** `build_exe.bat` builds the public edition: named panels only (194 models). To build a private edition
with your own panels built in, put them in a JSON file (same fields as in `main.py`) outside the repository and run
`build_local.bat "C:\path\local_templates.json"`; the result is `dist\JackStrip_V9.18_LOCAL.exe`. Do not publish that EXE.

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
- Choose the paper next to **Print / Export PDF**: **A4** or **A3** (always landscape; remembered).
  - **A3:** full-width 19" strips (420–444 mm) print **whole, rotated diagonally** (about 22–31°), exact length — one
    bay per page. Cut along the dashed outline. Strips that fit straight are printed straight.
  - **A4:** strips wider than ~280 mm are printed in two halves (Left / Right).

## Project layout
```
main.py               application
translations.py       interface texts (Arabic; add languages here)
JackStrip.spec        PyInstaller recipe        build_exe.bat / build_local.bat / run_from_source.bat
assets/               icon.ico, splash.png      branding/  logo, wordmarks, brand sheet, BRAND.md
docs/screenshots/     README images             tests/     smoke tests
```

## License
**MIT** — © 2026 Ebada Mohamed Ahmed. Free to use, modify and redistribute, including commercially, as long as the
copyright notice and licence text are kept. See [`LICENSE`](LICENSE). Libraries bundled in the EXE keep their own
licences (PySide6 / Qt: LGPL-3.0) — see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## بالعربية
<div dir="rtl">

**JackStrip** برنامج لتصميم وطباعة شرائط التسمية (Designation Strips) للوحات الـ Patchbay في الصوت والفيديو،
بحيث تنطبق كل خانة على الجاك الخاص بها تماماً عند الطباعة بالمقاس الحقيقي 100%.
صُمّم لبيئة البث: عربات النقل الخارجي (OB)، وغرف التحكم الرئيسية (MCR)، والاستوديوهات.

**للبدء:**
1. نزّل ملف EXE من [صفحة آخر إصدار](https://github.com/ebadamohamedahmed/JackStrip/releases/latest). هو ملف واحد لا يحتاج إلى تثبيت.
2. اختر لوحتك من **Panel model** واكتب الأسماء على الملصقات.
3. عاير طابعتك مرة واحدة من **📐 Calibrate**.
4. اطبع **شريطًا تجريبيًا واحدًا** بالحجم الفعلي 100%، وقِس خط الـ100 مم، ثم قارن الشريط باللوحة قبل طباعة الباقي.

**تحذير Windows:** ملف EXE غير موقّع رقميًا، لذلك قد تظهر رسالة "Windows protected your PC". نزّله من صفحة الإصدارات فقط، وقارن
ناتج `Get-FileHash` بملف `.sha256` المرفق. إذا تطابقا فاختر More info ثم Run anyway، وإذا اختلفا فاحذف الملف.

**لوحتك غير موجودة؟** [اطلبها من هنا](https://github.com/ebadamohamedahmed/JackStrip/issues/new?template=panel_request.yml) مع رابط ملف المصنّع أو قياساتك.

- **معايرة الطابعة:** صفحة مسطرة 200×150 مم، تقيسها وتُدخل القياس، فتُصحَّح كل طباعة لاحقة على نفس الطابعة.
- **درجة الثقة لكل قالب:** ✅ بيانات المصنّع · 📏 مقاس (مع المصدر) · ⚠️ تقديري · ✏️ معدّل، مع تحذير قبل طباعة أبعاد غير مؤكدة.
- **طباعة دقيقة:** الخانات تتبع خطوة الجاكات الفعلية والفجوة الوسطى والهوامش، مع خط معايرة 10 سم في كل صفحة.
- **قوالب موثّقة:** 186 موديلاً بأبعاد من الشركة المصنّعة أو من قوالب Canford الرسمية (Canare ولوحات Canford من نوع MUSA وBNC وXLR وRJ45 وFibre وTailboard و Mosses & Mitchell و Bittree و Neutrik / Rean و AVP و Argosy و CommScope و Hubbell)، إضافة إلى قوالبك الخاصة.
- **جدول التوصيل:** زر **📋 Wiring** (Ctrl+W). نوع الإشارة ورقم الكابل والجهاز والملاحظات لكل جاك، مع ترقيم تلقائي للكابلات وتصدير جدول Excel منسّق. يُحفظ في المشروع ولا يُطبع على الشرائط.
- **البحث بالنوع:** ابدأ بحرف: **V** فيديو، **A** صوت، **N** شبكة وبيانات، **F** ألياف ضوئية، **I** إنتركم، **P** طاقة (للوحاتك الخاصة). مثل `V 2x32` أو `A bantam` أو `N rj45`، أو استخدم الأزرار في **🔎 Find panel**. ويظهر الحرف بجانب كل لوحة في قائمة الموديلات.
- **واجهة عربية وإنجليزية، ومظهر فاتح وغامق**: زر **🌐** في الشريط العلوي. لا يتأثر شكل الطباعة ولا الملفات.
- **كتابة سريعة للملصقات:** ‏Enter للملصق التالي، و Shift مع النقر لتحديد مجموعة، وزر **🔢 Fill** ‏(Ctrl+L) للترقيم مثل `CAM ##` أو من قائمة أسماء، واللصق مباشرة من Excel.
- **حماية المشاريع:** حفظ بضغطة واحدة، وقائمة بآخر المشاريع، واستعادة العمل غير المحفوظ بعد التعطل أو انقطاع الكهرباء.
- **التراجع والإعادة:** ‏Ctrl+Z و Ctrl+Y لكل التعديلات، حتى 200 خطوة.
- **التكبير:** من 100 إلى 400 % (‏Ctrl مع عجلة الماوس أو − و +)، ولا يؤثر على مقاسات الطباعة.
- **البحث برقم المنتج:** زر **🔎 Find panel** (Ctrl+F). اكتب `48-4741` أو `AV-C224E1` أو كلمات مثل `bantam 2x48`. يصل 1906 رقم منتج من Bittree و Hubbell و Canford و Mosses & Mitchell و AVP و Argosy إلى القالب المناسب، ويضبط رقم Canford عدد صفوف المنتج أيضًا.
- **مكتبة القوالب بجانب البرنامج:** تظهر قوالبك مهما كانت طريقة فتح البرنامج، مع نسخة احتياطية `.bak` عند كل حفظ.
- **تحرير سهل:** نص وخط ولون ودمج وتقسيم لكل ملصق، حتى 20 لوحة في المشروع الواحد.
- **Excel:** تصدير واستيراد كامل للبيانات.
- **نسخة محمولة:** ملف EXE واحد مع شاشة تحميل.

**للتشغيل من الكود:** `pip install -r requirements.txt` ثم `python main.py`
**لبناء ملف EXE:** شغّل `build_exe.bat`، وسيظهر الملف في مجلد `dist`.

**نسختان من كود واحد:** ينتج `build_exe.bat` النسخة العامة، وفيها لوحات معروفة الشركة والموديل فقط (194 موديلاً). ولنسخة خاصة بقوالبك شغّل `build_local.bat "مسار ملف local_templates.json"`، فينتج `JackStrip_V9.18_LOCAL.exe`. لا تنشر هذه النسخة.
**الترخيص:** MIT — مجاني للاستخدام والتعديل والتوزيع (حتى تجارياً) بشرط إبقاء نص الترخيص واسم صاحب الحقوق. انظر `LICENSE` و `THIRD_PARTY_NOTICES.md`.
**عند الطباعة:** اختر Actual size / 100% وليس Fit to page، ثم قِس خط المعايرة.
**حجم الورق:** اختر A4 أو A3 بجانب زر الطباعة (بالعرض دائماً، ويُحفظ الاختيار). على **A3** تُطبع شرائط 19 إنش الكاملة (420–444 مم) **قطعة واحدة مائلة** (حوالي 22–31°) بطولها الحقيقي، لوحة واحدة في الصفحة — قُصّ على الخط المتقطع. على **A4** تُطبع الشرائط الأعرض من ~280 مم على نصفين (يسار / يمين).

</div>

## Author
**Ebada Mohamed** — senior TV broadcast engineer (OB / DSNG).
