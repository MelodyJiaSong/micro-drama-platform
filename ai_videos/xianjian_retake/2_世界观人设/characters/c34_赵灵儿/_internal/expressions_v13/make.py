from pathlib import Path
import os,sys,hashlib,json,time,subprocess,shutil,re,zipfile
from PIL import Image
w=Path(__file__).resolve().parent
c=w.parents[1];root=c.parents[4];os.chdir(root)
dest=c/'赵灵儿表情对照第九轮'
web=c.parents[2]/'episodes/ep01/previews/arc_v4_cast/linger9'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rel(f):return f.relative_to(root).as_posix()
def save(f,obj):f.write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')
base=w/'source.png'
if not base.exists():shutil.copyfile(Path('C:/Users/light/Downloads/exec-d15b5fd8-1993-4f25-9351-c38437c5679c.png'),base)
assert sha(base)=='d152b00f09a6fce4aa985ab9f79609d7eacb1ee9ccf650bc9141a8d964a8a60d'
brief=[
('正面 · 初见','完全正面直视镜头，松弛的闭唇浅笑像初遇，没有刻意咧嘴，能清楚比较鼻尖和两个嘴角。'),
('向左轻转 · 好奇','鼻尖向画面左偏约二十度，微歪头，眼神望向左上，轻抬一侧眉梢，嘴唇微微分开，像想到了一个问题。'),
('右三分之二侧 · 偷笑','鼻尖明显转向画面右边约四十五度，眼睛悄悄看回镜头，抿唇忍笑，一侧唇角俏皮地轻扬，脸颊轻轻鼓起。'),
('左正侧 · 静听','鼻尖朝画面最左边，严格九十度左侧脸，只看见一只眼，清楚呈现鼻梁鼻尖到唇峰和下颌的完整侧影，嘴角放松，平视前方，安静倾听。'),
('右正侧 · 风来','鼻尖朝画面最右侧，严格九十度右侧脸，只能看到一只眼，仰头一点点，微风吹动发丝，眼睛含笑地看远方。'),
('左斜侧 · 惊喜','转向画面左约四十五度，看到朝思暮想的朋友，眼睛一亮，眉梢轻提，嘴微张、上齿微露，开心又有一点不敢相信。'),
('低头 · 害羞','镜头略高，面孔轻轻朝画面右方，下巴收低，睫毛垂下，眼睛看向下方，双唇抿出藏不住的甜笑，面颊微红。'),
('微仰 · 开怀','接近正脸，微仰头放声笑起来，眼睛弯成月牙，笑容发自内心，自然露出整齐上齿、下巴和脸颊放松，漂亮而生动。'),
('回眸 · 招呼','肩背朝着相机，脸从肩膀上方向画面左边回头看向镜头，极有灵气地回眸一笑，唇齿轻启像是在说“快来呀”，动作自然。'),
('正面偏右 · 会意','鼻尖向画面右侧约十五度，眼睛略向上看，像是刚猜到一个小秘密，眉毛稍扬，闭唇俏皮笑，清澈明亮。')]
groups=[[0,1,2,3],[4,5,6,7],[8,9]]
def run(j,version=1):
 key=f'set{j}_v{version}'
 f=w/(key+'.png');log=f.with_suffix('.log')
 if f.exists()or log.exists():return
 layout='正方形大图，严格2×2等分，四张正方形独立照片无缝拼在一起。左上、右上、左下、右下依次为' if j!=2 else '横向2:1大图，左右两张同样大小的正方形照片无缝并列，严格中间切分，左、右依次为'
 prompt="""相片中的成年中国女演员饰演真人古装剧赵灵儿，制作高精度表演定妆照。唯一附图是演员本人的照片，锁定真人身份。原样保留她略宽的眼距、内眼角形状、圆润清澈的深茶色杏眼、眉毛形状、细而直的鼻梁和小巧自然的鼻尖、饱满的下唇和上扬的唇角、脸颊到下巴的纤秀曲线。任何角度都要像本人。只换发型和衣服，秀丽明媚，幸福感强，灵动可爱。
黑发中分，两侧各一个精巧的圆双髻，白色小珠花、浅蓝长飘带，半披长直发，两绺清秀鬓发，保留小玉滴坠耳环。白色交领浅蓝滚边、蓝色盘扣、宝蓝色暗花无袖比甲。每张同样的暖灰色摄影棚背景、淡金发丝逆光和柔和的正面补光，真实清晰的皮肤质感与细发丝，清透自然妆。85mm真人胸上近照，发髻完整入画，眼睛清晰对焦，下沿到锁骨下，脸占每格的主要空间。每格一个人，不出现手、文字、边框、标记或水印。
输出"""+layout+'。\n'+'\n'.join(str(i+1)+'、'+brief[k][1]for i,k in enumerate(groups[j]))
 if version>1:prompt+='\n重点是同一张脸随转头产生的真实透视和眼神变化，肤色明净。'
 t=f.with_suffix('.txt');t.write_text(prompt,encoding='utf8')
 with log.open('x',encoding='utf8')as h:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(f),'--prompt-file',rel(t),'--ref',rel(base)],stdout=h,stderr=subprocess.STDOUT)
 print(key,r.returncode,f.exists(),flush=True)
if __name__=='__main__':
 save(w/'brief.json',dict(source=sha(base),brief=brief,groups=groups))
 for i in sys.argv[1:]:run(*map(int,i.split('.')))
