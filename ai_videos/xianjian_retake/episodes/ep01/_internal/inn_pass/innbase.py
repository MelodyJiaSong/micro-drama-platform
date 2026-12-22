from live_plan import *
import screen,math,time
from tools import reference_use
from screen import ffcmd
d=Path(__file__).resolve().parent
base1=t/'edit';activeFilm=ep/'previews/s1_stride_cut'
book=read(bp);sc2=read(pp)['content']['scenes'][1]
src2=ep/'previews/x48_review_s2';src01=folders[1];src02=ep/'previews/x48_review_s7_s16'
def page(f):return read(f/'audio_preview.json')
def park(f):
 q=d/'before'/f.relative_to(drama)
 if not q.exists():q.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,q)
 return q
def p2(k):return ep/'scenes/s2'/('groups' if '_g'in k else 'shots')/k.split('_')[-1]/'资料包'
def grid(paths,key,w=272,h=156,cols=4):
 show(paths,'inn_pass_'+key,w,h,cols)
 shutil.copy2(delta/('inn_pass_'+key+'.jpg'),d/(key+'.jpg'))
def sheet(f,key,start,duration,rate,w=255,cols=4):
 screen.work=d;screen.sheet(f,key,rate,start,duration,w,cols)
auth='同时帮我validate scene2的preview，确保都更新过了，如果没问题，就直接生成视频。'
if __name__=='__main__':
 scene2=page(src2)
 grid([root/i['image'] for i in scene2['items']],'prev')
 paths=[]
 for j in sc2['groups']:
  for ref in j['refs']:
   if ref['kind']=='image'and root/ref['path']not in paths:paths.append(root/ref['path'])
 grid(paths,'assets',314,212)
 for i,(a,b)in enumerate([(37,50),(53,72),(72,97)]):sheet(base1/'s1_stride_cut.mp4','neck'+str(i),a,b-a,2,238,6)

