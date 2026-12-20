const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/index2.html');
const r=await p.evaluate(()=>{const ticks=[];let last=null;for(let t=S.w;t<=S.wStop+0.05;t+=1/1000){const k=Math.floor((wheelRot(t)+18)/36);if(last!==null&&k!==last)ticks.push(+t.toFixed(3));last=k;}
return {S,ticks,coins:COIN_T,chips:CHIP_T,hearts:HEART_T,type:TYPE_T}});
require('fs').writeFileSync('times2.json',JSON.stringify(r));console.log(r.ticks.length,r.type.length);await b.close();})();
