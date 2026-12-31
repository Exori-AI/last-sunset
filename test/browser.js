// node test/browser.js [url]: uses the page as a visitor would. Needs playwright-core and its browsers.
const { chromium } = require("playwright-core"), path = require("path");
const url = process.argv[2] || "file://" + path.resolve(__dirname, "../docs/index.html");
let bad = 0; const ok = (w, c, got) => { if (!c) bad++; console.log(c ? "ok  " : "BAD ", w, c ? "" : JSON.stringify(got)); };
(async () => {
  const b = await chromium.launch();
  for (const [tz, vp, want] of [["Europe/Berlin", { width: 1200, height: 900 }, "Berlin, Germany"], ["Asia/Calcutta", { width: 390, height: 800 }, "Kolkata, India"], ["Pacific/Niue", { width: 320, height: 640 }, "Alofi, Niue"]]) {
    const c = await b.newContext({ timezoneId: tz, viewport: vp, geolocation: { latitude: 50.94, longitude: 6.96 }, permissions: ["geolocation"] }), p = await c.newPage(), err = [];
    p.on("pageerror", e => err.push(String(e))); p.on("request", r => { if (/^http/.test(r.url()) && !r.url().startsWith(url)) err.push("asks for " + r.url()); });
    await p.goto(url); const T = s => p.textContent(s);
    ok(tz + ": starts at " + want, (await T("#where")) === want, await T("#where"));
    ok(tz + ": a time and a gap", /^\d\d:\d\d$/.test(await T("#time")) && /(in|ago)/.test(await T("#more")), await T("#more"));
    ok(tz + ": last is Alofi 19:01", /Alofi, Niue.*19:01/.test(await T("#last")), await T("#last"));
    ok(tz + ": first is Anadyr 14:12", /Anadyr, Russia.*14:12/.test(await T("#first")), await T("#first"));
    ok(tz + ": first sun of 2027 is Pitt Island 05:49, Kiritimati 28 minutes later (05:49 v 16:32 UTC)", /Pitt Island.*05:49 there, 16:04 UTC on 31 December/.test(await T("#dawn1")) && (await T("#dawn2")) === "28 minutes", [await T("#dawn1"), await T("#dawn2")]);
    ok(tz + ": a sunrise and the length of the night", /is at \d\d:\d\d, so the night between the years lasts \d+ hours/.test(await T("#dawn")), await T("#dawn"));
    ok(tz + ": no sideways scroll", await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), await p.evaluate(() => document.documentElement.scrollWidth));
    if (process.env.SHOT) await p.screenshot({ path: `${process.env.SHOT}-${vp.width}.png`, fullPage: true });
    for (const [n, t, m] of [["Longyearbyen, Svalbard & Jan Mayen", "No sunset", /isn't coming up.*October/], ["McMurdo, Antarctica", "No sunset", /stays up.*October/], ["falealupo, samoa", "19:01", /Thursday 31 December/]]) {
      await p.fill("#place", n); ok(tz + ": " + n, (await T("#time")) === t && m.test(await T("#more")) && !!(await T("#dawn")) === (t !== "No sunset"), [await T("#dawn"), await T("#time"), await T("#more")]);
    }
    await p.locator("#t").focus(); await p.keyboard.press("Home"); const all = await T("#cap");
    await p.keyboard.press("End"); const end = await T("#cap");
    ok(tz + ": slider runs from most to none", +all.match(/: (\d+) of/)[1] > 380 && / 0 of /.test(end), [all, end]);
    await p.click("#now"); ok(tz + ": back to now hides the button", await p.isHidden("#now"));
    await p.click("#here"); await p.waitForFunction(() => document.getElementById("where").textContent === "Where you are");
    if (tz === "Europe/Berlin") ok("Cologne by location is 16:35, as the Naval Observatory has it", (await T("#time")) === "16:35", await T("#time"));
    ok(tz + ": no errors, nothing fetched", !err.length, err); await c.close();
  }
  await b.close(); console.log(bad ? bad + " BAD" : "all fine"); process.exit(bad ? 1 : 0);
})();
