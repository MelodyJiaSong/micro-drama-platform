from boards import *
def from_old(t):
 return (prev/(t+'.py')).read_text(encoding='utf-8-sig')
def place(k,s):txt(w/(k+'.py'),s)
s=from_old('publish').replace('from asset import *','from role import *')
s=s.replace("rows[k]['orig'],","rows[k]['orig'],rel(before(k)),").replace("path.replace('_arc_v5','_arc_v4')","path.replace('_arc_v6','_arc_v4')")
s=s.replace("elif 'ZL60.png' in path:","elif 'ZL75.png' in path or 'ZL60.png' in path:").replace("('zl60_','zl75_')","('zl60_','zl75_','ly45_')")
s=s.replace('ZL75 · 定妆原照','LY45 · 正脸与侧脸').replace('ZL75 定妆原照','LY45 正面与双侧面').replace('ZL75 · 试镜正侧背','LY45 · 全身正侧背').replace('ZL75 全身三视图','LY45 全身三视图').replace("key='zl75_'","key='ly45_'")
s=s.replace("'_arc_v5','_arc_v6'","'_arc_v6','_arc_v7'").replace("'ZL60','ZL75'","'ZL75','LY45'").replace('故事板 v6','故事板 v7')
s=s.replace('赵灵儿已选 ZL60。模型参考中可看定版表情与全身三视图。','赵灵儿采用 ZL75 原照。模型参考可查看定妆原照与试镜全身三视图。').replace('赵灵儿采用 ZL75 原照。模型参考可查看定妆原照与试镜全身三视图。\')','赵灵儿采用 LY45 正面与双侧面定妆照。模型参考可查看脸部与全身三视图。\')')
s=s.replace("for s in ['lock60/'","for s in ['lock75/','ZL75','zl75_','z75_','lock60/'")
s=s.replace('cast_v6.zip','cast_v7.zip').replace('cast_v5.zip','cast_v6.zip')
s=s.replace("sheet,view('front'),view('side'),view('back'),movie,src]+sorted(vdir.glob('ZL75_???.png'))","sheet,view('front'),view('side'),view('back'),movie,src,portrait]").replace("and 'ZL60'not in k","and 'ZL75'not in k and 'ZL60'not in k").replace("zo.write(src,'assets/ZL75.png')","zo.write(src,'assets/LY45.png')").replace("not any('ZL60' in k","not any('ZL75' in k")
s=s.replace("assert {k[3]for k in uses}=={k for k in chosen if rows[k]['n']==n}","assert {k[3]for k in uses}=={k[3] for k in read(prev/f'uses{n}.json')}")
place('publish',s)
for k in ['browserqa','through','qa']:place(k,from_old(k))
s=from_old('integrate').replace('from navigation import normalize','')
s=s[:s.index('def flip()')]+s[s.index('def planning()'):]
s=s.replace("  assert rel(frame) not in policy['assets']","  assert rel(frame) not in policy['assets']")
s=s.replace("  backup(refs);save(refs,[dict(path=rel(src),sha256=sha(src))])","  backup(refs);save(refs,[dict(path=rel(q),sha256=sha(q))for q in (src,w/'layout'/(f'b{idx:02}.png'))])")
s=s.replace("('为衔接人物视线，整格水平翻转。'if idx==2 else '')","''")
s=s.replace("for key in ('image','path','original')","for key in ('image','path','original')").replace("rows[k]", "rows[k]")
s=s.replace("normalize(n);translate(n)","translate(n)").replace("'_arc_v5','_arc_v6'","'_arc_v6','_arc_v7'").replace("'_arc_v6')for r","'_arc_v7')for r")
s=s.replace("and 'lock75/'in","and 'lockLY45/'in").replace("translate(b);t=card(b);setcard(t,True)","translate(b);t=card(b);setcard(t,True)")
s=s.replace("put(castweb,castweb.read_text(encoding='utf8').replace('_arc_v6','_arc_v7').replace('cast_v5.zip','cast_v6.zip'))","put(castweb,article(castweb.read_text(encoding='utf8'),True))")
s=s[:s.index("if __name__")]+"""if __name__=='__main__':
 for k in sys.argv[1:]:dict(planning=planning,secondary=secondary)[k]()
"""
place('integrate',s)
s=from_old('verify').replace('lock75/frames/','lockLY45/frames/').replace("'_arc_v6'in dest","'_arc_v7'in dest")
s=s[:s.index(' audit=')]+""" save(w/'release.json',dict(totals=totals,episodes=report))
if __name__=='__main__':verify()
"""
place('verify',s)
