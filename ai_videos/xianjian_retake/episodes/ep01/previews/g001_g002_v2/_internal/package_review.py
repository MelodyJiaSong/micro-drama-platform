"""Package only review media, without logs, API data, manifests or game saves."""
from produce import *
import html,csv,io,zipfile
esc=html.escape
preview=read(P/'audio_preview.json')
HD=P/'G001-G002-stills.zip'
ZIP=P/'G001-G002-review.zip'
tag='木头剑与五百文'
def stamp(t):
    ms=round(t*1000)
    return f'{ms//60000:02}:{ms//1000%60:02}.{ms%1000:03}'
def package(dest,paths,docs):
    temp=HERE/(dest.name+'.tmp')
    files={}
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_STORED) as z:
        for k,v in docs.items():
            assert k not in files
            files[k]=hashlib.sha256(v).hexdigest()
            z.writestr(k,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=3)
        for k,p in paths.items():
            assert k not in files and p.is_file() and p.is_relative_to(D)
            assert not k.startswith('/') and '..' not in k and p.suffix in ('.mp4','.png','.html','.md','.vtt','.m4a')
            files[k]=sha(p)
            z.write(p,k,compress_type=zipfile.ZIP_DEFLATED if p.suffix in ('.html','.md','.vtt') else zipfile.ZIP_STORED,compresslevel=2)
    with zipfile.ZipFile(temp) as z:
        assert len(z.infolist())==len(files)
        for path,fp in files.items():
            with z.open(path) as f: assert hashlib.file_digest(f,'sha256').hexdigest()==fp,path
    temp.replace(dest)
    print(dest.name,len(files),dest.stat().st_size,sha(dest),flush=True)
    return dict(path=rel(dest),size=dest.stat().st_size,sha256=sha(dest),members=files)
def actor_files(complete=False):
    results={}
    for who,v in ACT.items():
        code=v.split('_')[1];key=v.split('_')[0]
        name=code+'_'+who.split('_')[1]
        folder=CHAR/who/v
        results['人物/'+name+'_正侧背.png']=folder/(key+'_views.png')
        if complete:
            results['人物/'+name+'_定妆.png']=folder/(v+'.png')
            for letter,view in zip(['正','侧','背'],['front','side','back']):
                results['人物/'+name+'_'+letter+'面.png']=folder/(key+'_'+view+'.png')
        else:results['人物/'+name+'_试镜.mp4']=folder/(v+'_turntable.mp4')
    return results
