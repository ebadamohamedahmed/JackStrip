# JackStrip PRO — V9.18 (24-12-2026)

## Search by type
- **🔎 Find panel** (Ctrl+F): start with a letter: **V** video, **A** audio, **N** network / data, **F** fibre, **I** intercom, **P** power. `V 2x32`, `A bantam`, `N rj45`;
  or click a type button, which also shows the number of panels.
- The model list and the search results show the letter next to every panel. Panel names are unchanged, so older projects open as before.
- Canford XLR / universal connection panels are found under A and V.
- **Add panel** has the new categories Fibre, Intercom and Power. There are no factory power panels; the P button appears with your first own one.
- All matching panels are listed, not only the first 60.

## Language and theme
- **🌐** in the top bar: interface in **English** or **العربية** (right to left), and a **dark**, **light** or Windows-following theme. The change is
  immediate; the open project, its undo history and unsaved changes are kept.
- Only the program window changes. Panels are never mirrored (J01 stays on the left); printed pages, project files and Excel files are the same in every
  language and theme.
- More languages can be added in `translations.py`; a missing text is shown in English.
- Calibration results are translated too.

## Fixed
- 14 video panels of AVP, Argosy and Bittree (BNC, F and DIN bulkheads) had the category "Canford BNC / DIN 1.0/2.3 / Micro BNC" instead of Video.
  Dimensions and prints were not affected. Projects and Excel files saved with the wrong name are corrected when opened.
- Seven Canford opticalCON and fibre panels moved from Network / Data to Fibre.
- The window could open taller than the screen (full HD at 125 %), which cut off the status bar. It now opens inside the screen area.
- Long font names and the source text in Adjust show their beginning, not their end.
- Dark theme: the wiring schedule shows its cell lines.
- Ctrl+A marks the text as well, so typing replaces it in the whole row instead of adding to it.
- Numbers in fields no longer touch the frame when built with Qt 6.12.0.

---

# JackStrip PRO — V9.17 (23-12-2026)

## Projects
- **Save** (Ctrl+S) writes to the project's own file without asking again; **Save as** (Ctrl+Shift+S) and the recent projects are under ▾ next to Save.
- The title shows the project name and `*` for unsaved changes. New, Open, Import and Exit ask only when there is something to save.
- **Recovery:** a safety copy is written a few seconds after each change. After a crash or power cut JackStrip offers it at the next start.
- A project file is replaced only when the new one is complete. A file that cannot be read or saved is reported and leaves the open project as it was.
- A `.jackstrip` file given to the program (double-click, "Open with") is opened.

## Faster label entry
- **Enter** / Shift+Enter: next / previous label, ↑ ↓: the label above / below. **Shift + click** selects a range, Ctrl + click adds or removes, Ctrl+A the row.
- **🔢 Fill** (Ctrl+L): `CAM #` or `CAM ##` as a series with first number, step and labels per number (2 for L / R pairs), or names from a list.
- **Paste from Excel** into the selected label: a column, a row, or a block of several lines. Ctrl+C copies the selected labels, also for another row or bay.

## Wiring schedule
- **📋 Wiring** (Ctrl+W): signal, cable number, device and notes for every jack, next to the labels from the strips. Numbers cables automatically,
  warns about a cable number used twice, copies and pastes cells to and from Excel.
- **Export Excel**: a formatted schedule with From, To, signal, labels, paired jack and notes; filter, frozen header, header on every printed page.
- The data is saved in the project and is part of the Excel export / import. It is never printed on the strips. Older versions ignore it.

## Undo and redo
- **Ctrl+Z / Ctrl+Y** or ↶ ↷: texts, fonts, colours, merge / split, panel model, Adjust, number of bays, wiring data and Excel import; 200 steps.
  Typing in one label is one step. New and Open start a new history.

## Zoom
- 100 to 400 % with − / +, Ctrl + mouse wheel (at the pointer), Ctrl++ / Ctrl+-, Ctrl+0. The view follows the selected label. Print sizes are not affected.
- On narrow windows the top buttons show only their icons instead of being cut off.

