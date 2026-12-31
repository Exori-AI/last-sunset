#!/usr/bin/env python3
"""When does the sun set for the last time in 2026, place by place?

No dependencies. Sun position from the low-precision formulas in Meeus,
Astronomical Algorithms, ch. 25; sunset = upper edge on a sea horizon (-0.833 deg).
"""
import math, re, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

UTC = timezone.utc
R = math.radians

def sun(t):
    """Declination (deg) and Greenwich hour angle (deg) of the sun at UTC time t."""
    jd = t.timestamp() / 86400 + 2440587.5
    T = (jd + 71 / 86400 - 2451545) / 36525
    L0 = 280.46646 + 36000.76983 * T
    M = 357.52911 + 35999.05029 * T
    C = (1.914602 - 0.004817 * T) * math.sin(R(M)) + 0.019993 * math.sin(R(2 * M)) + 0.000289 * math.sin(R(3 * M))
    om = 125.04 - 1934.136 * T
    lam = L0 + C - 0.00569 - 0.00478 * math.sin(R(om))
    eps = 23.4392911 - 0.0130042 * T + 0.00256 * math.cos(R(om))
    ra = math.degrees(math.atan2(math.cos(R(eps)) * math.sin(R(lam)), math.cos(R(lam))))
    dec = math.degrees(math.asin(math.sin(R(eps)) * math.sin(R(lam))))
    gmst = 280.46061837 + 360.98564736629 * (jd - 2451545)
    return dec, (gmst - ra) % 360

def alt(t, lat, lon):
    dec, gha = sun(t)
    h = R(gha + lon)
    return math.degrees(math.asin(math.sin(R(lat)) * math.sin(R(dec)) + math.cos(R(lat)) * math.cos(R(dec)) * math.cos(h)))

def last_sunset(lat, lon, tz, year=2026, h0=-0.833):
    """Last downward crossing of h0 before local midnight ending `year` (UTC time), or None in the last 24 h."""
    end = datetime(year + 1, 1, 1, tzinfo=tz).astimezone(UTC)
    step = timedelta(minutes=5)
    t = end
    for _ in range(288):
        a = t - step
        if alt(a, lat, lon) > h0 >= alt(t, lat, lon):
            lo, hi = a, t
            while hi - lo > timedelta(seconds=1):
                mid = lo + (hi - lo) / 2
                if alt(mid, lat, lon) > h0: lo = mid
                else: hi = mid
            return hi
        t = a
    return None

def zones(path="/usr/share/zoneinfo/zone.tab"):
    for line in open(path):
        if line.startswith("#"): continue
        cc, co, name = line.split("\t")[:3]
        m = re.match(r"([+-]\d+)([+-]\d+)$", co)
        def d(s, deg):
            n = s[1:]
            v = int(n[:deg]) + int(n[deg:deg + 2]) / 60 + (int(n[deg + 2:]) / 3600 if len(n) > deg + 2 else 0)
            return -v if s[0] == "-" else v
        yield name.strip(), d(m[1], 2), d(m[2], 3), ZoneInfo(name.strip())

FIX = lambda h: timezone(timedelta(hours=h))
EXTRA = [  # west and south edges the zone file has no line for
    ("Alofi, Niue", -19.055, -169.917, FIX(-11)),
    ("Poloa, American Samoa", -14.318, -170.835, FIX(-11)),
    ("Swains Island (empty)", -11.056, -171.08, FIX(-11)),
    ("Howland (empty)", 0.807, -176.617, FIX(-12)),
    ("Baker (empty)", 0.194, -176.477, FIX(-12)),
    ("Palmerston, Cook Is.", -18.05, -163.15, FIX(-10)),
    ("Kure (empty)", 28.39, -178.29, FIX(-10)),
    ("Falealupo, Samoa", -13.50, -172.79, FIX(13)),
]

if __name__ == "__main__":
    rows = []
    for n, la, lo, tz in list(zones()) + EXTRA:
        s = last_sunset(la, lo, tz)
        if s: rows.append((s, n, (s + timedelta(seconds=30)).astimezone(tz)))  # rounded to the minute
        else: print("no sunset in the last 24 h:", n, file=sys.stderr)
    rows.sort()
    pick = rows[:5] + [None] + rows[-16:] if "--all" not in sys.argv else rows
    for r in pick:
        print("..." if r is None else f"{r[0]:%m-%d %H:%M:%S}Z  local {r[2]:%H:%M}  {r[1]}")
