"""year.png: 2026 as a circle, coloured by who sees each date's last sunset (output of crown.py)."""
import math, os, subprocess
from datetime import date
A = [("2026-01-01", "2026-02-21", "Niue"), ("2026-02-22", "2026-02-26", "Poloa"), ("2026-02-27", "2026-03-20", "Midway"), ("2026-03-21", "2026-09-20", "Western Alaska"),
     ("2026-09-21", "2026-10-13", "Midway"), ("2026-10-14", "2026-10-17", "Poloa"), ("2026-10-18", "2026-12-31", "Niue")]
COL = {"Niue": "#ffc56b", "Poloa": "#ff5d73", "Midway": "#b58cff", "Western Alaska": "#5cc8e8"}
W = 1200; cx, cy, r1, r2 = 600, 665, 340, 440
D0 = date(2026, 1, 1)
an = lambda n: 2 * math.pi * n / 365 - math.pi / 2
pt = lambda r, a: f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}"
arcs = days = ""
for s, e, k in A:
    a, b = (date.fromisoformat(s) - D0).days, (date.fromisoformat(e) - D0).days + 1
    x, y = an(a), an(b); big = int(b - a > 182.5)
    arcs += f'<path d="M{pt(r2, x)} A{r2} {r2} 0 {big} 1 {pt(r2, y)} L{pt(r1, y)} A{r1} {r1} 0 {big} 0 {pt(r1, x)}Z" fill="{COL[k]}"/>'
for m in range(12):
    n = (date(2026, m + 1, 1) - D0).days; mid = an(n + 15)
    days += f'<path d="M{pt(r1, an(n))} L{pt(r2 + 12, an(n))}" stroke="#1a1233" stroke-width="3"/>'
    days += f'<text x="{cx + (r2 + 48) * math.cos(mid):.0f}" y="{cy + (r2 + 48) * math.sin(mid) + 10:.0f}" text-anchor="middle" class="m">{date(2026, m + 1, 1):%b}</text>'
tot = {k: sum((date.fromisoformat(e) - date.fromisoformat(s)).days + 1 for s, e, q in A if q == k) for k in COL}
assert sum(tot.values()) == 365
NAME = {"Niue": "Niue", "Poloa": "Poloa, American Samoa", "Midway": "Midway", "Western Alaska": "Western Alaska"}
leg = "".join(f'<rect x="395" y="{y - 22}" width="26" height="26" rx="5" fill="{COL[k]}"/><text x="436" y="{y}" class="g">{NAME[k]}</text><text x="436" y="{y + 32}" class="m">{tot[k]} days</text>'
              for k, y in zip(["Western Alaska", "Niue", "Midway", "Poloa"], (530, 620, 710, 800)))
html = f'''<!doctype html><meta charset="utf-8"><style>body{{margin:0}}text{{font-family:"DejaVu Sans",sans-serif;fill:#f4ead9}}
.h{{font-size:52px;font-weight:700}}.m{{font-size:26px;fill:#c9b4b4}}.g{{font-size:29px;font-weight:700}}</style>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="1300"><rect width="{W}" height="1300" fill="#1a1233"/>
<text x="600" y="90" text-anchor="middle" class="h">Who gets the last sunset of the day?</text>{arcs}{days}{leg}
<text x="600" y="1250" text-anchor="middle" class="m">Last on Earth to see the sun set on each date of 2026, where people live or work.</text></svg>'''
open("year.html", "w").write(html)
js = '''const {chromium}=require("playwright-core");(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1300}});await p.goto("file://"+process.argv[1]);await p.screenshot({path:process.argv[2]});await b.close()})()'''
subprocess.run(["bash", "-c", '. /var/tmp/pw2/env.sh; node -e "$0" "$1" "$2"', js, os.path.abspath("year.html"), os.path.abspath("year.png")], check=True)
