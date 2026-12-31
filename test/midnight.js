// node test/midnight.js: star.js against star.py for every place, then the page as a visitor would use it (needs playwright-core)
const { chromium } = require("playwright-core"), { execSync } = require("child_process"), path = require("path"), fs = require("fs");
const root = path.join(__dirname, ".."), file = root + "/docs/midnight/index.html", html = fs.readFileSync(file, "utf8"), url = process.argv[2] || "file://" + file;
const P = JSON.parse(html.match(/const PLACES = (\[\[.*?\]\]), ALIAS/s)[1]);
const sums = new Function(html.match(/<script>\s*([\s\S]*?)const PLACES/)[1].replace(/if \(typeof module.*\n/, "") + "; return { peak, altaz, STARS };")();
const theirs = JSON.parse(execSync(`python3 -c '
import json,sys
from star import *
from datetime import timedelta
out=[]
for _,_,la,lo,o in json.load(sys.stdin):
    m,mid=peak(lo,timezone(timedelta(minutes=o))); out.append([m*60,[altaz(n,mid,la,lo) for n in STARS]])
print(json.dumps(out))'`, { cwd: root, input: JSON.stringify(P) }));
let bad = 0, wt = 0, wa = 0; const ok = (w, c, got) => { if (!c) bad++; console.log(c ? "ok  " : "BAD ", w, c ? "" : JSON.stringify(got)); };
P.forEach(([, , la, lo, o], i) => {
  const mid = Date.UTC(2027, 0, 1) - o * 6e4; wt = Math.max(wt, Math.abs((sums.peak(lo, mid) - mid) / 1e3 - theirs[i][0]));
  Object.keys(sums.STARS).forEach((n, k) => { const q = sums.altaz(n, mid, la, lo), t = theirs[i][1][k]; wa = Math.max(wa, Math.abs(q.alt - t[0]), Math.abs((q.az - t[1] + 540) % 360 - 180) * Math.cos(t[0] * Math.PI / 180)); });
});
ok(`${P.length} places: star.js and star.py agree (${wt.toFixed(2)} s, ${wa.toFixed(4)} degrees)`, wt < 1 && wa < 0.01, [wt, wa]);
(async () => {
  const b = await chromium.launch();
  for (const [tz, w, where, time, more] of [["America/New_York", 1000, "New York, United States", "00:00", /exactly at midnight.*south, 33/], ["Africa/Johannesburg", 390, "Johannesburg, South Africa", "00:13", /13 minutes after.*straight up/], ["Asia/Calcutta", 320, "Kolkata, India", "23:42", /18 minutes before.*south, 5\d/]]) {
    const c = await b.newContext({ timezoneId: tz, viewport: { width: w, height: 900 }, geolocation: { latitude: 40.758, longitude: -73.9855 }, permissions: ["geolocation"] }), p = await c.newPage(), err = [], T = s => p.textContent(s);
    p.on("pageerror", e => err.push(String(e))); p.on("request", r => { if (/^http/.test(r.url()) && !r.url().startsWith(url)) err.push("asks for " + r.url()); });
    await p.goto(url); if (process.env.SHOT) await p.screenshot({ path: `${process.env.SHOT}-${w}.png`, fullPage: true });
    ok(tz, (await T("#where")) === where && (await T("#time")) === time && more.test(await T("#more")), [await T("#where"), await T("#time"), await T("#more")]);
    ok(tz + ": no sideways scroll", await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    const x = await p.evaluate(() => Object.fromEntries(["Sirius", "Rigel"].map(n => [n, +document.querySelector(`[data-n=${n}]`).getAttribute("cx")])));
    ok(tz + ": Rigel is on the west side", tz === "Africa/Johannesburg" ? x.Rigel < x.Sirius : x.Rigel > x.Sirius, x);
    for (const [n, t, m] of [["Longyearbyen, Svalbard & Jan Mayen", "Not from here", /far north/], ["McMurdo, Antarctica", "02:00", /sun is up/], ["madrid, spain", "01:19", /1 hour and 19 minutes after/]]) { await p.fill("#place", n); ok(tz + ": " + n, (await T("#time")) === t && m.test(await T("#more")), [await T("#time"), await T("#more")]); }
    await p.click("#here"); await p.waitForFunction(() => document.getElementById("where").textContent === "Where you are");
    if (tz === "America/New_York") ok("Times Square by location", (await T("#time")) === "00:00", await T("#time"));
    ok(tz + ": no errors, nothing fetched", !err.length, err); await c.close();
  }
  await b.close(); console.log(bad ? bad + " BAD" : "all fine"); process.exit(bad ? 1 : 0);
})();
