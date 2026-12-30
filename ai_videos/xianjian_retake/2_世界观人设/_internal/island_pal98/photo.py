from audit import *
import concurrent.futures
from tools.service_request import RequestLog
reg=json.loads((drama/ar.CATALOG).read_bytes())
assets={a['id']:a for a in reg['assets']}
def master(card):return Path(assets[reg['environments'][card]['master']['id']]['path'])
def render(card,view,prompt,refs,version='r01'):
 dest=root/'photos'/version/card/(view+'.png')
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():raise FileExistsError(dest)
 log=dest.with_suffix('.log')
 with log.open('x',encoding='utf8')as stream:
  a=[sys.executable,'tools/codex_image.py','--out',dest.relative_to(Path.cwd()),'--prompt',prompt]
  for f in refs:a+=['--ref',f.resolve().relative_to(Path.cwd())]
  subprocess.run(a,stdout=stream,stderr=subprocess.STDOUT,check=True)
 print(card,view,verify(dest,refs),flush=True)
def verify(dest,refs):
 events=ar.photo_events(RequestLog(dest).path)
 sig=sha(dest)
 w,h=Image.open(dest).size
 for rid,ev in events.items():
  t=ev.get('request',{}).get('target','')
  if Path(t).resolve()==dest.resolve():
   ar.check_photo_receipt(dest,dest.stem,sig,rid,w,h,[sha(p) for p in refs])
   return dict(sha256=sig,requestId=rid,width=w,height=h)
 raise ValueError('未获回执')
def parallel(jobs):
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
  tasks=[pool.submit(render,*a) for a in jobs]
  for f in concurrent.futures.as_completed(tasks):
   try:f.result()
   except Exception as e:print(str(e)[:190],flush=True)
if __name__=='__main__':
 front=root/'photos/r01/stonegate/front.png'
 print(verify(front,[master('stonegate')]),flush=True)
 intro='写实长片实景摄影，单幅16:9横版空镜，画面完整无边框无拼贴无人，色调自然。图一提供通直青石嵌墙、窄长方洞、黛青瓦、门匾的外观和树影光感，只取外墙外观；图二是门内的封闭甬道，采用它的石墙、带金边暗红地毯和室内光比。门洞外是秋草、山花、树丛和卵石小路，室内绝无露天树木。墙12.6米宽，净洞宽1.77米高2.77米，门槛齐地，洞后是有顶封闭暗青石走廊，金线朱毯宽1.6米贯通九米接侧向大殿。不要木门木构、月洞门、台阶、亮灯、夸张翘角、格窗、石狮和牌坊。唯一文字是南立面水月宮石匾。'
 jobs=[('stonegate',name,intro+spec,[front,master('hallway')],'r02') for name,spec in {
 'front':'从南8米正视门洞，眼高1.95米，21.5mm全幅。透过洞看见图二冷暗密闭室内；框内深处没有树、天空或庭院。前景湿润细碎石路近处向画右偏，门边无灯。门内红毯收在石门槛内，不出门。',
 'reverse':'反打，从冷暗的室内沿地毯向外看，距洞口1.65米，24mm机位高1.7米。石门框占画面两侧各三分之一，外部卵石小路向画左弯到约14米外长桥，路两侧各一尊远处小立像。背面没有牌匾也没有文字。保留亮部细节。',
 'side':'外景，站在门洞东侧5.4米、南侧4.3米，18mm眼高1.85米斜看西北，墙体强透视向画左退远，右前可见低矮侧山墙与瓦脊，洞口看见室内青石侧壁、红毯和投影。摄影机不得位于门中轴。',
 'wide':'向北远望，距正立面9.3米，机位高1.73米偏东0.94米。15.5mm超广角建筑风景，完整露出门厅两端外角以及两边绕去宫后的树荫草路、前景卵石路斜接门槛。视野开阔，门厅只占横向六成。站位在双像以内，双像在身后不入镜。',
 'plan':'垂直俯拍真实建筑航拍，无地平线。正北朝画面上方，正南下方。中间横置12.6米宽、4.48米深低双坡青瓦前厅，正中向上接3米宽4.5米长狭窄有顶甬道。檐下为墙，屋顶完整无剖切。下方花丛间的石子路近门居中，向下偏右缓弯。左右山墙以外环绕草路和树林。禁止平面设计图、标注、文字。'}.items()]
 parallel(jobs)