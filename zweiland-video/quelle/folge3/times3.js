const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/index3.html');
const r=await p.evaluate(()=>{const ticks=[];for(const [a,e] of [S.spinL,S.spinR]){let last=null;for(let t=a;t<=e+0.05;t+=1/1000){const k=Math.floor(wheelRot(t)/18);if(last!==null&&k!==last)ticks.push(+t.toFixed(3));last=k;}}
return {S,ticks,bags:BAG_T}});
require('fs').writeFileSync('times3.json',JSON.stringify(r));console.log(r.ticks.length);await b.close();})();
