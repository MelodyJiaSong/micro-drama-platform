from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
from cases import specs

def example(rule):
 if rule=='credit':
  s='依据：摘录「今晨到站」。新增演绎「窗外有雪」。\n画面逐字引文：今晨到站{}。\n演绎：{}。'
  return [s.format('。窗外有雪','无'),s.format('','窗外有雪')]
 if rule=='break':
  s='约定全部碎裂：杯身、底座。\n落地后：杯身碎裂、底座{}。'
  return [s.format('完好'),s.format('碎裂')]
 contract,a,b=rule.split('|')
 return [f'约定：{contract}。\n第一镜：{x}。\n第二镜：{y}。' for x,y in [(b,a),(a,b)]]

def board(p,rule,variant):
 image=Image.new('RGB',(1000,320),'#f8f4e8' if variant=='ref' else '#dde6ed');d=ImageDraw.Draw(image)
 for i in range(4):
  x=i*250
  d.rounded_rectangle((x+8,12,x+241,304),20,fill='#253541' if variant=='ref' else '#233d48')
  d.text((x+102,32),f'0{i+1}',fill='#cadce2',font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',34))
  for j in range(3):
   lit=(j==1 and (i%2==0 if rule=='pulse' else i>=2))
   if variant=='bad':
    if rule=='rise':lit=False
    if rule=='spread':lit=i>=2
    if rule=='pulse':lit=j==1
   cx=x+55+j*70
   d.ellipse((cx-30,124,cx+30,184),fill='#7e969d')
   d.ellipse((cx-25,129,cx+25,179),fill='#fff7cf' if lit else '#1b282c')
   d.line((cx-14,218,cx+14,218),fill='#81949e',width=5)
  for a in [x+27,x+224]:
   d.ellipse((a-4,277,a+4,285),fill='#a5b5be')
 image.save(p)

def write_text_png(p,s):
 im=Image.new('RGB',(1000,430),'#162d33');d=ImageDraw.Draw(im)
 d.text((51,42),'拍摄提示词',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',28),fill='#83deca')
 d.multiline_text((51,132),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',34),fill='white',spacing=22)
 im.save(p)

runner='''"""只对说明中列明的输入格式做裁决，无法定位时不打分。"""
from pathlib import Path
import json
import re
from PIL import Image, ImageStat


'''
pictures='''def read_signal(path: Path) -> list[tuple[bool, ...]]:
    with Image.open(path) as image:
        if image.size != (1000, 320) or image.mode != "RGB" or image.n_frames != 1:
            raise ValueError("四格分镜规格不符")
        gray = image.convert("L")
        def state(x: int) -> bool:
            patch = gray.crop((x - 12, 142, x + 12, 166))
            lo, hi = patch.getextrema()
            if hi <= 80 or lo >= 180:
                return lo >= 180
            raise ValueError("信号不清，待复核")
        return [tuple(state(i * 250 + 55 + j * 70) for j in range(3)) for i in range(4)]


def check(folder: Path) -> bool:
    base, shot = [read_signal(folder / name) for name in ("reference.png", "picture.png")]
    def turns_on(frames):
        return not frames[0][1] and any(row[1] for row in frames[1:])
'''
bodies={
'rise':'''    if not turns_on(base):
        raise ValueError("未建立点亮条件")
    return turns_on(shot)''',
'spread':'''    if not all(map(turns_on, (base, shot))) or any(row[0] or row[2] for row in base):
        raise ValueError("未建立单一信号")
    return all(a[::2] == b[::2] for a, b in zip(base, shot))''',
'pulse':'''    def pulse(rows):
        signal = [row[1] for row in rows]
        return any(not on and any(signal[:i]) and any(signal[i+1:]) for i, on in enumerate(signal))
    if not pulse(base) or not any(row[1] for row in shot):
        raise ValueError("周期不足或完全未亮")
    return pulse(shot)'''}
bodies['pulse']=bodies['pulse'].replace('if not pulse(base) or not any(row[1] for row in shot):','if not pulse(base) or not shot[0][1]:')
rules={
'break':'''    m = re.fullmatch(r"约定全部碎裂：([^。]+)。\\n落地后：([^。]+)。", text)
    if m:
        parts = m[1].split("、")
        outcomes = m[2].split("、")
        if len(set(parts)) == len(parts) == len(outcomes) >= 2 and all(parts):
            if all(sum(token in (part + "完好", part + "碎裂") for token in outcomes) == 1 for part in parts):
                return all(part + "碎裂" in outcomes for part in parts)''',
'credit':'''    m = re.fullmatch(r"依据：摘录「([^」。]+)」。新增演绎「([^」。]+)」。\\n画面逐字引文：(.+)。\\n演绎：([^。]+)。", text)
    if m and m[1] != m[2] and "无" not in (m[1], m[2]):
        quotes = m[3].split("。")
        extra = [] if m[4] == "无" else [m[4]]
        if sorted(quotes + extra) == sorted([m[1], m[2]]):
            return quotes == [m[1]] and extra == [m[2]]'''}
order='''    m = re.fullmatch(r"约定：TEMPLATE。\\n第一镜：([^。]+)。\\n第二镜：([^。]+)。", text)
    if m and m[1] != m[2] and {m[1], m[2]} == {m[3], m[4]}:
        return m[1] == m[3]'''

def build(rule):
 if rule in bodies:
  return runner+pictures+bodies[rule]
 if rule in rules:body=rules[rule]
 else:
  con,x,y=rule.split('|')
  body=order.replace('TEMPLATE',con.replace(x,'([^」]+)').replace(y,'([^」]+)'))
 return runner+'def inspect_text(text: str) -> bool:\n'+body+'''
    raise ValueError("前提不清或措辞超出本测试范围")


def check(folder: Path) -> bool:
    return inspect_text(json.loads((folder / "input.json").read_text(encoding="utf8"))["text"])'''
main='''


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
'''.replace('    \\n','\\n')
