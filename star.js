// The same sums as star.py. Times are milliseconds since 1970, UTC. Uses RAD from sun.js.
const STARS = /*STARS*/;
function star(name, ms) {
  const jd = ms / 864e5 + 2440587.5, T = (jd - 2451545) / 36525; let [ra, dec] = STARS[name];
  if (name === "Sirius") { ra -= 0.546 / 36 / Math.cos(dec * RAD) * T; dec -= 1.223 / 36 * T; }
  const m = 1.2812323 * T, n = 0.5567530 * T;
  const r = ra + m + n * Math.sin(ra * RAD) * Math.tan(dec * RAD), d = dec + n * Math.cos(ra * RAD);
  return { dec: d, gha: (((280.46061837 + 360.98564736629 * (jd - 2451545) - r) % 360) + 360) % 360 };
}
function altaz(name, ms, lat, lon) {
  const s = star(name, ms), h = (s.gha + lon) * RAD, la = lat * RAD, d = s.dec * RAD;
  return { alt: Math.asin(Math.sin(la) * Math.sin(d) + Math.cos(la) * Math.cos(d) * Math.cos(h)) / RAD,
    az: (Math.atan2(-Math.sin(h) * Math.cos(d), Math.sin(d) * Math.cos(la) - Math.cos(d) * Math.sin(la) * Math.cos(h)) / RAD + 360) % 360 };
}
// The moment Sirius is highest, within half a turn of `mid`.
function peak(lon, mid) { const h = (((star("Sirius", mid).gha + lon + 180) % 360) + 360) % 360 - 180; return mid - h / 360.98564736629 * 864e5; }
