from scout import *
from concurrent.futures import ThreadPoolExecutor
W=I/'breeze45';W.mkdir(exist_ok=True)
z=fold('c34')/'_internal/lockLY45'
head=fold('c34')/'赵灵儿正侧面选角第一轮/LY45.png'
hero=R/next(r['path']for s in rd(E/'prompts.json')['content']['scenes']if s['id']=='s40'for t in s['groups'] for r in t['refs']if r['key']=='c1B_选角近照')
plate=rd(I/'index.json')
book=rd(E/'previews/first_meeting_zl75/preview.json')
from datetime import datetime
def backup(d):
 for name in ['first_meeting_zl75','ep03_island_full','ep03_forest_blade','ep03_spring_game']:
  a=E/'previews'/name/'preview.json'
  if not(d/(name+'.json')).exists():shutil.copy2(a,d/(name+'.json'))
backup(W)
book=rd(W/'first_meeting_zl75.json')
sets=dict(
brow=[8,13,15,17],ash=[32,33,34,35],soft=[36,37,38,39],bridge=[40,41,42,43],courtyard=[44,45,46,47],bottle=[48,49,50,51],name=[52,53,54,55],promise=[56,57,58,59])
out=W/'art';out.mkdir(exist_ok=True)
look='''输出一张横向16:9电影分镜摄影图，严格等分2行2列四个16:9电影画面，正中十字无缝拼接，无边框无留白，无文字。第一张图是同一名成年女演员LY45的正侧近照，请严格复现她的脸型、眼距、眼尾、眉峰、唇形和鼻尖，第二张全身定妆，第三张是成年男演员的选角照。人物只在指定画格内出现。真人古装电影，克制的细腻情绪，薄雾散射，真实皮肤与湿润自然光，轻微胶片颗粒，非插画。'''
ward='''女演员完整造型按第二张，中分低双环髻，白珠花、清透水滴耳环和细蓝飘带，同一件靛蓝提花比甲，浅蓝色三对细盘扣，齐腰的浅蓝细腰绦，交领白色长袖衣与白色长裙。男演员束发、米色粗麻袍，斜挎灰布包，黑护腕。'''
def make(k):
 f=out/(k+'.png');log=out/(k+'.log')
 if f.exists()or log.exists():return
 refs=[head,z/'full.png',hero]
 if k=='water':
  refs+=[R/plate['peach3']['path']]
  text=look+'''第四张为桃花泉背景。这组是古装电影的水声与净发细节。左上低视角环境远景，薄雾里的桃花树、右侧碧色泉池、左侧青苔石岸和树桩，蓝色比甲和白色花簪叠放在树桩上。右上静物微距，木瓢在泉面舀起清水和一片桃花，仅物件。左下侧面仅取成年女子的五官和一绺被水浸湿的长发，几滴水珠顺着鬓发落下，双眼轻闭，安宁，背景是泉水波纹。右下同一张脸眼眉微距，睁眼听见林间声音，眼神往画左。人物表演以面部为限，身穿完整白色高领交领长袖服装，构图底边在下巴，长发自然披散，没有发饰，不见其他人。'''
 elif k=='bank':
  refs+=[R/plate['peach3']['path']]
  text=look+'''第四张桃花泉，浅雾，石路在左，水面在右。只出现米色古装黑护腕的男主和物品，不出现其他人。物品是一件折叠的靛蓝提花外衫、浅蓝色盘扣和一枚白花簪。左上微距，在青苔树桩左边缘的一件靛蓝衣物的一角被突来阵风吹起来，几片桃花一起卷动，白花簪留在右侧。右上，青年侧背对右方的泉水，低头，双手在衣服掉落之前接住即将从树桩滑落的靛蓝外衫，侧面中景。左下青年已将外衫放回桩上，双手撤开，清晰看到靛蓝衣物与白花簪。右下青年背对泉水，向左侧低头拱手恳求，掌中没有物品，略慌张。'''
 else:
  layout=out/(k+'_source.png')
  args=[item for ix in sets[k]for item in ['-i',book['items'][ix]['image']]]
  graph=';'.join(f'[{j}:v]scale=800:450,setsar=1[a{j}]'for j in range(4))+';[a0][a1][a2][a3]xstack=inputs=4:layout=0_0|800_0|0_450|800_450[out]'
  subprocess.run(['ffmpeg','-y','-v','error',*args,'-filter_complex_threads','1','-filter_complex',graph,'-map','[out]','-frames:v','1',layout],check=True)
  refs.append(layout)
  text=look+'''第四张为旧四格构图。请为这四格重新拍摄，保留第四张每格的场景、机位、背景、人物数量、人物朝向、视角与微表情。原本是背影或过肩请维持背影和过肩，单人画面不增加其他人。务必将所有女主角改成第一张新定妆，不沿用旧脸。'''+ward
  if k=='brow':text=look+'''第四张四格构图只借鉴原机位、光线、细微表情与桃花泉树影，四格里全部换成第一张的成年女演员，只有单人面部或眼部特写。白色高领长袖交领衣，黑发自然披散，尚未戴珠花或飘带，湿发丝贴在鬓边，脸颊有水珠。只拍五官，画面下缘停在下巴。按从左到右从上到下的顺序，听见脚步略一惊、向左皱眉质问、目光警惕地注视树桩、坚定让远处的人走远。去掉原有的文字和水印。'''
  if k=='bottle':text+='第四张的右上和左下都要改用同一只小白瓷细颈药瓶，封口完整，女主画右递出，男主两手接住。右下药瓶已经收好。'
  if k=='courtyard':text+='右上角女演员摇头示意不用拜，指向门内，着急催他赶紧进去，不能大笑。'
  if k=='promise':text+='左上两人望向石窗外海面，两根高耸白石柱像海上的大门，窗外有一帆小船。'
 txt=f.with_suffix('.txt');txt.write_text(text,'utf8')
 wr(f.with_suffix('.sources.json'),{rel(q):sha(q)for q in refs})
 with log.open('x',encoding='utf8')as g:
  res=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(f),'--prompt-file',rel(txt),*[a for p in refs for a in ['--ref',rel(p)]]],stdout=g,stderr=subprocess.STDOUT)
 print(datetime.now(),k,res.returncode,f.exists(),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:list(pool.map(make,sys.argv[1:] or ['water','brow','bank',*list(sets)[1:]]))
