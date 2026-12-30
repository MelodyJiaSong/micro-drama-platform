from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_continuous110';old=d/'previews/local_ep03_s8_five104c'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
p=d/'previews/ep03_s8_board108';b=read(p/'preview.json');z=read(old/'audio_preview.json');reg=read(d.parents[1]/'_internal/asset_registry.json');db={x['id']:x for x in reg['assets']}
q.mkdir(exist_ok=True)
assert sha(b['video'])==b['sha256']
sp.run(['ffmpeg','-loglevel','error','-y','-i',b['video'],'-vf',"split[a][b];[a]trim=end_frame=96[x];[b]trim=start_frame=101,setpts=PTS-STARTPTS,tpad=start=5:start_mode=clone[y];[x][y]concat=n=2:v=1:a=0,settb=1/24,setpts=N,fps=24,tpad=stop_mode=clone:stop=2,trim=end_frame=360",' -c:a'.strip(),'copy','-c:v','libx264','-crf','14','-movflags','faststart',q/'peach.mp4'],check=True)
print(b['version'],b['editVersion'],b['title'],b['tagline']);print([round(i['end']*24) for i in b['items']]);print(read(d/'_internal/scene_shots/local/ep03_s8.json')['variants'][0]['backgrounds'][:1]);print(z['seedance']['groups'][0]['shots'][0]['staging'])


