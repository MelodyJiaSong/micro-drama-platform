import json
from pathlib import Path
import math
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / '.cache/production281_python'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Rectangle, Polygon

ROOT = Path(__file__).resolve().parents[6]
TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t31_challenger_deep'
OUT = TOPIC / 'storyboard/keyframes'
INVENTORY = {}
FONT = ROOT / '.cache/fonts/misans/MiSans-Regular.ttf'
font_manager.fontManager.addfont(str(FONT))
plt.rcParams['font.family'] = font_manager.FontProperties(fname=str(FONT)).get_name()
plt.rcParams['axes.unicode_minus'] = False
BG, INK, BLUE, AMBER = '#f6f3ec', '#233b4a', '#6e9cad', '#c48830'


def canvas(title, subtitle):
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis('off')
    ax.text(.7, 8.15, title, fontsize=36, color=INK)
    ax.text(.7, 7.45, subtitle, fontsize=20, color='#61737a')
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig, ax


def arrow(ax, a, b, color=BLUE, width=2):
    ax.annotate('', xy=b, xytext=a, arrowprops={'arrowstyle':'-|>', 'lw':width, 'color':color, 'mutation_scale':18})


def save(fig, key, lang):
    path = OUT / f'{key}_diagram_v4{ ".en" if lang == "en" else ""}.png'
    if not path.exists():
        fig.savefig(path, dpi=120, facecolor=BG)
    INVENTORY[f'{key}/{lang}'] = {
        'image':path.relative_to(ROOT).as_posix(),
        'source':'Matplotlib text objects; not OCR or independent visual verification',
        'texts':[{'text':t.get_text(),'px':round(t.get_fontsize()*120/72,1)} for t in fig.axes[0].texts]
    }
    plt.close(fig)


