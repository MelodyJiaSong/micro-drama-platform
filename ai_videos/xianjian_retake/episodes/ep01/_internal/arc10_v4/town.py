from catalog import *
import subprocess,concurrent.futures
roster={int(i):[n,f,t,v]for i,n,f,t,v in (s.split('|')for s in (w/'town.txt').read_text('utf8').splitlines())}
def actor(i):return next(chars.glob(f'c{i}_*'),None) if i<41 else chars/f'c{i}_{roster[i][0]}'
def picture(i):
 n,f,t,v=roster[i];c=actor(i)
 folder=c/'_internal/casting';folder.mkdir(parents=True,exist_ok=True)
 path=folder/'angles.png';log=folder/'angles.log'
 if path.exists()or log.exists():return
 ref=next(p.glob('ep*_arc_v3/_internal/frames/'+f+'.png'))
 desc='古装真人武侠电影服化道定妆照。严格横向宽幅3:2构图，在纯净浅灰无缝摄影棚中，等宽横排三个竖直的全身视图。只选择参考剧照里描述的一个人：'+t+'。三人其实是同一个人的三个角度，严格按照从左至右：左三分之一为正对镜头全身正面，中央三分之一为头和身体朝画面右边严格90度的侧面，右三分之一为背对镜头的正背面。三格同样身高，发型服饰面貌绝对一致。每一格都是完整全身，从头顶到鞋底都清晰可见，上下留百分之六的余白，人物之间留白，互不遮挡，鞋底与头发都不能出框。放松站立，双臂自然下垂，双手不拿物件。明亮均匀柔和布光，真实皮肤纹理，衣物有质感。图中只出现这三道身影，无多余人物、道具或景物，无边框、文字、标志、水印。'
 (folder/'look.txt').write_text(desc,encoding='utf8')
 with log.open('x',encoding='utf8')as out:
  a=subprocess.run([sys.executable,'tools/codex_image.py','--out',str(path.relative_to(root)),'--prompt-file',str((folder/'look.txt').relative_to(root)),'--ref',str(ref.relative_to(root))],stdout=out,stderr=subprocess.STDOUT)
 print(i,n,a.returncode,path.exists(),flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=6)as pool:list(pool.map(picture,roster))
