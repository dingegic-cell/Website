const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+__dirname+'/index4.html');await p.waitForTimeout(300);
const r=await p.evaluate(()=>{const ticks=[];let last=0;for(let t=S.cl;t<S.end;t+=1/120){const a=wheelRot(t);if(Math.floor(a/18)>Math.floor(last/18))ticks.push(t);last=a;}
return {S,ticks,bags:BAG_T,fly:FLY_T,chips:CHIP_T,hearts:HEART_T}});
require('fs').writeFileSync('times4.json',JSON.stringify(r));await b.close();})();
