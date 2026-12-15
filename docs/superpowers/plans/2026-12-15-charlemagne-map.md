# Kingdom of Charlemagne Map Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A self-contained interactive page `charlemagne/index.html` showing the growth of Charlemagne's realm, 768-814.

**Architecture:** A Python build script (`charlemagne/build/build_geo.py`) clips Natural Earth 50m land, lakes and rivers to western Europe and assembles hand-traced historical regions from shared border lines (so neighbours share exact edges) into `charlemagne/geo.json`. `index.html` projects lon/lat with a Lambert azimuthal equal-area projection centred on 8E 48N and draws SVG; territories are clipped to the land shape so polygons may run into the sea.

**Tech Stack:** Python 3 with shapely (build time only), vanilla HTML/CSS/JS, SVG. No map library, no tiles.

**Spec:** docs/superpowers/specs/2026-12-15-charlemagne-map-design.md

## Global Constraints
- Two served files only: `charlemagne/index.html`, `charlemagne/geo.json`.
- Light and dark themes via `light-dark()`; usable at 360 px wide.
- Borders are approximate; the page says so and names its references.

## Review Focus
- Slider at 768 and at 814: every region shows the right status at both ends.
- Region status in war years (hatched "being conquered") vs after (solid).
- Tooltips on touch devices (tap shows, tap elsewhere hides).
- Polygons never colour land outside their intended area (sea vertices that cut across islands or other coasts).
- geo.json failing to load: the page shows a message, not a blank box.

---

### Task 1: Geodata build
**Files:** Create `charlemagne/build/build_geo.py`, output `charlemagne/geo.json`.
- [ ] Download Natural Earth 50m land, lakes, rivers GeoJSON to the scratchpad.
- [ ] Clip to lon -12..26, lat 34..60, round to 0.01 deg, drop parts under 2 vertices.
- [ ] Define shared border lines and regions: frank_charles, frank_carloman, aquitaine-included; lombard (N + Spoleto), papal, benevento, bavaria, istria, saxony, frisia_east, spanish_march, pannonia, croats, slavs, brittany. Each with `from`, `war` (start of fighting), `kind` (rule | dependent).
- [ ] Check: every region closes, no self-intersection, and sea vertices sit off the coast (script prints any vertex inside other regions' land).
- [ ] Commit.

### Task 2: Page
**Files:** Create `charlemagne/index.html`.
- [ ] Map SVG: sea, land, territories (clipped to land), hatch patterns, lakes, rivers, borders, places and labels.
- [ ] Slider 768-814 with play button and per-year note; legend; territory list; sources note.
- [ ] Verify with Playwright screenshots at 768, 788, 814, desktop and phone, light and dark.
- [ ] Commit, push, publish as artifact.
