// DSH 0.2.2-rc.5 has content-addressed file receipts, without a MIME field.
import { constants } from 'node:fs'
import { open, realpath, lstat } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { createHash } from 'node:crypto'
import { spawn } from 'node:child_process'

export const reserve = 8192 + 1536 // vision + timestamps and delimiters
export const isVideo = b => b.type === 'file' &&
  /\.(?:mp4|m4v|mov|mkv|webm|avi|mpg|mpeg|m2ts|3gp|flv|wmv|ogv|mxf)$/i.test(b.attachment?.name)
export const uploaded = m => m.role === 'user' && m.source?.kind === 'user' &&
  typeof m.source.rpcId === 'string' && !!m.source.rpcId
export function selectUpload(messages) {
  // Reuse during the tool loop and retries. A new user prompt retires the visual input.
  const m = messages.findLast(uploaded)
  if (!m) return
  const files = m.content.filter(isVideo)
  if (files.length > 1) throw Error('Cosmos supports one video per message. Please upload the videos separately.')
  if (!files.length) return
  const ref = files[0].attachment
  const occurrences = messages.filter(uploaded).flatMap(x => x.content)
    .filter(b => b.type === 'file' && b.attachment.attachmentId === ref.attachmentId && b.attachment.name === ref.name).length
  return {ref, id: m.id, occurrences}
}
export function layout(w,h,frames,duration,light=false) {
  if (![w,h,frames].every(Number.isSafeInteger) || frames<2 || w<1 || h<1 ||
      w*h>67108864 || Math.max(w/h,h/w)>32 || !Number.isFinite(duration) || duration<=0)
    throw Error('Unsupported dimensions, duration or frame count for Cosmos video.')
  const n = Math.min(light?64:256, frames-frames%2, Math.max(2, 2*Math.round(duration*(light?2:4)/2)))
  const scale=Math.min(1, Math.sqrt(16777216/(w*h*n)))
  const width=Math.max(32,Math.floor(w*scale/32)*32)
  const height=Math.max(32,Math.floor(h*scale/32)*32)
  const indices=Array.from({length:n},(_,i)=>Math.round(i*(frames-1)/(n-1)))
  const tokens=width*height*n/2048
  if (tokens>8192) throw Error('Video exceeds the Cosmos pixel budget.')
  return {width,height,indices,tokens}
}
async function verifiedFile(store,ref) {
  const sha = /^sha256:([a-f0-9]{64})$/.exec(ref.attachmentId)?.[1]
  if (!sha || !Number.isSafeInteger(ref.bytes) || ref.bytes<=0 || !ref.name ||
      /[\/\\\x00-\x1f]/.test(ref.name) || /^\.{1,2}$/.test(ref.name)) throw Error()
  const home=resolve(process.env.DSH_HOME)
  const root=join(home,'attachments/v1')
  const leaf=join('files',sha.slice(0,2),sha,ref.name)
  const canonical=join('file-objects',sha.slice(0,2),sha)
  const path=store.fileHostPath(ref)
  const base=await realpath(home)
  if (path!==join(root,leaf) || await realpath(path)!==join(base,'attachments/v1',leaf) ||
      await realpath(join(root,canonical))!==join(base,'attachments/v1',canonical)) throw Error()
  const fh=await open(path, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK)
  try {
    const st=await fh.stat(), object=await lstat(join(root,canonical))
    if (!st.isFile() || !object.isFile() || st.uid!==process.getuid() || st.size!==ref.bytes ||
        st.ino!==object.ino || st.dev!==object.dev) throw Error()
    const key=[sha,st.ino,st.size,st.mtimeMs,st.ctimeMs].join(':')
    return {fh,key,sha,path}
  } catch(err) { await fh.close(); throw err }
}
// Give the decoder a verified, seekable descriptor only. No path, URL, playlist or external references.
const input=['-v','error','-protocol_whitelist','fd','-format_whitelist',
  'mov,matroska,webm,avi,mpegts,mpeg,flv,asf,ogg,mxf','-fd','3','-i','fd:']
