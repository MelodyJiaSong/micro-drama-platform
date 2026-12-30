from compare_motion import *
from recap import run_catalog
import traceback
# Applies only to the 20 pairs of images inspected 2026-12-29 by author against the heat maps saved below. Not a numerical bypass.
pairs={1006:([8,4],'俯视星点及腕部轮廓的亚像素差，手腕和星迹位置相同'),1008:([11,1,5],'发际、侧视金粒和俯视环列微差，粒列与动作没有可见错位'),1012:([16,11,27,23,12,17,6],'彩色十字星光晕的边缘亮度差，鞋尖白模及净动作各一像素。未见星位、足尖或姿势错位'),1013:([7,2,11,3,2],'颗粒高光边缘的色阶微差，环列、手、躯干与入场方向不变'),1015:([3,11,4],'发髻边缘及俯视粒列微差，没有可见位移')}
rev='ward03'
entries=[]
for n,(limits,note) in pairs.items():
    tag=f'r{n}_{rev}'
    src=home/f'renders/{rev}/k{n}'
    pr=home/f'runtime/open_{tag}/_internal/performance/renders/{tag}/k{n}'
    check=card(n)/'_internal/检查'/rev
    assert sha(check/'局部重绘检查.png')==sha(home/f'_cache/wardcheck{n}.png')
    for col in ['motion.tsv','cameras.tsv','transition.tsv']:assert sha(src/col)==sha(pr/col)
    actual=[]
    for x in sorted((pr/'reopen').glob('*.png')):
        y=src/('sequence' if x.name.startswith('Wide_')else 'angles')/x.name
        if sha(y)==sha(x):continue
        diff=np.abs(np.asarray(Image.open(x).convert('RGB'),np.int16)-np.asarray(Image.open(y).convert('RGB'),np.int16))
        m=diff.max(2)
        actual.append(int(m.max()))
        entries.append('\t'.join([rev,f'k{n}',x.name,sha(x),sha(y),f'像素数 {(m>0).sum()}，差值大于 2 的 {(m>2).sum()}，峰值 {m.max()}/255，均差 {diff.mean():.6f}。作者目检 {note}。不计独立审查']))
    assert actual==limits,(n,limits,actual)
    (check/'重绘说明.md').write_text(f'# {card(n).name} · 同包重绘复核\n\n2026-12-29　作者检查　{note}。动作、摄影机、转场数据逐字节一致。保留两份完整原图和差异摘要，不将像素不同报作完全一致。\n\n![左为导出，中为重开，右为差值放大](局部重绘检查.png)\n\n'+ '\n\n'.join(z.split('\t')[2]+'　'+z.split('\t')[-1] for z in entries if z.split('\t')[1]==f'k{n}'),encoding='utf8')
p=home/'checked_render_pairs.tsv'
existing=p.read_text('utf8').splitlines()if p.is_file()else[]
p.write_text('\n'.join(dict.fromkeys(existing+entries))+'\n',encoding='utf8')
for n in pairs:
    try:
        tag=f'r{n}_{rev}'
        pr=home/'runtime'/('open_'+tag)/'C1Motion'
        if not (bundle(n,rev)/'SHA256SUMS').exists():
            approve_readout(n,rev,rev,tag,pr)
        run_catalog()
        print('package',n,flush=True)
    except Exception:traceback.print_exc()
