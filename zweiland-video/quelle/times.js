const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.cwd()+'/index.html');
const r=await p.evaluate(()=>{const ticks=[];let last=null;for(let t=17.4;t<=20.25;t+=1/1000){const k=Math.floor((wheelRot(t)+18)/36);if(last!==null&&k!==last)ticks.push(+t.toFixed(3));last=k;}return {people:PEOPLE_T,ticks,coins:COIN_T}});
require('fs').writeFileSync('times.json',JSON.stringify(r));console.log(r.people.length,r.ticks.length);await b.close();})();
