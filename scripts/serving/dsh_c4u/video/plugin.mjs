import { join } from 'node:path'
import { unlink, mkdir, writeFile } from 'node:fs/promises'

import { isVideo, uploaded, selectUpload, reserve, videoCache, injectVideo } from './video.mjs'

export const name='c4u-video'
export const inject=['llm','sessions','attachments','tokenMeter']
const provider='c4u-mis'
const modelId='/workspace/model'
const route=x=>x?.provider===provider && x?.model===modelId
const env=process.env

async function gateway() {
  const url=env.C4U_URL, key=env.C4U_API_KEY, job=env.C4U_JOB||'local'
  if(!/^http:\/\/127\.0\.0\.1:\d+\/v1$/.test(url||''))throw Error('Invalid C4U loopback address.')
  const r=await fetch(url+'/models',{headers:{authorization:'Bearer '+key},redirect:'error',signal:AbortSignal.timeout(25000)})
  if(!r.ok || !(await r.json()).data.some(m=>m.id===modelId))throw Error('C4U endpoint does not serve '+modelId)
  return {url,key,job}
}

function reserveContext(ctx,status) {
  const meter=ctx.tokenMeter, original=meter.measure
  function measure(session,header) {
    const m=original.call(this,session,header)
    if(!route((header??session.requestHeader())?.config))return m
    const user=session.deriveMessages().findLast(uploaded)
    if(!user?.content.some(isVideo))return m
    const events=session.snapshotEvents()
    const seq=events.findLast(e=>e.type==='user/message' && e.data.id===user.id)?.seq
    if(seq===undefined)return m
    // A measured provider baseline after this upload already includes its vision tokens.
    if(m.baseline.kind==='usage' && events.findLast(e=>e.type==='assistant/message' && e.data.usage)?.seq>seq)return m
    status.reserved=reserve
    const nodes=m.nodes.map(n=>n.seq===seq?Object.freeze({...n,tokens:n.tokens+reserve}):n)
    return Object.freeze({...m,nodes:Object.freeze(nodes),surfaceTokens:m.surfaceTokens+reserve,
      surfaceDeltaTokens:m.surfaceDeltaTokens+reserve,totalTokens:m.totalTokens+reserve})
  }
  meter.measure=measure
  ctx.effect(()=>()=>{meter.measure=original})
}

export async function apply(ctx) {
  if(!env.C4U_API_KEY || !env.C4U_URL)return
  const gw=await gateway(ctx)
  const prepare=videoCache(), receipts=new WeakMap()
  const statusPath=join(env.DSH_HOME,'cache','c4u-video-'+process.pid+'.json')
  await mkdir(join(env.DSH_HOME,'cache'),{recursive:true,mode:0o700})
  const status={pid:process.pid,job:gw.job,port:Number(new URL(gw.url).port),video_api:1,
    hot:false,ready:false,requests:0,videos:0}
  const publish=()=>writeFile(statusPath,JSON.stringify(status),{mode:0o600})
  ctx.effect(()=>()=>unlink(statusPath).catch(()=>{}))
  reserveContext(ctx,status)
  // Capture only typed, receipt-backed messages still on the session's committed surface.
  // DSH preserves the frozen source object during file projection. No prompt text is parsed.
  ctx.on('llm/stream',(options,next)=>{
    if(route(options) && options.sessionId && !options.purpose){
      const user=options.messages.findLast(uploaded)
      if(user?.content.some(isVideo)){
        const session=ctx.sessions.get(options.sessionId)
        const actual=session?.deriveMessages().findLast(uploaded)
        if(actual===user){
          try {
            const plan=selectUpload(options.messages)
            receipts.set(user.source,{...plan,handle:ctx.llm.fileRequestText(plan.ref),sessionId:options.sessionId})
          } catch(err) {receipts.set(user.source,{error:err.message,sessionId:options.sessionId})}
        }else receipts.set(user.source,{error:'Unverified video attachment.',sessionId:options.sessionId})
      }
    }
    return next()
  })
  let current,restore
  function attach() {
    let adapter
    try {adapter=ctx.llm.registration(provider).adapter} catch {return}
    if(current===adapter)return
    const original=adapter.streamWithSnapshot
    if(typeof original!=='function')throw Error('Unsupported DSH pi-ai adapter.')
    restore?.()
    function wrapped(options,snapshot) {
      if(!route(options))return original.call(this,options,snapshot)
      const user=options.messages.findLast(uploaded)
      const plan=options.purpose?undefined:receipts.get(user?.source)
      if(plan?.error)throw Error(plan.error)
      if(plan && (plan.sessionId!==options.sessionId || plan.id!==user.id))throw Error('Invalid video receipt scope.')
      const models=snapshot.models
      const scoped={
        getModel:models.getModel.bind(models),
        streamSimple(model,context,opts) {
          if(model.baseUrl!==env.C4U_URL || model.api!=='openai-completions' || model.id!==modelId)
            throw Error('Unexpected Cosmos video route.')
          const active={...model,baseUrl:gw.url}
          const onPayload=async (originalPayload,requested)=>{
            let p=await opts.onPayload?.(originalPayload,requested)??originalPayload
            if(plan){
              const video=await prepare(ctx.attachments,plan.ref,opts.signal,env.C4U_VIDEO_LIGHT==='1')
              p=injectVideo(p,plan,video)
              status.frames=video.meta.frames_indices.length
              status.videoTokens=video.tokens
            }
            return p
          }
          const transport=async(url,init)=>{
            if(String(url)!==gw.url+'/chat/completions'||init?.method!=='POST')
              throw Error('Cosmos video endpoint unavailable.')
            if(plan && (typeof init.body!=='string'||!init.body.includes('"video_url"')||!init.body.includes('"media_io_kwargs"')))
              throw Error('Native video payload was dropped.')
            const r=await fetch(url,{...init,redirect:'error'})
            status.requests++
            status.http=r.status
            if(plan)status.videos++
            await publish().catch(()=>{})
            return r
          }
          return models.streamSimple(active,context,{...opts,apiKey:gw.key,onPayload,fetch:transport})
        }
      }
      return original.call(this,options,{...snapshot,models:scoped})
    }
    current=adapter
    adapter.streamWithSnapshot=wrapped
    restore=()=>{if(adapter.streamWithSnapshot===wrapped)adapter.streamWithSnapshot=original}
    status.ready=true
    return publish()
  }
  ctx.on('llm/adapters-updated',attach)
  ctx.effect(()=>()=>restore?.())
  await attach()
}
