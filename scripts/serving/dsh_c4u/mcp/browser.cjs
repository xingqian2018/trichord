const chromium=require('playwright-core').chromium
const dns=require('node:dns').promises
const net=require('node:net')
const fs=require('node:fs')
const input=JSON.parse(fs.readFileSync(0,'utf8'))
async function run(){
  const target=new URL(input.url)
  if(!['http:','https:'].includes(target.protocol)||target.username||target.password||target.port||!target.hostname.includes('.')||net.isIP(target.hostname)||!/^[a-z0-9.-]+$/.test(target.hostname))throw Error('Invalid public URL')
  const host=target.hostname
  if(/(\.internal|\.local|\.corp|\.localhost|\.nvidia\.com|\.slack\.com|\.googleusercontent\.com|\.google\.com)$/i.test(host)&&!['www.nvidia.com','developer.nvidia.com','docs.nvidia.com','research.nvidia.com','blogs.nvidia.com','build.nvidia.com','www.google.com'].includes(host))throw Error('Use dedicated connector')
  const ips=await dns.resolve4(host)
  if(!ips.length||ips.some(ip=>!net.isIPv4(ip)||/^(?:0|10|127|169\.254|172\.(?:1[6-9]|2[0-9]|3[01])|192\.(?:0|168)|100\.(?:6[4-9]|[78]\d|9\d|1[01]\d|12[0-7])|198\.(?:18|19|51)|203\.0\.113|22[4-9]|23\d|24\d|25\d)\./.test(ip)))throw Error('Public pages only')
  const b=await chromium.launch({channel:'chrome',headless:true,chromiumSandbox:true,args:['--no-proxy-server','--disable-background-networking','--disable-quic','--force-webrtc-ip-handling-policy=disable_non_proxied_udp','--host-resolver-rules=MAP '+host+' '+ips[0]+', MAP * ~NOTFOUND']})
  try{
    const c=await b.newContext({acceptDownloads:false,serviceWorkers:'block',viewport:{width:1200,height:800}})
    await c.route('**/*',route=>{
      const r=route.request(),u=new URL(r.url())
      return ['GET','HEAD'].includes(r.method())&&u.origin===target.origin&&!u.username&&!u.password ?route.continue():route.abort()
    })
    await c.routeWebSocket('**/*',ws=>ws.close())
    const p=await c.newPage()
    p.setDefaultTimeout(5000)
    await p.goto(target.href,{waitUntil:'domcontentloaded',timeout:18000})
    if(input.link){
      const a=p.getByRole('link',{name:input.link,exact:true}).first()
      const href=await a.getAttribute('href')
      if(!href||new URL(href,p.url()).origin!==target.origin) throw Error('Only same-site links are allowed')
      await p.goto(new URL(href,p.url()).href,{waitUntil:'domcontentloaded',timeout:14000})
    }
    await p.waitForTimeout(600)
    const summary=await p.evaluate(()=>({url:location.href,title:document.title,text:document.body.innerText.slice(0,7300),links:[...document.links].filter(a=>a.origin===location.origin&&a.innerText.trim()).slice(0,24).map(a=>[a.innerText.trim().slice(0,75),a.href.slice(0,320)])}))
    if(input.screenshot)summary.image=(await p.screenshot({type:'jpeg',quality:70})).toString('base64')
    console.log(JSON.stringify(summary))
  }finally{await b.close()}
}
run().catch(e=>{console.error(e.name,'browser request failed');process.exitCode=1})
