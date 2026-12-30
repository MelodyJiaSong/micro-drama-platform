from edition import *
from PIL import Image
chars=[
 ('1','2,a08','五十多岁，江南说书人，额头横纹和风霜，花白须髭，长脸，垂眼袋。'),
 ('2','a13,3,8','二十多岁，宽脸厚眉，端正亲切的结实猎户，保持小胡须和略黑的肤色。'),
 ('3','6,a14,22','二十多岁，清瘦脸，棱角分明，剑眉，长发束起，脸颊干净没有胡须。'),
 ('4','a17,14','三十多岁，眼窝深，曾经英俊，蓄短髭，眼角有沧桑。'),
 ('5','b04,a22','二十多岁头巾妇人，脸颊圆匀有力，十分英气。只画她，取下头巾，完整露出原生发际线。'),
 ('6','56,a24,42','二十多岁素朴秀丽的少妇，脸柔和清丽，肤色白皙，不戴白花。'),
 ('7','23,b32','图中三十多岁魁伟浓眉道人，偏方脸，双眉斜飞，胡须从下巴垂下。'),
 ('8','47,d07,c02','二十多岁清俊青年，鼻梁高，唇线薄，面颊干净，除去白色皮帽，露出高额头。'),
 ('9','36,d05','三十多岁壮实军官，络腮短胡须，宽大方面，虎目。完全摘去头盔，眉心无阴影。')]
def make(row):
 k,refs,brief=row;folder=V/'skin'/k;p=folder/'face.png';log=folder/'source.json'
 if log.exists():return
 r=[old[j]if j in old else frame(j) for j in refs.split(',')]
 txt='图1主人公是影片中原创虚构演员，维持他的骨相、年龄和样貌。'+brief+'为三维角色制作纹理基准，拍摄正面标准高精度肖像，单幅正方形，高分辨率。严格正面平视，像登记照，眼睛对着镜头且水平，左右两只耳朵完全可见、等大，鼻尖在正中央。中性表情，嘴唇轻闭，长发全部向后梳紧，头顶发髻不用入镜，清楚露出发际线和双耳。去除配饰、帽子、斗笠，裸露范围只有脸和脖子，穿同剧古装。裁至锁骨，脸从发际到下巴占高70%，背景均匀中灰。接近无阴影的平行柔光，皮肤本色，左右均匀曝光，不要轮廓光和色偏、不要阴阳脸。85mm人像实拍，精细的毛孔、须根、眉毛和皱纹，干净无伤痕，拒绝磨皮。只有一个头，同一个人，同一个正面角度。无字，勿有水印或标线。'
 pf=folder/'brief.txt';write(pf,txt);cmd=[sys.executable,'tools/codex_image.py','--out',rel(p),'--prompt-file',rel(pf)]
 for z in r:cmd+=['--ref',rel(z)]
 dump(log,dict(avatar='c'+k,sources={rel(z):sha(z)for z in r},args=cmd[1:]))
 with (folder/'result.log').open('wb')as f:res=sp.run(cmd,cwd=R,stdout=f,stderr=f)
 print(k,Image.open(p).size if p.exists()else 'failed',flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(make,chars))
