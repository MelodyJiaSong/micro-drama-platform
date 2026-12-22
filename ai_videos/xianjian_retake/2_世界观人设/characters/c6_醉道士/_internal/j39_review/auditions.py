from pathlib import Path
import subprocess,sys,concurrent.futures as cf
out=Path(__file__).resolve().parent
actor=out.parents[1];bs=actor.parents[1];root=bs.parents[2]
refs=[actor/'_internal/casting_j31_j40/J39.png',actor/'c6_醉道士.png',bs/'props/p7_酒葫芦/p7_酒葫芦.png']
assert (root/'tools/codex_image.py').exists()
brief="""一张超宽横版、2:1比例的中国古装真人电影角色定妆摄影联络表，极高画质，摄影棚暖灰色无缝背景。图一是已选演员的身份原照，所有角度是这同一位东亚男演员，仔细还原图一眉眼、鼻梁、酒窝、唇形与骨相。图二定服装和发式与身材比例，图三是随身佩戴的小酒葫芦细节。保留微微上扬的两撇极细长髭、下巴独立一小束飘散尖须、眼尾笑纹、灰青色旧布扎的高发髻、米白内襟、交领洗旧青灰道袍、旧棕色窄腰带、黑布鞋和暗红绳。红绳从本人左肩垂至本人左腰，挂唯一一只巴掌大的红褐色双节葫芦，前视在观众右侧，背视在观众左侧。无剑，双手放松。可信的皮肤细纹、胡须发丝、布料纹理。古装演员真实试妆照，真实人类五官和手，光源柔和，肤色自然。
版面严格分成左右等宽的两个区域，左半区是三个并排独立的头顶到鞋底全身像，第一人正对镜头、第二人严格侧身面向画左露出左腰、第三人完全背对镜头，脚下同一水平线，三位不重叠，发髻和鞋都留足边距。右半区恰好四格等大近距离大头像，两行两列，各占画面高度一半，右上区域第一行从左到右是正脸自然放松、四分之三侧脸讨酒时憋着笑；下排从左到右是开怀露齿笑、突然收起笑意凝神看向对手时的侧转近照。所有脸清晰，对焦眼睛。只要这七个角度。无标题无标记无水印无字无边框，紧密排版。不混入其他人。"""
takes={
'A':'守住图一最有亲和力的样子，约四十六岁，颧颊适中，发色黑多白少，衣袍中灰青色。玩世不恭，眼角里藏着慈爱。平时肩膀放松，善意逗弄徒弟。自然暖侧光，正脸和图一高度一致。',
'B':'返璞归真的老江湖，五十五岁左右。同一人的晚十年妆，鬓角和颏须中有非常可辨的成缕银丝，笑纹深一些，颧骨清晰，眼神仍亮，头顶挽发略松，灰袍略偏淡，旧布有柔软褶皱。落拓温厚，笑时和蔼，沉静时很有阅历。',
'C':'收敛而挺拔的剑术宗师，四十七岁。发髻梳得干净紧实，眉骨有力，眼神专注清明，锐而不凶，瘦削硬朗的下颌，细髭收得利落，眉尾轻挑。深靛青灰的旧道袍，肩线平直，站得松而挺，袖口收束。低调威严，笑起来才透出醉意。',
'D':'大醉初醒，洒脱不羁的山野高人，约五十岁。图一同一人，松垮发髻，两缕醒目的碎发垂到颧边，略长蓬松尖须，皮肤晒成健康的麦色。旧袍偏浅烟灰麻色，衣摆风尘磨白，袖口不齐。站姿放松，笑起来很畅快有感染力，最后一格眼神骤然清醒深邃。'}
def one(t):
 f=out/('J39'+t+'.png');p=f.with_suffix('.txt');log=f.with_suffix('.log')
 if f.exists()or log.exists():return
 p.write_text(brief+'\n本组唯一造型方向：'+takes[t],'utf8')
 args=[sys.executable,'tools/codex_image.py','--out',str(f.relative_to(root)),'--prompt-file',str(p.relative_to(root))]
 for x in refs:assert x.exists();args+=['--ref',str(x.relative_to(root))]
 with log.open('xb')as dst:r=subprocess.run(args,cwd=root,stdout=dst,stderr=subprocess.STDOUT)
 print(t,r.returncode,f.exists(),flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4)as ex:list(ex.map(one,takes))

