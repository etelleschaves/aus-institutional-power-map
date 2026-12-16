/* Visual QA only: temporary PDFs and screenshots, never new source archives. */
const {chromium} = require("playwright");
const fs = require("node:fs"), path = require("node:path"), assert = require("node:assert/strict");
const {pathToFileURL} = require("node:url");
(async () => {
  const out = process.argv[2];
  assert(out && path.isAbsolute(out) && fs.statSync(out).isDirectory() && !fs.lstatSync(out).isSymbolicLink());
  assert.equal(fs.readdirSync(out).length, 0, "Use a fresh, empty QA directory");
  const app = path.resolve(__dirname, ".."), base = pathToFileURL(path.join(app, "index.html"));
  const browser = await chromium.launch({headless: true, executablePath: process.env.DECISION_CASE_CHROMIUM_PATH || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"});
  try {
    const context = await browser.newContext({offline: true, viewport: {width: 1440, height: 1040}});
    const page = await context.newPage(), errors = [], requests = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("request", r => { if (/^https?:/.test(r.url())) requests.push(r.url()); });
    for (const key of ["yfys-2021", "ndis-therapy-2024"]) {
      const url = new URL(base); url.searchParams.set("case", key);
      await page.goto(url.href);
      assert.equal(await page.locator("#case-content").getAttribute("data-case-id"), "local:case:" + key);
      await page.screenshot({path: path.join(out, key + "-top.png")});
      await page.locator("#comparisons-section").screenshot({path: path.join(out, key + "-comparisons.png")});
      await page.locator("#timeline-kind").selectOption("request");
      await page.pdf({path: path.join(out, key + ".pdf"), preferCSSPageSize: true, printBackground: false,
        displayHeaderFooter: true, headerTemplate: "<span></span>",
        footerTemplate: '<div style="font-size:9px;font-family:Times,serif;color:black;width:100%;text-align:center">MAW-AUS · local research · <span class="pageNumber"></span> / <span class="totalPages"></span></div>'});
    }
    assert.deepEqual(errors, []); assert.deepEqual(requests, []);
    console.log(JSON.stringify({status: "pass", qa_pdfs: 2, requests, errors, output: out}));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
