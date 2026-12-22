from see_cast import *
folder=w/'sharp';folder.mkdir(exist_ok=True)
batches={}
for n in range(4,11):
 a=read(p/f'ep{n:02}_arc_v3/audio_preview.json')
 shots=[r for r in a['items'] if int(r['chapter'][1:])>=48]
 for k in range(0,len(shots),4):
  batch=shots[k:k+4]
  batches[f'{n:02}_{k//4+1:02}']=batch
fixes={'a778':'画左头领握刀仅逼近大娘肩侧，两人手臂各自分明，逍遥在远处。','a836':'打开蓝布包袱露出旧铁剑、手卷、几枚铜钱、玉镯、绣花鞋和棕黄纸药包。','b895':'男主俯身解开系在树干外侧的绳结，手停在树皮前，不碰女子身体。','b899':'紫衣月如掉剑，手里空了，剑掉在脚边，神情不甘。','b954':'李逍遥跪地，右手按左侧心口，手指放松，衣袖连贯，无血。','c1006':'提篮小童挠头，赵灵儿弯身道歉。','c1009':'赵灵儿看着银钗，银钗的小银花、垂坠珍珠清晰，逍遥手指只捏住钗尾。','d1106':'青衣家丁喊完加油马上掩住嘴，旁边是穿灰衣的另一位留须年长观众，两人面孔迥异。','d1138':'紫衣林月如懊恼垂目，剑尖落向擂台地板，剑身与手臂分离清晰，输赢已分。','k952':'逍遥倒在地上捂住胸口，无血，勉强挤出一丝苦笑，脸色苍白，不摆悠闲姿势。','f587':'李逍遥对道士拱手作揖，左掌包住右拳，衣袖分明。','e488':'刚喂完药，李逍遥俯身看婶婶是否醒来，不碰触脸。','h738':'灵儿已低下头，双眼闭合，肩膀颤抖，侧逆光，和之前镜头有明显景别变化。'}
def make(key):
 batch=batches[key]
 dest=folder/(key+'.png')
 log=dest.with_suffix('.log')
 if log.exists() or dest.exists():return
 sources=[Path(j['image'])for j in batch]
 parts=[fixes.get(Path(r['image']).stem,r['detail']) for r in batch]
 if len(parts)==4:spec='严格为16:9横幅四宫格。恰好两行两列，四个独立横向16:9镜头，无边框无间隙，分割在正中央，上下左右各占整幅的一半。依次左上、右上、左下、右下。'
 elif len(parts)==2:spec='上下两个等大的横向16:9镜头拼成8:9的竖幅，两行一列，中线分割。'
 else:spec='单张16:9横幅画面，禁止拼贴。'
 text='高质量古装电影故事板重绘，'+spec+'依照参考图顺序逐格进行，图一对应第一格，以此类推。每一格不得重复、混合或串场。严格保持对应参考的演员长相、发型、服饰、动作主体与机位方向。每幅镜头重新绘制到高分辨率，去除糊脸、塑料感、锐化边缘、低清马赛克及错位肢体。自然面部肌理与布料细节，眼睛清晰有神，解剖真实，手指正确，手腕与衣袖连接清楚，环境写实，有真实的大气透视、光影和景深。无字幕、无编号、无文字、无黑边、无水印。各画面内容按顺序为：'+'；'.join(parts)
 dest.with_suffix('.txt').write_text(text,encoding='utf8')
 args=[sys.executable,'tools/codex_image.py','--out',str(dest.relative_to(root)),'--prompt-file',str(dest.with_suffix('.txt').relative_to(root))]
 for r in sources:args+=['--ref',str(r)]
 with log.open('x',encoding='utf8') as out:res=subprocess.run(args,stdout=out,stderr=subprocess.STDOUT)
 print(key,res.returncode,dest.exists(),flush=True)
if __name__=='__main__':
 save(folder/'map.json',{k:[Path(r['image']).stem for r in batch]for k,batch in batches.items()})
 with concurrent.futures.ThreadPoolExecutor(int(sys.argv[1]))as pool:list(pool.map(make,sorted(batches,key=lambda key:(int(key[-2:]),key))))
