from pathlib import Path
H=Path(__file__).parent;M=H.parent/'lotus_full118'
def get(n):return (M/n).read_text('utf8')
def put(n,s):(H/n).write_text(s,'utf8')
s=get('core.py').replace('ep03_lotus_full118','ep03_lotus_seed119')
s=s.replace('if __name__',"""def remux(src,ad,dest):
 subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(src),'-i',str(ad),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(dest)],check=True)
if __name__""")
s=s.replace("if 'stills' not in sys.argv:encode()","if 'stills' not in sys.argv:encode()").replace("(6,21,26,35,43,66,88,93)","(6,29,30,31,33,34,66,88)")
put('core.py',s)
s=get('metadata.py')
s=s.replace("def assets():",'''notes[30]='手部特写|从莲蓬带到掌心，白点是摘下的雪莲子。掌心抬到眼前，保留空孔作对照|裂柱南侧褐叶'
notes[31]='中近景拉至全景|先看他低头端详，跟住右手收进右后胯包的动作，再拉开看褐叶绕过裂柱|绕柱褐叶'
notes[33]='过肩近景|先重复摘取前的构图，再从空孔向上移到裂缝里夹着的粉色花瓣|裂柱南侧褐叶'
notes[34]='侧面中景|手从空莲蓬收回，摸到右后方的包，目光转向来路|裂柱南侧褐叶'
overrides.update({
29:'他俯下身，一颗饱满的雪莲子露在莲蓬中央。右手伸近，指尖刚碰到它。',
30:'他摘出最后一颗雪莲子，摊在掌心，惊奇地低声说「这么大的雪莲子？」',
31:'他瞧着手里的雪莲子，神色一软，轻声说「留着，给婶婶。」右手把它轻轻放进布包。褐叶带着他绕过柱子。',
32:'褐叶拐了几道弯。又一朵莲蓬映入眼帘，他习惯性地探手去摘。',
33:'指尖摸了个空。他一愣，疑惑道「咦？空的？」手停在空孔上方，顺着裂纹看见熟悉的粉色花瓣。',
34:'他摸了摸刚装进雪莲子的右胯包，回头看向来路，懊恼地低声说「怎么又绕回来了？」'})
def assets():''')
s=s.replace("   home=F/gid",'''   if n in (30,31,33):
    template=ref['seedance']['groups'][33]
    voice=copy.deepcopy(next(x for x in template['inputs'] if x['kind']=='audio'))
    assert all(x['kind']!='audio'for x in g['inputs'])
    g['inputs'].append(voice)
    g['prefix']=g['prefix'].replace('。造型图只取外观','，李逍遥 · 声线@音频1。造型图只取外观')
    g['suffix']=template['suffix']
   home=F/gid''')
s=s.replace("target=put(source,upload/Path(file['path']).name)","target=put(source,upload/(('%02d_audio1.mp3'%(i+1))if file['kind']=='audio' else Path(file['path']).name))")
s=s.replace("   pr=home",'''   if 28<=n<=34 or n in (49,51,80):
    g['prefix']=g['prefix'].replace('白点是莲子','白点是雪莲子')
   if n==33:g['prefix']=g['prefix'].replace('白点是雪莲子，深色圆孔是取籽后留下的空位。','莲蓬已空，中央只留一个深色空孔。')
   if n==31:g['prefix']+='\\n画面里的这一颗从上一镜掌心接来，收好后再离开。'
   pr=home''')
s=s.replace("   items.append(item)","""   if 29<=n<=34:item['title']=' · '.join(item['title'].split(' · ')[:2]+[{29:'莲蓬里最后一颗',30:'这么大的雪莲子？',31:'留着，给婶婶',32:'又见莲蓬',33:'空的？',34:'绕回来了'}[n]])
   items.append(item)""")
s=s.replace('双层预演118','双层预演119').replace('第 3 集 · 荷叶水阵 · 完整双层三维预演','第 3 集 · 荷叶水阵 · 雪莲子与空莲蓬').replace('出林至桃林水声，六段共 95 镜。','出林至桃林水声，共 95 镜。第 29–34 镜更新了摘莲子和认路的反应。')
put('metadata.py',s)
s=get('deliver.py').replace("id='s33-s34',title='荷叶水阵 · 完整双层三维预演 · 95 镜'","id='s35-s38',title='荷叶水阵 · 雪莲子 · 完整 95 镜'").replace("s.index('ep03_lotus_cine117'","s.index('ep03_lotus_full118'").replace(".p118",".p119").replace("('试踩荷叶','s34','st3'),('摘子折返','s34','st30')","('摘雪莲子','s34','st30'),('认出空莲蓬','s34','st36'),('试踩荷叶','s34','st3')")
put('deliver.py',s)
