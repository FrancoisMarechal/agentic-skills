---
name: |
  slide-deck-to-editable-images
description: |
  Load when the user wants to transform a slide deck (Keynote .key or PowerPoint .pptx) into a library of individually editable slide images without the slide background and title, browse/edit them through a mosaic website, and reassemble new decks with reveal.js or markdown-based slide presentation software (e.g. Quarto). Covers the Keynote/PPTX round-trip, background/title stripping, index.qmd of slide titles, mosaic generation and deck reassembly.
---

# Slide deck to editable images

Transform a slide deck into a library of clean, editable slide images and reassemble new decks from them.

## Pipeline

Given a deck file passed as an argument (`.key` or `.pptx`):

1. **Convert (Mac only)** — `scripts/convert_keynote.sh <deck>` exports a `.key` deck to `.pptx` via AppleScript/Keynote, then exports the stripped deck back to per-slide PNG images.
2. **Strip** — `scripts/strip_deck.py <deck.pptx> -o <stripped.pptx> -i <index.qmd>` removes the background (slide `<p:bg>`, layout and master backgrounds and their images) and the title placeholder shape of every slide, using only the Python standard library (a `.pptx` is a zip of XML). Slide titles are collected into `index.qmd`.
3. **Export slide images (Mac only)** — `scripts/export_slides.applescript` exports each slide of the stripped deck as `slides/slide-NN.png` (Keynote "export as slide images", PNG, transparent-friendly).
4. **Mosaic** — `scripts/build_mosaic.py slides/ -i index.qmd -o mosaic/` generates a website showing a clickable mosaic of all slides; each tile links to its image file so it can be opened and edited one by one. A Quarto listing (`mosaic/index.qmd`) and a standalone `mosaic/mosaic.html` are both produced; render the Quarto project when available, open the HTML otherwise.
5. **Reassemble** — `scripts/assemble_deck.py slides/ selection.yml -o newdeck.qmd` builds a new presentation (reveal.js via Quarto, or plain markdown) from the selected slide images, one section per slide, using the titles from `index.qmd`.

## Workflow

```
deck.key ──convert──▶ deck.pptx ──strip──▶ stripped.pptx + index.qmd
              └─export─▶ slides/slide-NN.png
slides/ + index.qmd ──build_mosaic──▶ mosaic/ (edit tiles one by one)
slides/ + selection.yml ──assemble_deck──▶ newdeck.qmd (reveal.js)
```

Selection file format (`selection.yml`): `slides: [1, 3, 5]` or `- slide: N` entries; deck title with `title:`.

## Rules

- Never modify the original deck; always write to an output folder.
- Title removal targets title placeholders (`ph type="title|ctrTitle"`); other shapes are preserved.
- Background stripping removes slide-level `<p:bg>` and the backgrounds/pictures of the associated layouts and masters, so the exported images show only the slide content.
- If Keynote or PowerPoint automation is unavailable (non-macOS session), operate directly on a `.pptx` with `strip_deck.py`, `build_mosaic.py` and `assemble_deck.py`; ask the user to attach the deck file.
- After each step, verify the output (count slides, check the XML/QMD) before continuing; report the final folder layout to the user.

## Example

```bash
# 1-2-3 on the Mac
./scripts/convert_keynote.sh Lectures/WEEK1.key
python3 scripts/strip_deck.py WEEK1.pptx -o stripped/WEEK1.pptx -i stripped/index.qmd
python3 scripts/build_mosaic.py stripped/slides -i stripped/index.qmd -o stripped/mosaic
# edit tiles, then
python3 scripts/assemble_deck.py stripped/slides stripped/selection.yml -o newdeck.qmd
quarto render newdeck.qmd
```

## Sources and history

Built from the reasoning-journal thread in topic 03: convert_keynotes.sh slide-title extraction (2025-07-06), mosaic based on quarto tables with a per-slide link (2025-05-20), removal of PowerPoint slide layouts and backgrounds (2025-05-25, 2025-06-19), PowerPoint to reveal.js (2024-12-14), and the EPFL course podcast "slides as editable elements" TODO (2026-12-01).
