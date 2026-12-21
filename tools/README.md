# Esplanade pile wall – daily update tools

Run from the repo root. Requires Python 3 (Pillow, matplotlib, numpy, pypdf, playwright), Node + Playwright Chromium, poppler-utils, Thai font Loma.

1. Add/refresh `tools/db/BP<n>.json` for each pile worked that night (copy the shape of an existing file).
2. `OUT_DIR=/path/out python3 tools/update_site.py --night YYYY-MM-DD --poured BP42,BP56 [--drilling BPx] [--stuck BPx] [--artifact live.html]`
3. Commit and push.

- `record.py` – A4 pile record
- `section.py` – adds A3 section + detail sheets (3 sheets total)
- `progress_sheet.py` – daily Progress Pile Wall sheet (blue = previous, red = this night)
- `target90.py` – 90-day catch-up sheet, reads `pours.json`
- Dates are the work-night date (a pour after midnight belongs to the previous night).

- `chart_patch.py` – progress chart panel (กราฟ button) + D.pours in the 3D pages; update_site runs it
- `adit_patch.py` – RS Adit pile wall progress in rs-adit.html: `python3 tools/adit_patch.py rs-adit.html P01-P14,P27-P31` (list = all poured)
- `menu_patch.py` – +/- button to collapse the right-hand buttons (collapsed on phones)
