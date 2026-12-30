"""本机审听。复用原片源和已核验的无空间处理分句，不另生成声音。"""
from edition import *
import shutil,os,re,html
from collections import Counter
B=E/'cue';C=B/'_internal/v3';S=C/'studio4';M=C/'mixG';legacy=S/'earlier'
def archive(file,base):
 dest=legacy/base
 if not dest.is_file():
  dest.parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(file,dest)
 return dest.read_text('utf8')
def tc(t):
 j=round(t*24);return f'{j//1440:02}:{j//24%60:02}:{j%24:02}'
def package():
 solo=get(S/'solo.json');sounds=solo['sources'];src=get(S/'projection.json');meta=get(M/'binding.json')
 assert len(sounds)==207 and len(set(u['file']for u in sounds))==207 and meta['voices']==207
 assert sha(B/'第一集_完整配音试听.m4a')==solo['program']==meta['files'][rel(V/'soundtrack_G.m4a')]
 assert all(u['model']=='seed_audio_1.5'and sha(R/u['file'])==u['sha256'] for u in sounds)
 seq=get(V/'timelineH.json');pics=get(V/'selection.json')
 by={r['key']:p for r,p in zip(seq,pics,strict=True)}
 byshot={q['key']:q for q in seq}
 spec={q['id']:q for q in src['lines']}
 qmap={'b06_1':'酒盅不动，像是刚听完一件不可思议的笑话，问的是自己大哥。','b08_1':'赞身手一句脱口而出。拿过酒盅，语气跟着动作走。','d13_1':'隔着院墙高声催，话尾着急。','e27_1':'说出杨爷两字，等她反应，再补一句是官兵。','e29_1':'好像在报告亲眼看见的事。说到长枪，声音放平。'}
 out=[]
 for u in sounds:
  r=spec[u['id']];q=byshot[u['key']];image=by[u['key']]
  direct=qmap.get(u['id'],r['direction'])
  out.append(dict(id=u['id'],shot=u['key'],n=q['n'],scene=q['heading'],loc=q['location'],role=u['role'],speaker=u['speaker'],voice=u['voice'],line=u['line'],note=direct,
    wav=u['audio'],src=os.path.relpath(R/image['source'],B).replace('\\','/'),digest=u['sha256'],at=u['at']/48000,secs=u['samples']/48000,start=u['first'],end=u['end'],tc=tc(u['first'])))
 return out
def manuscript(data):
 f=B/'配音导演本.md';old=archive(f,'配音导演本.md')
 cast=old[old.index('## 演员与称谓'):old.index('## 逐场对白')].strip().replace('备选音色','录音音色').replace('念完威胁即停','喊完即停')
 text=['# 风雪惊变 · 配音导演本','','[整集试听](第一集_完整配音试听.m4a)　[逐句审听](配音审听.html)　[剪辑表](第一集对白剪辑表.csv)　[声音审看与出处](声音审看与出处.md)','',
 '第一集有声版。13 个角色、207 句对白，全部选自媒体生成服务的 SeedAudio 1.5 录音。下表用每句首字到末字的剪后位置标时，按分、秒、帧列出，每秒 24 帧。呼吸和尾音以独立 WAV 为准，剪辑表中的起点和长度采用 48 kHz 采样数。','',cast,'','## 逐场对白','']
 scene=''
 for v in data:
  label=v['shot'].split('_')[0].upper()
  if label!=scene:
   scene=label;text+=['### '+label+'　'+v['scene'],'',v['loc'],'','| 首字至末字 | 镜头 | 说话人 | 对白与单条试听 | 表演 |','|---|---|---|---|---|']
  text+=['| '+v['tc']+'–'+tc(v['end'])+' | '+v['shot']+' | '+v['speaker']+' | ['+v['line']+']('+v['wav']+') | '+v['note']+' |']
 write(f,'\n'.join(text)+'\n')
