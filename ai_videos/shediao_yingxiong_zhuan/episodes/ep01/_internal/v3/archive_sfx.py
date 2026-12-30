"""仅收集可明确从原页验证 CC0 的公开既有声音录音。不含音乐、台词或任何生成服务。"""
from edition import *
from urllib.request import Request,urlopen
from urllib.parse import urlsplit
from html import unescape
from datetime import datetime,timezone
sys.path.insert(0,str(R))
from tools.service_request import RequestLog
W=E/'cue/_internal/v3/field';W.mkdir(exist_ok=True,parents=True)
log=RequestLog(W)
def request(uri,cap):
 def take():
  with urlopen(Request(uri),timeout=40)as req:
   if urlsplit(req.url).hostname not in ['freesound.org','cdn.freesound.org']:raise ValueError('站点发生改变')
   chunk=req.read(cap+1)
   if len(chunk)>cap:raise ValueError('过长')
   return chunk
 body=log.invoke('Freesound','GET 既有录音或授权页',dict(url=uri,usage='首集预演现场声，来源页 CC0 限定'),take)
 return body
def fetch(e):
 k,r=e;url=r['url'];number=str(r['number'])
 doc=W/k
 filename=doc/'original.mp3';stamp=doc/'receipt.json'
 if stamp.exists():
  assert filename.is_file()and sha(filename)==get(stamp)['sha256']
  return
 assert re.fullmatch(r'https://freesound.org/people/[^/]+/sounds/'+number+'/',url)
 doc.mkdir(exist_ok=True)
 try:
  source=request(url,1600000);h=source.decode('utf8')
  license=re.findall('https?://creativecommons.org/[a-z0-9/.-]+',h)
  assert license and set(u.split('.org/')[-1].strip('/')for u in license)=={'publicdomain/zero/1.0'},license[:2]
  link=re.search(r'https://cdn.freesound.org/previews/\d+/'+number+r'_\d+-hq\.mp3',h)
  assert link is not None,'缺少公开高码率素材';uri=link.group(0)
  title=unescape(re.search(r'<title>(.*?)</title>',h,re.S).group(1)).strip()
  assert not re.search(r'\b(song|tune|music|theme|cover|melody|score|piano)\b',title,re.I),title
  b=request(uri,16*1024*1024)
  assert b[:3]==b'ID3' or b[:1]==b'\xff'
  temp=doc/'inspection.mp3';temp.write_bytes(b)
  im=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',temp]))['streams'][0]
  assert im.get('codec_type')=='audio'and int(im['sample_rate'])>=32000
  sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-i',temp,'-vn','-f','null','-'],check=True)
  temp.replace(filename)
  stampinfo=dict(id=number,title=title,page=url,artist=url.split('/')[4],source_sha256=hashlib.sha256(source).hexdigest(),license=license[0],url=uri,description=r.get('title'),sha256=sha(filename),file=rel(filename),seconds=float(im['duration']),rate=int(im['sample_rate']),channels=int(im['channels']),bitrate=int(im.get('bit_rate',0)),utc=datetime.now(timezone.utc).isoformat())
  dump(stamp,stampinfo)
  print(k,round(stampinfo['seconds'],2),im['channels'],title[:72],flush=True)
 except Exception as error:
  print('未收录',k,str(error)[:110],flush=True)
  write(doc/'issue.txt',str(error)[:500])
if __name__=='__main__':
 items=get(V/sys.argv[1])
 import time
 for i,r in enumerate(items.items()):
  if (W/r[0]/'receipt.json').exists():continue
  if i:time.sleep(13)
  fetch(r)
