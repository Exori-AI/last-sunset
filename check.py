"""Compare sunset.py with the US Naval Observatory for 40 random places and dates of 2026 (latitudes up to 60). Needs the internet."""
import json, random, urllib.request
from datetime import datetime, timedelta
from sunset import alt, FIX, UTC

random.seed(2026)
worst, n, rows = 0, 0, []
while n < 40:
    lat, lon = round(random.uniform(-60, 60), 2), round(random.uniform(-180, 180), 2)
    d = datetime(2026, 1, 1) + timedelta(days=random.randrange(365))
    tz = round(lon / 15)
    u = f"https://aa.usno.navy.mil/api/rstt/oneday?date={d:%Y-%m-%d}&coords={lat},{lon}&tz={tz}"
    data = json.load(urllib.request.urlopen(u, timeout=30))["properties"]["data"]
    theirs = next(x["time"] for x in data["sundata"] if x["phen"] == "Set")
    lo = d.replace(hour=12, tzinfo=FIX(tz)).astimezone(UTC); hi = lo + timedelta(hours=11)
    while hi - lo > timedelta(seconds=1):
        m = lo + (hi - lo) / 2
        lo, hi = (m, hi) if alt(m, lat, lon) > -0.833 else (lo, m)
    mine = hi.astimezone(FIX(tz)); h, mi = map(int, theirs.split(":"))
    diff = (mine - d.replace(hour=h, minute=mi, tzinfo=FIX(tz))).total_seconds()
    worst = max(worst, abs(diff)); n += 1; rows.append(diff)
    print(f"{d:%m-%d} {lat:7.2f} {lon:8.2f}  theirs {theirs}  mine {mine:%H:%M:%S}  {diff:+.0f} s")
print(f"{n} compared, worst difference {worst:.0f} s (their times are whole minutes, so up to 30 s is rounding)")