## Template library (183 → 186 manufacturer models ✅, 7 → 8 measured 📏)
- **Bittree CAP0271** TT monitor patchbay, 1x32 plus the MON jack, from its panel drawing.
- **Bittree B24 ARTIST** intercom patchbay (Riedel Artist), 2x24 TT 2RU with 3 strips, from the values printed on its drawing.
- **Bittree DSGIGE124D** RJ45 1x24 in four groups of 6 (📏: positions measured on the drawing, not printed).
- **Hubbell HP / HPJ** RJ45 panels: 6-port label, from Hubbell's Word label templates.
- **Find panel** knows 955 Bittree part numbers (943 → 1906 codes, with 8 of Hubbell): `B96DC-FNIBS/E3 M2OU12B`, `B64S-2MWTHD`, `S96T-1MWNBK` … A short code such as
  `B96DC` now shows every matching model first, then the other codes.
- Nine Bittree templates (968 / PS96DB25i and F, all Mini-WECo, Keystone, XLR / PS16DB25QX) compared with their own panel drawings: positions agree
  within 0.03 mm, no change needed.

## Fixed
- **Add panel** and **Adjust**: OK and Cancel stay visible on small or strongly scaled screens; the fields scroll.
- **Add panel** no longer closes without saving when the name is empty, refuses names of built-in panels (they were lost after a restart), asks before
  replacing one of your own panels, and checks that the labels fit the pitch and the strip.
- After saving, the new panel can be used for the current bay with one click. Panels with 1 to 3 ports, labels up to 200 mm and 0.001 mm steps are accepted.

---

# JackStrip PRO — V9.16 (23-12-2026)

## Template library — 59 panels added (126 → 183 manufacturer models ✅, 5 → 7 measured 📏)
- **AVP** (30, from catalogue AMS25 v1.1): Mini-WECO 2x32 and 2x34 in 1, 1.5 and 2RU; Micro video 2x48 2RU; RGB jackfield; Longframe RPT 2x24 / 2x26;
  Bantam 2x48 stereo-spaced; Morph Bantam; Datapatch RS422; Universal bulkhead 12 and 16-way; Modular bulkhead 1x6.
- **Argosy** (4, from its Designation Strip drawings): BNC / F termination panels 1x16, 1x20, 1x24 and B-gauge audio jackfield 2x32.
- **CommScope** (2): 6-port labels of the M2400 / M4800 and SYSTIMAX 360 MFTP / HFTP panels.
- **Switchcraft** (1): 13-way marking strip of the 1400 / 2600 series 1/4 in panels.
- **Switchcraft** (2, 📏): TT EZ NORM 2x48 in 1.5RU and 2RU, from the marking strip drawings DS368 and DS371 to DS373.
- **Bittree** (20, from its panel DWG drawings): 968 TT with stereo spacing, 488 / 489 long-frame, WECO 2x12 and 3x24, E-series and Mini-Triax 2x24,
  Micro-Video 2x48 / 2x32 (3G and 12G+), BNC, F, DIN 1.0/2.3 and Micro BNC bulkheads.
- **Find panel** now knows 943 product codes.

## Fixed
- **Bittree 2x48 TT and Mini-WECo label positions.** Bittree's panel drawings show 14.2 mm across the middle of a 2x48 TT row (8.5 mm elsewhere);
  up to V9.15 the templates had no middle distance, so labels were **up to 2.9 mm off**. Mini-WECo pitch is 13.081 mm, not 13.052 (up to 0.5 mm off).
  Projects keep the dimensions they were saved with: select the panel model again to get the corrected positions, then print a test strip.
- **Adjust**: opening it and pressing OK no longer changes a pitch such as 15.875 mm to 15.88 mm or marks the panel as Modified.
  Fields show 3 decimals, and the strip length is no longer rounded to 0.1 mm.

---

# JackStrip PRO — V9.15 (23-12-2026)

## Find a panel by product code
- **🔎 Find panel** (Ctrl+F): search by product code or by words. **900 product codes** (Canford, Mosses & Mitchell, AVP) lead to their template;
  spaces and dashes don't matter, and part of a code is enough. Your own templates are found by name.
- A Canford code also sets the number of rows of that product. Products with more than 3 rows need a second bay; the dialog says so.
- If the dealer lists two strip templates for one product, both are shown with a note.
- Codes come from Canford's product pages (read 23-12-2026) and from the AVP and Mosses & Mitchell template sources.
  No new dimensions: still 131 factory templates.

---

# JackStrip PRO — V9.14 (23-12-2026)

