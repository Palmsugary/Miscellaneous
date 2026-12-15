# Kingdom of Charlemagne map: design

## Intent
A self-contained interactive page, a sibling of `brisbane-300km/`, showing how far
Charlemagne's realm reached and how it grew between 768 and 814.

## Goals
- Full-width map of western Europe (Ebro to Elbe, North Sea to Rome) with
  Natural Earth coastlines, major rivers and lakes, in muted parchment tones.
- Territory stages as coloured areas: the Frankish kingdom inherited in 768
  (Charlemagne's and Carloman's shares), Lombard Italy (774), Saxony (772-804),
  Bavaria (788), the Spanish March (795-811), and tributary/dependent lands
  (Avars, Slavic peoples, Brittany, Benevento) hatched.
- A 768-814 timeline slider that fades conquests in, each date with a
  one-line note (e.g. 800, crowned emperor in Rome).
- Key places with tooltips: Aachen, Rome, Paris, Pavia, Paderborn, Barcelona,
  Verdun, Roncesvalles and other battle sites.
- A territory list with dates and a sources note under the map.
- Light and dark themes; works on phones.

## Non-goals
- Precise borders: early-medieval borders are approximate and the page says so.
- Later partitions (Verdun 843) beyond a mention.

## Constraints
- No third-party map service or JS library; one `index.html` plus a `geo.json`
  in `charlemagne/`, matching the Brisbane page's structure.
- Historical borders are hand-traced from standard reference maps (Shepherd's
  Historical Atlas, Putzger, Wikimedia Commons "Frankish Empire" maps).

## Approaches
1. Self-contained SVG page with own projection and bundled geo.json (picked:
   same as the existing map, works offline, no dependencies).
2. Leaflet with web tiles: modern tiles show today's roads and cities, wrong
   for a historical map, and adds a dependency.
3. Static image: no timeline, no tooltips.

## Left to the builder
Exact palette, polygon tracing detail, note wording, battle list.
