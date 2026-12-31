"""For each date in 2026: which populated place sees the last sunset of that date (its own calendar, latest in UTC)?"""
from datetime import datetime, timedelta, date
from itertools import groupby
from sunset import *
places = [(n, a, o, z) for n, a, o, z in zones() if not n.startswith("Antarctica")]
places += [e for e in EXTRA if "empty" not in e[0]]
A = ZoneInfo("America/Adak"); N = ZoneInfo("America/Nome"); H = ZoneInfo("Pacific/Honolulu")
places += [("Atka", 52.196, -174.2, A), ("Gambell, St Lawrence I.", 63.78, -171.74, N), ("Savoonga", 63.69, -170.48, N), ("Diomede", 65.76, -168.95, N),
           ("Wales, Alaska", 65.61, -168.09, N), ("Shishmaref", 66.26, -166.07, N), ("St Paul", 57.12, -170.28, N), ("Nikolski", 52.94, -168.87, N), ("Mekoryuk", 60.39, -166.19, N), ("Point Hope", 68.35, -166.80, N), ("Hooper Bay", 61.53, -166.10, N),
           ("Niihau", 21.9, -160.15, H), ("Manihiki", -10.4, -161.0, FIX(-10))]
def last(d, lat, lon, tz):
    end = (datetime(d.year, d.month, d.day, tzinfo=tz) + timedelta(days=1)).astimezone(UTC)
    t = end
    for _ in range(144):
        a = t - timedelta(minutes=10)
        if alt(a, lat, lon) > -0.833 >= alt(t, lat, lon):
            while t - a > timedelta(seconds=1):
                m = a + (t - a) / 2
                if alt(m, lat, lon) > -0.833: a = m
                else: t = m
            return t
        t = a
out, d = [], date(2026, 1, 1)
skip = sys.argv[1:]  # e.g. Midway: leave out places whose name contains this
def group(name, tz):
    if "Niue" in name: return "Niue"
    k = getattr(tz, "key", "")
    return "Western Alaska" if k in ("America/Adak", "America/Nome") or k.startswith("America/") else name
west = [p for p in places if datetime(2026, 1, 1, tzinfo=p[3]).utcoffset() <= timedelta(hours=-8) and not any(x in p[0] for x in skip)]
while d.year == 2026:
    t, i = max((t, i) for i, p in enumerate(west) if (t := last(d, *p[1:])))
    out.append((d, group(west[i][0], west[i][3]), t, west[i][0])); d += timedelta(days=1)
for k, g in groupby(out, key=lambda r: r[1]):
    g = list(g); m = max(r[2].strftime("%H:%M") for r in g)
    print(f"{g[0][0]:%d %b} to {g[-1][0]:%d %b}  {len(g):3} days  {k:22} latest {m} UTC  ({', '.join(sorted({r[3] for r in g}))})")