## Template library — 38 Canford panels added (88 → 126 manufacturer models ✅)
- **BNC / DIN 1.0/2.3 / Micro BNC** 12 to 48-way including 12G; **microMUSA** 2x48; **MUSA** and **B-Gauge** 1U 2x26, **B-Gauge** 1U 2x24.
- **XLR / universal** 16, 12, 8-way and half rack; **RJ45 PRO** 8, 16, 24-way; **Ethercon**; **Keystone** 8, 16, 24-way.
- **Fibre / opticalCON** 8 to 24-way; **tailboard panels** 2U with 2, 4, 5, 6, 7 and 8 connectors; **DVI** 4 and 6-way.
- Source: 37 DWG strip templates linked on Canford's product pages; every jack position is stored and was compared with the drawing.
- The Canford 1U 2x26 panel, left out before because of its ambiguous pitch, is settled by its own template (141).

## Fixed
- **Adjust** accepts label widths and pitches above 50 mm (wide panels were changed to 50 mm by opening it and pressing OK), and no longer marks
  a panel with stored jack positions as Modified when nothing was changed.

---

# JackStrip PRO — V9.13 (23-12-2026)

## Template library — Mosses & Mitchell added (69 → 88 manufacturer models ✅)
- **B-gauge** 20, 24, 26 and 32-way; **bantam** 40-way, 48-way mono (centre divide or continuous) and 48-way stereo pairs.
- Each panel with its **slide-in** and its **snap-on** strip; the 20, 24 and 26-way B-gauge also with the 8 mm strip of the multi-row panels.
- Source: the DWG strip templates that Canford publishes for these jackfields. Check which strip type your panel has.
- The stereo-pair panels store a position for every jack; opening such a project needs V9.11 or later.

---

# JackStrip PRO — V9.12 (23-12-2026)

## Template library — AVP added (54 → 69 manufacturer models ✅)
- **AVP** WECO / longframe 2x24, 2x26 and 2x28 (1RU, 1.5RU, 2RU), Mini-WECO 3x32 2RU, micro video 2x48 (1RU, 1.5RU),
  bantam 2x48 (1RU, 2RU) and longframe RPT 2x24 2RU.
- Source: the dimensions printed on AVP's own Designation Layout Drawings (DXF).

## Template library — two widely sold audio patchbays (📏 Measured)
- **Neutrik NYS-SPP-L1 2x24** — measured on Neutrik's own DXF drawing: 18.0 mm pitch, 430.45 mm label recess.
- **Switchcraft StudioPatch 9625** — left half and right half (the panel has separate 209.6 × 6.1 mm strips per 24 jacks);
  pitch 8.634 mm from Switchcraft's own designation strip template.
- They are 📏 Measured, not ✅: some values were read off the drawings. Print a test strip first.

## Two editions from one source
- **GitHub edition** (`build_exe.bat`) — named panels only: every factory template now has a maker and model (74 models).
  Three panels without a maker/model (`Video-TP-16-BNC-3G-OB`, `Ebada Bantam 48 TT 2x48`, `Standard Video BNC 2x24`) left the
  factory list. Projects that use them still open and print with the dimensions stored in the project.
- **Local edition** (`build_local.bat "path\to\local_templates.json"`) — builds `JackStrip_V9.12_LOCAL.exe` with your own
  private templates built in and protected; the title shows `LOCAL`. The private file is ignored by git.
- 28 automated tests, including a check that no private template file is tracked by git.

---

# JackStrip PRO — V9.11 (22-12-2026)

## Template library — Neutrik / Rean added (45 → 54 manufacturer models)
- **Neutrik / Rean LA48-70 2x24** (17.8 mm pitch, 444 × 7.6 mm strip), **Neutrik / Rean RPM48 2x24** (18.0 mm, 444 × 4.3 mm)
  and **Neutrik NPPA-TT-32 2x16** (27.0 mm, 444 × 9.1 mm).
- Source: the panel definition files of Neutrik's own **Patchlabel 1.0** program (1999–2000). The format is undocumented
  (field meanings inferred) and the data is old — compare a printed strip with your panel first.
- Irregular panels: **NPPA-TT 2x48, NPP-TB 2x24, NPP-TT 2x48, XPM96 2x48, MA96 2x48, NYS-SPP 2x24 (China)**.

## Irregular panels — a position for every jack
- A template can now hold the exact position of every jack, so a space before the first jack, in the middle or between
  groups is shown and printed as it is on the panel. Labels are centred on their jacks; an end label stops at the strip end.
