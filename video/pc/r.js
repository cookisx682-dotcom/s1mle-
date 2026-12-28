// node r.js still t1,t2,... | node r.js seg from to outdir
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.html':'text/html','.json':'application/json'}[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('console',m=>{if(m.type()=='error')console.log('C',m.text())});p.on('pageerror',e=>console.log('ERR',e.message));
const [,,mode,a,c,dir]=process.argv;await p.goto(`http://localhost:${srv.address().port}/?k=${process.env.K||1}`);await p.waitForFunction('window.ready',{timeout:60000});
const snap=async(t,f)=>{const s=await p.evaluate(t=>{renderAt(t);return jpg()},t);fs.writeFileSync(f,Buffer.from(s.split(',')[1],'base64'))};
if(mode=='cues')fs.writeFileSync('cues.json',JSON.stringify(await p.evaluate('CUES')));
if(mode=='shots'){fs.mkdirSync('st',{recursive:true});const S=await p.evaluate('shots');const f=(a||'.2,.5,.9').split(',').map(Number);const idx=c?c.split(',').map(Number):S.map((_,i)=>i);for(const i of idx)for(const k of f){const t0=Date.now();await snap(S[i][0]+(S[i][1]-S[i][0])*k,`st/${String(i).padStart(2,0)}_${k}.jpg`);if(i==idx[0])console.log(Date.now()-t0,'ms')}}
if(mode=='seg'){fs.mkdirSync(dir,{recursive:true});for(let i=+a;i<+c;i++){const f=`${dir}/${String(i).padStart(5,0)}.jpg`;if(!fs.existsSync(f))await snap(i/30,f)}}
await b.close();srv.close()})();
