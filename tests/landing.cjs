const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
const fs=require("node:fs");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH});
  try{
    const page=await browser.newPage();
    const docs=path.resolve(__dirname,"../docs");
    for(const width of [375,768,1360]){
      await page.setViewportSize({width,height:900});
      await page.goto(pathToFileURL(path.join(docs,"index.html")).href);
      assert.equal(await page.getByRole("heading",{level:1}).count(),1);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      for(const link of await page.locator("a").evaluateAll(nodes=>nodes.map(n=>n.getAttribute("href")))){
        if(!/^(https:|#)/.test(link))assert.ok(fs.existsSync(path.join(docs,link)),link);
      }
    }
    await page.getByRole("link",{name:"Explore the dashboard"}).click();
    assert.ok(page.url().endsWith("/dashboard.html"));
    console.log("PASS: landing page, internal assets, dashboard navigation and three viewport widths");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
