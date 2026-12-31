// node checkpeak.js [places] [seed]
// Runs the page's own code for places drawn at random and asks the US Naval Observatory where Sirius is at that second.
// Exit 0: every place within 5 s. 1: at least one isn't. 2: a place couldn't be checked, so there is no answer.
const fs = require("fs");
const html = fs.readFileSync(__dirname + "/docs/midnight/index.html", "utf8");
const at = html.indexOf("const STARS"), end = html.indexOf("\n", html.indexOf("const PLACES"));
const { peak, PLACES } = new Function("const RAD = Math.PI / 180;" + html.slice(at, end) + "\nreturn { peak, PLACES };")();
let seed = +(process.argv[3] || 1);
const rnd = () => (seed = seed * 48271 % 2147483647) / 2147483647;
(async () => {
  const left = [...PLACES], n = Math.min(+(process.argv[2] || 20), left.length);
  let worst = 0, bad = 0, unread = 0;
  for (let i = 0; i < n; i++) {
    const [name, , lat, lon, off] = left.splice(Math.floor(rnd() * left.length), 1)[0];
    const ms = Math.round(peak(lon, Date.UTC(2027, 0, 1) - off * 6e4) / 1e3) * 1e3, iso = new Date(ms).toISOString();
    try {
      const r = await fetch(`https://aa.usno.navy.mil/api/celnav?date=${iso.slice(0, 10)}&time=${iso.slice(11, 19)}&coords=${lat},${lon}`, { signal: AbortSignal.timeout(30000) });
      const s = (await r.json()).properties.data.find(x => x.object === "SIRIUS").almanac_data;
      const off_s = (((s.gha + lon + 180) % 360 + 360) % 360 - 180) * 86400 / 360.98564736629;
      worst = Math.max(worst, Math.abs(off_s));
      if (Math.abs(off_s) > 5) { bad++; console.log(`${name}: ${off_s.toFixed(1)} s off`); }
    } catch (e) { unread++; console.log(`${name}: not checked (${e.message})`); }
  }
  console.log(`${n - unread} of ${n} places checked (${PLACES.length} on the page), worst ${n > unread ? worst.toFixed(1) + " s" : "unknown"}, ${bad} over 5 s, ${unread} not checked`);
  process.exit(unread || !n ? 2 : bad ? 1 : 0);
})();