async function run(tool,args,file,signal,max=32*1024*1024) {
  // Separate open descriptions prevent ffprobe's seeks from moving ffmpeg's input offset.
  const fh=await open(file.path,constants.O_RDONLY|constants.O_NOFOLLOW|constants.O_NONBLOCK)
  try {
    const st=await fh.stat()
    if([file.sha,st.ino,st.size,st.mtimeMs,st.ctimeMs].join(':')!==file.key) throw Error()
    return await new Promise((ok,fail)=>{
      signal?.throwIfAborted()
      const child=spawn(tool,args,{stdio:['ignore','pipe','ignore',fh.fd],
        signal, timeout:180000, killSignal:'SIGKILL',env:{PATH:process.env.PATH,LC_ALL:'C'}})
      const chunks=[]
      let size=0
      child.stdout.on('data',b=>{size+=b.length; if(size>max) child.kill('SIGKILL'); else chunks.push(b)})
      child.on('error',fail)
      child.on('close',code=>code===0 && size<=max ? ok(Buffer.concat(chunks)) : fail(Error()))
    })
  } finally {await fh.close()}
}
function splitJPEG(buf) {
  const out=[], end=Buffer.from([255,217])
  for(let i=0;i<buf.length;) {
    if(buf[i]!==255 || buf[i+1]!==216) throw Error()
    const j=buf.indexOf(end,i+2)
    if(j<0) throw Error()
    out.push(buf.toString('base64',i,j+2))
    i=j+2
  }
  return out
}
async function decode(file,signal,light,count=false) {
  const meta=JSON.parse(await run('ffprobe',[...input,'-select_streams','V:0',
    ...(count?['-count_frames']:[]),'-show_entries',
    'stream=index,width,height,nb_frames,nb_read_frames,avg_frame_rate,r_frame_rate,duration:stream_side_data=rotation:format=duration','-of','json'],file,signal,65536))
  const s=meta.streams[0]
  const total=Number(count?s.nb_read_frames:s.nb_frames)
  if(!count && !(total>=2)) return decode(file,signal,light,true)
  const rate=v=>{const [a,b]=String(v).split('/').map(Number);return a/b}
  const duration=Number(s.duration)||Number(meta.format.duration)||total/rate(s.avg_frame_rate)
  let fps=rate(s.avg_frame_rate)
  if(!(fps>0 && Number.isFinite(fps))) fps=rate(s.r_frame_rate)||total/duration
  if(!(fps>0 && Number.isFinite(fps))) throw Error()
  const swap=s.side_data_list?.some(x=>Math.abs(x.rotation)%180===90)
  const {indices,width,height,tokens}=layout(swap?s.height:s.width,swap?s.width:s.height,total,duration,light)
  const select="lt(selected_n,"+indices.length+")*eq(n,round(selected_n*"+(total-1)+"/"+(indices.length-1)+"))"
  const filter="select='"+select+"',scale="+width+':'+height+':flags=bicubic,setsar=1' 
  const jpeg=splitJPEG(await run('ffmpeg',['-nostdin','-threads','4',...input,
    '-map','0:'+s.index,'-an','-sn','-dn','-vf',filter,'-fps_mode','passthrough',
    '-c:v','mjpeg','-q:v','4','-pix_fmt','yuvj420p','-threads','2','-f','image2pipe','-'],file,signal))
  if(jpeg.length!==indices.length) {
    if(!count) return decode(file,signal,light,true)
    throw Error()
  }
  return {url:'data:video/jpeg;base64,'+jpeg.join(','),width,height,tokens,
    meta:{num_frames:-1, fps, frames_indices:indices,total_num_frames:total,duration}}
}
export function videoCache() {
  const cache=new Map()
  return async function prepare(store,ref,signal,light=false) {
    let file
    try {
      file=await verifiedFile(store,ref)
      signal?.throwIfAborted()
      const key=file.key+':'+light
      const hit=cache.get(key)
      if(hit && hit.expires>Date.now()) return hit.value
      const hash=createHash('sha256')
      for await (const buf of file.fh.createReadStream({autoClose:false,start:0,signal})) hash.update(buf)
      if(hash.digest('hex')!==file.sha) throw Error()
      const value=await decode(file,signal,light)
      const st=await file.fh.stat()
      if([file.sha,st.ino,st.size,st.mtimeMs,st.ctimeMs].join(':')!==file.key) throw Error()
      if(cache.size>=2) cache.delete(cache.keys().next().value)
      const entry={value,expires:Date.now()+600000}
      cache.set(key,entry)
      setTimeout(()=>{if(cache.get(key)===entry)cache.delete(key)},600000).unref()
      return value
    } catch {
      signal?.throwIfAborted()
      throw Error('Cosmos video validation or decoding failed. Upload a valid local video with at least two frames.')
    } finally { await file?.fh.close() }
  }
}
export function injectVideo(p,plan,video) {
  // Match only the exact DSH-generated handle for a validated receipt. Never derive a path from text.
  if(p.model!=='/workspace/model' || p.media_io_kwargs || !plan.handle) throw Error('Invalid Cosmos video payload.')
  let target, seen=0
  for(const m of p.messages) {
    const parts=typeof m.content==='string'?[{type:'text',text:m.content}]:m.content||[]
    for (const b of parts) {
      if(b.type==='video_url') throw Error('Duplicate native video.')
      if(m.role!=='user'||b.type!=='text')continue
      const n=b.text.split(plan.handle).length-1
      if(n){seen+=n;target=m}
    }
  }
  if(!target||seen!==plan.occurrences)throw Error('Ambiguous video attachment. Please upload the file in a new message.')
  const content=typeof target.content==='string'?[{type:'text',text:target.content}]:target.content
  const videoPart={type:'video_url',video_url:{url:video.url}}
  return {...p, messages:p.messages.map(m=>m===target?{...m,content:[...content,videoPart]}:m),
    media_io_kwargs:{video:video.meta}}
}
