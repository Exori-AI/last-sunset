"""docs/index.html and docs/midnight/index.html from page.src.html, midnight.src.html, star.js, sun.js, the time zone list and Natural Earth's land outlines (land.json)."""
import json, os
from datetime import datetime
from sunset import zones, EXTRA, UTC
from sunrise import EAST

iso = dict(l.rstrip("\n").split("\t")[:2] for l in open("/usr/share/zoneinfo/iso3166.tab") if l[0] != "#")
cc = {l.split("\t")[2].strip(): l[:2] for l in open("/usr/share/zoneinfo/zone.tab") if l[0] != "#"}
off = lambda tz: int(datetime(2026, 12, 31, 12, tzinfo=tz).utcoffset().total_seconds() / 60)
P = []
for n, la, lo, tz in zones():
    if n == "Pacific/Niue": P.append(["Alofi, Niue", n, -19.055, -169.917, off(tz)]); continue
    parts = n.replace("_", " ").split("/")
    P.append([", ".join(dict.fromkeys(parts[:0:-1] + [iso[cc[n]]])), n, round(la, 3), round(lo, 3), off(tz)])
P += [[n, "", la, lo, off(tz)] for n, la, lo, tz in EXTRA + EAST[:1] if "empty" not in n and "Niue" not in n]
assert len({p[0] for p in P}) == len(P), "two places with one name"
known = {p[1] for p in P}
links = [l.split()[1:3] for l in open("/usr/share/zoneinfo/tzdata.zi") if l.startswith("L ")]
alias = {new: old for old, new in links if old in known and new not in known}

d = ""
for f in json.load(open("land.json"))["features"]:
    g = f["geometry"]
    for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
        for ring in poly:
            if max(p[1] for p in ring) < -60: continue
            d += "M" + "L".join(f"{(x + 180) * 2:.1f} {(84 - y) * 300 / 144:.1f}" for x, y in ring) + "Z"
s = open("page.src.html").read()
for k, v in {"/*SUN*/": open("sun.js").read(), "/*PLACES*/": json.dumps(P, ensure_ascii=False), "/*ALIAS*/": json.dumps(alias), "/*LAND*/": d}.items():
    assert s.count(k) == 1, k
    s = s.replace(k, v)
open("docs/index.html", "w").write(s)
print(len(P), "places,", len(alias), "other names,", len(s), "bytes")

from star import STARS, MARKS, peak, ZoneInfo
J = {n: [round(r * 15, 5), round(d, 5), m] for n, (r, d, m) in STARS.items()}
marks = sorted(([n, round(peak(lo, ZoneInfo(z))[0] * 60)] for n, (la, lo, z) in MARKS.items()), key=lambda q: abs(q[1]))
s = open("midnight.src.html").read()
for k, v in {"/*SUN*/": open("sun.js").read(), "/*STAR*/": open("star.js").read().replace("/*STARS*/", json.dumps(J)), "/*PLACES*/": json.dumps(P, ensure_ascii=False), "/*ALIAS*/": json.dumps(alias), "/*MARKS*/": json.dumps(marks)}.items():
    assert s.count(k) == 1, k
    s = s.replace(k, v)
os.makedirs("docs/midnight", exist_ok=True)
open("docs/midnight/index.html", "w").write(s)
print("midnight page:", len(s), "bytes")
