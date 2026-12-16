/* Offline end-to-end checks. Requires Playwright + a local Chromium runtime. */
const {chromium} = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");

(async () => {
  const app = path.resolve(__dirname, ".."), out = process.argv[2] ? path.resolve(process.argv[2]) : path.join(app, "verification");
  fs.mkdirSync(out, {recursive: true});
  const browser = await chromium.launch({headless: true, executablePath: process.env.APPOINTMENTS_CHROMIUM_PATH || chromium.executablePath()});
  const errors = [], requests = [], checks = [];
  try {
    const context = await browser.newContext({viewport: {width: 1440, height: 1120}, offline: true});
    const page = await context.newPage();
    page.on("pageerror", e => errors.push(e.message));
    page.on("request", r => { if (/^https?:/.test(r.url())) requests.push(r.url()); });
    await page.goto(pathToFileURL(path.join(app, "index.html")).href);
    await page.waitForSelector(".row");
    assert.equal(await page.locator(".row").count(), 36);
    assert.equal(await page.locator("#result-count").innerText(), "36 of 36 rows");
    checks.push("36 reviewed rows rendered from file:// with networking disabled");
    await page.screenshot({path: path.join(out, "desktop.png"), fullPage: true});
    await page.locator("#search").fill("renee fry");
    assert.equal(await page.locator(".row").count(), 1);
    assert.match(await page.locator("#detail").innerText(), /Renée Fry-McKibbin/);
    assert.match(await page.locator("#detail").innerText(), /Renee Fry-McKibbon/);
    assert.match(await page.locator("#detail").innerText(), /28 Feb 2030/);
    checks.push("Accent-insensitive search, corrected name/date and original row displayed");
    await page.locator("#search").fill("Andrea");
    await page.locator("#role").selectOption("Acting Chair");
    await page.locator("#time").selectOption("on");
    await page.locator("#date").fill("2026-11-30"); await page.locator("#date").dispatchEvent("change");
    assert.equal(await page.locator(".row").count(), 1);
    await page.locator("#date").fill("2026-12-01"); await page.locator("#date").dispatchEvent("change");
    assert.equal(await page.locator(".row").count(), 0);
    assert.equal(await page.locator("#empty").isVisible(), true);
    await page.locator("#date").fill(""); await page.locator("#date").dispatchEvent("change");
    assert.equal(await page.locator("#filter-error").isVisible(), true);
    checks.push("Inclusive end-date, empty results, and invalid/empty date error");
    await page.locator("#reset").click();
    await page.locator("#held-view").click();
    assert.equal(await page.locator(".row").count(), 6);
    assert.equal(await page.locator("#time").isDisabled(), true);
    assert.equal(await page.locator("#date").isDisabled(), true);
    await page.locator("#search").fill("Kate");
    assert.match(await page.locator("#detail").innerText(), /25 September 2029/);
    assert.match(await page.locator("#detail").innerText(), /26 September 2029/);
    assert.equal(await page.locator('#detail a[href$="#page=165"]').count() > 0, true);
    await page.screenshot({path: path.join(out, "held.png"), fullPage: true});
    checks.push("Six holds separated; date controls disabled; conflicting source dates and PDF p.165 link visible");
    await page.locator("#search").fill("Jenny");
    assert.equal(await page.locator(".row").count(), 2);
    assert.match(await page.locator("#detail").innerText(), /2099/);
    await page.locator("#reset").click(); await page.locator("#reviewed-view").click();
    await page.locator("#body").selectOption({label: "APRA Executive Board"});
    assert.equal(await page.locator(".row").count(), 4);
    await page.locator("#reset").click();
    await page.locator("#search").fill("Gina");
    await page.locator(".row").first().focus(); await page.keyboard.press("Enter");
    assert.equal(await page.locator("#inspector-title").evaluate(el => el === document.activeElement), true);
    await page.getByText("Person identity & other reviewed rows", {exact: true}).click();
    assert.equal(await page.locator(".related").count(), 1);
    await page.locator(".related").click();
    assert.equal(await page.locator(".row").count(), 2);
    assert.equal(await page.locator('.row[aria-pressed="true"]').count(), 1);
    checks.push("Body filters, keyboard activation, inspector focus, exact-identity navigation");
    const badLinks = await page.locator("a[href]").evaluateAll(links => links.filter(a => !/^(https:|file:)/.test(a.href)).map(a => a.href));
    assert.deepEqual(badLinks, []);
    await page.locator("#reset").click();
    for (const width of [375, 320]) {
      await page.setViewportSize({width, height: 850});
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      await page.locator("#search").fill("Andrea");
      await page.locator(".row").first().click();
      assert.equal(await page.locator("#inspector-title").evaluate(el => el === document.activeElement), true);
      if (width === 375) {
        await page.screenshot({path: path.join(out, "mobile.png"), fullPage: true});
        await page.screenshot({path: path.join(out, "mobile-inspection.png")});
      }
    }
    checks.push("375px and 320px layouts without horizontal overflow; mobile row selection focuses detail");
    assert.deepEqual(errors, []); assert.deepEqual(requests, []);
    checks.push("Zero JavaScript errors and zero HTTP(S) requests");
    fs.writeFileSync(path.join(out, "browser-verification.json"), JSON.stringify({status: "pass", checked_at: new Date().toISOString(), browser: await browser.version(), checks, errors, requests}, null, 2) + "\n");
    console.log(JSON.stringify({status: "pass", checks: checks.length, errors, requests}, null, 2));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
