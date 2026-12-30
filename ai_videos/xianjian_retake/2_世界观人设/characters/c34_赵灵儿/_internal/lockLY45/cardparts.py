def setcard(t,shots=False):
 t['summary']='LY45 · 仙灵岛少宫主。眉眼清亮，鼻尖微翘。半披双髻配白珠花、浅蓝飘带和水滴玉坠，白交领宽袖、靛蓝短比甲，浅蓝腰绦系在身前。'
 t['evidence']='她先看一眼来人，才决定要不要笑。听见逍遥也自幼失去双亲，眼里的警惕慢慢散去。报上名字时，笑先到了眼睛里。问完「你呢」，停一下，等他接话。'
 if t.get('audition'):t['audition']['label']='历史试镜 · ZL75 旧造型（仅供原声对照）'
 face=[ref(vdir/(id+'.png'),label)for id,label in [('A01','正面'),('A04','朝左侧面'),('A05','朝右侧面')]]
 views=[ref(view(k),v) for k,v in zip(('front','side','back'),('全身正面','全身侧面','全身背面'))]
 t['images']=[ref(src,'LY45 · 正面与双侧面'),ref(vdir/'portrait.png','半身定妆'),ref(sheet,'全身定妆')]+views
 labs=read(w.parent/'card_LY40/brief.json')
 def section(name,ids):
  return dict(label=name,pictures=[ref(vdir/(i+'.png'),labs[i][0]if i in labs else {'LY31':'浅笑 · LY31','LY40':'开怀 · LY40'}[i])for i in ids if (vdir/(i+'.png')).exists()])
 seq=[section('八个角度',['A01','A02','A03','A04','A05','A06','A07','A08']),section('九种表情',['LY40','LY31','E03','E04','E05','E06','E07','E08','E09']),dict(label='全身定妆',pictures=views)]
 keep=[g for g in t['studies']['groups'] if g['label']not in ('六个角度','六种表情','全身定妆','八个角度','九种表情')]
 t['studies']=dict(title='赵灵儿 · LY45',note='按 LY45 正面与双侧面定妆。笑容参考 LY40 和 LY31。旧版转身视频只保留作原声记录。',groups=seq+keep)
def article(html,web):
 s=html.replace('_arc_v6','_arc_v7').replace('cast_v6.zip','cast_v7.zip')
 i=s.index('<article id="c34"');j=s.index('</article>',i)
 r=s[i:j]
 address=lambda f:media(f)if web else 'c34/'+f.name
 episodes=''.join(f'<a href="{host+link(n)}" target="_blank">EP{n:02}</a>'for n in range(3,11))if web else ''
 dest='http://127.0.0.1:8779/linger15/' if web else address(portrait)
 r=r.split('>')[0]+f'><section><small>C34　LY45 · 定版</small><h2>赵灵儿 <em>69 句</em></h2><nav>{episodes}</nav><nav><a href="{dest}" target="_blank">定妆卡</a><a href="{address(src)}" target="_blank">正面与双侧面</a><a href="{address(sheet)}" target="_blank">全身三视图</a><a href="{address(movie)}" target="_blank">旧版转身试镜</a></nav><a href="{address(sheet)}" target="_blank"><img style="width:100%" src="{address(sheet)}" alt="赵灵儿全身正侧背"></a><p>沿用旧版试镜原声，造型以 LY45 为准。</p></section><img style="width:100%;object-fit:contain" src="{address(portrait)}" alt="LY45 定妆">'
 return s[:i]+r+s[j:]
