from live_plan import *
tag='stride_live_04'
def brief():
 return '请以独立观众身份，只对 S1 本轮两条开场长镜进行一次图文审查。Vision 是前面大侠梦末尾伸手够不到剑令人发笑，醒后见到家人的不舍。请看两条实际提示、定妆和用户已经确认的白模抽帧，有没有阻止拍摄的矛盾，尤其起跑、用剑、手、追击与接回卧房。只审 A、B 两个梦境长镜，卧房是已保留的接戏上下文。明确给出通过或不通过和理由，列出必改项，没有请写无必改。只审图文，不声称观看成片。不要调用任何工具。250字内。\n'+(t/'view.txt').read_text('utf8')
if __name__=='__main__':
 print(ask.__globals__['directory'],ask.__globals__['work'],flush=True)
 ask(tag,brief(),[t/'stride_cast.jpg',t/'stride_view.jpg'])
