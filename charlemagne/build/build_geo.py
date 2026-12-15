"""Build charlemagne/geo.json.

Usage: python3 build_geo.py <natural-earth-dir> <out.json>

The natural-earth dir must hold ne_10m_land, ne_50m_lakes and
ne_10m_rivers_lake_centerlines as GeoJSON (from github.com/nvkelso/natural-earth-vector).

Historical regions are hand-traced, approximate outlines built from shared
border lines, so neighbours meet exactly. Vertices may lie at sea: every region
is intersected with the land before it is written out.
References: W. R. Shepherd, Historical Atlas (1923), "Europe at the death of
Charles the Great" and "Partition of 843"; Putzger, Historischer Weltatlas; R. McKitterick,
Charlemagne (2008); Wikimedia Commons maps of the Frankish realm 768-814.
"""
import json, sys
from shapely.geometry import shape, box, Polygon, MultiPolygon, LineString, MultiLineString, mapping
from shapely.ops import unary_union

NE, OUT = sys.argv[1], sys.argv[2]
BBOX = box(-25, 27, 45, 68)

def load(name):
    return json.load(open(f"{NE}/{name}.geojson"))["features"]

def rnd(coords):
    out = []
    for x, y in coords:
        p = [round(x, 3), round(y, 3)]
        if not out or out[-1] != p:
            out.append(p)
    return out

def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon)]

def rings(g, min_area=0.0):
    out = []
    for p in polys(g):
        if p.area < min_area: continue
        r = [rnd(p.exterior.coords)] + [rnd(i.coords) for i in p.interiors if Polygon(i).area >= min_area]
        out.append([x for x in r if len(x) >= 4])
    return out

# ---------------------------------------------------------------- base map
land = unary_union([shape(f["geometry"]) for f in load("ne_10m_land")]).intersection(BBOX)
land = land.simplify(0.012, preserve_topology=True)
lakes = unary_union([shape(f["geometry"]) for f in load("ne_50m_lakes")]).intersection(BBOX)

RIVER_NAMES = {"Rhein": "Rhine", "Rhin": "Rhine", "Rhine": "Rhine", "Nederrijn": "Rhine", "Waal": "Rhine",
               "Lek": "Rhine", "IJssel": "IJssel", "Donau": "Danube", "Danube": "Danube", "Rhône": "Rhône",
               "Rhne": "Rhône", "Tevere": "Tiber", "Maas": "Meuse", "Mosel": "Moselle", "Drau": "Drava",
               "Tisa": "Tisza", "Sane": "Saône", "Schelde": "Scheldt"}
SKIP = {"Caledonian Canal", "Ferenc Csatorna", "Soroksari Duna", "Gta lv", "Klarlven", "Motala strm",
        "Ness", "Oich", "Vorma"}
rivers = []
for f in load("ne_10m_rivers_lake_centerlines"):
    p = f["properties"]
    n = p.get("name")
    if not n or n in SKIP or (p.get("scalerank") or 10) > 9: continue
    g = shape(f["geometry"]).intersection(BBOX)
    if g.is_empty: continue
    g = g.simplify(0.01)
    lines = [g] if isinstance(g, LineString) else list(getattr(g, "geoms", []))
    for l in lines:
        if isinstance(l, LineString) and len(l.coords) > 1:
            rivers.append({"n": RIVER_NAMES.get(n, n), "r": p["scalerank"], "c": rnd(l.coords)})

# ---------------------------------------------------------------- shared border lines (lon, lat)
def rev(l): return list(reversed(l))

PYR = [(-1.78, 43.37), (-1.4, 43.05), (-0.7, 42.85), (0.2, 42.7), (0.75, 42.75), (1.45, 42.6),
       (2.0, 42.4), (2.6, 42.38), (3.17, 42.43)]                       # Pyrenees, Atlantic -> Med
MED_W = [(3.5, 42.6), (4.2, 43.15), (5.5, 42.9), (6.8, 43.1), (7.62, 43.7)]  # sea, Gulf of Lion
ALPS = [(7.55, 43.79), (7.0, 44.2), (6.95, 44.9), (7.05, 45.45), (7.17, 45.87), (8.0, 46.25),
        (8.5, 46.5), (9.3, 46.5), (10.4, 46.65)]                         # Franks | Lombards
