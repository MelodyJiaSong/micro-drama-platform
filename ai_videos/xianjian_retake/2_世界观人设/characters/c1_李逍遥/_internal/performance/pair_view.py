"""Read differing reopen renders. Inspect both source images before entering any per-image decision."""
from release import *
def pairs(n,rev):
    test=f'r{n}_{rev}'
    proof=home/f'runtime/open_{test}/_internal/performance/renders/{test}/k{n}'
    src=home/f'renders/{rev}/k{n}'
    assert len(list((proof/'reopen').glob('*.png')))==7
    assert all(sha(src/f)==sha(proof/f)for f in ['motion.tsv','cameras.tsv','transition.tsv']+(['contacts.tsv']if n>=2000 else[]))
    for x in sorted((proof/'reopen').glob('*.png')):
        y=src/('sequence'if x.name.startswith('Wide_')else'angles')/x.name
        if sha(y)==sha(x):continue
        a,b=Image.open(y).convert('RGB'),Image.open(x).convert('RGB')
        diff=np.abs(np.array(a,np.int16)-np.array(b,np.int16))
        coords=np.argwhere(diff.max(2)>0)
        yield x,y,a,b,diff,coords
def see(n,rev):
    items=[]
    for x,y,a,b,diff,points in pairs(n,rev):
        print(n,x.stem,len(points),int(diff.max()),flush=True)
        assert len(points)<140
        for yy,xx in points:items.append((x.stem,a,b,int(xx),int(yy),int(diff[yy,xx].max())))
    if not items:return
    w,h,cols=306,140,4
    img=Image.new('RGB',(cols*w,h*((len(items)+cols-1)//cols)),'#14181d');dr=ImageDraw.Draw(img)
    for j,(label,a,b,x,y,diff) in enumerate(items):
        col=j%cols*w;row=j//cols*h
        for i,im in enumerate((a,b)):
            img.paste(im.crop((x-36,y-28,x+36,y+28)).resize((144,112),Image.Resampling.NEAREST),(col+148*i,row))
        dr.text((col+3,row+114),f"{label} {x},{y} max={diff}",fill='white')
    img.save(home/f'_cache/{rev}_{n}_check.png')
def file_note(n,rev,counts,note):
    refs=[];ledger=home/'checked_render_pairs.tsv'
    for x,y,a,b,diff,points in pairs(n,rev):
        assert counts[x.stem.split('_',1)[0]+'_'+x.stem.split('_')[1]]==(len(points),int(diff.max()))
        pos=' '.join(f'({xx},{yy})'for yy,xx in points)
        key='\t'.join((rev,f'k{n}',x.name,sha(x),sha(y)))+'\t'
        memo=f'像素数 {len(points)}，坐标 {pos}，峰值 {diff.max()}/255，均差 {diff.mean():.8f}。作者放大并排检查，{note}。保留原图和重开图，两份摘要独立存档，另交独立复核。'
        if key not in ledger.read_text('utf8'):refs.append(key+memo+'\n')
    with ledger.open('a',encoding='utf8')as stream:stream.writelines(refs)
