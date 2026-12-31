#!/usr/bin/env python3
"""When is Sirius at its highest on New Year's night, on the clock, place by place?

No dependencies. Star places are J2000 catalogue values, precessed to the date
(Meeus ch. 21, low precision) with proper motion for Sirius. Sidereal time as in sunset.py.
"""
import math, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from sunset import zones
UTC = timezone.utc; R = math.radians; D = math.degrees
# name: RA hours, dec deg (J2000), magnitude
STARS = {
 'Sirius': (6+45/60+8.92/3600, -(16+42/60+58/3600), -1.46), 'Betelgeuse': (5+55/60+10.3/3600, 7+24/60+25/3600, .5),
 'Rigel': (5+14/60+32.3/3600, -(8+12/60+6/3600), .13), 'Bellatrix': (5+25/60+7.9/3600, 6+20/60+59/3600, 1.64),
 'Alnilam': (5+36/60+12.8/3600, -(1+12/60+7/3600), 1.69), 'Alnitak': (5+40/60+45.5/3600, -(1+56/60+34/3600), 1.77),
 'Mintaka': (5+32/60+.4/3600, -(17/60+57/3600), 2.23), 'Saiph': (5+47/60+45.4/3600, -(9+40/60+11/3600), 2.09),
 'Aldebaran': (4+35/60+55.2/3600, 16+30/60+33/3600, .86), 'Procyon': (7+39/60+18.1/3600, 5+13/60+30/3600, .34),
 'Pollux': (7+45/60+18.9/3600, 28+1/60+34/3600, 1.14), 'Castor': (7+34/60+36/3600, 31+53/60+18/3600, 1.58),
 # A planet: this place is for New Year's night 2026/27 only (JPL Horizons; it moves 0.03 degrees in 13 hours).
 'Jupiter': (148.6306/15, 13.7048, -2.41),
 'Capella': (5+16/60+41.4/3600, 45+59/60+53/3600, .08), 'Adhara': (6+58/60+37.5/3600, -(28+58/60+20/3600), 1.5),
}
MARKS = {'Times Square': (40.7580, -73.9855, 'America/New_York'), 'Taipei 101': (25.0340, 121.5645, 'Asia/Taipei'),
 'Tahrir Square, Cairo': (30.0444, 31.2357, 'Africa/Cairo'), 'The Bund, Shanghai': (31.2400, 121.4900, 'Asia/Shanghai'),
 'Plaza de Bolivar, Bogota': (4.5981, -74.0758, 'America/Bogota'), 'Stephansplatz, Vienna': (48.2085, 16.3731, 'Europe/Vienna')}
def place(name, jd):
    ra, dec, _ = STARS[name]; ra *= 15; T = (jd - 2451545) / 36525
    if name == 'Sirius': ra += -.546/3600/math.cos(R(dec)) * T*100; dec += -1.223/3600 * T*100
    m, n = 1.2812323*T, .5567530*T   # degrees
    return (ra + m + n*math.sin(R(ra))*math.tan(R(dec))) % 360, dec + n*math.cos(R(ra))
def jd(t): return t.timestamp()/86400 + 2440587.5
def gha(name, t):
    ra, dec = place(name, jd(t))
    return (280.46061837 + 360.98564736629*(jd(t)-2451545) - ra) % 360, dec
def altaz(name, t, lat, lon):
    g, dec = gha(name, t); h = R(g + lon); la, d = R(lat), R(dec)
    a = math.asin(math.sin(la)*math.sin(d) + math.cos(la)*math.cos(d)*math.cos(h))
    z = math.atan2(-math.sin(h)*math.cos(d), math.sin(d)*math.cos(la) - math.cos(d)*math.sin(la)*math.cos(h))
    return D(a), D(z) % 360
def peak(lon, tz, name='Sirius', year=2026):
    """Minutes after local midnight ending `year` at which the star is due south or north, -720..720."""
    mid = datetime(year+1, 1, 1, tzinfo=tz).astimezone(UTC)
    g, dec = gha(name, mid); h = (g + lon + 180) % 360 - 180
    return -h / 360.98564736629 * 1440, mid
if __name__ == '__main__':
    rows = sorted((peak(lo, tz)[0], n, la) for n, la, lo, tz in zones())
    c = lambda m: '%s%d:%02d' % ('-' if m < 0 else '+', abs(round(m))//60, abs(round(m)) % 60)
    print(len(rows), 'places, Vostok and other bases included')
    for k in (1, 5, 15, 30, 60): print('  within', k, 'min of midnight:', sum(abs(m) <= k for m, *_ in rows))
    for m, n, la in rows: print(c(m), n)
    print('\nLandmarks, in seconds after midnight')
    for n, (la, lo, z) in MARKS.items(): print(f'{peak(lo, ZoneInfo(z))[0]*60:+5.0f}', n)
    print('Times Square, New Year by New Year:', {y+1: round(peak(MARKS["Times Square"][1], ZoneInfo("America/New_York"), year=y)[0]*60) for y in range(2019, 2035)})
