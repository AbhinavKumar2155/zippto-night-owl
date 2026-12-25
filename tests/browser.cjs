/* Run with Playwright installed and CHROME_PATH set if using a system browser. */
const { chromium } = require("playwright");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const assert = require("node:assert/strict");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || undefined,headless:true});
  try {
    const page=await browser.newPage();
    const docs=path.join(__dirname,"../docs");
    const visit=name=>page.goto(pathToFileURL(path.join(docs,name)).href);
    const errors=[];
    page.on("pageerror",error=>errors.push(error.message));
    await visit("offline.html");
    await page.locator("#kpis strong").first().waitFor();
    assert.equal(await page.locator("#kpis strong").count(),6);
    assert.equal(await page.getByLabel("Hour band").inputValue(),"Night");
    assert.equal(await page.locator(".kpi small").nth(3).textContent(),"Day · ₹97.17");
    await page.getByLabel("Trend metric").selectOption("margin");
    await page.getByRole("button",{name:/^Week 3,/}).click();
    assert.equal(await page.getByLabel("Week",{exact:true}).inputValue(),"3");
    await page.getByRole("button",{name:/^Week 3,/}).click();
    assert.equal(await page.getByLabel("Week",{exact:true}).inputValue(),"*");
    await page.getByRole("button",{name:"Day",exact:true}).click();
    assert.equal(await page.locator("#kpis strong").nth(3).textContent(),"₹97.17");
    await page.getByRole("button",{name:"Clear all filters"}).click();
    assert.equal(await page.locator("#kpis strong").first().textContent(),"1,73,726");
    await page.getByLabel("Hour band").selectOption("Night");
    const values=await page.locator("#kpis strong").allTextContents();
    assert.equal(values[0],"29,343");
    assert.equal(values[3],"₹-21.52");
    assert.equal(values[4],"85.7%");
    assert.equal(await page.locator("#detail tbody button").first().textContent(),"Hyderabad");
    await page.getByRole("button",{name:"Hyderabad",exact:true}).click();
    await page.getByRole("button",{name:"All cities",exact:true}).click();
    await page.getByRole("button",{name:"Hyderabad",exact:true}).click();
    assert.equal(await page.locator("#kpis strong").nth(3).textContent(),"₹-52.14");
    await page.getByLabel("Week",{exact:true}).selectOption("1");
    await page.getByLabel("Experiment group").selectOption("control");
    await page.getByLabel("Store",{exact:true}).selectOption("SHYD00");
    assert.ok(Number((await page.locator("#kpis strong").first().textContent()).replaceAll(",",""))>0);
    await page.getByLabel("Store",{exact:true}).selectOption("SHYD06");
    assert.equal(await page.locator("#kpis strong").first().textContent(),"0");
    assert.match(await page.locator("#status").textContent(),/No delivered orders/);
    const download=page.waitForEvent("download");
    await page.locator("#export").click();
    assert.equal((await download).suggestedFilename(),"night-owl-selection.csv");
    for(const width of [375,768,1280]){
      await page.setViewportSize({width,height:800});
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    }
    await page.getByRole("link",{name:/CFO memo/}).click();
    assert.match(await page.title(),/CFO memo/);
    if(process.env.RENDER_MEMO==="1") await page.pdf({path:path.join(docs,"CFO-memo.pdf"),format:"A4",margin:{top:"16mm",bottom:"16mm",left:"14mm",right:"14mm"}});
    await page.getByRole("link",{name:/Full report/}).click();
    assert.equal(await page.locator("pre").count(),12);
    assert.deepEqual(errors,[]);
    console.log("PASS: KPIs, all filters, store drill-down, empty state, export, three widths, memo and SQL links.");
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
