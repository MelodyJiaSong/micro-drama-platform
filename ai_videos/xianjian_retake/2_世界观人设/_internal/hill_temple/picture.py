"""仅创建本组正式照片及镜头空镜。每次通过仓库入口先写日志，已尝试的目标不重提。"""
from play import *
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(ROOT))
from tools.asset_registry import photo_events,check_photo_receipt
from tools.service_request import RequestLog
ART=D/'2_世界观人设/background/_internal/hill_temple'
ART.mkdir(exist_ok=True,parents=True)
def output(name): return ART/(name+'.png')
def receipt(name,refs):
    path=output(name)
    ledger=RequestLog(path).path
    matches={uid:z for uid,z in photo_events(ledger).items() if z.get('request',{}).get('target')==str(path)}
    if not path.is_file():
        raise RuntimeError((name,"无图",list(matches)))
    uid,ev=next((uid,z) for uid,z in matches.items() if z.get('result',{}).get('response',{}).get('localArtifact',{}).get('sha256')==sha(path))
    with Image.open(path) as im:
        width,height=im.size
        im.verify()
    refhash=[sha(output(x)) for x in refs]
    check_photo_receipt(path,name,sha(path),uid,width,height,refhash)
    assert width>=1280 and height>=720 and width>height,(width,height)
    return dict(requestId=uid,path=path.relative_to(ROOT).as_posix(),sha256=sha(path),width=width,height=height,refs=refs)
def shoot(row):
    name,prompt,refs=row
    folder=W/'photo'/name
    path=output(name)
    folder.mkdir(exist_ok=True,parents=True)
    path.parent.mkdir(exist_ok=True,parents=True)
    txt=folder/'prompt.txt'
    if txt.is_file():
        assert txt.read_text('utf8')==prompt,'参数有改动请使用新版本'
    else:
        txt.write_text(prompt,'utf8')
    if not path.exists():
        if (folder/'attempt.json').exists():
            print(name,'已有请求，请核对日志',flush=True);return
        argv=[sys.executable,'tools/codex_image.py','--out',str(path.relative_to(ROOT)),'--prompt-file',str(txt.relative_to(ROOT))]
        for ref in refs:
            assert output(ref).is_file()
            argv.extend(['--ref',str(output(ref).relative_to(ROOT))])
        print('submit',name,flush=True)
        write(folder/'attempt.json',dict(when=datetime.datetime.now().astimezone().isoformat(),refs=refs,prompt=sha(txt)))
        with (folder/'result.log').open('wb')as log:
            result=subprocess.run(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode!=0:
            print(name,result.returncode,(folder/'result.log').read_text('utf8',errors='replace')[-400:],flush=True)
            return
    rec=receipt(name,refs)
    write(folder/'receipt.json',rec)
    print(name,rec['width'],rec['height'],rec['sha256'][:16],flush=True)

look='为写实古装电影拍的空场勘景照片，横构图16:9原生高清，单张满幅照片。大量真实细小工艺与生活痕迹，35毫米胶片细腻色阶，温润低饱和，层层空气透视，暗部保留细节。没有人和动物，没有字幕水印或现代设施，不能是绘画、游戏画面或三维渲染。'
hill='江南近海山中，三更过后的月光从山谷透入，云隙带一点浅冷的银蓝，黛青山影可读，草叶湿润深绿。一条约三米多宽的自然黄褐土径在灰赭色层状粗岩与青冈灌丛之间上行，近景为磨亮的不规则石芯、压实土粒、湿枯叶和外露的树根，路边高草与几星极小的粉白野花。视线中段，被草木包住的灰岩小丘把路分开，两翼都是确实可走的缓坡土径，左边弯向远处谷地、右侧贴山转入林中。路左一株斜出的老常绿阔叶树框住画面，右侧有节理的岩壁被蕨叶掩住。没有台阶、铺装、护栏、灯火、建筑。'
temple='江南近海孤山顶上，一座破败的小山神庙，晨曦刚到，薄雾山岚穿过稀落的小松与树林，冷色天光，柔金色低侧光自右侧照来。整座建筑独立、低矮、朴拙，仅一层三开间，面宽约11米，檐高三米，单檐两坡硬山木构，略翘的浅灰白封边，褐色旧瓦长苔、数处小缺口，屋脊平实。褪色褐木竖板墙，正面中间仅一处无门扇常开方门洞，宽约1.8米，门内幽暗，可隐约见到一小段赭红砖地。门左右各恰好三块窄长方直棂木窗格，下半为实板，紧闭破旧。整栋坐在仅一掌高的浅青灰方石单层台基上，周围全是草地。门前一条窄碎石土路向画面左边弯去一口小小的露天圆石井。山岩和深绿野草环抱，零星小白花。不要立像、牌匾、香案、灯笼、围墙、附楼、亭子、长阶、台阶、石栏和装饰性大殿。'
hall='江南荒废小山神庙的唯一一间空殿。十米见方，低矮的裸木梁椽与深色旧瓦底，三面都是烟褐色竖木板，侧墙没有窗，木板裂隙漏细光。地上是旧暗朱红方砖，灰白色细缝通铺，斑驳有泥灰，绝非地毯。从正门望向后壁，正中背墙嵌一个很小的旧木龛，挂一片撕破的赭黄色下垂布幔，龛内仅一尊很小的砖红陶坐像，比膝盖略高，两旁各一件深木细长竖架。龛下前方一张约2.4米长的极朴素深木窄供桌，桌上仅一只空粗陶小碗，桌前一个褪红扁长方跪垫，右后角靠墙一口黑褐大陶缸。左后侧靠墙有一段向内伸的矮暗红木栅栏，缺了几根栏杆。两侧墙边堆着干稻草，前景左墙倒着一块旧黑木匾和两盏残破小红纸灯，字迹磨蚀。近景中线偏左一只约膝高的青铜三足圆香炉，炉中没有香烟。中间空地宽敞。蓝灰破晓天光从摄影机身后敞开的门和门侧格窗进来，少量柔和暖光斑，清晰可读。没有高大立像、蒲团群、额外桌椅、蜡烛或华丽彩绘。'
if __name__=='__main__':
    rows=[('hill/front01',look+hill+'机位是路中离地1.50米，28mm广角平视，斜望上坡分叉。',[]),
          ('temple/front01',look+temple+'摄影机在门正前方偏右14米，离地1.55米，28mm。整栋从檐角到台基收全，画面左侧能看到井。',[]),
          ('shrine_hall/front01',look+hall+'摄影机在人眼高度，从敞开门口居中正视后龛，18mm建筑广角，收齐正面和两侧墙，竖线垂直。',[])]
    if len(sys.argv)>1:
        rows=read(W/'photo'/sys.argv[1])
    with ThreadPoolExecutor(max_workers=2)as ex:
        list(ex.map(shoot,rows))
