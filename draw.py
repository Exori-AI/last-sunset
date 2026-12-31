"""map.png: two last sunsets, one date line. Outlines and line: Natural Earth 1:10m (public domain)."""
import json, math, subprocess, os
W, H = 1200, 1500; X0, Y0 = -175.6, -12.55; K = 1200 / 7.9; C = math.cos(math.radians(16.5))
KY = K / C
px = lambda x: (x - X0) * K
py = lambda y: 300 + (Y0 - y) * KY
isl = json.load(open("islands.json"))
line = [f["geometry"] for f in json.load(open("lines.json"))["features"] if "Date" in f["properties"]["name"]]
pts = max((c for g in line for c in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]])), key=len)
pts = [(x, y) for x, y, *_ in pts if -23 < y < -9.0 and x < -170]
dl = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in pts)
poly = "".join(f'<path d="M{" L".join(f"{px(x):.1f},{py(y):.1f}" for x, y in p)}Z" fill="#0d1420" stroke="#ffd9a0" stroke-width="2.5"/>' for ps in isl.values() for p in ps)
fx, fy = px(-172.79), py(-13.50); nx, ny = px(-169.917), py(-19.055)
def card(x, y, place, day, utc, col):
    return f'''<g transform="translate({x},{y})"><text class="p">{place}</text>
<text y="78" class="t" fill="{col}">7:01 pm</text><text y="126" class="d">Thursday 31 December</text><text y="172" class="u">{utc}</text></g>'''
def sunset(x, y, r=26):
    return f'<circle cx="{x}" cy="{y}" r="{r*3.2}" fill="url(#g)"/><circle cx="{x}" cy="{y}" r="9" fill="#fff3d6"/>'
svg = f'''<!doctype html><meta charset="utf-8"><style>body{{margin:0}}text{{font-family:"DejaVu Sans",sans-serif;fill:#f4ead9}}
.h{{font-size:62px;font-weight:700}}.s{{font-size:33px;fill:#d9c7b8}}.p{{font-size:36px;font-weight:700}}.t{{font-size:74px;font-weight:700;fill:#ffc56b}}.d{{font-size:33px}}.u{{font-size:29px;fill:#c9b4b4}}
.m{{font-size:27px;fill:#c9b4b4}}.l{{font-size:28px;fill:#ff9d7a}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1233"/><stop offset=".55" stop-color="#46234f"/><stop offset="1" stop-color="#7a3b4a"/></linearGradient>
<radialGradient id="g"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".95"/><stop offset="1" stop-color="#ff8a4a" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="url(#b)"/>
<polyline points="{dl}" fill="none" stroke="#ff9d7a" stroke-width="5" stroke-dasharray="16 12"/>
{poly}{sunset(fx, fy)}{sunset(nx, ny)}
<rect width="{W}" height="235" fill="#1a1233"/>
<text x="60" y="105" class="h">Two last sunsets of 2026</text><text x="60" y="165" class="s">Same date, same minute on the clock, 24 hours apart</text>
{card(50, 585, "Falealupo, Samoa", "", "31 Dec, 06:01 UTC", "")}
{card(640, ny-255, "Alofi, Niue", "", "1 Jan, 06:01 UTC", "")}
<text x="{px(-172.35)}" y="{py(-16.1)}" class="l">International Date Line</text>
<text x="{px(-170.95)+40}" y="{py(-14.3)-52}" class="m">American Samoa</text><text x="70" y="{py(-18.75)}" class="m">Tonga</text>
<rect y="{H-80}" width="{W}" height="80" fill="#1a1233"/><text x="60" y="{H-30}" class="m">Times agree with the US Naval Observatory. Map: Natural Earth.</text></svg>'''
open("map.html", "w").write(svg)
js = '''const {chromium}=require("playwright-core");(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});await p.goto("file://"+process.argv[1]);await p.screenshot({path:process.argv[2]});await b.close()})()''' % (W, H)
subprocess.run(["bash", "-c", '. /var/tmp/pw2/env.sh; node -e "$0" "$1" "$2"', js, os.path.abspath("map.html"), os.path.abspath("map.png")], check=True)