def report():
 s=get(S/'compare_G.json');files=get(S/'solo.json')
 assert s['exact']==2206 and s['reference']==2235
 h=B/'声音审看与出处.md';old=archive(h,'声音审看与出处.md')
 intro="""# 风雪惊变 · 有声版审听

[播放第一集](第一集_完整配音试听.m4a)　[按角色试听](配音审听.html)　[配音导演本](配音导演本.md)　[剪辑表](第一集对白剪辑表.csv)

整集 12 分 31 秒。31 场里，张十五开口前留着江水，郭啸天倒地后配乐退出，片尾最后一句说完还有约九秒水声与扣碗声。审听时可以先关掉画面，看能否从声音听出每次相遇、最难作出的选择，以及谁在说谎。

## 声音文件

| 试听或导入剪辑 | 内容 |
| --- | --- |
| [节目声原带](_internal/v3/mixG/mix.wav) | 完整对白、动作、场地和音乐 |
| [对白](_internal/v3/mixG/dialogue.wav) | 含房间反射、远近与左右位置 |
| [直接声](_internal/v3/mixG/direct.wav) | 保留声像、呼吸和响度修整，关闭场地效果 |
| [按角色归档](第一集对白/) | 207 条独立 WAV，剪入起点在[剪辑表](第一集对白剪辑表.csv) |
| [无对白伴奏](_internal/v3/mixG/effects_and_score.wav) | 含配乐、环境与动作，沿用有声版的避让 |
| [配乐](_internal/v3/mixG/music.wav) | 六条即梦器乐录音的 37 段剪辑 |
| [环境](_internal/v3/mixG/wild.wav) | 53 段现场底声 |
| [动作](_internal/v3/mixG/fx.wav) | 697 个声点，含同一动作的多层素材 |
| [普通字幕](../_internal/v3/dialogueH.srt) · [带说话人](../_internal/v3/dialogueH-cc.srt) | 257 个字幕区间，另计片头与时地字幕 |

全长 WAV 均为 48 kHz、24 bit、双声道，起点是画面第一帧，长 36,050,000 个采样点。各分轨在总线处理之前导出。分句读回后按起点合并，与直接声轨的最大绝对差小于 0.00000024。节目声 AAC 复测为 −18.83 LUFS，真峰值 −2.16 dBTP，响度范围 5.50 LU。

## 本轮实听

13 个角色各用一种音色，207 句取自 96 份不同的录音。每份保留请求、服务端结果、下载摘要和独立转写。优先选取语速合适的表演，截短台词之间的空白，入选剪辑的变速系数均为 1。表演内外有呼吸，不按整场长度拉慢。

- 从江岸开始分段听完整集，并复听了转写有疑问的口令和人名。整条 AAC 的[服务端转写](_internal/v3/qc/dub_G/scribe.json)与对白本按汉字比对，2,235 个字中顺序匹配 2,206 个。笑声、语气尾音、同音姓名和短促口令会影响机读。逐条差异放在[对照记录](_internal/v3/studio4/compare_G.json)。此数值只作定位。
- “礼单”被记作人名，“看那道士”被拆成了别的词。回听时能听出指人和问礼单的语气。口令“搜屋”的两个音贴得紧。“金人的狼牙棒”在混音识别中被听成“亲人的狼牙棒”，单条转写和实听可辨，保留字幕辅助。两声“哥”和梦中两次“铁哥”也按原声核过。
- 雪夜酒桌补回第一回第 135 至 141 行谈公文与结交好汉的前后关系，另录新对白。早先谈曲三脚印的一条服务断连，原请求仍单列待确认，未重提或计入录成。军士催人出门、白帽公子报信的早期稿被服务退回，改为警告火势和含蓄的报丧，保留“长枪”说辞。全部入选表演都来自 SeedAudio 1.5。
- 当前可以审听。角色辨识、语气和音画贴合仍请看片判断。口形使用远程词时码与字内估算，尚有预排动作。未做真人动捕，未锁片，未提交 Seedance。

[合成与声轨核验](_internal/v3/mixG/binding.json)　[分句还原](_internal/v3/studio4/solo.json)　[剪后字时码](_internal/v3/studio4/stamps.json)　[对白原词与改词](_internal/v3/studio4/projection.json)　[上次无对白混音](../_internal/v3/soundtrack_E.m4a)

"""
 write(h,intro+old[old.index('## 配乐母带'):].replace('另见[混音参数]','见[音乐剪辑包络]').replace('音乐剪辑包络](_internal/v3/mixE/music.automation.json)。','音乐剪辑包络](_internal/v3/mixE/music.automation.json)。有声版另加[对白下的音量变化](_internal/v3/mixG/faders.npz)。'))
 sr=D/'2_世界观人设/sound/README.md';old=archive(sr,'全剧早期声样.md')
 write(sr,'# 声音资产核验\n\n## 第一集 · 风雪惊变\n\n[整集试听](../../episodes/ep01/cue/第一集_完整配音试听.m4a)　[角色分句](../../episodes/ep01/cue/配音审听.html)　[轨道与回听](../../episodes/ep01/cue/声音审看与出处.md)\n\n第一集 13 个录音角色已录成 207 句，独立文件在[第一集对白](../../episodes/ep01/cue/第一集对白/)。本集首演人物和群众音色按台词角色管理。郭靖、黄蓉等后续角色没有在本集开口，本次未做其成长阶段声样。下列历史核验只描述当时的全剧声样进展。\n\n## 旧版全剧试音记录\n\n'+old.split('\n',2)[2].replace('## 文件和路径','### 文件和路径').replace('## 本轮复查','### 当时复查'))
