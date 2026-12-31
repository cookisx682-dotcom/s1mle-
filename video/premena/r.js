// node r.js cues | node r.js at t1,t2,... | node r.js seg from to outdir
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.json':'application/json'}[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('console',m=>{if(m.type()=='error')console.log('C',m.text())});p.on('pageerror',e=>console.log('ERR',e.message));
const [,,mode,a,c,dir]=process.argv;const EP=process.env.EP||1;await p.goto(`http://localhost:${srv.address().port}/?k=1&ep=${EP}`);await p.waitForFunction('window.ready',{timeout:120000});
const snap=async(t,f)=>{const s=await p.evaluate(t=>{renderAt(t);return jpg()},t);fs.writeFileSync(f,Buffer.from(s.split(',')[1],'base64'))};
if(mode=='cues')fs.writeFileSync(EP==2?'cues2.json':'cues.json',JSON.stringify(await p.evaluate('CUES')));
if(mode=='at'){fs.mkdirSync('st',{recursive:true});for(const t of a.split(',').map(Number)){const t0=Date.now();await snap(t,`st/${EP==2?'e2_':''}${t.toFixed(2)}.jpg`);console.log(t,Date.now()-t0,'ms')}}
if(mode=='seg'){fs.mkdirSync(dir,{recursive:true});for(let i=+a;i<+c;i++){const f=`${dir}/${String(i).padStart(5,0)}.jpg`;if(!fs.existsSync(f))await snap(i/30,f)}}
await b.close();srv.close()})();
