from ovalstory import *
F=U/'blender'
def publish_movie():
 p=Z/'audio_preview.json'
 d=rd(U/'selection.json');data=rd(p);cur=sha(p)
 assert data['title']==title and not(d['allow_submission'] or d['motion_refs'] or d['video_refs'])
 assert [k['id']for k in d['candidates']]==['K01','K04','K09','K11','K14']
 for k in d['candidates']:assert sha(R/k['src'])==k['sha']
 scene=F/'Thorn.blend';vid=F/'motion.mp4'
 h=sha(vid);assert rd(F/'decoded.json')['sha']==h
 preview=Z/f'motion_{h[:12]}.mp4'
 shutil.copyfile(vid,preview)
 beats=[
 (0,'林道有伏兵','人从树下走出来。近处和石头旁各有一只小叶妖。'),
 (62,'横刀接扑','第一只扑向胸口，刀横过来接住它，另一只绕向树根。'),
 (101,'借树避开','退到树背面，第二只扑空。看树干能否挡住它的来路。'),
 (154,'挡开后还击','出树后先格挡，趁它落下时劈中第一只。'),
 (195,'低扑与追刀','另一只贴地抢进，后让半步，再上前一刀。'),
 (242,'树后又有响动','两处碎叶落定，大妖在路的另一头现身。'),
 (295,'第一鞭','大妖留在远端，藤梢甩到刀上。'),
 (342,'风咒逼退','卷叶从右向左，人被打退到树边，重新站稳。这里仅标方向与受击时机。'),
 (436,'跃起追击','风停后大妖从远处扑来，横刀顶回去。'),
 (477,'近身第二鞭','落地又甩出一记短鞭，挡开后才有破绽。'),
 (499,'反击','趁主根露出来压低刀锋，叶甲倒下。'),
 (534,'归于平静','留一点喘息，确认前方还能走。')]
 cue=[dict(t=n/24,end=beats[i+1][0]/24 if i+1<len(beats)else 24,title=l,detail=x) for i,(n,l,x)in enumerate(beats)]
 licenseText='动作节选并改编自 Das Morton《Iaido 2.webm》（CC BY 4.0）和 ColoradoKarateClub《Kihon for the 6th kyu test.ogv》（CC BY 2.0）。截取关节运动，重定向到 Blender 骨骼，重新编排交手、落脚和挥刀。人体基础网格来自 MakeHuman / MPFB（CC0）。'
 readme='''林中突围 · Blender 5.2.3 LTS · 动作试演
打开 Thorn.blend，用空格键播放。相机视角按小键盘 0 切换。时间线第 1 至 576 帧，每秒 24 帧，镜头已设好。独立工程不依赖外部 FBX。带游戏曲和打击音的版本是 motion.mp4，工程内只放动作，不含混音。
本次使用穿黄衣的动作替身，只看路线、速度和攻防节奏。飞叶标记风咒走向。不要把这条试演交给模型当参考。正式形象、表演与特效另定。

'''+'\n'.join(f'{n/24:05.2f}秒  第{n+1}帧  {l}  {x}'for n,l,x in beats)+'\n\n'+licenseText+'''
https://commons.wikimedia.org/wiki/File:Iaido_2.webm
https://creativecommons.org/licenses/by/4.0/
https://commons.wikimedia.org/wiki/File:Kihon_for_the_6th_kyu_test.ogv
https://creativecommons.org/licenses/by/2.0/
动作替身衣装、叶妖和场景为本次试演制作。音乐与音效沿用项目内原游戏素材，仅限内部审看。
'''
 (F/'README.txt').write_text(readme,'utf-8-sig')
 archive=Z/'blender_24s.zip';tmp=archive.with_suffix('.tmp')
 with zipfile.ZipFile(tmp,'w')as a:
  for x in [scene,vid,F/'README.txt']:a.write(x,x.name)
 with zipfile.ZipFile(tmp)as a:assert a.testzip()==None
 tmp.replace(archive)
 data['downloads']=[t for t in data['downloads']if t['file']!=archive.name]+[dict(label='下载 Blender 工程与视频',file=archive.name)]
 data['motionStudy']=dict(label='Blender 动作版',approved=False,title='林中突围 · Blender 动作预演',description='24 秒 · 黄衣替身只演走位和交手，风效只标方向。仅供审看，不上传模型。可在「故事板」上方下载工程与视频。',fps=24,clips=[dict(label='林战全段',note='点击下方节点跳转，暂停后可逐帧看交手。',video=rel(preview),duration=24,items=cue)])
 data['notes']=[x for x in data['notes']if x['title']!='动作试演来源']+[dict(title='动作试演来源',items=[licenseText,'来源及许可链接见工程包 README.txt。混音使用项目里的游戏战斗曲和游戏音效。'])]
 v=hashlib.sha256((h+sha(Z/'grove_16.zip')+sha(scene)).encode()).hexdigest()[:12]
 data['editVersion']=v
 t=p.with_suffix('.tmp');wr(t,data);assert sha(p)==cur;t.replace(p)
 d['main']=d['main'].split('&v=')[0]+'&v='+v
 d.update(board=sha(p),motion=d['main'].replace('&audio=1','&audio=1&view=motion'),motionSha=h,blendSha=sha(scene),archiveSha=sha(archive))
 wr(U/'selection.json',d)
 print(d['motion'],preview.name,archive.stat().st_size)
if __name__=='__main__':publish_movie()