- On A4 these strips are cut halfway between the two middle jacks, so the two halves join to the exact full length.
- In ⚙ Adjust only label width and height can be changed for these panels.

## Left and right margin
- **Add panel** and **⚙ Adjust** now have separate **Left Margin** and **Right Margin** (the right one follows the left one
  until you change it) for panels whose jacks are not centred on the strip.
- Positions and right margin are saved in projects and Excel. Older projects open unchanged and print exactly as before.
  Projects that use irregular panels or a different right margin must be opened in V9.11 or later: older versions
  ignore these values and would print wrong positions.

---

# JackStrip PRO — V9.10 (21-12-2026)

## Paper size: A4 or A3
- New **Paper** selector in the Output toolbar, next to Print / Export PDF: **A4** or **A3**, always landscape.
  The choice is remembered and shown in the status bar ("Paper A3 landscape").

## A3: whole 19" strips, printed diagonally
- On A3, a full-width strip (Bittree 420.6 mm, Canare 420–426.5 mm, Canford 432 / 444 mm) is longer than the
  printable width (~410 mm). JackStrip now prints it **in one piece, rotated** by the smallest angle that fits
  (0.5° steps; e.g. 2-row Bittree 1.5RU ≈ 28°, Canford 444 mm ≈ 31°), one bay per page.
- Exact size is kept: the rotation is applied in millimetres and the printer calibration is applied after it,
  so length and height stay true in X and Y. The part title shows the angle (e.g. "PB-01 ↗ 28°").
- Strips that fit straight are printed straight; on A4 wide strips are still printed in two halves.

## Templates
- **Canford microMUSA 12G UHD 1U 2x24 (48-4501)** — pitch 18.4 mm from Canford designation strip template 179,
  two 444 × 5 mm type 1 strips from the product page.
- **From Canford's DWG templates** (read in AutoCAD: strip outline, jack-centre lines, pitch dimension):
  B-Gauge jackfield 1U 2x20 (45-4210, template 138), Bantam jackfield 1U 2x48 mono-pitch with centre space
  (45-4150, template 176 — 8.7 mm pitch, 13.79 mm across the centre), 4.1mm connection panel 32-way PA1/114
  (template 181). Printed label centres match the DWG jack centres exactly.

## End jacks closer than half a pitch (negative side margin)
- Side margin may now be negative (−50…50 mm in ⚙ Adjust / Add panel). Used when the end jacks sit closer to the
  strip ends than half a pitch; the label width is then made narrower so the end labels stay on the strip.
  ⚙ Adjust refuses values that would push the first/last label past the strip end.
- New templates using it: **Canford termination panel 1U 1x12 9-pin D-sub** (template 154: 37.5 mm pitch, end
  jacks 10.05 mm from the ends, labels 20.1 mm) and **Bittree XLR bulkhead / PS16DB25QX 1x16 1RU** (DS380-10:
  26.67 mm pitch, labels 20.5 mm).

## Panels with three strips
- A bay can now have **1, 2 or 3 designation strips** (rows A, B, C) — on screen, in selection / merge / split /
  text editing, printing (including A3 diagonal), project files (`C_…` keys) and Excel (`C …` columns).
  Older projects open unchanged. Add panel allows 3 rows.
- New templates: **Bittree Mini-WECo 3x32 2RU** (MW96T-DS430-10) and **Canford MUSA 3G HD 2U 3x16 two-way /
  monitoring (48-4370, template 148)**. **45 manufacturer-verified models.**

## Licence
- JackStrip PRO is now open source under the **MIT License** (© 2026 Ebada Mohamed Ahmed) — see `LICENSE`.
- `THIRD_PARTY_NOTICES.md` lists the libraries bundled in the EXE and their licences (PySide6 / Qt: LGPL-3.0).

---

# JackStrip PRO — V9.9 (21-12-2026)

## Template library — Bittree added (27 → 37 manufacturer-verified models)
- **Bittree TT audio:** 968/968S/PS96DB25i 2x48 1RU, 968/969/PS96DB25F 2x48 1.5RU, 968 2x48 2RU,
  969 2x48 2RU front-selectable, PS48DB25F 2x24 desktop.
- **Bittree Mini-WECo video (3G / 12G+):** 1x32 1RU, 2x32 1RU, 2x32 1.5RU, 2x32 2RU.
- **Bittree keystone data:** DSKP124 1x24 1RU.
- Pitch and label height from Bittree's own designation-strip templates (.docx, fixed twip column widths);
  strip length from Bittree's designation-strip product pages. Every model is ✅ with its source in the tooltip.
