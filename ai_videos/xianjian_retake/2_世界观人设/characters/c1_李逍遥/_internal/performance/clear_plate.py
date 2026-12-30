"""本剧 c1 的对照定帧，锁人物、机位和前后拍，按原片复核意见单独改版。"""
from sky_cinema import *
from progress import batches, peaks
from pathlib import Path
import sys
def plate(n):
    k=peaks[n]
    from care_cinema import editions,lighting
    v={**editions,1002:'b08',1003:'b09',1016:'b08'}[n]
    z=next((home/'renders'/v/f'k{n}').rglob(f'Wide_Body_{k:04}.png'))
    out=f'Wide_Body_{k:04}'
    if (home/'stills'/f'k{n}'/'g01'/(out+'.txt')).exists():return
    ref=sorted((card(n)/'cinema').glob('g*/Wide_%04d.png'%k))[-1]
    place=env[n].replace('人和空中巨剑','人') if n in env else lighting[n]
    spec={1002:'两位防守人仍然稳稳站立。三人双手均空，湿雪地面没有剑也没有剑坑。',
          1003:'严格只有左侧三位成年武人和右侧一位常人身高的青年。青年并指在面前，左手扶腕，双膝略屈。没有白袍人，没有飞剑，不画叠影。',
          1016:'严格只有左侧三位武人和右侧一位主角青年。主角双手已降至身侧，站在石台右侧。画面无巨剑、无普通剑，也没有剑的影子。'}.get(n,'一人全身入画。前伸右手食中两指并拢，其他手指弯屈，左手收腰，细看脚底接地、袖口褶皱，画面里没有别的人。')
    if n==1010:spec='严格两人。左侧青年右手食中两指并拢向前，左手守腰，右侧是穿蓝衣的同伴。完全保留同伴身躯下压的状态。'
    make_image(n,'g01',out,z,place+'图四只取同场的背景、衣着与曝光。取图三的分镜，画幅和脚点与图三严格对齐。',spec+'这是完全关闭所有术法的实拍底片。场景恢复自然光，去除全部特效、粒子、发光、光圈、轨迹和烟尘，不残留术法造成的彩色反射。',[ref])
def repaint():
    n=1002
    z=next((home/'renders/b08/k1002').rglob('Wide_Composite_0144.png'))
    make_image(n,'g02','Wide_0144',z,env[n]+'图四是0.08秒前的实拍定帧。以图四为绝对底片，机位、景别、雪地、全部剑柄、三人头脚、关节和手势全部固定。', '此刻两位深衣防守者的衣料和脸侧同时泛起一拍短促冷白反射光，保留衣纹和轮廓。两人依旧直立稳当，前后站位不动，双拳半握护胸，肩膀只轻轻一缩，眼睛仍看向右方。腰背竖直，头和拳都保持原位。下半身紧绷，双脚牢牢抓地。严禁后仰、摔倒、张手、抛飞或拔剑。落剑全部竖直插在原地，实体细长，雪屑落定。无爆炸。',[card(n)/'cinema/g01/Wide_0140.png'])
if __name__=='__main__':
    for v in sys.argv[1:]:
        if v=='fix144':repaint()
        else:plate(int(v))
