// node card.js : draws the two share pictures from card.html (1200 x 630)
const { chromium } = require('playwright-core');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  for (const [h, f] of [['sunset', 'docs/card.png'], ['midnight', 'docs/midnight/card.png']]) {
    await p.goto('about:blank'); await p.goto('file://' + __dirname + '/card.html#' + h);
    await p.screenshot({ path: f });
  }
  await b.close();
})();
