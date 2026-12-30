from pathlib import Path
import sys,subprocess as sp,concurrent.futures,json,time
z=Path(__file__).resolve().parent.relative_to(Path.cwd()); b=z.parents[1]/'ep04_s44_block10/_internal'
master=z/'art/master.png'
cams=json.loads((b/'cams.json').read_bytes())
directions=[
'',
'向前殿右侧斜拍。画幅偏左一根深色旧木柱，右边是侧墙上格窗，画面最左下角有供案的端头和两支烛。主要拍侧墙，后方三尊造像不入画。中间偏右空出半身人物位置。',
'向前殿左后侧斜拍，左边石墙、木格窗和两根旧木柱，供案左端与数支烛从画面右侧伸入，圆香炉在右下角，造像局部被右边框切掉。中间保留空间。',
'姥姥近景的空背景，向右侧墙斜拍。画面最左边只露供案一角的蜡烛，左三分之一处深色旧木柱、画面右侧是格窗与青灰墙，镜头比上一中景更紧。浅景深，焦点在镜头前2米的空中。没有佛像入镜。',
'向殿左侧反拍，左侧老木柱与柔亮木格窗，供案左端从右侧伸进来，案上有几支暖色短红蜡烛，右上角最多只看到浅色石像下摆。画幅中央留空给人物。浅景深。',
'向右边侧墙拍摄，左侧约三分之一能看到供案右端和数支红蜡烛，有木柱、侧墙、木格窗，中间偏右留空。不要在中心摆佛像。保持紧凑取景。',
'向左侧墙反拍，镜头几乎横穿前殿，只有旧木立柱、深灰青石侧墙，微亮的窄木格窗在画幅右缘。不能看到佛像、香炉、供案或正门，镜头前3米留空，焦点在此。',
'离地4.5米俯拍，从门向供案，略偏左，高位三人全景的无人底图。大量暗朱红长毯铺过地面，中央偏后是铜香炉，烛案横跨画面上部，造像下部在顶部边缘，头部在画外。']
def run(n):
 eye,target,lens=cams[n-1]
 dest=z/f'art/plate{n}.png';p=dest.with_suffix('.txt')
 if dest.exists():return
 prompt=f"""给同一部真人古装电影新拍一张同一寺殿不同机位的无人场景照。16:9满幅横图。第一张参考为实景总览，仅用于锁定同一座殿、木料、墙壁和家具、天气照明。第二张是此镜的摄影构图测量图，取景范围、透视和物体边界完全遵照第二张，绝不继承几何图的质感、形状细节、灰色块或颜色。相机高{eye[2]}m，{lens}mm全画幅球面摄影镜头。{directions[n-1]} 只拍实际映入这个取景框的局部，不要为了交代完整环境改回正面全景。写实摄影，木材岁月包浆、蜡泪、青灰石自然磨损，白天自然侧窗柔光，烛光色温暖、阴影有细节。光线克制，不做梦幻辉光或水纹。绝不出现真人、演员、简模、图形、摄影机、文字、标志。拒绝3D渲染、插画、戏剧化光束或游戏质感。一张现实世界的镜头照片。"""
 p.write_text(prompt,'utf8')
 with (z/f'plate{n}.log').open('w',encoding='utf8') as log:
  r=sp.run([sys.executable,'tools/codex_image.py','--out',dest,'--prompt-file',p,'--ref',master,'--ref',b/f'bg{n}.jpg'],stdout=log,stderr=sp.STDOUT)
 print(n,r.returncode,flush=True)
if __name__=='__main__':
 assert master.is_file()
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(run,map(int,sys.argv[1:])))
