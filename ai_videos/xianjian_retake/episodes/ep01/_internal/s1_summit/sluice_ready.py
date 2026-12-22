from sluice_assets import *
import rain_ready
rain_ready.out=out=delta
review=ep/'previews/storm_review_s1/audio_preview.json'
pick=['ep1_s1_'+n for n in ['st24','st25','st19','st20','st21']]
starting=['ep1_s1_'+n for n in ['g3','g2','st24','g8','st25','st19','st21']]
if __name__=='__main__':
 rain_ready.refs()
 save(out/'pickup.json',dict(zip(pick,['鬼婆追击的右向侧脸','深渊上空连续绕障和斜擦','销脚离开锁孔','俯视梯口与齐平收门，备用','销脚进入锁孔'])))
 q='你是本轮唯一独立观众。请单独审阅这份古装戏第一场的八段拍摄稿、五段备用特写与参考资产图。观众能否看懂谁在身后追、飞行高度与意外撞壁、梦与醒来、卧房机关动作和家人间的感情？是否愿意看下去？用中文给出通过或不通过结论、依据与必须修改的地方，如没有写无必改。350 字内。备用特写按需替换主镜中的画面，不用重复说话。只评图文不声称看过成片，不调用工具不读写文件。\n'
 ask('sluice_audience',q+'\n\n'.join((pack(k)/'prompt.txt').read_text('utf8')for k in groups+pick),[out/'refs.jpg'])

