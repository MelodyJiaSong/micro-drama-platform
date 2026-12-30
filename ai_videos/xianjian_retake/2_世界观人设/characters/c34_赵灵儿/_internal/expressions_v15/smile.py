from make import *
photo=w/'LY30.png'
assert sha(photo)==sha(dest/photo.name)==sha(web/photo.name)==read(w/'check.json')['images'][-1]['image']
out=w/'LY30_r2.png'
assert not out.exists()
f=out.with_suffix('.txt')
f.write_text("""请直接在所附真人照片上局部修改同一个人的笑容。她听到心上人的俏皮话，刚刚忍不住绽开一个明亮、灵动又清甜的笑。与原来的大笑相比收小笑的幅度，双唇放松，唇峰清晰，嘴角向上弯而不向两边用力拉开，双唇微启，只在中间隐约露出很细的一线白色上齿。脸颊自然放松，别挤起苹果肌。笑意留在眼里，眼睛自然舒展一些，眼尾微弯，清澈有光，瞳仁清晰可见，目光依旧看镜头。仍然明显地欢喜在笑，保有少女的俏丽与灵气。
只改变微笑引起的表情运动。尽可能逐像素保留原照片其他部分，尤其是她本人的眼型、眼距、鼻尖与鼻翼、唇形、脸宽、下颌轮廓和下巴，不能换脸、美颜、磨皮或改妆。原片角度与构图、双髻白珠花浅蓝飘带、玉耳坠、靛蓝暗花比甲、三对浅蓝花形盘扣、白色交领、细腰绳、原有的光线与暖灰背景均原样保留。单张竖幅2:3原景别，真实摄影，无文字。""",encoding='utf8')
with out.with_suffix('.log').open('x',encoding='utf8')as h:
 r=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(f),'--ref',rel(photo)],stdout=h,stderr=subprocess.STDOUT)
print(r.returncode,out.exists())
