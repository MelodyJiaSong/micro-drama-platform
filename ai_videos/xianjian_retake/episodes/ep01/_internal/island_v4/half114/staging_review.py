from common114 import *
from audience114 import review
src=W/'spatial.json';data=read(src)
files=[]
for lo in [1,49]:
 f=W/('space'+str(lo)+'.jpg');files.append(f)
 sp.run(['ffmpeg','-v','error','-y','-start_number',str(lo),'-i',W/'blocking/%03d.png','-vf',f"scale=224:126,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%{{eif\\:n+{lo}\\:d}}':fontsize=15:x=4:y=3:box=1:boxcolor=black:fontcolor=white,tile=6x8",'-frames:v','1','-q:v','2',f],check=True)
ask='独立审看这段节奏精简的剧情与空间关系。没有工具调用。第一和第二图是每镜单独的白模站位图。第三四图是观众所见的审看图，只作观感示意。刻字、道具、人体动作细节由文字和另附的原件约束，白模只表明相对位置及接触支撑物，不能要求它有写实的表情、特效或道具细节。检查压缩后两尊是否容易混为一次、第一次承重、第四至第五尊换叶、最后一击、折返和踩砖升桥的因果与接触是否看懂。只报真实硬错误，180字内，以通过或退回开头。\n'+'\n'.join(s['text']for g in data['groups']for s in g['shots'])
review('staging',src,ask,files+[W/'check0.jpg',W/'check48.jpg'])

