"""For each date in 2027: which populated place sees the first sunrise of that date (its own calendar, earliest in UTC)?"""
import sys
from datetime import datetime, timedelta, date
from itertools import groupby
from zoneinfo import ZoneInfo
from sunset import alt, zones, EXTRA, UTC
from sunrise import EAST
places = [p for p in zones() if not p[0].startswith("Antarctica")]
places += [p for p in EXTRA + EAST if "empty" not in p[0] and "tip" not in p[0]]
K = ZoneInfo("Asia/Anadyr")
places += [("Uelen", 66.16, -169.81, K), ("Lavrentiya", 65.58, -171.0, K), ("Lorino", 65.50, -171.72, K), ("Provideniya", 64.42, -173.23, K), ("Novoye Chaplino", 64.50, -172.86, K),
           ("Sireniki", 64.42, -173.95, K), ("Neshkan", 67.04, -172.96, K), ("Enurmino", 66.95, -171.86, K), ("Egvekinot", 66.32, -179.12, K), ("Beringovsky", 63.06, 179.36, K)]
def first(d, lat, lon, tz):
    t = datetime(d.year, d.month, d.day, tzinfo=tz).astimezone(UTC)
    for _ in range(144):
        b = t + timedelta(minutes=10)
        if alt(t, lat, lon) <= -0.833 < alt(b, lat, lon):
            while b - t > timedelta(seconds=1):
                m = t + (b - t) / 2
                if alt(m, lat, lon) > -0.833: b = m
                else: t = m
            return b
        t = b
def group(name, tz): return "Eastern Chukotka" if tz.__str__() == "Asia/Anadyr" else name
skip = sys.argv[1:]  # e.g. Kiritimati: leave out places whose name contains this
east = [p for p in places if datetime(2027, 1, 1, tzinfo=p[3]).utcoffset() >= timedelta(hours=10) and not any(x in p[0] for x in skip)]
out, d = [], date(2027, 1, 1)
while d.year == 2027:
    t, i = min((t, i) for i, p in enumerate(east) if (t := first(d, *p[1:])))
    out.append((d, group(east[i][0], east[i][3]), t, east[i][0])); d += timedelta(days=1)
for k, g in groupby(out, key=lambda r: r[1]):
    g = list(g)
    print(f"{g[0][0]:%d %b} to {g[-1][0]:%d %b}  {len(g):3} days  {k:26} earliest {min(r[2].strftime('%H:%M') for r in g)} UTC  ({', '.join(sorted({r[3] for r in g}))})")
