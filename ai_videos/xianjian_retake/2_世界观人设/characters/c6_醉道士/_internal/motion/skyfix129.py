"""同一山顶一场戏的月相衔接，仅校对 U588 和 U743 的左上月轮。"""
from supplement import submit,folder,PHOTO
import sys
def sky(tag):
    art=folder(1)/'ref/film/v07'
    detail={'one':'双手空着分开，人腾空屈膝，鞋底悬着一把剑尖向下的短剑，岩地只有一只酒葫芦。','rest':'人物站得自然放松，目光平静，双手完全空着垂下，地面只有一只酒葫芦。绝对没有任何兵器、特效、光点或光束。'}[tag]
    text='请只修复第一张电影静帧画面左上角的月亮。保留镜头、所有人物与物件，原画横幅十六比九。把左上缺了一块的月亮改成完整的正圆满月，满月尺寸和冷白色薄云的质感与同一场戏图二相同。满月四周没有遮挡，圆盘边缘完整，只有一轮满月，保持上一镜的连续性。第二张只作满月参考，不得带入其中的动作或道具。第一张的其余部分人脸、发髻、衣袍、双手、鞋子、葫芦和场地完整保留。'+detail
    submit(1,'v08',tag,text+PHOTO,[art/(tag+'.png'),art/'swallow.png'])
if __name__=='__main__':
    for name in sys.argv[1:]:
        try:sky(name)
        except RuntimeError as e:print(str(e)[-75:],flush=True)
