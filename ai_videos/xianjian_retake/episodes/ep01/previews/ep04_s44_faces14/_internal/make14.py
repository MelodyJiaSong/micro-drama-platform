from pathlib import Path
z=Path(__file__).resolve().parent
last=z.parents[1]/'ep04_s44_stage13/_internal'
s=(last/'faces.py').read_text('utf-8-sig')
s=s[:s.index(' if k==3:')]+""" prompt='制作这位演员的三种基本情绪表情板。参考图里是同一个演员，请严格保留原演员脸型五官、年龄、发型发饰、衣领与肤色。真人摄影，横向宽幅2:1，左中右三列完全等宽，各一张锁骨以上正面肖像，三个头一样大、眼睛同一水平线，头顶发髻完整，浅暖灰纯色背景、同样的柔和光线。顺序必须严格遵守：左列开心，眉眼舒展，嘴角上扬露出自然笑容，双眼笑弯；中列悲伤，眉头内侧上抬，泪光盈眶，嘴角下垂，忍泪；右列愤怒，眉头下压紧锁，目光锐利，咬紧牙关。三个表情明显不同、典型而真实，避免夸张变形。不出现文字、水印、手部、其他人物或边框。'
"""+s[s.index(' p=f.with_suffix'):]
s=s.replace('[3,1,0,2]','[1,0,2]').replace("refs[k if k<3 else 1]","last/'cast'/f.with_suffix('.png').name")
(z/'faces.py').write_text(s,'utf8')
