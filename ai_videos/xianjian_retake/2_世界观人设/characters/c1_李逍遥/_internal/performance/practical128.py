"""Manual selections. Film plates for new angles and clean exposure studies."""
from revisions128 import *
from capture_batch import fresh
from exchange_stills import beats as swords,angle,field,tools
import traceback
def explain(n,out,src,reason,old=None):
    if old is not None:
        receipt=home/f'stills/k{n}'/old.parent.name/(old.stem+'.log')
        prior=proof(old,receipt.read_text('utf8'))
    else:prior='该镜头第一次取景'
    with (home/'_internal/电影修订原由.jsonl').open('a',encoding='utf8')as log:
        log.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),item=n,check=prior,change=reason,reference=sha(src),output=str(out.relative_to(stage(n)))),ensure_ascii=False)+'\n')
def bare(n):
    b=ca.peaks[n];key=f'Wide_Body_{b:04}'
    ver='g02'if n in (1004,1010) else 'g01'
    old=stage(n)/f'cinema/g01/{key}.png' if ver=='g02' else None
    out=stage(n)/f'cinema/{ver}/{key}.png'
    if ver=='g01'and not fresh(n,b,'Wide_Body'):return
    if out.exists() or (home/f'stills/k{n}/{ver}/{key}.txt').exists():return
    src=pose(n,b,'Wide','Body',ca.editions[n])
    h=stage(n)/('cinema/g03/' if n==1012 else 'cinema/g01/')/f'Wide_{b:04}.png'
    assert src.exists() and h.exists()
    base=ca.lighting[n]+'从光效包中取原始摄影底片。第四张只定景别和颜色，演员、视线与身体关节依图三。'
    subject='米色青年盯住画左，右手朝那边平举，食指中指并在一起，其余手指弯曲，左手收在腰间，鞋底压实。'
    if n==1010:subject+='仅有两人。右半边的同伴仍低头单膝跪立，穿深灰交领旧衫。明暗靠天色与云的漫射。'
    else:subject+='独自一人，右前腰一只黑结，恰好两条长短不等的黑布带尾。地面湿润，衣摆受自然风。'
    note='本幅拍清实景和布料的原有明度，画面不能出现光斑、亮线、圆环、发光物和任何超自然特效，侧逆光不做虚假光边。'
    explain(n,out,src,subject+note,old)
    make_image(n,ver,key,src,base,subject+note,[h])
def contact():
    n=2003;b=38
    old=stage(n)/'cinema/g02/Wide_0038.png'
    out=stage(n)/'cinema/g03/Wide_0038.png'
    if out.exists()or(home/'stills/k2003/g03/Wide_0038.txt').exists():return
    src=pose(n,b,'Wide','White','spray03')
    note='深蓝衣来人已经把小朱红陶酒瓶撤回腰后，嘴角朝外吹出一缕白色浅弧形细酒雾。他右手握着酒坛，一点酒雾也不是从坛口射出。画右米衣青年右手单手提起斜剑，肘留在身体远侧，使剑身和握剑的手退到后景。米衣青年空着的左前臂挡在自己胸口前面、稍高于护手，一眼能看清左臂的深褐色绑腕和空拳。冲来的飞珠在摄影机近侧越过钢刃前景，酒雾的末端向下弯，白色水滴在他的左臂缠腕布上绽开，留下湿痕，剑上干干净净。两人重心尚未后收。'
    explain(n,out,src,'上版酒液看似终止于剑身，换用白模以把液体与左腕对齐。'+note,old)
    make_image(n,'g03','Wide_0038',src,field[2003]+'只有两位成年练武者，腰以上的细节保持清楚，全身和双脚都在画内。上一版图四只取雪地、发带和靛蓝衣裳，不沿用酒液落点。',note,[old])
def sword(n,b):
    key=f'Wide_{b:04}'
    base=stage(n)/'cinema/g01'/('Wide_0038.png' if n==2001 else 'Wide_0042.png')
    old=base.with_name(key+'.png')
    out=stage(n)/'cinema/g02'/(key+'.png')
    if out.exists()or(home/f'stills/k{n}/g02/{key}.txt').exists():return
    src=pose(n,b,'Wide','White','cuts05')
    transfer=field[n]+'两名成年人身形有别，画右米衣，画左的陪练用蓝布头巾蒙面，穿靛蓝旧麻衣。用最后一张的冷暖色和材质，以白模关系决定站位和接触。'
    note=swords[n][b]+'两人均全身。握剑右手虎口朝护手，手指确实握住剑柄。李的左肘向身前弯起，左拳护在自己胸口附近，左手必须与持剑手分开，绝不垂在腿旁。'
    if n==2001:note=swords[n][b]+'前脚刚接地，剑身刚到水平线偏上，和对面蓝衣人之间尚余二十余厘米。两人全身，虎口朝剑格。'
    explain(n,out,src,note,old)
    make_image(n,'g02',key,src,transfer,tools[n]+note,[base])
if __name__=='__main__':
    for a in sys.argv[1:]:
        try:
            if a=='contact':contact()
            elif ':' in a:sword(*map(int,a.split(':')))
            else:bare(int(a))
        except RuntimeError:traceback.print_exc();break
        except Exception:traceback.print_exc()
