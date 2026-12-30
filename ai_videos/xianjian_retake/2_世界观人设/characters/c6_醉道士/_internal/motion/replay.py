"""隔离复玩入口。只含按键，无分镜、时间码和结论。"""
import argparse,re,sys
from pathlib import Path
sys.dont_write_bytecode=True
from take import run,BASE,HOME_R,digest
from scan import open_take,scan,video

inputs={
    "teach": "G2222322222222222|G.|G0000003000000000|G.|G.",
    "first": "M4|A345 345 345 345|G111|Gx",
    "beg": "G00000..3..x|G0...x|G3..x|G0...x|G0..x",
    "drink": "U272|G0..x",
    "canal": "C0|G30|Gx|K1|C1|Gx",
    "altar": "G3300000|Gx|G.|G3|Gx",
    "sleep": "G3|Gx",
    "forest": "M4|A341 377 340 349 340 345|G11111111|G.|G.|G.....|G.",
    "warning": "G22222222222222222222222222222|G.",
    "hall": "G22222222222222222222222222222222|G..|G21|Gx",
    "ask": "G1|Gx",
    "gift": "G003333333|Gx|G.",
    "parting": "G1|Gx",
    "trial": "M4|A390 337 393 340 370 341|G222222222222222222222233"
}
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('batch',help='全新目录，仅英数下划线及短横线')
    ap.add_argument('keys',nargs='+',choices=[*BASE,'all'])
    ap.add_argument('--lead',type=int,default=0,help='读档后额外等待的游戏 tick')
    ap.add_argument('--recorded-only',action='store_true',help='只把已有原件制成静音查看版')
    ap.add_argument('--custom',help='单档改键，指令用 | 分隔')
    args=ap.parse_args()
    assert re.fullmatch('[a-zA-Z0-9_-]+',args.batch) and 0<=args.lead<=45
    todo=list(BASE) if 'all' in args.keys else args.keys
    if args.custom:assert len(todo)==1
    for key in todo:
        dest=HOME_R/args.batch/key
        if not args.recorded_only:
            if dest.exists():raise FileExistsError(dest)
            button=(args.custom or inputs[key]).split('|')
            if args.lead:button=['G'+'.'*args.lead,*button]
            run(key,args.batch,button)
        f=open_take(args.batch,key)
        try:
            if not (dest/'scan.csv').exists():scan(f)
            if not (dest/'video.json').exists():video(f)
        finally:f.close()
        print(key,digest(dest/'play.mp4'),flush=True)