LECH = [(10.4, 46.65), (10.5, 47.2), (10.75, 47.6), (10.85, 48.35), (10.85, 48.7)]  # Alemannia | Bavaria
BAV_N = [(10.85, 48.7), (11.3, 48.9), (11.7, 49.3), (12.3, 49.7)]       # Franconia | Bavaria
FR_E = [(12.3, 49.7), (12.2, 50.2), (11.8, 50.5), (11.7, 50.9), (12.0, 51.5)]  # Thuringia | Slavs
SAX_S = [(12.0, 51.5), (11.5, 51.6), (10.6, 51.55), (9.7, 51.3), (9.0, 51.2), (8.4, 51.05),
         (7.6, 51.25), (7.0, 51.5), (6.6, 51.7), (6.7, 52.2), (6.45, 52.85)]  # Franks | Saxons
FRIS_W = [(6.45, 52.85), (6.2, 53.35)]                                 # Franks | East Frisians (Lauwers)
NSEA = [(6.1, 53.55), (4.8, 53.3), (4.2, 52.4), (3.2, 51.6), (1.75, 51.0), (1.3, 50.4), (0.4, 49.95),
        (-1.0, 49.75), (-1.5, 49.85), (-2.0, 49.75), (-1.85, 49.0), (-1.75, 48.75)]  # sea
BRET = [(-1.95, 48.68), (-1.95, 48.2), (-2.1, 47.7), (-2.45, 47.5)]    # Franks | Bretons
ATL = [(-2.7, 47.2), (-2.4, 46.6), (-1.7, 45.6), (-1.6, 44.5), (-1.85, 43.6)]  # sea
# Charlemagne's share | Carloman's share, 768-771 (from the Pyrenees to the Lech)
DIV = [(0.75, 42.75), (1.2, 43.6), (1.6, 44.5), (1.8, 45.5), (1.5, 46.5), (2.0, 47.5), (2.0, 48.3),
       (2.6, 49.1), (3.0, 49.45), (3.6, 49.6), (4.5, 49.6), (5.5, 49.55), (6.4, 49.2), (7.95, 48.98),
       (8.8, 49.05), (9.9, 48.95), (10.85, 48.7)]

BAV_S = [(10.4, 46.65), (11.2, 46.3), (11.9, 46.5), (12.4, 46.65), (13.0, 46.58), (13.7, 46.5)]  # Bavaria | Friuli
BAV_E = [(13.7, 46.5), (14.6, 46.45), (15.5, 46.7), (15.8, 47.1), (15.0, 47.6), (14.5, 48.2), (14.5, 48.6)]
BOH = [(14.5, 48.6), (13.8, 48.8), (13.0, 49.2), (12.3, 49.7)]          # Bavaria | Bohemia
FRIULI_E = [(13.7, 46.5), (13.75, 46.0), (13.75, 45.65)]
ADR_N = [(13.45, 45.7), (12.9, 45.4), (12.75, 45.0)]                    # sea
PAPAL_W = [(12.1, 44.9), (11.6, 44.85), (11.2, 44.5), (11.4, 44.2), (12.0, 43.9), (12.3, 43.5),
           (12.1, 43.1), (12.2, 42.7), (11.9, 42.5), (11.6, 42.35)]     # Lombard Tuscia | papal lands
TYR_N = [(11.4, 42.25), (10.6, 42.6), (9.9, 43.6), (8.6, 44.1), (7.9, 43.75), (7.62, 43.7)]  # sea
TYR_R = [(11.4, 42.25), (11.9, 41.75), (12.6, 41.3), (13.0, 41.15)]     # sea
ROME_E = [(13.25, 41.29), (13.35, 41.5), (13.4, 41.8), (13.2, 42.1), (12.9, 42.3), (12.6, 42.55),
          (12.5, 42.9), (12.6, 43.2), (12.9, 43.35), (13.2, 43.45), (13.55, 43.62)]  # papal | Spoleto, Benevento
ADR_P = [(13.6, 43.8), (12.8, 44.2), (12.5, 44.7)]                       # sea
SPO_B = [(13.4, 41.8), (13.8, 41.9), (14.0, 42.1), (14.4, 42.25)]       # Spoleto | Benevento
ADR_S = [(14.6, 42.4), (14.0, 43.2), (13.7, 43.75)]                     # sea
ADR_B = [(14.9, 42.15), (16.0, 41.75), (17.0, 41.2), (18.1, 40.7)]      # sea
HEEL = [(18.0, 40.55), (17.85, 40.15)]                                  # Benevento | Byzantine Otranto
ION = [(17.5, 40.05), (16.9, 39.95)]                                    # sea
CAL = [(16.85, 39.4), (16.2, 39.15), (16.05, 39.1)]                     # Benevento | Byzantine Calabria
TYR_S = [(15.8, 39.5), (15.4, 40.0), (14.7, 40.2), (14.0, 40.6), (13.7, 40.9), (13.3, 41.15)]  # sea

