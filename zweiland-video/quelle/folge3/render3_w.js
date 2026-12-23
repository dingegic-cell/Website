const {chromium}=require('playwright');const {spawn}=require('child_process');
const WP=JSON.parse(require('fs').readFileSync('warp3.json'));
const W=u=>{for(let k=0;k<WP.length-1;k++){const [u0,t0]=WP[k],[u1,t1]=WP[k+1];if(u>=u0&&u<=u1)return t0+(u-u0)*(t1-t0)/(u1-u0);}return u;};
(async()=>{const FPS=30,DUR=81.0,N=Math.round(FPS*DUR);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','png','-i','-','-i','mix3.wav',
'-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-profile:v','high','-r','30','-movflags','+faststart',
'-c:a','aac','-b:a','320k','-shortest','out_f3v.mp4'],{stdio:['pipe','inherit','inherit']});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/index3.html');await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<N;i++){await p.evaluate(t=>render(t),W(i/FPS));const buf=await p.screenshot({type:'png'});
if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%150==0)console.log('frame',i);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done');})();