def gallery(rows):
    parts=[]
    for c in CHAPTERS:
        parts.append(f'<h2 id="{c["id"]}">{esc(c["title"])}<small>{stamp(c["t"])}</small></h2><section>')
        for row in (r for r in rows if r[0]==c['id']):
            sc,shot,n,when,end,f,title,action,caption,pl,link=row
            parts.append(f'<article><a href="{esc(f)}" target="_blank" rel="noopener"><img loading="lazy" src="{esc(f)}" alt="{esc(title)}"></a><div><small>{shot}　{n}　{when}</small><h3>{esc(title)}</h3><p>{esc(action)}</p><blockquote>{esc(caption)}</blockquote></div></article>')
        parts.append('</section>')
    return """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'"><title>木头剑与五百文 · 镜头册</title>
<style>body{margin:auto;padding:0 4vw 10vw;max-width:1520px;background:#f7f5ec;color:#1f2d27;font:16px/1.6 system-ui,'Microsoft YaHei',sans-serif}nav{background:#f7f5ecf5;position:sticky;top:0;display:flex;flex-wrap:wrap;gap:8px 28px;padding:14px 0;border-bottom:1px solid #cccbc2}a{color:#275649;text-decoration:none}h1,h2{font-family:SimSun,serif;scroll-margin:85px}h2{border-bottom:2px solid #316053;padding:8px 0;margin-top:2em}h2 small{float:right;font:14px/2 system-ui}small{color:#796441;font-variant-numeric:tabular-nums}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:22px}article{overflow:hidden;box-shadow:0 1px 4px #46341d12;border-radius:7px;background:white}img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;background:#1b2a24}article div{padding:12px 18px}h3,p{margin:4px 0}h3{font-size:19px}p{font-size:15px}blockquote{margin:12px 0 5px;color:#5b574e;border-left:2px solid #d4a558;padding:0 10px}blockquote:empty{display:none}</style></head>
<body><nav><b>余杭镇</b><a href="#s1">一 · 木头剑</a><a href="#s2">二 · 五百文</a><a href="人物/X28_李逍遥_正侧背.png">逍遥三视图</a><a href="人物/S33_李大娘_正侧背.png">大娘三视图</a></nav><h1>木头剑与五百文</h1><p>余杭客栈　/　两场四十四镜　/　点图看原大。时间取自有声试剪，同一镜中的切出与切回各占一格。</p>""" + ''.join(parts)+'</body></html>'
def pack():
    photos=actor_files(True)
    desk=actor_files(False)
    desk.update({'01_点此播放.html':HERE/'offline.html','两场故事.md':EP/'木头剑.md','对白字幕.vtt':P/'dialogue.vtt'})
    hd=photos.copy()
    for i,c in enumerate(CHAPTERS,1):
        board=EP/'scenes'/c['id']/'board'/'scene_board.png'
        hd[f'排练分镜/第{i}场.png']=board
        desk[f'排练分镜/第{i}场.png']=board
    seen={};rows=[]
    for item,s in zip(preview['items'],S,strict=True):
        sc=s['scene'];sid=s['id']
        assert item['chapter']==sc and item['title'].startswith(sid+' · ')
        for j,f in enumerate(item['frames']):
            oldpath=f['original']
            t=f['t']
            end=item['frames'][j+1]['t'] if j+1<len(item['frames']) else item['end']
            if oldpath not in seen:
                name=f'剧照/{sc}/{len(seen)+1:02}_{sid}_{j+1}.png'
                seen[oldpath]=name
                hd[name]=REPO/oldpath
            cues=' '.join(c['who']+'：'+c['text'] for c in preview['cues'] if c['t']<end and c['end']>t)
            rows.append((sc,sid,j+1,stamp(t),stamp(end),seen[oldpath],s['title'],s['action'],cues,s.get('voice_from','接上句' if s.get('voice_over') else ''),s['game']))
    assert len(rows)==61 and len(seen)==60
    table=io.StringIO(newline='')
    w=csv.writer(table)
    w.writerow(['场次','镜号','镜中画面序号','剪辑入点','剪辑出点','相对图片路径','镜名','整镜动作','画面内字幕','声音','游戏场号'])
    w.writerows(rows)
    notes='''木头剑与五百文　｜　余杭镇 · 内部试剪

两场 44 镜，试剪 2 分 23.62 秒。第二场从 01:25 开始。60 张不同的横幅画面共出现 61 次，第 1 场 13 镜切到手腕后回到两人。
X28 竖屏试镜约 6 秒，S33 约 7 秒。S33 末尾只到后侧，背面按试镜姿态补画，其余角度从试镜提取。
第 1 场 13、14 镜直接使用试镜对白。其他 27 句主角对白按同一声样试配。头领 3 句为临时声线。
排练分镜按整秒留了起收。剪辑版以声音带动换图，四句对白跨入下一镜。最终以本次审片意见为准。未完成全片听审，请勿对外发行。
'''
    brief=notes+'''
解压后在浏览器打开 01_点此播放.html。它已包含三条音轨和全部播放画面，断网也能使用。
点画面播放，点章名跳转，点下方数字选镜。用 C 开关字幕，F 切换全屏，左右键切镜。
在需要调整的地方点“写本镜意见”。离开前点“导出意见”，保存场名、镜号、当前画面和时间。关闭页面后草稿不保留。
人物文件夹里的 MP4 是含原声的独立试镜。对白字幕时间对应试剪素材。
'''
    hdtext=notes+'''
先完整解压，再打开 01_镜头册.html。选择章名或人物，点图可看原始尺寸。
剧照目录有 60 张 1672 × 941 原图。镜头表逐次记录切换时刻，镜中重复的画面引用同一文件。
人物目录含两套选定造型、正面、侧面、背面和三视图。余杭空间文件夹是取景参考与补画，不是游戏截图。
'''
    for d in sorted((D/'2_世界观人设/background/yuhang').glob('bg*')):
        path=d/(d.name+'.png')
        if path.exists():hd['余杭空间/'+path.name]=path
    report=[package(ZIP,desk,{'请先读我.txt':brief.encode('utf-8-sig')}),package(HD,hd,{'请先读我.txt':hdtext.encode('utf-8-sig'),'01_镜头册.html':gallery(rows).encode('utf8'),'镜头表.csv':table.getvalue().encode('utf-8-sig')})]
    save(HERE/'qa/packages.json',report)
if __name__=='__main__':pack()
