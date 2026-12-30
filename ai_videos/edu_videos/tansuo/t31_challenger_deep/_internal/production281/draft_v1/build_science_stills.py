import json
from pathlib import Path
import math
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / '.cache/production281_python'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Rectangle, Polygon

ROOT = Path(__file__).resolve().parents[5]
TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t31_challenger_deep'
OUT = TOPIC / 'storyboard/keyframes'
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
    ax.text(.7, 8.15, title, fontsize=29, color=INK, weight='bold')
    ax.text(.7, 7.55, subtitle, fontsize=15, color='#61737a')
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    return fig, ax


def arrow(ax, a, b, color=BLUE, width=2):
    ax.annotate('', xy=b, xytext=a, arrowprops={'arrowstyle':'-|>', 'lw':width, 'color':color, 'mutation_scale':18})


def save(fig, key, lang):
    path = OUT / f'{key}_diagram{ ".en" if lang == "en" else ""}.png'
    if not path.exists():
        fig.savefig(path, dpi=120, facecolor=BG)
    plt.close(fig)


for lang in ['zh', 'en']:
    en = lang == 'en'
    fig, ax = canvas('Pressure acts from every direction' if en else '压力从四面八方作用',
                     'Conceptual demonstration · foam contains compressible gas' if en else '独立演示 · 泡沫含有可压缩气泡，不在海中投放物品')
    for cx, size, label in [(4.5, 1.35, 'Near the surface' if en else '接近海面'), (11.3, .65, 'At depth' if en else '深处')]:
        ax.add_patch(Polygon([(cx-size,3.1-size),(cx+size,3.1-size),(cx+size*.8,3.1+size),(cx-size*.8,3.1+size)],
                             facecolor='white', edgecolor=INK, lw=3))
        for i in range(8):
            ang = i * math.pi/4
            rr = 2.1 if size > 1 else 1.8
            arrow(ax, (cx+rr*math.cos(ang),3.1+rr*math.sin(ang)),
                  (cx+(size+.12)*math.cos(ang),3.1+(size+.12)*math.sin(ang)))
        ax.text(cx, 5.95, label, ha='center', fontsize=23, color=INK)
    ax.text(8, 1, 'Shape change is illustrative, not a calibrated size comparison' if en else '含气材料会缩小；形变幅度只作示意，不是定量实验结果', ha='center', fontsize=18, color=INK)
    save(fig, 'V07', lang)

    fig, ax = canvas('A pressure hull separates inside from outside' if en else '球形舱壳承受内外压差',
                     'Fictional full-depth craft · structural principle, not an engineering drawing' if en else '虚构全海深潜航器 · 结构原理示意，不是认证工程图')
    cx, cy = 8, 3.8
    ax.add_patch(Circle((cx,cy),2.05,facecolor='#71838b',edgecolor=INK,lw=3))
    ax.add_patch(Circle((cx,cy),1.63,facecolor=BG,edgecolor=INK,lw=2))
    for i in range(10):
        ang=i*2*math.pi/10
        arrow(ax,(cx+3.0*math.cos(ang),cy+3.0*math.sin(ang)),(cx+2.13*math.cos(ang),cy+2.13*math.sin(ang)))
    ax.text(cx,cy+.25,'~1 atm',ha='center',fontsize=31,color=INK)
    ax.text(cx,cy-.4,'Cabin air' if en else '舱内空气',ha='center',fontsize=20,color=INK)
    ax.text(1,3.9,'Outside' if en else '舱外',fontsize=22,color=INK)
    ax.text(1,3.2,'>1,000 atm',fontsize=25,color=INK)
    ax.text(12,3.9,'Metal shell' if en else '金属舱壳',fontsize=22,color=INK)
    ax.text(8,.55,'At ~10.9 km · approximate pressures · shell thickness is illustrative' if en else '约10.9公里深处 · 压力为概数 · 舱壳厚度非工程比例',ha='center',fontsize=17,color=INK)
    save(fig, 'V08', lang)

    fig, ax = canvas('Gas pockets and living tissue respond differently' if en else '含气泡的材料，与活体不同',
                     'Water compresses much less than gas; cells still need pressure adaptations' if en else '水比气体难压缩得多；活细胞仍需要适应高压')
    for cx,title,color in [(3.2,'Gas pockets' if en else '气泡',AMBER),(8,'Body fluids' if en else '体液',BLUE),(12.8,'Living cells' if en else '活细胞','#70877d')]:
        ax.add_patch(Circle((cx,4),1.45,facecolor='white',edgecolor=color,lw=4))
        ax.text(cx,6.25,title,ha='center',fontsize=25,color=INK)
    for x,y,s in [(2.6,4.5,.3),(3.55,4.4,.23),(3,3.5,.34),(3.8,3.5,.16)]:
        ax.add_patch(Circle((x,y),s,facecolor=BG,edgecolor=AMBER,lw=2))
    for x,y in [(7.5,4.6),(8.35,4.5),(7.9,3.7),(8.6,3.4)]:
        ax.add_patch(Circle((x,y),.13,facecolor=BLUE,edgecolor='none'))
    for x,y in [(12.3,4.4),(13.15,4.3),(12.8,3.55)]:
        ax.add_patch(Circle((x,y),.3,facecolor='#e0e6dd',edgecolor='#70877d',lw=2))
    ax.text(3.2,1.8,'Compress readily' if en else '容易被压小',ha='center',fontsize=22,color=INK)
    ax.text(8,1.8,'Much less compressible' if en else '体积变化小得多',ha='center',fontsize=22,color=INK)
    ax.text(12.8,1.8,'Must function under pressure' if en else '高压下仍要正常工作',ha='center',fontsize=22,color=INK)
    ax.text(8,.6,'Conceptual comparison · not a specific molecular mechanism for this amphipod' if en else '一般物理与生理示意 · 不代表已测定这只端足类的分子机制',ha='center',fontsize=17,color=INK)
    save(fig,'V15b',lang)

    fig, ax = canvas('The deep seafloor is connected to the upper ocean' if en else '深渊的食物，与上层海洋相连',
                     'Organic matter sinks; some is eaten or decomposed on the way' if en else '有机物下沉；一部分在途中已被吃掉或分解')
    ax.add_patch(Rectangle((1,1.25),14,5.65,facecolor='#d9e6e8',edgecolor='none'))
    ax.plot([1,15],[6.9,6.9],color=BLUE,lw=3)
    for x in [3,5,7,9,11,13]:
        arrow(ax,(x,6.2),(x-.25,3.5),AMBER)
    for x,y in [(2.6,5.7),(4.7,4.6),(7.3,5.3),(9.7,4.5),(12.7,5.5),(5,2.8),(9,2.2)]:
        ax.scatter([x],[y],s=26,color=AMBER)
    ax.add_patch(Polygon([(1,2.9),(4,2.5),(6,1.7),(10,1.7),(12,2.3),(15,3.2),(15,1.25),(1,1.25)],facecolor='#b9afa1',edgecolor=INK,lw=2))
    arrow(ax,(3.8,2.8),(6.1,1.95),INK);arrow(ax,(12.4,2.7),(10.1,1.95),INK)
    ax.text(8,6.55,'Upper ocean' if en else '上层海洋',ha='center',fontsize=23,color=INK)
    ax.text(8,3.1,'Organic particles' if en else '下沉有机颗粒',ha='center',fontsize=22,color=INK)
    ax.text(8,.55,'Slope transport also supplies material · not a measured section' if en else '坡面输运也会带来物质 · 非实测地形剖面',ha='center',fontsize=17,color=INK)
    save(fig, 'V16', lang)

    fig, ax = canvas('A bending, subducting plate forms the trench' if en else '板块弯曲、俯冲，形成海沟',
                     'Geological process diagram · geometry and timescale simplified' if en else '地质过程示意 · 形状与时间尺度均作简化')
    ax.add_patch(Rectangle((1,2),14,4.7,facecolor='#d9e6e8',edgecolor='none'))
    ax.add_patch(Polygon([(1,4.3),(5.2,4.3),(6.7,3.3),(8,2.9),(9.1,4.1),(10,4.6),(15,4.9),(15,1.3),(1,1.3)],facecolor='#c7b8a6',edgecolor=INK,lw=2))
    ax.add_patch(Polygon([(1,4.3),(5.2,4.3),(6.7,3.3),(8,2.9),(9.5,1.2),(10.1,.7),(8.7,1.1),(6.2,2.8),(5,3.5),(1,3.5)],facecolor='#8c9b9d',edgecolor=INK,lw=2))
    arrow(ax,(2.5,3.95),(4.6,3.95),INK);arrow(ax,(7.5,2.7),(9,1.4),INK)
    ax.text(3.3,5.5,'Pacific Plate' if en else '太平洋板块',fontsize=23,color=INK,ha='center')
    ax.text(8,6.2,'Ocean trench' if en else '海沟',fontsize=24,color=INK,ha='center')
    arrow(ax,(8,5.9),(8,3.05),AMBER)
    ax.text(12.2,5.5,'Overriding plate' if en else '上覆板块',fontsize=23,color=INK,ha='center')
    ax.text(8,.18,'Structure only · not bathymetric geometry or a vertical crack' if en else '仅解释结构关系 · 不是实测测深剖面，也不是竖直裂缝',ha='center',fontsize=16,color=INK)
    save(fig, 'V17', lang)

(TOPIC / '_internal/production281/science_stills_receipt.json').write_text(json.dumps({
    'status':'generated_candidate', 'generated_by':'matplotlib', 'languages':['zh','en'],
    'shots':['V07','V08','V15b','V16','V17'], 'source_claims':['G06','G07','G08','G10','G13','BIO04','BIO13','BIO14'],
    'limitations':['示意比例，不冒称实测剖面或认证工程图','静帧不构成动态或用户听审证据']
},ensure_ascii=False,indent=2),encoding='utf-8')
print('8 science stills generated')