FSX = [(6.45, 52.85), (7.2, 53.0), (7.9, 53.05), (8.55, 53.35)]         # Frisians | Saxons
FRIS_SEA = [(8.5, 53.75), (7.0, 53.85), (6.2, 53.6)]                    # sea
SAX_COAST = [(8.6, 53.85), (8.9, 54.0), (8.65, 54.2), (8.85, 54.28)]    # sea
EIDER = [(9.2, 54.3), (9.6, 54.33), (9.95, 54.38), (10.25, 54.45)]      # Saxons | Danes
LIMES = [(10.25, 54.45), (10.2, 54.15), (10.3, 53.85), (10.55, 53.4)]   # Limes Saxoniae
ELBE = [(10.55, 53.4), (11.0, 53.2), (11.4, 53.1), (11.9, 52.85), (11.75, 52.4), (11.65, 52.13), (11.85, 51.9)]

SPM = [(3.17, 42.43), (3.4, 42.2), (3.3, 41.8), (2.4, 41.3), (2.1, 41.3), (1.9, 41.5), (1.6, 41.8),
       (1.2, 42.0), (0.7, 42.1), (0.3, 42.3), (-0.5, 42.5), (-0.7, 42.85)]

DANUBE = [(14.5, 48.6), (15.5, 48.45), (16.4, 48.3), (17.1, 48.1), (18.0, 47.75), (18.9, 47.8),
          (18.9, 47.0), (18.9, 46.0), (18.9, 45.55)]
DRAVA = [(18.9, 45.55), (18.0, 45.8), (17.0, 46.2), (16.3, 46.4), (15.5, 46.7)]
ISTR = [(13.75, 45.65), (14.1, 45.5), (14.45, 45.33)]
ISTR_SEA = [(14.25, 45.15), (14.0, 44.7), (13.4, 44.9), (13.4, 45.5), (13.45, 45.7)]
CRO_SE = [(19.1, 45.0), (18.3, 44.6), (17.5, 44.3), (17.0, 43.9), (16.7, 43.45)]
CRO_SEA = [(16.3, 43.4), (15.8, 43.6), (15.1, 44.1), (14.6, 44.6), (14.6, 45.1)]
SLAV_E = [(15.4, 48.95), (15.9, 49.6), (16.4, 50.2), (16.9, 50.4), (15.6, 51.2), (14.8, 51.8),
          (14.6, 52.6), (14.3, 53.3), (14.2, 53.9)]
BALTIC = [(13.6, 54.75), (12.0, 54.35), (11.3, 54.6)]
BRIT_SEA = [(-3.0, 47.2), (-4.5, 47.6), (-5.3, 48.4), (-4.5, 48.95), (-3.0, 49.0), (-2.1, 48.75)]

def ring(*parts):
    pts = []
    for part in parts:
        for p in part:
            if not pts or pts[-1] != p:
                pts.append(p)
    if pts[0] == pts[-1]:
        pts.pop()
    return Polygon(pts)

i = PYR.index((0.75, 42.75))
REGIONS = {
    "charles": [ring(PYR[: i + 1], DIV, BAV_N, FR_E, SAX_S, FRIS_W, NSEA, BRET, ATL)],
    "carloman": [ring(PYR[i:], MED_W, ALPS, LECH, rev(DIV))],
    "bavaria": [ring(BAV_S, BAV_E, BOH, rev(BAV_N), rev(LECH))],
    "lombard": [ring(ALPS, BAV_S, FRIULI_E, ADR_N, PAPAL_W, TYR_N),
                ring(rev(ROME_E[2:]), SPO_B, ADR_S)],
    "papal": [ring([ADR_N[-1]], PAPAL_W, TYR_R, ROME_E, ADR_P)],
    "benevento": [ring(SPO_B, ADR_B, HEEL, ION, CAL, TYR_S, ROME_E[:2])],
    "frisia": [ring(rev(FRIS_W), FSX, FRIS_SEA)],
    "saxony": [ring(SAX_S, FSX, SAX_COAST, EIDER, LIMES, ELBE)],
    "spanish_march": [ring(SPM, PYR[2:])],
    "istria": [ring(ISTR, ISTR_SEA)],
    "pannonia": [ring(DANUBE, DRAVA, [(15.8, 47.1), (15.0, 47.6), (14.5, 48.2)])],
    "croats": [ring(BAV_E[:3], rev(DRAVA), CRO_SE, CRO_SEA, rev(ISTR), rev(FRIULI_E))],
    "slavs": [ring(LIMES, ELBE, rev(FR_E), rev(BOH), SLAV_E, BALTIC)],
    "brittany": [ring(BRET, BRIT_SEA)],
}

