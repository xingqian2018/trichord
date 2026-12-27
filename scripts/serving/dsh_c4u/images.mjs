const send=globalThis.fetch
globalThis.fetch=(url,opt)=>{
  if(String(url)===process.env.C4U_URL+"/chat/completions" &&
     opt?.method==="POST" && typeof opt.body==="string"){
    const p=JSON.parse(opt.body)
    let n=0
    for(const m of p.messages||[]) if(Array.isArray(m.content))
      for(const c of m.content) if(c.type==="image_url") n++
    if(n && p.model==="/workspace/model"){
      const mm=p.mm_processor_kwargs??={}
      mm.images_kwargs={...mm.images_kwargs,min_pixels:65536,max_pixels:Math.floor(8388608/n)}
      const headers=new Headers(opt.headers)
      headers.delete("content-length")
      opt={...opt,headers,body:JSON.stringify(p)}
    }
  }
  return send(url,opt)
}
