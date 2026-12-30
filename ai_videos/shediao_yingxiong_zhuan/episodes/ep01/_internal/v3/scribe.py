"""经服务端送远程 ASR。只作实听的补充，绝不把器乐轨的检测当配音通过。"""
from edition import *
sys.path.insert(0,str(R))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
client=MediaClient()
def asr(p,name):
 log=RequestLog(E/'cue/_internal/v3/qc')
 folder=E/'cue/_internal/v3/qc'/name;folder.mkdir(exist_ok=True,parents=True)
 out=folder/'scribe.json';req=folder/'submit.json'
 if req.exists():
  old=get(req);assert old['sha256']==sha(p)
  print('本次材料已登记。请检查原结果。');return
 auth='用户要求第一集完整配音与声音质检，允许音频消耗积分。仅对该集本地混音进行远程转写核对。'
 args=['transcribe','--audio',rel(p),'--out',rel(out),'--authorization',auth]
 doc=dict(module='creation',argv=args,sha256=sha(p))
 dump(req,doc)
 try:
  ret=log.invoke('media_generation_service','POST /v1/provider/creation/cli',doc,lambda:client.provider_cli('creation',args))
  dump(folder/'status.json',ret);print('status',ret.get('returncode'),out.is_file(),str(ret.get('stdout'))[:180])
  if out.is_file():print('examined',str(get(out))[:250])
 except Exception as e:
  write(folder/'issue.txt',str(e)[:1100]);print(str(e)[:430])
if __name__=='__main__':
 p=V/sys.argv[1];assert p.is_file()and p.resolve().parent==V
 asr(p,sys.argv[2])