out_regions, ok = [], True
for rid, ps in REGIONS.items():
    for p in ps:
        if not p.is_valid:
            ok = False
            print("INVALID", rid, file=sys.stderr)
    geom = unary_union([p.buffer(0) for p in ps]).intersection(land)
    out_regions.append({"id": rid, "rings": rings(geom, 0.0015)})

# overlap check between regions (on land)
geoms = {r: unary_union([p.buffer(0) for p in ps]).intersection(land) for r, ps in REGIONS.items()}
keys = list(geoms)
for a in range(len(keys)):
    for b in range(a + 1, len(keys)):
        ov = geoms[keys[a]].intersection(geoms[keys[b]]).area
        if ov > 0.002:
            print(f"OVERLAP {keys[a]} / {keys[b]}: {ov:.4f} sq deg", file=sys.stderr)
for k, g in geoms.items():
    parts = sorted(polys(g), key=lambda p: -p.area)
    print(f"{k:14s} area {g.area:7.3f}  parts {len(parts)}  small parts: "
          + ", ".join(f"{p.representative_point().x:.1f},{p.representative_point().y:.1f}({p.area:.3f})" for p in parts[1:6]))

# ---------------------------------------------------------------- Treaty of Verdun, 843
# West | Middle: Scheldt, then west of the Meuse, the Saone and the Rhone.
VD_WM = [(3.4, 51.6), (3.6, 51.38), (4.3, 51.2), (3.72, 51.05), (3.39, 50.6), (3.25, 50.05), (4.0, 49.75),
         (4.75, 49.5), (4.9, 49.0), (5.0, 48.5), (5.2, 48.0), (5.3, 47.6), (5.1, 47.0), (4.85, 46.5),
         (4.6, 46.0), (4.6, 45.5), (4.75, 45.0), (4.7, 44.5), (4.65, 44.0), (4.6, 43.6), (4.4, 43.2)]
# Middle | East: Frisia to the Weser, the Saxon border, the Rhine (Mainz, Worms and Speyer to the east),
# the Aar and the Alps, then Friuli and Istria to Italy.
VD_ME = ([(8.55, 53.7)] + rev(FSX) + rev(SAX_S)[SAX_S[::-1].index((6.45, 52.85)) + 1: SAX_S[::-1].index((6.6, 51.7)) + 1]
         + [(6.8, 51.2), (6.95, 50.9), (7.25, 50.6), (7.6, 50.35), (7.85, 49.95), (7.8, 49.5), (8.1, 49.0),
            (7.8, 48.6), (7.6, 47.9), (7.6, 47.56), (8.2, 47.45), (8.4, 47.0), (8.5, 46.5), (9.3, 46.5), (10.4, 46.65)]
         + BAV_S[1:] + FRIULI_E[1:] + ISTR[1:] + [(14.4, 45.0)])
VERDUN = {
    "west": ring(VD_WM, [(4.4, 38.0), (-12.0, 38.0), (-12.0, 58.0), (3.4, 58.0)]),
    "middle": ring(VD_WM, [(4.4, 38.0), (20.0, 38.0)], rev(VD_ME), [(8.55, 58.0), (3.4, 58.0)]),
    "east": ring(VD_ME, [(26.0, 44.0), (26.0, 58.0), (8.55, 58.0)]),
}
EMPIRE = unary_union([geoms[k] for k in ("charles", "carloman", "bavaria", "lombard", "papal", "saxony",
                                          "frisia", "spanish_march", "istria", "pannonia")])
verdun_out = []
for vid, poly in VERDUN.items():
    if not poly.is_valid:
        ok = False
        print("INVALID verdun", vid, file=sys.stderr)
    g = poly.buffer(0).intersection(EMPIRE)
    print(f"verdun {vid:7s} area {g.area:7.3f}")
    verdun_out.append({"id": vid, "rings": rings(g, 0.0015)})

doc = {"land": rings(land, 0.003), "lakes": rings(lakes, 0.003), "rivers": rivers, "regions": out_regions, "verdun": verdun_out}
json.dump(doc, open(OUT, "w"), separators=(",", ":"))
print("wrote", OUT, "ok" if ok else "WITH INVALID POLYGONS")
