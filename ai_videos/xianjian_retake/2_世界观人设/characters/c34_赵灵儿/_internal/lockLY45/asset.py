from boards import *
from urllib.parse import quote
from tools import shot_pack,reference_use
import zipfile,io,csv
role=li.name
c=li;d=show
host='http://127.0.0.1:8766'
def media(f):return host+'/api/media?path='+quote(rel(f))
def link(n):return '/episode-preview?path='+rel(new(n))+'&audio=1'
def stamp(f):return int(Path(f).stat().st_mtime*1000)
def ref(f,name):
 assert f.is_file(),f
 return dict(path=rel(f),label=name)
def view(k):return li/'views'/f'{role}_{k}.png'
sheet=view('views')
castweb=p/'arc_v4_cast/index.html'
casting=chars/'_internal/casting/G189'
vdir=li/'赵灵儿表情对照第八轮'
movie=li/(role+'_turntable.mp4')
home=host+'/drama?drama=ai_videos/xianjian_retake&deck=locals&id=c34'
speech=w/(role+'_ZL75.mp3')
def put(f,s):backup(f);txt(f,s)
def commit(f,obj,pretty=None):
 prevtext=f.read_text(encoding='utf8') if f.exists() else ''
 if pretty is None:pretty=2 if prevtext.startswith('{\n  "')else 1 if prevtext.startswith('{\n "')else 0
 out=json.dumps(obj,ensure_ascii=False,indent=pretty)if pretty else json.dumps(obj,ensure_ascii=False,separators=(',',':'))
 if prevtext.strip()!=out:put(f,out+'\n')
def updateobj(f,func):
 before=sha(f);obj=read(f);func(obj);assert sha(f)==before,f;commit(f,obj)
