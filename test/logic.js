// node test/logic.js: sun.js against sunset.py for every place on the page, to the second
const { execSync } = require("child_process"), path = require("path"), fs = require("fs");
const root = path.join(__dirname, ".."), { lastSunset, firstSunrise } = require("../sun.js");
const html = fs.readFileSync(root + "/docs/index.html", "utf8"), P = JSON.parse(html.match(/const PLACES = (\[\[.*?\]\]), ALIAS/s)[1]);
const py = `import json,sys
from sunset import last_sunset, FIX
from sunrise import first_sunrise
P = json.load(sys.stdin)
print(json.dumps([[(lambda s: s and s.timestamp())(f(la, lo, FIX(o / 60))) for _, _, la, lo, o in P] for f in (last_sunset, first_sunrise)]))`;
const theirs = JSON.parse(execSync("python3 -c '" + py + "'", { cwd: root, input: JSON.stringify(P) }));
let failed = 0;
for (const [k, f, what] of [[0, lastSunset, "sunset"], [1, firstSunrise, "sunrise"]]) {
  let worst = 0, bad = 0, none = 0;
  P.forEach(([n, , la, lo, off], i) => {
    const a = f(la, lo, Date.UTC(2027, 0, 1) - off * 6e4), b = theirs[k][i];
    if (a === null && b === null) { none++; return; }
    if (a === null || b === null) { bad++; console.log("one says none:", n); return; }
    const d = Math.abs(a / 1000 - b); worst = Math.max(worst, d); if (d > 2) { bad++; console.log(n, d); }
  });
  console.log(`${P.length} places, ${none} without a ${what} that day in both, worst difference ${worst.toFixed(1)} s, ${bad} bad`);
  failed += bad;
}
process.exit(failed ? 1 : 0);
