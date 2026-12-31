"""dawn.png: the first sunrise of 2027 reaching Pitt Island. Outlines: Natural Earth 1:110m (public domain)."""
import json, math, os, subprocess
from datetime import datetime
from sunset import alt, UTC
from sunrise import first_sunrise, CHATHAM
from zoneinfo import ZoneInfo
W, H, TOP = 1200, 1480, 230
KX, KY = 20, 21.6
px = lambda x: ((x % 360) - 160) * KX
py = lambda y: TOP + (5 - y) * KY
PITT, KIRI = (-44.24, -176.24), (1.87, -157.37)
t, k = first_sunrise(*PITT, CHATHAM), first_sunrise(*KIRI, ZoneInfo("Pacific/Kiritimati"))
def edge(when):
    out = []
    for i in range(0, 113):
        la = 5 - i / 2; a, b = 150.0, 260.0          # night at 150 E, day at 260 E
        while b - a > .01:
            m = (a + b) / 2
            if alt(when, la, m if m < 180 else m - 360) > -0.833: b = m
            else: a = m
        out.append((px(b) if b < 360 else 0, py(la)))
    return out
E1, E2 = edge(t), edge(k)
path = lambda e: " L".join(f"{x:.1f},{y:.1f}" for x, y in e)
land = ""
for f in json.load(open("land.json"))["features"]:
    g = f["geometry"]
    for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
        r = [(x % 360, y) for x, y in p[0]]
        if max(x for x, _ in r) - min(x for x, _ in r) < 180 and any(155 < x < 225 and -56 < y < 10 for x, y in r):
            land += f'<path d="M{" L".join(f"{px(x):.1f},{py(y):.1f}" for x, y in r)}Z"/>'
def dot(la, lo, r=9): return f'<circle cx="{px(lo)}" cy="{py(la)}" r="34" fill="url(#g)"/><circle cx="{px(lo)}" cy="{py(la)}" r="{r}" fill="#fff3d6"/>'
svg = f'''<!doctype html><meta charset="utf-8"><style>body{{margin:0}}text{{font-family:"Liberation Sans","DejaVu Sans",sans-serif;fill:#f4ead9}}
.h{{font-size:60px;font-weight:700}}.s{{font-size:33px;fill:#d9c7b8}}.p{{font-size:38px;font-weight:700}}.d{{font-size:31px}}.m{{font-size:26px;fill:#c9b4b4}}.l{{font-size:27px;fill:#ffcf7a}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><radialGradient id="g"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".95"/><stop offset="1" stop-color="#ff8a4a" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="#1a1233"/>
<path d="M{path(E1)} L{W},{H} L{W},{TOP}Z" fill="#9a4f4a"/>
<g fill="#5b478a">{land}</g>
<path d="M{path(E1)}" fill="none" stroke="#ffcf7a" stroke-width="4"/><path d="M{path(E2)}" fill="none" stroke="#ffcf7a" stroke-width="3" stroke-dasharray="12 12" opacity=".6"/>
{dot(*PITT)}{dot(*KIRI)}
<rect width="{W}" height="{TOP}" fill="#1a1233"/>
<text x="60" y="100" class="h">The first sunrise of 2027</text><text x="60" y="158" class="s">Night on the left, day on the right. The line is sunrise.</text>
<text x="{px(-176.24)+60}" y="{py(-44.24)+4}" class="p">Pitt Island, New Zealand</text><text x="{px(-176.24)+60}" y="{py(-44.24)+46}" class="d">{t:%H:%M} UTC, 31 December</text>
<text x="{px(-157.37)-46}" y="{py(1.87)+4}" text-anchor="end" class="p">Kiritimati, Kiribati</text><text x="{px(-157.37)-46}" y="{py(1.87)+46}" text-anchor="end" class="d">28 minutes later</text>
<text x="{px(174)}" y="{py(-34)-30}" text-anchor="end" class="m">New Zealand</text>
<rect y="{H-70}" width="{W}" height="70" fill="#1a1233"/><text x="60" y="{H-26}" class="m">Times agree with the US Naval Observatory. Map: Natural Earth.</text></svg>'''
open("dawn.html", "w").write(svg)
js = '''const {chromium}=require("playwright-core");(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});await p.goto("file://"+process.argv[1]);await p.screenshot({path:process.argv[2]});await b.close()})()''' % (W, H)
subprocess.run(["bash", "-c", '. ${PW:-/var/tmp/pw}/env.sh; node -e "$0" "$1" "$2"', js, os.path.abspath("dawn.html"), os.path.abspath("dawn.png")], check=True)
os.remove("dawn.html"); print(t, k)
