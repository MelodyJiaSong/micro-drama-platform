from make3 import *
from viewer import ask
import runpy
cases=root/'ai_videos/_internal/eval_cases'
def run(c):return runpy.run_path(str(cases/c/'run.py'))
def validate():
 out={}
 for name in ['target-side','gesture-aim','prop-description','prop-chroma','object-place','fixed-aperture']:
  fn=run(name)['check']
  before,after=[fn(cases/name/side)for side in ('before','after')];assert not before and after
  out[name]=[before,after]
 def ex(k):return (live(key(k))/'prompt.txt').read_text(encoding='utf8')
 rows=ex('s2g2').splitlines();u=next(x for x in rows if x.startswith('固定机位，'))
 b=ex('s2g4');i=b.index('连续两镜，');u2='\n'.join(b[i:].splitlines()[:3])
 assert run('target-side')['inspect_text'](u) and run('prop-description')['inspect_text'](u2)
 assert not run('target-side')['inspect_text'](u.replace('指向画面右','指向画面左'))
 assert not run('prop-description')['inspect_text'](u2.replace('反打，钱袋主体为棕','反打，钱袋主体为红'))
 for k in ['s2g5','s3g1']:assert 'p6_' not in ex(k)and '衣襟'in ex(k)
 assert '从此门一直关着' in b and '塞进交叠的衣襟' in b
 for k in ['s4g2','s4g3','s4g4','s5g2','s5g3','s6g1','s6g2','s6g3']:
  assert '梨形细颈单耳壶' in ex(k)and '无侧嘴' in ex(k)
 assert all('揭盖' not in ex(k)and '提耳'not in ex(k)for k in ['s6g2','s6g3'])
 assert '扶柱起身'in ex('s6g2') and '全程仅画外音'in ex('s6g3')
 save(q/'flow.json',dict(replay=out,real_prompt=[u,u2],mutation='反向指令和换色各拦截一次',not_applicable='同步机位物件互斥不适用于前后时刻。旧稿未写手掌方向，原文需复核。关门过程允许开度改变。',source={k:sha(live(k)/'prompt.txt')for k in jobs()}))
def review(n):
 js=[k for k in jobs() if (k.startswith('ep1_s2_'))==(n==2)]
 purpose='第二场承接伙计出门，结尾交到门口与醉汉交涉。第1和第3段沿用现有表演。核对让客进门方向、赏钱的交接和收纳。' if n==2 else '第三至第六场。上场伙计在二楼收了赏钱完整藏进衣服，老板娘在一楼吩咐他赶走门边老道。核对楼层、门柱站坐、白瓷酒壶与老道葫芦的归属、邀约是否能理解。'
 return '你是唯一的独立冷观众。只审下列连续拍摄稿、台词和实际图片素材，审核连续性、能否读懂动机并愿意看下去，列出必须修改才可拍摄的问题。不要调用工具。不把配音或影片当成已看过的内容。明确回答通过或不通过，并引用动作证据，250字内。'+purpose+'\n'+'\n'.join((live(k)/'prompt.txt').read_text('utf8')for k in js)
def tag(n):return 'courtyard_production_'+str(n)+'_01'
def audit(n):
 pics={};packs={}
 for i in ([2]if n==2 else [3,4,5,6]):
  cues=page(src2 if i==2 else src01)['cues'];expected=[v['text']for v in cues if i==2 or v['chapter']=='s'+str(i)]
  lines=[]
  for k,j in jobs().items():
   if not k.startswith(f'ep1_s{i}_'):continue
   p=live(k);m=read(p/'manifest.json');txt=(p/'prompt.txt').read_text('utf8');packs[k]=sha(p/'manifest.json')
   assert shot_pack.state(p,j)=='ok'and txt.strip()==shot_pack.filled(j['text'],j['refs']).strip(),k
   assert not reference_use.inspect_pack(root,ep,p,m),k
   lines.extend(x.split('：',1)[1]for x in txt.splitlines()if x.startswith(('李逍遥','李大娘','苗人头领','蓝巾随从','青衣随从','醉道士')))
   for a in m['refs']:
    f=p/a['upload']
    if a['kind']=='image':pics[sha(f)]=f
  print(i,len(lines),flush=True);assert lines==[x.replace('嘿，几位客官','哎，几位客官') for x in expected],(lines,expected)
 name='rev_'+str(n);show(list(pics.values()),'innnew'+name,269,163,4)
 shutil.copy2(delta/('innnew'+name+'.jpg'),q/(name+'.jpg'))
 save(q/(name+'.json'),dict(at=stamp(),message=auth,packs=packs,assets=list(pics)))
 ask(tag(n),review(n),[q/(name+'.jpg')])
if __name__=='__main__':validate();audit(int(sys.argv[1]))


