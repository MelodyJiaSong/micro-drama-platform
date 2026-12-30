from playreview import root,M,C,cues,getV
import urllib.request, urllib.error, json, datetime, sys
sys.path.insert(0,str(M))
from playcheck import link
d={}
for cue in cues:
    for v in ('color','white'):
        f=getV(cue)/(v+'.mp4')
        target=link(f)
        try:
            req=urllib.request.Request(target,headers={'Range':'bytes=0-47'})
            with urllib.request.urlopen(req,timeout=8) as fp:
                with f.open('rb') as local: check=fp.read(48)==local.read(48)
                info={'code':fp.status,'content':fp.getheader('Content-Type'),'same48':check}
        except urllib.error.HTTPError as e:info={'code':e.code}
        except (TimeoutError,urllib.error.URLError) as e:info={'error':type(e).__name__}
        d[cue+v]=info
        print(cue,v,info,flush=True)
        if 'error' in info:break
(root/'http.json').write_text(json.dumps(dict(at=datetime.datetime.now().astimezone().isoformat(),results=d),indent=2),encoding='utf8')
