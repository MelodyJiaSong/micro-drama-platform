from ovalpaint import *
details['hush']='''第一张参考图是上一页的四格故事板，沿用它森林的湿润电影照片风格、环境、机位和左树右岩的空间位置；第二张参考图是墨绿大叶妖设定。另画四张新镜头组成无缝2×2等大画面，重点是土地上自然留下痕迹、没有人物。画面没有人体、怪物以外的任何活物、标识或武器。不要旋风特效。
左上：山路大全景，林道两处散着两小摊被击散的黄绿碎叶和折断的须根，雨滴从榕树上落进小水坑，一阵短暂寂静。没有眼睛，怪物尚未出现。左边树根前是空地。
右上：风停的下一瞬，低机位宽镜头，湿土上有一道刚被气流扫成弧线的落叶和两条短短的鞋底刮痕，指向画面左侧老榕树前的空地。右方远处孤零零的大叶妖完好无损站在右侧岩石下，盯着左侧的空地，巨大深绿色叶甲卷角；中间隔着整条山路。没有任何气旋、涡流特效。
左下：山路的中景，右半部墨绿大叶妖的棕色主根已经断成两段，叶甲坍塌侧翻在地，如一堆巨大松散溃败的卷曲破叶，红眼消失，泥水溅起，没了生机。只留一只怪的深绿色残骸，绝对没有站立的妖怪。
右下：顺着石路看过去，三堆散乱的黄绿叶子、折断的卷叶和根须安静躺在路边，薄雾后通向远处明亮的林间小径，枝头又开始滴水，路中留白。漂亮的收尾远景。没有活的怪物或眼睛。'''
refs=[J/'wind.png',boss/(boss.name+'.png')]
k='hush';out=J/(k+'.png');log=J/(k+'.txt');req=J/(k+'.json');assert not req.exists() and not out.exists()
log.write_text(setting+'\n'+details[k],encoding='utf8')
args=[sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(log)]
for v in refs:args.extend(['--ref',rel(v)])
with req.open('x',encoding='utf8')as t:json.dump(dict(args=args,role='林中余波'),t,ensure_ascii=False)
with (J/(k+'.log')).open('w',encoding='utf8')as stream:x=subprocess.run(args,stdout=stream,stderr=subprocess.STDOUT)
print(k,x.returncode,out.exists())