for lang in ['zh', 'en']:
    en = lang == 'en'
    fig, ax = canvas('Pressure from all directions' if en else '各个方向的水压', 'Diagram' if en else '示意')
    for cx, size, label in [(4.5, 1.35, 'Surface' if en else '海面'), (11.3, .65, 'Deep' if en else '深处')]:
        ax.add_patch(Polygon([(cx-size,3.1-size),(cx+size,3.1-size),(cx+size*.8,3.1+size),(cx-size*.8,3.1+size)],
                             facecolor='white', edgecolor=INK, lw=3))
        for i in range(8):
            ang = i * math.pi/4
            rr = 2.1 if size > 1 else 1.8
            arrow(ax, (cx+rr*math.cos(ang),3.1+rr*math.sin(ang)),
                  (cx+(size+.12)*math.cos(ang),3.1+(size+.12)*math.sin(ang)))
        ax.text(cx, 5.95, label, ha='center', fontsize=23, color=INK)
    ax.text(8, 1, 'Gas compression' if en else '气泡压缩', ha='center', fontsize=22, color=INK)
    save(fig, 'V07', lang)

    fig, ax = canvas('Inside vs outside' if en else '舱内与舱外', '~10.9 km · schematic' if en else '万米深处示意')
    cx, cy = 8, 3.8
    ax.add_patch(Circle((cx,cy),2.05,facecolor='#71838b',edgecolor=INK,lw=3))
    ax.add_patch(Circle((cx,cy),1.63,facecolor=BG,edgecolor=INK,lw=2))
    for i in range(10):
        ang=i*2*math.pi/10
        arrow(ax,(cx+3.0*math.cos(ang),cy+3.0*math.sin(ang)),(cx+2.13*math.cos(ang),cy+2.13*math.sin(ang)))
    ax.text(cx,cy+.25,'~1 atm' if en else '海面气压',ha='center',fontsize=31,color=INK)
    ax.text(cx,cy-.4,'Cabin' if en else '舱内',ha='center',fontsize=22,color=INK)
    ax.text(1,3.9,'Outside' if en else '舱外',fontsize=22,color=INK)
    ax.text(1,3.2,'>1,000 atm' if en else '千倍以上',fontsize=25,color=INK)
    ax.text(12,3.9,'Hull' if en else '舱壳',fontsize=22,color=INK)
    save(fig, 'V08', lang)

    fig, ax = canvas('Gas, water, cells' if en else '气泡、水与细胞', 'Diagram' if en else '示意')
    for cx,title,color in [(3.2,'Gas' if en else '气泡',AMBER),(8,'Water' if en else '水',BLUE),(12.8,'Cells' if en else '细胞','#70877d')]:
        ax.add_patch(Circle((cx,4),1.45,facecolor='white',edgecolor=color,lw=4))
        ax.text(cx,6.25,title,ha='center',fontsize=25,color=INK)
    for x,y,s in [(2.6,4.5,.3),(3.55,4.4,.23),(3,3.5,.34),(3.8,3.5,.16)]:
        ax.add_patch(Circle((x,y),s,facecolor=BG,edgecolor=AMBER,lw=2))
    for x,y in [(7.5,4.6),(8.35,4.5),(7.9,3.7),(8.6,3.4)]:
        ax.add_patch(Circle((x,y),.13,facecolor=BLUE,edgecolor='none'))
    for x,y in [(12.3,4.4),(13.15,4.3),(12.8,3.55)]:
        ax.add_patch(Circle((x,y),.3,facecolor='#e0e6dd',edgecolor='#70877d',lw=2))
    ax.text(3.2,1.8,'Compressible' if en else '易压缩',ha='center',fontsize=22,color=INK)
    ax.text(8,1.8,'Less compressible' if en else '较难压缩',ha='center',fontsize=22,color=INK)
    ax.text(12.8,1.8,'Pressure adaptations' if en else '适应高压',ha='center',fontsize=22,color=INK)
    save(fig,'V15b',lang)

    fig, ax = canvas('Where food comes from' if en else '食物从哪里来', 'Diagram' if en else '示意')
    ax.add_patch(Rectangle((1,1.25),14,5.65,facecolor='#d9e6e8',edgecolor='none'))
    ax.plot([1,15],[6.9,6.9],color=BLUE,lw=3)
    for x in [3,5,7,9,11,13]:
        arrow(ax,(x,6.2),(x-.25,3.5),AMBER)
    for x,y in [(2.6,5.7),(4.7,4.6),(7.3,5.3),(9.7,4.5),(12.7,5.5),(5,2.8),(9,2.2)]:
        ax.scatter([x],[y],s=26,color=AMBER)
    ax.add_patch(Polygon([(1,2.9),(4,2.5),(6,1.7),(10,1.7),(12,2.3),(15,3.2),(15,1.25),(1,1.25)],facecolor='#b9afa1',edgecolor=INK,lw=2))
    arrow(ax,(3.8,2.8),(6.1,1.95),INK);arrow(ax,(12.4,2.7),(10.1,1.95),INK)
    ax.text(8,6.55,'Upper ocean' if en else '上层',ha='center',fontsize=23,color=INK)
    ax.text(8,4.7,'Marine snow' if en else '海雪',ha='center',fontsize=22,color=INK)
    ax.text(8,3.1,'Eaten / decomposed' if en else '部分被吃掉或分解',ha='center',fontsize=22,color=INK)
    ax.text(8,.55,'Down slopes' if en else '沿坡下沉',ha='center',fontsize=22,color=INK)
    save(fig, 'V16', lang)

    fig, ax = canvas('How a trench forms' if en else '海沟的形成', 'Structural diagram' if en else '结构示意')
    ax.add_patch(Rectangle((1,2),14,4.7,facecolor='#d9e6e8',edgecolor='none'))
    ax.add_patch(Polygon([(1,4.3),(5.2,4.3),(6.7,3.3),(8,2.9),(9.1,4.1),(10,4.6),(15,4.9),(15,1.3),(1,1.3)],facecolor='#c7b8a6',edgecolor=INK,lw=2))
    ax.add_patch(Polygon([(1,4.3),(5.2,4.3),(6.7,3.3),(8,2.9),(9.5,1.2),(10.1,.7),(8.7,1.1),(6.2,2.8),(5,3.5),(1,3.5)],facecolor='#8c9b9d',edgecolor=INK,lw=2))
    arrow(ax,(2.5,3.95),(4.6,3.95),INK);arrow(ax,(7.5,2.7),(9,1.4),INK)
    ax.text(3.3,5.5,'Pacific Plate' if en else '太平洋板块',fontsize=23,color=INK,ha='center')
    ax.text(8,6.2,'Trench' if en else '海沟',fontsize=24,color=INK,ha='center')
    arrow(ax,(8,5.9),(8,3.05),AMBER)
    ax.text(12.2,5.5,'Other plate' if en else '另一块板块',fontsize=23,color=INK,ha='center')
    ax.text(8,.35,'Moves underneath' if en else '向下移动',ha='center',fontsize=22,color=INK)
    save(fig, 'V17', lang)

(TOPIC / '_internal/production284/science_stills_receipt_v4.json').write_text(json.dumps({
    'status':'generated_candidate', 'generated_by':'matplotlib', 'languages':['zh','en'],
    'shots':['V07','V08','V15b','V16','V17'], 'source_claims':['G06','G07','G08','G10','G13','BIO04','BIO13','BIO14'],
    'limitations':['示意比例，不冒称实测剖面或认证工程图','静帧不构成动态或用户听审证据']
},ensure_ascii=False,indent=2),encoding='utf-8')
print('10 concise science stills available (v3)')
(TOPIC/'_internal/production284/chart_texts_v4.json').write_text(json.dumps(INVENTORY,ensure_ascii=False,indent=2),encoding='utf-8')
