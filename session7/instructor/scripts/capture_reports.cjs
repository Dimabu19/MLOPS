/* Capture actual local Evidently output. Usage: node scripts/capture_reports.cjs
 * PLAYWRIGHT_MODULE may point to an existing Playwright installation.
 * All HTTP(S) requests are blocked to verify the prepared reports work offline.
 */
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');

(async () => {
  const browser = await chromium.launch({headless:true, args:['--no-sandbox']});
  try {
    for (const number of [3, 4]) {
      const folder = path.join(root, `labs/lab${number}/output`);
      const report = path.join(folder, 'monitoring_report.html');
      const page = await browser.newPage({viewport:{width:1400,height:1100},deviceScaleFactor:2});
      const errors = [], blocked = [];
      page.on('pageerror', error => errors.push(error.message));
      await page.route(/^https?:/, route => {blocked.push(route.request().url()); return route.abort();});
      await page.goto('file://' + report, {waitUntil:'networkidle'});
      await page.getByText('Data Drift Summary', {exact:true}).waitFor();
      const urlRow = page.getByRole('row').filter({hasText:'has_url'});
      const lengthRow = page.getByRole('row').filter({hasText:'message_length'});
      assert.match(await urlRow.innerText(), /Detected/);
      if (number === 4) assert.match(await lengthRow.innerText(), /Not Detected/);
      const table = page.locator('table').first();
      const tableBox = await table.boundingBox();
      const header = page.getByRole('row').first();
      const headerBox = await header.boundingBox();
      const stat = page.getByRole('columnheader', {name:'Stat Test',exact:true}).first();
      const statBox = await stat.boundingBox();
      const lastBox = await lengthRow.boundingBox();
      await page.screenshot({path:path.join(folder,'report_overview.png'),fullPage:true});
      // Crop the real table to columns needed for the beginner explanation.
      await page.screenshot({path:path.join(folder,'report_features.png'),clip:{x:tableBox.x,y:headerBox.y,width:statBox.x-tableBox.x-8,height:lastBox.y+lastBox.height-headerBox.y}});
      await urlRow.locator('button').first().click();
      const plot = page.locator('.js-plotly-plot');
      await plot.waitFor();
      await page.waitForTimeout(600);
      const traces = await plot.evaluate(element => element.data.map(trace => ({name:trace.name,x:trace.x,y:trace.y})));
      const current = traces.find(t=>t.name==='current');
      const reference = traces.find(t=>t.name==='reference');
      const yesIndex = current.x.indexOf('yes');
      assert.equal(current.y[yesIndex], number === 3 ? 8 : 140);
      assert.equal(reference.y[reference.x.indexOf('yes')], number === 3 ? 2 : 20);
      await plot.screenshot({path:path.join(folder,'url_distribution.png')});
      assert.deepEqual(errors, []);
      const evidence = {status:'PASS',browser:await browser.version(),offline:true,blocked_requests:blocked,
        url_row:await urlRow.innerText(),length_row:await lengthRow.innerText(),
        report_sha256:crypto.createHash('sha256').update(fs.readFileSync(report)).digest('hex'),
        javascript_errors:errors,traces,screenshots:['report_overview.png','report_features.png','url_distribution.png'],
        screenshot_note:'Actual report UI and chart; cropped without changing plotted values or labels.'};
      fs.writeFileSync(path.join(folder,'browser-checks.json'),JSON.stringify(evidence,null,2)+'\n');
      console.log(`PASS Lab ${number}: offline HTML, actual URL chart counts and screenshots.`);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => {console.error(error);process.exit(1);});
