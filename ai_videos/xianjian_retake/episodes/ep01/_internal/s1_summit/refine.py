from editing import *
import shutil
before=stage/'first'
before.mkdir(exist_ok=True)
for f in ['edl.json','join.txt','join24.txt','s1_summit_cut.mp4','qc.json','qc.log','picture.mp4','speechcheck.json']:
    if not (before/f).exists():shutil.copy2(stage/f,before/f)
ed=read(before/'edl.json')
import copy
orig=(before/'join.txt').read_text(encoding='utf8').splitlines()
C=Cut();C.files=ed['sources']
rows=ed['edits'];marks={x['shot']:x for x in ed['marks']}
def adjust(idx,ii,oo,start=None,end=None):
    r=rows[idx];s=r['start'] if start is None else start;e=r['end'] if end is None else end
    r['filters']=re.sub(r'trim=start_frame=\d+:end_frame=\d+,setpts=\(PTS-STARTPTS\)\*\d+/\d+',f'trim=start_frame={ii}:end_frame={oo},setpts=(PTS-STARTPTS)*{e-s}/{oo-ii}',r['filters']).replace("trim=end_frame="+str(r['end']-r['start']),"trim=end_frame="+str(e-s))
    r.update(srcIn=ii,srcOut=oo,start=s,end=e)
def move(idx,delta,first=0,x=.5,y=.5):
    r=rows[idx];n=r['end']-r['start']-first
    r['filters']+=f",scale=2560:1440:flags=bicubic,format=yuv444p,zoompan=z='1+{delta}*max(0,on-{first})/{n}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d=1:s=1280x720:fps=24,format=yuv420p"
adjust(8,429,531,end=688)
move(8,.17,85,.505,.6)
rows[8]['why']+='剪在飞入洞口的剪影还悬空的瞬间，去掉空洞与水花。'
adjust(9,0,107,start=688)
rows[9]['why']+='多留岩壁逼近的时间。'
marks['st34'].update(t=677/24,photoAt=683/24)
marks['st25'].update(t=688/24,photoAt=30.47)
adjust(12,260,326)
marks['st40']['photoAt']=37.24
rows[12]['why']+='袖口只掠过，不压住醒来的节奏。'
rows[18]['filters']=rows[18]['filters'].replace('1+-0.0*','1+0.115*')
move(25,.105,0,.47,.54)
# Cut while the second wave is still crossing, to the pursuer in the same wide shot.
adjust(6,151,182,end=493)
adjust(7,255,284,start=493,end=524)
rows.insert(8,copy.deepcopy(rows[7]));orig.insert(8,orig[7])
adjust(8,296,358,start=524,end=586)
rows[8]["why"]="提前切到崖壁。去掉手和风刃重叠和姿态突变的十二帧，撞击声与紫光击中岩檐同拍。"
rows[6]["why"]="第二击的光还在掠过镜头时切出，去掉收袖的空拍。"
rows[7]["why"]="先见逍遥回头、躲闪。在他的手伸直前切到岩壁。"
marks["st32"].update(photoAt=22.13,t=524/24)
# Use the bottom of the very same shot of the seated young man, not his later boot.
rows[16]["key"]="g4"
adjust(16,459,480)
rows[16]["filters"]=rows[16]["filters"].replace('crop=984:552:145:111','crop=582:328:492:392').replace('zoom)*0.32','zoom)*0.42')
rows[16]["why"]="沿用他坐在地上的同一个镜头，切到手扶床沿和松出的木楔。出门时才修。"
indices=[6,7,8,9,10,13,16,19,26]
with ThreadPoolExecutor(max_workers=3)as pool:
    for i,f in zip(indices,pool.map(C.piece,[rows[i]for i in indices])):
        orig[i]="file '"+f.name+"'"
(stage/'join.txt').write_text('\n'.join(orig)+'\n',encoding='utf8')
save(stage/'edl.json',ed)
import alignfps
def digest(f):return hashlib.sha256(ffcmd('-i',f,'-map','0:a:0','-c:a','copy','-f','adts','-')).hexdigest()
movie=stage/'s1_summit_cut.mp4';prior=before/movie.name
s=read(before/'speechcheck.json')
assert digest(movie)==digest(prior) and s['movie']==sha(prior)
s.update(movie=sha(movie),same_audio_as=sha(prior),audio_sha=digest(movie))
save(stage/'speechcheck.json',s)
import qc_edit
qc_edit.check(movie)
