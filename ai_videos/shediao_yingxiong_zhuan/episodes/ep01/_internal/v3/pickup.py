from edition import *
from PIL import Image
def adjust(sid,ch,refs=(),n=2):
 r=next(q for q in script() if q['sid']==sid);src=snap(r)
 output=V/'revise'/sid/f'r{n}.png';record=output.with_suffix('.json')
 if record.exists()or output.exists():return
 if not src.exists():print('missing',src,flush=True);return
 brief='电影剪辑需返修连续性。图1为本镜原始画面，必须只输出一张新的横向16:9高清实景武侠片剧照，构图填满1920×1080无字无框。服化道和原创演员面孔与图1严格一致，保留电影感的光线色调。'+ch+'。只表现指定的一个瞬间，不加文字、水印、边框或拼版。'
 if n==3:src=output.with_name('r2.png')
 ref=[src]+[old[str(x)] if str(x) in old else frame(x)for x in refs]
 p=output.with_suffix('.txt');write(p,brief)
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(output),'--prompt-file',rel(p)]
 for z in ref:cmd+=['--ref',rel(z)]
 dump(record,dict(reason=ch,argv=cmd[1:],sources={rel(z):sha(z)for z in ref}))
 with output.with_suffix('.log').open('wb')as log:res=sp.run(cmd,cwd=R,stdout=log,stderr=log)
 if output.exists():
  with Image.open(output)as im:sz=im.size;im.verify()
  print(sid,sz,flush=True)
 else:print('failed',sid,res.returncode,flush=True)
no_sword='这时还没有赠剑。完全去掉桌上的两柄交叉短剑及任何刀具，替换成一碟切开的咸鸭蛋、一碗蚕豆、三个小陶杯，形制朴素。人物保留。'
fix={'a27':('改用极低的地面机位，近景只见带露水草丛和烂泥地上几只黄麂留下的小小分趾蹄印，高草中两人隐于远景树后，夜林。强调猎物迟迟没来。',), 'b07':(no_sword+'兄弟没有握手，两人的手臂各自垂在身前，动作明确分开，一个正指向门外踏雪而过的披蓑道人，观众应该能看清他。',),'b11':('图1左侧的郭啸天正向道人抱拳。右侧的杨铁心没有拿铁枪或兵器，双手空空，侧开半步，远方大雪。',),'b06':(no_sword,),'b08':(no_sword,),'b13':(no_sword,),'b14':(no_sword,)}
if __name__=='__main__':
 keys=sys.argv[1:]or list(fix)
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(lambda k:adjust(k,*fix[k]),keys))
