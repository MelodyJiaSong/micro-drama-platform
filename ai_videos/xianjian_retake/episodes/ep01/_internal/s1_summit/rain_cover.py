from rain_ready import *
from tools import reference_use
covers=['ep1_s1_st24','ep1_s1_st25','ep1_s1_st16']
notes=['从鬼婆迎面近景接挥袖全景，单独拍她的两次攻击，解决大远景里追兵看不清的问题。','用靴底侧全景、柱后跟拍与擦壁侧面交代两脚何时离剑，避开正对着墙冲的错觉。','保留举铲的手腕和间距，肩后另取一句带酒窝的回话，避免被纯侧脸挡住表情。']
def inspect_covers():
 brief='你是这一轮补充机位的独立审稿人，只看这些资料，不调用工具不读写文件。以下是同一场戏的三组主镜头和分开拍摄的补充机位。补镜只拆用个别部分，会与主镜交叉剪辑，不要求每一秒都用上。判断能否和主镜接得上、动机/连续性有无导致必须修改的硬伤。请用简短约200字给出明确通过或不通过，和具体的证据、必改项或无必改。仅评文字与参考，不声称看过视频。\n'
 for n,k in zip((2,3,7),covers):
  brief+='\n主镜\n'+(pack(groups[n-1])/'prompt.txt').read_text(encoding='utf8')+'\n备选机位\n'+(pack(k)/'prompt.txt').read_text(encoding='utf8')
 ask('rain_pick_view',brief,[out/'refs.jpg'])
if __name__=='__main__':inspect_covers()

