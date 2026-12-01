# Studio – customisable website templates

Every site is generated from a short spec (`gen/<category>.py`) using one component library (`gen/core.py`) and one stylesheet (`shared/components.css`).
The pages carry `data-t` (text), `data-media` (photo) and `data-sec` (section) markers; the shared admin (`admin/`) reads those markers straight from the pages, so every template gets a full editor without extra configuration.

## What a buyer can change (no code)
Colours, fonts, corner shape, button style (with live preview and one-click styles) · logo and favicon (all icon sizes generated) · every text · every photo · show/hide sections · contact details and social links · form messages inbox · password.

## Build
```
python3 gen/run_construction.py            # builds dist/<slug>/ and dist/<slug>.zip for the construction category
python3 gen/run_construction.py roofsm     # one site
```
Photos come from Pexels (free licence) and are cached in `cache/`.

## Add a new category
1. Copy `gen/construction.py`, change the copy, photos and section list. Reuse components from `core.py` (hero kinds: split, full, center, angle, search; headers: classic, strip, center, pill, dark, clear, solid).
2. Add a `run_<category>.py` with the specs (palette, fonts, header, hero, section order).
3. `python3 gen/publish_portfolio.py` registers sites in the portfolio catalogue.

## Install (buyer)
Upload `<slug>.zip` in cPanel, extract, open `/admin/`, paste the key from `admin/data/setup.key`, create the owner account. Needs PHP 8+ with gd and dom.
