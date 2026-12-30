from lab import *
def compare(n,rev,ctag):
    src=home/f'renders/{rev}/k{n}';pr=home/f'runtime/open_{ctag}/_internal/performance/renders/{ctag}/k{n}'
    if not (pr/'reopen.txt').exists():return
    files=[]
    out=card(n)/'_internal/检查'/rev;out.mkdir(parents=True,exist_ok=True)
    for s in sorted((pr/'reopen').glob('*.png')):
        p=src/('sequence' if s.name.startswith('Wide')else 'angles')/s.name
        if sha(p)!=sha(s):files.append((p,s))
    print(n,[(k,sha(src/k)==sha(pr/k))for k in ['motion.tsv','cameras.tsv','transition.tsv']])
    if not files:return
    page=Image.new('RGB',(910,len(files)*166),'#182431');dr=ImageDraw.Draw(page)
    for row,(p,s)in enumerate(files):
        a=Image.open(p).convert('RGB');b=Image.open(s).convert('RGB')
        d=np.abs(np.array(a,np.int16)-np.array(b,np.int16));m=d.max(2)
        y,x=np.unravel_index(m.argmax(),m.shape); left,top=max(0,min(x-128,a.width-256)),max(0,min(y-69,a.height-138))
        box=(left,top,left+256,top+138)
        small=Image.fromarray(np.uint8(np.clip(m*16,0,255))).resize((256,138))
        for j,im in enumerate([a.crop(box),b.crop(box),small]):page.paste(im,(j*262,row*166))
        dr.text((3,row*166+139),f'{p.stem}    [{x},{y}]   changed={int((m>0).sum())}   >2={int((m>2).sum())}   >10={int((m>10).sum())}  max={m.max()}   mean={d.mean():.6f}',fill='#fff1ae')
    page=page.crop((0,0,786,len(files)*166));page.save(out/'局部重绘检查.png')
    page.save(home/f'_cache/wardcheck{n}.png')
    print(n,len(files))
if __name__=='__main__':
    for n in [1006,1008,1012,1013,1015]:
        compare(n,'ward03',f'r{n}_ward03')
    compare(1014,'jug04','r1014_jug04')