- Not added yet: Mini-WECo 3x32 (3 strips), XLR / PS1625QX, 488/489 long-frame, GigE panels,
  and panels whose template is "Coming Soon" or DWG-only.

---

# JackStrip PRO — V9.8 (19-12-2026)

## Template library — more manufacturer-verified models (13 → 27)
- **Canford MUSA 3G HD** video patch panels: 1U 2x20, 1U 2x24, 1U 2x32 / microMUSA, 2U 2x20, 2U 2x24.
  Pitch from Canford's own designation-strip template for each panel; strip paper size from Canford
  *Designation strips – Snap-on*. One strip per connector row (rows = 2).
- **Canare unloaded jack panels** (Catalog 27E): MJ2-M48CK-1U, VJ2-V20/V24/V26-1U, VJ2-V24/V26-2U, MJ2-M32-1U/-1.5U/-2U.
- Every new model is ✅ Manufacturer data with its exact source in the tooltip.
- Deliberately not added (published data inconsistent or incomplete): Canford 1U 2x26, Canford 3U 4x24, Canare 32MD-ST-4U.

## Template library file — no more "missing" custom templates
- The library is now read from and saved **next to the program** (the EXE folder), not the current folder.
  Before, opening a project by double-click or from a shortcut with another "Start in" folder showed no custom templates.
- A library left in the old place is still found; the next save moves it next to the program.
- If the program folder is read-only, the library is saved in the user's AppData\JackStrip folder instead.
- Every save keeps the previous file as `patch_templates_library.enc.bak` and writes atomically (no half-written file).
- The status bar tooltip shows which library file is in use.

---

# JackStrip PRO — V9.7 (18-12-2026)

## Printer calibration
- **📐 Calibrate** (top bar): prints a test page with a 200 mm horizontal and 150 mm vertical ruler (1/5/10 mm ticks).
  Enter the measured lengths; JackStrip stores an X/Y correction **per printer** and applies it to every later print.
- Corrections over 3 % warn ("Fit to page" was probably on); over 5 % are refused.
- PDF / XPS / OneNote outputs are never corrected — the file stays exact 1:1.
- The print header shows the calibration in use, e.g. `Calibrated for "HP M404": X x1.0081 Y x0.9980 (2026-12-18)`.
- Manual font sizes now follow the calibration too.

## Template confidence levels
- Every template and bay carries a level: **✅ Manufacturer data · 📏 Measured · ⚠️ Estimated / unverified · ✏️ Modified in this project**.
- Shown as a coloured dot in the model list (tooltip shows the source), as a badge on the canvas, in the status bar and on the printout.
- **Add panel** asks for the level and a source; Measured / Manufacturer require a source (who/how/when or datasheet).
- **⚙ Adjust** records a new measurement (Measured + source) or marks the bay **Modified**; custom templates can be updated in the library.
- Before printing, bays with unverified or modified dimensions are listed and you confirm.
- Levels are saved in projects and in Excel exports; older files get their level by comparing with the library template.
- Factory templates always come from the program (the library file now stores only your custom templates).
- Custom templates made before V9.7 have no recorded source, so they show as ⚠️ Estimated until confirmed in ⚙ Adjust.

---

# JackStrip PRO — V9.6 (18-12-2026)

First public release, including the `Video-TP-16-BNC-3G-OB` factory template.

## Files (release folder)
| File | Purpose |
|---|---|
| `JackStrip_V9.6.exe` | Portable single-file program (no Python needed) |
| `main.py` | Source code |
| `JackStrip_V9.6.spec` | PyInstaller build recipe (with bootloader splash) |
| `splash.png` | Image shown instantly while the EXE unpacks |
| `branding/` | Logo, icon, wordmarks, brand sheet, BRAND.md |
| `build_exe.bat` | Rebuilds the EXE (writes `build_log.txt`) |
| `run_from_source.bat` | Runs `main.py` with the installed Python |
| `icon.ico` | EXE file icon (new JackStrip mark) |

## Identity and splash
- Name: **JackStrip PRO** — *Patchbay Label Studio*. Projects save as `.jackstrip` (JSON).
- Logo: a tally-coloured designation strip aligned over its jacks; bolder variant for 16–48 px. Embedded in the code.
- Identity colours across the interface: Signal Cyan accent (`#22D3EE`), Tally Amber selection. See `branding/BRAND.md`.
- Loading splash: instant bootloader splash while the EXE unpacks, then a live splash with progress (min. 1.2 s).
- Faster start-up: pandas now loads only when you import/export Excel.

