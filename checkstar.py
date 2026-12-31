"""Against the US Naval Observatory: GHA and declination of the stars it lists, at three times."""
import json, urllib.request
from datetime import datetime
from star import *
worst = 0; seen = 0
for day, tm, la, lo in (('2027-01-01','00:00:00',30,0),('2027-01-01','05:00:00',30,-75),('2027-01-01','08:00:00',30,-120)):
    d = json.load(urllib.request.urlopen(f'https://aa.usno.navy.mil/api/celnav?date={day}&time={tm}&coords={la},{lo}', timeout=40))
    t = datetime.fromisoformat(f'{day}T{tm}+00:00')
    for r in d['properties']['data']:
        n = r['object'].capitalize()
        if n in STARS:
            g, dec = gha(n, t); a = r['almanac_data']
            e = max(abs((g-a['gha']+180) % 360-180), abs(dec-a['dec'])); worst = max(worst, e); seen += 1
            if n == 'Sirius' or e > .05: print(day, tm, n, round(g,3), round(a['gha'],3), round(dec,3), round(a['dec'],3))
            if n == 'Sirius': print('   alt', round(altaz(n,t,la,lo)[0],3), a['hc'], 'az', round(altaz(n,t,la,lo)[1],2), a['zn'])
    m = [r for r in d['properties']['data'] if r['object'] == 'Moon']; print('   Moon up:', [(r['almanac_data']['hc'], r['almanac_data']['zn']) for r in m])
print(seen, 'readings, worst difference', round(worst, 4), 'deg =', round(worst*4*60, 1), 's of time')
