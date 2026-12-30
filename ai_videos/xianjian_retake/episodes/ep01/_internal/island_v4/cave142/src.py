from pathlib import Path
import json,sys,hashlib,subprocess as sp,os,shutil
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];p=d/'previews';g=d.parents[1]/'0_research/game_capture/_internal';q=p/'ep03_peach142';q.mkdir(exist_ok=True)
b=w.parent/'cave141'
def read(f):return json.loads(f.read_text('utf8'))
def dump(f,x):f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
def run(*args):return sp.check_output(['ffmpeg','-v','error','-nostdin','-y',*map(str,args)])
cuts=list(zip('2 4 5 6 6b 8 8b 9 9b 14 14b 15 16 17 21 22'.split(),[1,62,110,169,209,322,371,462,504,909,950,1027,1086,1126,1430,1520],[61,109,168,204,246,370,409,503,538,949,1026,1085,1125,1169,1519,1571],[21,86,136,187,218,343,385,483,517,930,993,1056,1100,1143,1499,1551]))
if __name__=='__main__':
 for j,(_,a,z,f) in enumerate(cuts,1):shutil.copyfile(b/f'edition/f{f:04}.jpg',w/f's{j:02}.jpg')
 for i,pat in enumerate(['s%02d.jpg','%02d.png']):
  run('-start_number',[1,4][i],'-i',w/pat,'-vf','scale=280:-2,tile=4x4','-frames:v',1,w/f'm{i}.jpg')
 print([sha(w/f'{i:02}.png')[:12] for i in range(4,17)])