## Print accuracy fixes
- Centre gap now correct in printed labels: right half no longer shifted 12.7 mm past the cut line; single-strip prints keep the gap.
- 10 cm calibration line was 90 mm long and ~0.06 mm thick → now exactly 100 mm, 0.4 mm.
- Manual font size uses true points (was ~5.5 % small).
- Auto-fit checks width and height; labels whose text cannot fit are listed in a warning instead of being clipped silently.
- Page breaks use the real part height (no content off the bottom of the page).
- Merged labels crossing the page split print on both halves.

## Logic fixes
- Delete Model acts on the current tab (was always Bay 01).
- Model combo stays in sync with the canvas after add/delete/open.
- Open project: short/hand-edited files padded to 96 ports; >20 bays loaded with a warning instead of crashing.
- Excel import: blank cells no longer crash; numbers keep their text ("12" not "12.0"); starts from clean bays; asks to save first.
- Merging across the centre gap is blocked with an explanation; span repair is structural and no longer runs inside paint.
- Removed tabs are freed; font cache is bounded.

## New interface
- Dark theme (also dialogs, print preview, message boxes) with dark Windows title bar.
- Logo embedded in the code: window, taskbar, top bar and print header — no icon.ico needed at runtime.
- Grouped top bar; card-based editor; realistic panel drawing (rack ears, TT/BNC jacks, centre-gap marker).
- Hover highlight + tooltip per label; dimensions read-out; >450 mm warning; status bar.
- Shortcuts: Ctrl+N / Ctrl+O / Ctrl+S / Ctrl+P, Ctrl+M merge, Ctrl+Shift+M split.

## Manufacturer-verified templates (13 new factory models)
Only data printed by the manufacturer was used. Source: **Canare Catalog 27E – Panels and Patchbays**, 75 Ω video patchbay table
(https://canare.co.jp/en/catalog/docs/27E/Canare27E_Patchbays.pdf). Column **P** was confirmed as the jack centre-to-centre pitch on
Canare's own 32MD drawing (12.7 mm between adjacent jacks). Hover a model in the list to see its source.

| Model | Ch | Pitch P (mm) | Designation strip (mm) |
|---|---|---|---|
| Canare 20DV 1RU/2RU | 20 | 20.0 | 426 × 6.2 |
| Canare 24DV 1RU | 24 | 17.0 | 426 × 6.2 |
| Canare 24DV-2U | 24 | 17.0 | 420 × 18.4 |
| Canare 26DV 1RU | 26 | 16.0 | 426 × 6.2 |
| Canare 26DV-2U | 26 | 16.0 | 420 × 18.4 |
| Canare 32MD-ST 1RU | 32 | 12.7 | 426 × 6.2 |
| Canare 32MD-ST-2U | 32 | 12.7 | 420 × 18.4 |
| Canare 32SVK-ST 1RU | 32 | 12.7 | 426 × 6.2 |
| Canare 32SVK-ST-1.5U | 32 | 12.7 | 426.5 × 16.7 |
| Canare 32MCKA-ST 1RU | 32 | 13.05 | 426 × 8.5 |
| Canare 32MCKA-ST 1.5RU/2RU | 32 | 13.05 | 426.5 × 16.7 |
| Canare 48MCK-H 1RU | 48 | 8.7 | 426 × 6.2 |
| Canare 48MC 1RU | 48 | 8.7 | 426 × 8.5 |

Derived (not printed): label cell width = P (continuous strip), side margin = (strip − channels × P) / 2 (jacks centred).
Rows = 1: one designation strip per channel column. Skipped: 32MD-ST-4U (3 rows, not supported yet).

Not added (no dimensions published as data): Neutrik NYS-SPP / NYS-SPP-L1, Bittree, Switchcraft — their pitch is only in drawing images
or not published.

Note on existing template "Canare 32MD-ST Mid-Size 2x32": pitch 12.7 matches Canare, but Canare's strip is 426 × 6.2 mm
(template has 430 mm / 8.0 mm label height). Left unchanged.

## Not changed yet (phase 2)
- Template library storage/"encryption" and its location next to the EXE.
- Save always asks for a file name; no unsaved-changes tracking.
