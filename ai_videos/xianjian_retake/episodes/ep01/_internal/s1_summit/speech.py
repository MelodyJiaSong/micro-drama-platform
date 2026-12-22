from screen import *
def short(k):
 d=work/'transcripts';d.mkdir(exist_ok=True)
 target=d/(k+'.json')
 if target.exists():return
 inp=clip(k)if k.startswith('g') else work/'edit/s1_summit_cut.mp4'
 key=k+'_compact'
 src=d/(key+'.mp3')
 if not src.exists():ffcmd('-y','-i',inp,'-vn','-ar','16000','-ac',1,'-b:a','32k',src)
 req=d/(key+'.start.json');dest=d/(key+'.json')
 if not req.exists():
  save(req,dict(original=rel(inp),video=sha(inp),audio=sha(src),stamp=stamp(),comment='对响应为 HTTP 409 curl 55 reset 的转写改用小体积音频核对，视频不重提。'))
  argv=['transcribe','--audio',str(src),'--out',str(dest),'--authorization','本场已授权。远程核对本次第一场拍摄对白。']
  invoke('creation transcribe compressed',dict(argv=argv,original=rel(inp),sha=sha(src)),lambda:MediaClient().provider_cli('creation',argv))
 if not dest.exists():return
 p=read(dest)
 assert p.get('http_status')==200 and p['source_sha256']==sha(src)
 if not target.exists():shutil.copy2(dest,target)
 print(k,p['actual_transcription']['text'][:180])
if __name__=='__main__':
 with ThreadPoolExecutor(2)as pool:list(pool.map(short,sys.argv[1:]))