def htmlfile(data):
 tpl=r"""<!doctype html>
<html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>风雪惊变 · 第一集配音审听</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#efece4;color:#2c2822;font:15px/1.7 'Microsoft YaHei',sans-serif}button,a,input,select{font:inherit}button,select,a{cursor:pointer}button{border:none}a{color:inherit;text-decoration-thickness:1px;text-underline-offset:4px}header,main{margin:auto;max-width:1520px}header{display:flex;justify-content:space-between;align-items:center;padding:19px 3.1vw 15px;border-bottom:1px solid #c6bca8;gap:20px;flex-wrap:wrap}.title{display:flex;align-items:center;gap:15px}.seal{background:#9b3d2d;color:#fff4df;padding:5px 10px;font:600 16px/1.22 SimSun;letter-spacing:1px}h1{font:600 clamp(23px,2.1vw,36px)/1.45 'Songti SC',SimSun,serif;letter-spacing:.17em;margin:0}small{font-size:12px;color:#746958;letter-spacing:.055em}nav{display:flex;gap:20px;flex-wrap:wrap;font-size:13px}main{display:grid;grid-template-columns:1.12fr 1fr;gap:3.1vw;padding:24px 3.1vw}.listen{position:sticky;top:18px;align-self:start}.film{background:#201e18;aspect-ratio:16/9;position:relative;overflow:hidden}.film img{width:100%;height:100%;object-fit:cover}#caption{position:absolute;top:11px;left:13px;padding:2px 9px;color:#fffaf1;background:#16140fc4;font-size:12px;letter-spacing:.12em}.monitor{background:#222621;color:#faf5e9;padding:18px 21px 20px}.meter{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}.meter button,.playrow button{padding:4px 12px;background:none;color:inherit;border:1px solid #878579;border-radius:2px;font-size:13px}.meter button.on,.playrow button.on{background:#dac49a;color:#24221b;border-color:#dac49a}.meter span{font-size:12px;color:#b8b5a7}#master,#single{width:100%;height:35px;display:block;margin-top:14px}.control[hidden]{display:none!important}#line{font:600 22px/1.6 'Songti SC',SimSun;margin:13px 0 6px;text-wrap:balance;min-height:35px}.label{font-size:13px;color:#dbc59c;margin-top:14px}.playrow{display:flex;align-items:center;gap:8px;margin-top:15px}.playrow a{margin-left:auto;font-size:13px}#note{color:#ccc7b8;font-size:13px;margin:0}#policy{font-size:12px;margin:13px 0;color:#746958}#policy a{white-space:nowrap}.tools{display:grid;grid-template-columns:1fr auto;gap:10px}select,input{min-width:0;background:#fbf9f35c;border:1px solid #c4baa6;border-radius:2px;padding:9px 12px;color:#2c2822}input:focus,select:focus,button:focus-visible{outline:2px solid #af6431;outline-offset:2px}.where{display:flex;justify-content:space-between;font-size:12px;color:#695f4e;padding:11px 0}.where label{cursor:pointer}.where input{accent-color:#9b3d2d;vertical-align:middle}.rows{list-style:none;margin:0;padding:0;overflow-y:scroll;scrollbar-color:#aaa18a #ece7dd;height:calc(100vh - 214px);min-height:330px;border-top:1px solid #afa48e}.cue{background:none;color:inherit;text-align:left;border-bottom:1px solid #d8cfbe;width:100%;display:grid;grid-template-columns:83px 1fr;align-items:baseline;gap:12px;padding:13px 11px;font-size:16px}.cue:hover{background:#e5dfd0}.cue[data-live=true]{background:#dcd8c7;box-shadow:inset 4px 0 #984331}.cue small{color:#6e6252;font:12px 'Consolas',monospace}.cue b{display:block;color:#7d392a;font-size:12px;font-weight:600;margin-bottom:3px}.cue span{display:block}.cue .number{display:block;color:#756e5f;font-size:11px;margin-top:6px}.cue small{align-self:center}#empty{padding:26px;text-align:center} @media(max-width:900px){main{grid-template-columns:1fr}.listen{position:static}.rows{height:51vh}.film{max-height:40vh}.film img{object-fit:contain}nav{gap:12px}#line{font-size:19px}.monitor{padding:12px 16px}.cue{font-size:14px}}
</style>
<header><div class="title"><span class="seal">射雕<br>壹集</span><div><h1>风雪惊变</h1><small>配音审听　/　13 个角色　207 句　12 分 31 秒</small></div></div>
<nav><a href="第一集_完整配音试听.m4a" download>整集 AAC</a><a href="_internal/v3/mixG/mix.wav" download>混音 WAV</a><a href="_internal/v3/mixG/dialogue.wav" download>对白分轨</a><a href="第一集对白剪辑表.csv" download>剪辑表</a></nav></header>
<main><section class="listen"><div class="film"><img alt="本镜剧照" id="picture"><div id="caption"></div></div>
<div class="monitor"><div class="meter"><div><button id="full" class="on">整集混音</button> <button id="dry">单句直接声</button></div><span id="duration">48 kHz　立体声</span></div>
<audio class="control" preload="metadata" id="master" controls src="第一集_完整配音试听.m4a"></audio>
<audio class="control" hidden preload="metadata" id="single" controls></audio>
<div class="label" id="who"></div><p id="line"></p><p id="note"></p><div class="playrow"><button id="prev">上一句</button><button id="again">重听</button><button id="next">下一句</button><a id="down" download>下载本句 WAV</a></div></div>
<p id="policy">点右侧台词试听。整集模式会提前半秒起听，单句保留气口和声像，关闭房间反射。剧照只作画面定位。<br>全部对白来自 SeedAudio 1.5。时码按分、秒、帧表示，每秒 24 帧。<a href="声音审看与出处.md">来源和回听记录</a></p></section>
<section><div class="tools"><input type="search" id="find" placeholder="搜台词、说话人或场次" aria-label="搜索台词"><select aria-label="按角色筛选" id="role"><option value="">全部角色</option></select></div>
<div class="where"><span id="count"></span><label><input type="checkbox" id="follow" checked> 跟随整集播放</label></div><div id="rows" class="rows" aria-label="对白列表"></div></section></main>
<script>
const cues=__CUES__,shots=__SHOTS__,el=id=>document.getElementById(id),btns=[],master=el('master'),single=el('single');
let j=-1,mode='full',visible=[],shotId=0;
const text=(id,s)=>el(id).textContent=s;
for(const n of new Set(cues.map(r=>r.role))){let opt=document.createElement('option');opt.value=n;opt.textContent=n+'　'+cues.filter(r=>r.role===n).length;el('role').append(opt)}
function showFrame(n){if(shotId===n)return;shotId=n;let s=shots[n-1];el('picture').src=s.src;text('caption',s.place+'　·　'+s.key.toUpperCase().replace('_',' '))}
function detail(i,scroll){
 if(i<0||i>=cues.length)return;
 if(j!==i){
  if(j>=0)btns[j].dataset.live='false';j=i;const r=cues[i];btns[j].dataset.live='true';single.src=r.wav;el('down').href=r.wav;
  text('line',r.line);text('note',r.note);text('who',r.role+'　/　'+r.voice+'　　 '+r.tc+'　·　'+r.secs.toFixed(2)+' 秒');
 }
 if(scroll&&visible.includes(i)){const v=btns[i],list=el('rows');list.scrollTop+=v.getBoundingClientRect().top-list.getBoundingClientRect().top-list.clientHeight*.36}
}
function safePlay(a){a.play().catch(e=>{if(e.name!=='AbortError')text('note','无法播放，请检查媒体文件是否和本页一起保留。')})}
function pick(i,play=true,scroll=false){
 if(i==null||i<0||i>=cues.length)return;
 master.pause();single.pause();detail(i,scroll);const c=cues[i];showFrame(c.n);
 const a=mode==='full'?master:single;a.currentTime=mode==='full'?Math.max(0,c.start-.5):0;
 if(play)safePlay(a)
}
function switchMode(k){if(mode===k)return;mode=k;for(const z of ['full','dry'])el(z).classList.toggle('on',k===z);master.hidden=k!=='full';single.hidden=k!=='dry';pick(j,true,true)}
function filter(){visible=[];let query=el('find').value.trim().toLowerCase(),role=el('role').value;const f=document.createDocumentFragment();cues.forEach((r,i)=>{if(role&&r.role!==role)return;if(query&&![r.scene,r.loc,r.text,r.line,r.role,r.speaker,r.id,r.shot].join(' ').toLowerCase().includes(query))return;visible.push(i);f.append(btns[i])});el('rows').replaceChildren(f);text('count',visible.length?'共 '+visible.length+' 句，按片中顺序排列':'没有符合条件的对白') }
function move(dir){const a=visible.indexOf(j);if(!visible.length)return;pick(visible[a<0?0:(a+dir+visible.length)%visible.length],true,true)}
cues.forEach((r,i)=>{let b=document.createElement('button');b.className='cue';let time=document.createElement('small');time.textContent=r.tc;let id=document.createElement('span');id.className='number';id.textContent=r.shot.toUpperCase().replace('_',' · ');time.append(id);
 let txt=document.createElement('span');let name=document.createElement('b');name.textContent=r.speaker+'　·　'+r.scene;txt.append(name,document.createTextNode(r.line));b.append(time,txt);btns.push(b);b.onclick=()=>pick(i)})
el('role').onchange=filter;el('find').oninput=filter;el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);el('again').onclick=()=>pick(j);el('full').onclick=()=>switchMode('full');el('dry').onclick=()=>switchMode('dry');

master.addEventListener('timeupdate',()=>{
 if(mode!=='full')return;
 const t=master.currentTime,fr=Math.floor((t+.002)*24),s=shots.find(x=>x.last>fr)||shots.at(-1);showFrame(s.n);
 const idx=cues.findIndex(x=>t>=x.start-.115&&t<=x.end+.11);
 if(idx>=0&&idx!==j){if(j>=0&&Math.abs(t-(cues[j].start-.5))<.47&&!master.seeking)return;detail(idx,el('follow').checked)}
});
filter();detail(0,false);showFrame(1)
</script></html>"""
 shots=[];timeline=get(V/'timelineH.json')
 for r in get(V/'selection.json'):
  row=timeline[r['n']-1]
  shots.append(dict(n=r['n'],last=r['frame']+r['length'],place=row['location'],key=r['key'],src=os.path.relpath(R/r['source'],B).replace('\\','/')))
 out=tpl.replace('__CUES__',json.dumps(data,ensure_ascii=False,separators=(',',':'))).replace('__SHOTS__',json.dumps(shots,ensure_ascii=False,separators=(',',':')))
 write(B/'配音审听.html',out)
if __name__=='__main__':
 users=package();manuscript(users);report();htmlfile(users);print(len(users),'条',len(set(u['role']for u in users)),'个角色')
