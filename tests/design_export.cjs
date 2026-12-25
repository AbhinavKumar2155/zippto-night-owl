/* Export editable Figma-importable surfaces from the rendered, populated dashboard. */
const { chromium } = require("playwright");
const { mkdir, writeFile } = require("node:fs/promises");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

async function exportDesign() {
  const root = path.join(__dirname,"..");
  const dest = path.join(root,"design");
  await mkdir(dest,{recursive:true});
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH || undefined});
  try {
    for(const [name,width] of [["desktop",1360],["mobile",390]]) {
      const page = await browser.newPage({viewport:{width,height:900}});
      await page.goto(pathToFileURL(path.join(root,"docs/offline.html")).href);
      await page.locator(".kpi em").waitFor();
      const svg = await page.evaluate(()=>{
        const ns="http://www.w3.org/2000/svg",doc=document;
        const node=(type,attrs,parent)=>{
          const el=doc.createElementNS(ns,type);
          Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,String(v)));
          parent?.append(el);return el;
        };
        const frame=node("svg",{xmlns:ns,width:innerWidth,height:doc.documentElement.scrollHeight});
        const title=(group,name)=>{node("title",{},group).textContent=name};
        title(frame,"Zippto Night Owl — night shift overview");
        function draw(el,parent){
          const s=getComputedStyle(el),r=el.getBoundingClientRect();
          if(!r.width||!r.height||s.visibility==="hidden"||s.display==="none"||el.tagName==="SCRIPT")return;
          const g=node("g",{},parent);
          const label=el.getAttribute("aria-label")||el.id||el.tagName.toLowerCase();
          title(g,label);
          if(s.backgroundColor!=="rgba(0, 0, 0, 0)")
            node("rect",{x:r.x,y:r.y,width:r.width,height:r.height,rx:parseFloat(s.borderRadius)||0,fill:s.backgroundColor},g);
          for(const [side,x1,y1,x2,y2] of [["Top",r.left,r.top,r.right,r.top],["Bottom",r.left,r.bottom,r.right,r.bottom],["Left",r.left,r.top,r.left,r.bottom],["Right",r.right,r.top,r.right,r.bottom]]){
            const w=parseFloat(s["border"+side+"Width"]);
            if(w)node("line",{x1,y1,x2,y2,stroke:s["border"+side+"Color"],"stroke-width":w},g);
          }
          const addText=(str,x,y)=>{
            const t=node("text",{x,y,fill:s.color,"font-size":s.fontSize,"font-family":"Segoe UI, Arial, sans-serif","font-weight":s.fontWeight,"letter-spacing":s.letterSpacing==="normal"?0:s.letterSpacing},g);
            t.textContent=str;
          };
          if(el.tagName==="SELECT"){
            addText(el.selectedOptions[0].textContent,r.left+8,r.top+r.height/2+parseFloat(s.fontSize)*.35);
            addText("⌄",r.right-16,r.top+r.height/2+4);return;
          }
          for(const child of el.childNodes){
            if(child.nodeType===Node.ELEMENT_NODE){draw(child,g);continue}
            if(child.nodeType!==Node.TEXT_NODE)continue;
            const range=doc.createRange();let line=null;
            for(const word of child.textContent.matchAll(/\S+/g)){
              range.setStart(child,word.index);range.setEnd(child,word.index+word[0].length);
              const box=range.getBoundingClientRect();
              if(!box.width)continue;
              if(!line||Math.abs(line.y-box.y)>1){
                if(line)addText(line.text,line.x,line.baseline);
                line={x:box.x,y:box.y,baseline:box.bottom-parseFloat(s.fontSize)*.21,text:word[0]};
              }else line.text+=" "+word[0];
            }
            if(line)addText(line.text,line.x,line.baseline);
          }
        }
        draw(doc.body,frame);
        return new XMLSerializer().serializeToString(frame);
      });
      await writeFile(path.join(dest,name+".svg"),svg);
      await page.close();
    }
  }finally{await browser.close()}
}
exportDesign().catch(e=>{console.error(e);process.exitCode=1});
