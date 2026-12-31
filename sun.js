// The same short sun formulas as sunset.py (Meeus, ch. 25). Times are milliseconds since 1970, UTC.
const RAD = Math.PI / 180;
function sun(ms) {
  const jd = ms / 864e5 + 2440587.5, T = (jd + 71 / 86400 - 2451545) / 36525;
  const L0 = 280.46646 + 36000.76983 * T, M = (357.52911 + 35999.05029 * T) * RAD;
  const C = (1.914602 - 0.004817 * T) * Math.sin(M) + 0.019993 * Math.sin(2 * M) + 0.000289 * Math.sin(3 * M);
  const om = (125.04 - 1934.136 * T) * RAD;
  const lam = (L0 + C - 0.00569 - 0.00478 * Math.sin(om)) * RAD, eps = (23.4392911 - 0.0130042 * T + 0.00256 * Math.cos(om)) * RAD;
  const ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam)) / RAD;
  const gmst = 280.46061837 + 360.98564736629 * (jd - 2451545);
  return { dec: Math.asin(Math.sin(eps) * Math.sin(lam)) / RAD, gha: (((gmst - ra) % 360) + 360) % 360 };
}
function alt(ms, lat, lon) {
  const s = sun(ms), h = (s.gha + lon) * RAD;
  return Math.asin(Math.sin(lat * RAD) * Math.sin(s.dec * RAD) + Math.cos(lat * RAD) * Math.cos(s.dec * RAD) * Math.cos(h)) / RAD;
}
// Last sunset before `end`, looking back `days`. null if there was none.
function lastSunset(lat, lon, end, days = 1) {
  const H0 = -0.833, STEP = 3e5;
  let t = end, at = alt(t, lat, lon);
  for (let i = 0; i < 288 * days; i++) {
    const a = t - STEP, aa = alt(a, lat, lon);
    if (aa > H0 && H0 >= at) {
      let lo = a, hi = t;
      while (hi - lo > 1000) { const m = (lo + hi) / 2; if (alt(m, lat, lon) > H0) lo = m; else hi = m; }
      return hi;
    }
    t = a; at = aa;
  }
  return null;
}
// First sunrise after `start`, looking `days` ahead. null if there is none.
function firstSunrise(lat, lon, start, days = 1) {
  const H0 = -0.833, STEP = 3e5;
  let t = start, at = alt(t, lat, lon);
  for (let i = 0; i < 288 * days; i++) {
    const b = t + STEP, ab = alt(b, lat, lon);
    if (at <= H0 && H0 < ab) {
      let lo = t, hi = b;
      while (hi - lo > 1000) { const m = (lo + hi) / 2; if (alt(m, lat, lon) > H0) hi = m; else lo = m; }
      return hi;
    }
    t = b; at = ab;
  }
  return null;
}
if (typeof module !== "undefined") module.exports = { sun, alt, lastSunset, firstSunrise };
