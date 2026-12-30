from pathlib import Path
import sys,hashlib,json
W=Path(__file__).resolve().parent
B=W.parents[1]
D=B.parents[2]
sys.path.insert(0,str(B))
import walk,scout690
class Destination:
    parents=B.parents
    def __truediv__(self,s):return W/s
    def __fspath__(self):return str(W)
walk.w=W
scout690.w=Destination()
save=D/'0_research/game_capture/_internal/_internal/s020_s119/ch23/before370.rpg'
def sha(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def inputs():
 return {p.resolve().as_posix():sha(p) for p in [save,walk.p/'pal_rec.exe',B/'walk.py',B/'scout690.py',B/'pole.py',*(a for a in (walk.p/'run').iterdir() if a.suffix.lower() in ('.mkf','.msg') or a.name.lower()=='word.dat')]}
def route(name,seq):
 walk.run(name,seq,checkpoint=save,maps=(5,4))
if __name__=='__main__':
 before=inputs()
 (W/'inputs.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),'utf-8')
 route('doorA',['2','2','0','0','0','000','33','33','11','11','00','111','111','111','00'])
 route('doorB',['1','2','2','0','0','0','1','00','11','00','11','000','33','333','000'])
 scout690.sweep('yard',save,[],5,(95,17),lambda uv: 81<=uv[0]<=108 and 14<=uv[1]<=34)
 assert inputs()==before
 print('source hashes unchanged')
