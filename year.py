"""Niue or Poloa: whose sun goes down last, day by day through 2026? (both UTC-11)"""
from datetime import date, datetime, timedelta, timezone
from sunset import alt, FIX, UTC
def sunset(d, lat, lon, tz=FIX(-11)):
    lo = datetime(d.year, d.month, d.day, 12, tzinfo=tz).astimezone(UTC); hi = lo + timedelta(hours=9)
    while hi - lo > timedelta(seconds=1):
        mid = lo + (hi - lo) / 2
        if alt(mid, lat, lon) > -0.833: lo = mid
        else: hi = mid
    return hi
P = {"Niue": (-19.055, -169.917), "Poloa": (-14.318, -170.835)}
prev, n = None, {"Niue": 0, "Poloa": 0}
d = date(2026, 1, 1)
while d.year == 2026:
    s = {k: sunset(d, *v) for k, v in P.items()}
    w = max(s, key=s.get); n[w] += 1
    gap = (s["Niue"] - s["Poloa"]).total_seconds()
    if w != prev or d.day == 21: print(d, w, f"Niue minus Poloa {gap/60:+.1f} min")
    prev = w; d += timedelta(days=1)
print(n)
