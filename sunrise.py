#!/usr/bin/env python3
"""Who sees the first sunrise of 2027? The same sums as sunset.py, the other way up."""
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from sunset import alt, zones, EXTRA, FIX, UTC

def first_sunrise(lat, lon, tz, year=2027, h0=-0.833):
    """First upward crossing of h0 after local midnight starting `year` (UTC time), or None in the first 24 h."""
    t = datetime(year, 1, 1, tzinfo=tz).astimezone(UTC)
    step = timedelta(minutes=5)
    for _ in range(288):
        b = t + step
        if alt(t, lat, lon) <= h0 < alt(b, lat, lon):
            lo, hi = t, b
            while hi - lo > timedelta(seconds=1):
                mid = lo + (hi - lo) / 2
                if alt(mid, lat, lon) > h0: hi = mid
                else: lo = mid
            return hi
        t = b
    return None

NZ, CHATHAM = ZoneInfo("Pacific/Auckland"), ZoneInfo("Pacific/Chatham")
EAST = [  # east and south edges the zone file has no line for
    ("Pitt Island, New Zealand", -44.24, -176.24, CHATHAM),
    ("Kahuitara Point, Pitt Island (its eastern tip)", -44.27, -176.15, CHATHAM),
    ("Owenga, Chatham Island", -44.02, -176.37, CHATHAM),
    ("Caroline Island, Kiribati (empty)", -9.94, -150.21, FIX(14)),
    ("Flint Island, Kiribati (empty)", -11.43, -151.82, FIX(14)),
    ("Antipodes Islands (empty)", -49.68, 178.80, NZ),
    ("Bounty Islands (empty)", -47.75, 179.08, NZ),
    ("Campbell Island (empty)", -52.55, 169.20, NZ),
    ("East Cape, New Zealand", -37.69, 178.55, NZ),
    ("Gisborne, New Zealand", -38.66, 178.02, NZ),
    ("Lavena, Fiji", -16.87, -179.88, FIX(12)),
]

if __name__ == "__main__":
    rows = []
    for n, la, lo, tz in list(zones()) + EXTRA + EAST:
        s = first_sunrise(la, lo, tz)
        if s: rows.append((s, n, (s + timedelta(seconds=30)).astimezone(tz)))  # rounded to the minute
        else: print("no sunrise in the first 24 h:", n, file=sys.stderr)
    rows.sort()
    pick = rows[:18] + [None] + rows[-5:] if "--all" not in sys.argv else rows
    for r in pick:
        print("..." if r is None else f"{r[0]:%m-%d %H:%M:%S}Z  local {r[2]:%a %d %H:%M}  {r[1]}")
