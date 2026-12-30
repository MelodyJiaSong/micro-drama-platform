from pathlib import Path
M=Path(__file__).parent;N=M.parent/'lotus_cine117'
def get(n):return (N/n).read_text("utf8")
def save(n,s):(M/n).write_text(s,"utf8")
s=get('core.py').replace('ep03_lotus_cine117','ep03_lotus_full118').replace('pilot.blend','full.blend').replace('==30','==95').replace('range(4)','range(1)')
s=s[:s.index(' sub=')]+''' return H/('geoB' if geo else 'cine')/f'f{i:04}.png'
def encode():
 src=V/'_internal/mix.m4a'
 write(H/'sound.json',dict(source=src.as_posix(),sourceSha256=sha(src),segments=segments,frames=track['frames'],fps=24,sha256=sha(src)))
 common=['-map','1:a','-c:v','libx264','-threads','5','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-g','24','-c:a','copy','-movflags','+faststart']
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','6','-framerate','24','-start_number','1','-i',str(H/'both'/'f%04d.png'),'-i',str(src),'-filter_complex','[0:v]split[a][b];[a]crop=960:540:0:0[main]','-map','[main]',*common,str(H/'review.mp4'),'-map','[b]',*common,str(H/'paired.mp4')],check=True)
def stills():
 import cv2,numpy as np
 for d in ['cine','geoB']:(H/d).mkdir(exist_ok=True)
 proof=[]
 for r in shots:
  for f in {r['a'],r['b'],r['mid']}| (set(range(3566,3575)) if r['n']==71 else set()):
   a=cv2.imread(str(H/'both'/f'f{f:04}.png'))
   for i in range(2):assert cv2.imwrite(str(pp(f,i)),a[:,960*i:960*(i+1)],[cv2.IMWRITE_PNG_COMPRESSION,1])
   if f==r['mid']and r['n'] in (6,21,26,35,43,66,88,93):
    proof.append(cv2.resize(a,(1280,360),interpolation=cv2.INTER_AREA))
 assert cv2.imwrite(str(U/'comparison.jpg'),np.concatenate(proof))
if __name__=='__main__':
 if 'stills' not in sys.argv:encode()
 if 'encode' not in sys.argv:stills()
'''
save('core.py',s)
save('check_pair.py',get("check_pair.py").replace("1680","4943").replace("1681","4944").replace("-70)","-4943/24)").replace('941,951','3566,3575').replace("assert j==30","assert j==95"))
s=get('metadata.py').replace('pilot.blend','full.blend').replace('双层预演117','双层预演118').replace('角度说明','角度说明')
s=s.replace('def assets():','''layout116=read(H.parent/'lotus_space116/calibration.json')
for r in layout116['shots']:
 n=r['index']
 if n not in notes:
  v0=r['view']
  label={3:'跟拍远景',12:'俯拍全景',13:'脚步特写',16:'试探近景',21:'高位全景',25:'持锤中景',26:'锤击特写',35:'换叶全景',36:'侧拍全景',37:'大远景',39:'大远景',43:'临台全景',46:'铭文特写',47:'仰拍近景',49:'莲子特写',50:'病榻近景',52:'俯拍远景',55:'隔水远景',66:'取符特写',68:'大远景',77:'倒影近景',79:'铭文特写',80:'莲蓬特写',93:'石碑近景',95:'背侧中全景'}.get(n,r['size'])
  pos={14:'四砖仍暗，台外只有开阔水面',47:'白玉像高于少年，取脸和身后光轮',64:'少年立在第五尊石像旁，右手举起带裂纹的短柄',43:'从褐叶望去，白玉像立在水面前方的八角石台上',46:'镜头正对石座下的铭板，字只在审看层显示，实拍字样为「苦海无涯，回头是岸」',50:'回忆中卧于枕上的是婶婶，水阵里的少年不入画',55:'近岸脚下到对面石台之间是深水，无法直接迈过',77:'隔水望向白玉台，水面能看到白玉像的倒影',79:'闪回石座铭板，画面重心在下面一行「回头是岸」',80:'闪回同一只空莲蓬，白莲子已被取走',93:'石碑在少年前侧，四字自上而下读作「仙灵洞天」'}.get(n,r['event']or ref['items'][n-1]['detail'])
  notes[n]='|'.join([label,pos,v0['support']])
def assets():''')
s=s.replace("contacts={'少年':support}","contacts={('婶婶' if n==50 else '少年'):support}").replace("changes={'少年':pos}","changes={('婶婶' if n==50 else '少年'):pos}")
s=s.replace("if n in (4,5,69):chapters.append(dict(id=item['chapter'],t=item['t'],title={4:'出林',5:'试踩与折返',69:'断锤升桥'}[n]))","if not chapters or chapters[-1]['id']!=item['chapter']:chapters.append(copy.deepcopy(next(x for x in ref['chapters'] if x['id']==item['chapter'])))")
s=s.replace('第 3 集 · 荷叶水阵 · 三维预演','第 3 集 · 荷叶水阵 · 完整双层三维预演').replace('选段试映，沿用原混音。切换画面保留播放位置。第三段省去中途折返，从断锤直接接回八角台。','出林至桃林水声，六段共 95 镜。切换电影预演、几何走位与逐镜参考时保留播放进度。').replace('duration=70,','duration=track["frames"]/24,')
save('metadata.py',s)
s=get('deliver.py').replace('pilot.zip','full.zip').replace('pilot.blend','full.blend').replace('30 个摄影机','95 个摄影机').replace('three-cuts.mp4 用三个动作快速对比两层。','paired.mp4 左边是审看层，右边是同帧走位层。').replace("z.write(U/'three-cuts.mp4','three-cuts.mp4')","z.write(H/'paired.mp4','paired.mp4')").replace("sha(U/'three-cuts.mp4'),",'').replace('1 1680','1 4943')
s=s.replace("z.write(H/'track.json','_internal/track.json')","z.write(H/'track.json','track.json');z.write(H/'contact.json','_internal/contact.json')")
s=s.replace('在 Windows 终端','播放器采用从 Blender 工程导出的三维网格和逐帧变换，通过实时光栅渲染。水面反射、色调与阴影为预演效果。使用下面的 Blender 原生渲染命令时材质和灯光表现会有差别。在 Windows 终端')
s=s.replace("z.write(H/'opt.py'","for code in ['export.py','main.vert','main.frag','raster.py']:z.write(H/code,code)\n  z.write(H/'opt.py'")
s=s[:s.index("  '## 本次选段")]+"  '## 审看范围','', '从出林、试叶、寻六像、回头辨路，直到升桥后走入桃林。沿用有声剪辑的时间，换水道与路程保留跳切。角色是三维替身，表情、手指和衣料动力学没有精修。','',\n"+s[s.index("  '## 机位索引"):]
s=s.replace("s=s[:start]","s=s[:start]")
s=s.replace("id='s35-s37',title='荷叶水阵 · 双层三维预演'","id='s33-s34',title='荷叶水阵 · 完整双层三维预演 · 95 镜'").replace("s.index('ep03_lotus_space116'","s.index('ep03_lotus_cine117'").replace('.p117','.p118')
s=s.replace("('最后一锤','s37','st3')","('白玉观音','s36','st1'),('最后一锤','s37','st4')").replace("('机关升桥','s37','st27')","('机关升桥','s37','st27'),('走入桃林','s38','st1')")
save('deliver.py',s)
s=get('checkweb.py').replace('lotus_cine117','lotus_full118').replace('==[1920,540,70]','[:2]==[1920,540]').replace('477/24','1441/24').replace('-53.675','-178.75').replace('105000','145000').replace('playbackRate=1','playbackRate=2').replace('[.37,1,False','[.37,2,False').replace('25,27,30','25,27,30,43,50,72,86,95')
save('checkweb.py',s)
