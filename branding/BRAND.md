# JackStrip — Visual Identity

**JackStrip Express PRO** · *Patchbay Label Studio* · Ebada Broadcast Edition
(formerly "PatchCAD Express PRO", renamed 18-12-2026 to avoid a clash with the commercial PatchCAD product.)

## Idea
**The strip, aligned to the jack.** The mark is a designation strip, its groups coloured like broadcast tally,
sitting exactly over its row of jacks: what JackStrip prints, and the precision it promises.

## Files
| File | Use |
|---|---|
| `jackstrip_mark_1024.png` / `_256.png` | App mark, README, social preview |
| `jackstrip.ico` | Windows icon (16–256 px; 16–48 px use a bolder simplified drawing) |
| `jackstrip_wordmark_dark.png` | Logo + name on dark backgrounds |
| `jackstrip_wordmark_light.png` | Logo + name on light backgrounds / print |
| `jackstrip_brand_sheet.png` | One-page overview |
| `make_brand.py` | Regenerates every asset (PySide6; `python make_brand.py out`) |

## Colour
| Name | Hex | Use |
|---|---|---|
| Ink | `#0B1220` | Backgrounds |
| Slate | `#1F2937` | Surfaces, cards |
| Strip White | `#F8FAFC` | Labels |
| **Signal Cyan** | `#22D3EE` | Primary accent: buttons, focus, links, "Strip" in the name |
| Tally Amber | `#FFC233` | Selection, group colour |
| Tally Red | `#EF4444` | Errors, delete, group colour |
| Tally Green | `#22C55E` | OK, group colour |

## Type
- Wordmark: **Inter Display ExtraBold** — "Jack" white (or Ink on light), "Strip" Signal Cyan (`#0891B2` on light).
- Interface: Segoe UI (Windows), Inter elsewhere.
- Tagline: `PATCHBAY LABEL STUDIO`, spaced capitals.

## Rules
- Keep clear space around the mark of at least ¼ of its width.
- Don't recolour the tally bars or the jacks; don't put the mark on busy photos.
- Below 48 px use `jackstrip.ico` / the small variant (no text lines, bolder strip).
