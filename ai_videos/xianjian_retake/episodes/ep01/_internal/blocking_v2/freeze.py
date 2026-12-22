from common import *
from contract import RULES,path_for,OUT
from zipfile import ZipFile
from pathlib import Path
import tempfile,subprocess,base64
import cv2,numpy,PIL
from playwright.sync_api import sync_playwright
R=root/'ai_videos/_internal/eval_cases'
old=read(BASE/'preview.json')
new=read(NEXT/'audio_preview.json')
seq=read(work/'independent.json')
inputs=read(work/'programs.json')
def mkkey(k):return 'ep1_s'+k.replace('.','_st')
def picture(row):return root/row['image']
def copy(p,folder):
    dst=folder/('picture'+p.suffix)
    shutil.copyfile(p,dst)
    return dst
def badplates():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page()
        code=(work/'draw.js').read_text('utf8')
        page.evaluate("src=>window.plate=src",'data:image/png;base64,'+base64.b64encode(bg(25).read_bytes()).decode())
        for k,what,expression in [('5.8','single','jug(816,258,1.2,0,false);'),('3.1','color',"c.fillStyle='#bb440085';c.fillRect(0,0,1280,720);")]:
            f=next(i for i in new['items'] if frame_key(i)==k)['frames'][-1]
            control=code.replace(" return can.toDataURL", " "+expression+" return can.toDataURL")
            raw=page.evaluate(control,dict(f,url='plate'))
            (work/(what+'.png')).write_bytes(base64.b64decode(raw))
        browser.close()
def data(side,rule,k,folder,archive):
    before=side=='before'
    source=old if before else new
    rows=source['items']
    i=next(i for i in rows if frame_key(i)==k)
    pic=picture(i)
    folder.mkdir(exist_ok=True,parents=True)
    path=path_for(mkkey(k))
    def contents(f):return archive.read(rel(f)) if before else f.read_bytes()
    def unpack(k):
        folder=path_for(mkkey(k))
        return json.loads(contents(folder/'manifest.json'))['refs']
    refs=unpack(k)
    text=contents(path/'prompt.txt').decode('utf8')
    d=dict(key=mkkey(k),text=text,refs=refs,frames=[])
    title='调整前' if before else '调整后'
    if rule in ['asset','pack','leak','speech','set','prompt','seat','angles','pass','pot']:
        pk=folder/'pack'
        for file in ['manifest.json','prompt.txt']+[r[q] for r in refs for q in ('file','upload')]:
            f=pk/file;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(contents(path/file))
        if rule=='leak':
            (folder/'forbidden.png').write_bytes(archive.read(rel(path.parent/'planning/st4_first_frame.png')))
            if before:
                (pk/refs[0]['file']).rename(pk/'costume.png')
                title='改名负例'
        if rule=='pack' and before:
            shutil.copyfile(pic,pk/'upload/unlisted.webp')
            title='多放一张图的负例'
        if rule=='speech' and before:
            title='移除声样的负例'
            d['refs']=[r for r in refs if r['kind']!='audio']
            man=read(pk/'manifest.json');man['refs']=d['refs'];save(pk/'manifest.json',man)
            for r in refs:
                if r['kind']=='audio':
                    for key in ('upload','file'):(pk/r[key]).unlink()
    if rule in ['master','angles','pass']:
        sourceplan=read((src if before else ep)/'prompts.json')['content']['scenes']
        d['order']=[mkkey(s) for s in expected()]
        d['groups']=[dict(shots=g['shots'],duration=g['duration'],text=g['text']) for sc in sourceplan for g in sc.get('groups',[]) if rule=='master' or mkkey(k) in g['shots']]
        if rule=='pass' and not before:text=d['groups'][0]['text']
        if rule=='pass' and before:text='\n'.join(contents(path_for(mkkey('5.'+str(n)))/'prompt.txt').decode('utf8') for n in range(6,10))
    if rule=='pot':
        d['sources']=[]
        (folder/'jugs').mkdir(exist_ok=True)
        for unit in ['4.8','5.6','5.7','5.9']:
            r=next(r for r in unpack(unit) if 'white_pot' in r['key'] or 'p27_' in r['key'] or unit=='4.8' and 'first_frame' in r['key'])
            (folder/'jugs'/(unit+'.png')).write_bytes(contents(path_for(mkkey(unit))/r['file']))
            d['sources'].append(r['src'])
        pic=folder/'jugs/4.8.png'
    if rule in ['state','dream','format']:
        eligible={'state':['5.6','5.7','5.8','5.9'],'dream':['1.1','1.23','1.24','1.25'],'format':['2.16','2.17','2.18']}[rule]
        for idx,f in enumerate(f for u in rows if frame_key(u) in eligible for f in u.get('frames',[u])):
            original=picture(f)
            local='frame_%02d'%idx+original.suffix
            shutil.copyfile(original,folder/local)
            item={a:b for a,b in f.items() if a in ['t','beat','grip','pot','seated','gourd','actors']}
            d['frames'].append(dict(item,image=local))
    if rule=='dream':
        if before:pic=picture(next(i for i in rows if frame_key(i)=='1.24'))
        else:pic=picture(i['frames'][3])
    if rule=='source':
        clean=bg(88).parent/'views/set_v2.png'
        d['empty_plate_hash']=sha(clean)
        pic=bg(88) if before else clean
        shutil.copyfile(clean,folder/'approved.png')
    if rule in ('color','single'):
        if before:
            title='受控负例 · '+('偏色' if rule=='color' else '两把壶')
            pic=work/(rule+'.png')
        else: pic=picture(i['frames'][-1])
        if rule=='color':
            shutil.copyfile(picture(next(u for u in new['items'] if frame_key(u)=='3.1')),folder/'reference.png')
    if rule=='time':
        d.update(timeline=[{a:u[a] for a in ['chapter','t','end']} for u in rows],cues=source.get('cues',[]),audio_hash=sha(BASE/'_internal/mix.wav'))
        save(folder/'captions.json',list(cues()))
        shutil.copyfile(BASE/'_internal/mix.wav',folder/'mix.wav')
    p=copy(pic,folder)
    d['picture']=p.name
    save(folder/'input.json',d)
    return dict(image=side+'/'+p.name,title=title,prompt=text if (folder/'pack').is_dir() else '',verdict=['未通过','通过'][not before],evidence='S'+k.replace('.',' · ST')+'　'+('负例为固定扰动，未改原素材。' if '负例' in title else '旧版未提供调度版的结构化数据。' if before and rule in ['master','time','state','dream'] else '保留原始输入，见本例独立材料。'))
def freeze():
    badplates()
    with ZipFile(src/'sources_v1.zip') as archive:
        for key,slug,label,k,reason in seq:
            target=R/slug
            if (target/'fixture.zip').exists(): continue
            target.mkdir(exist_ok=True,parents=True)
            body=inputs['header']+'    '+inputs['rules'][key].replace('\n','\n    ')+'\n'+inputs['tail']+'\n'
            (target/'run.py').write_text(body,encoding='utf8')
            (target/'requirements.txt').write_text('Pillow=='+PIL.__version__+'\nnumpy=='+numpy.__version__+'\nopencv-python-headless=='+__import__('importlib.metadata').metadata.version('opencv-python-headless')+'\n',encoding='utf8')
            case=dict(id=slug,label=label,rule=RULES[key],summary=reason,controls=2)
            for side in ('before','after'):case[side]=data(side,key,k,target/side,archive)
            files=[p for p in sorted(target.rglob('*')) if p.is_file() and p.name not in ['case.json','fixture.zip'] and p!=target/'manifest.json']
            case['files']=len(files)
            save(target/'case.json',case)
            save(target/'manifest.json',{p.relative_to(target).as_posix():sha(p) for p in files+[target/'case.json']})
            verify=subprocess.run([sys.executable,'-I',target/'run.py'],text=True,capture_output=True)
            print(slug,verify.returncode,verify.stdout.strip(),verify.stderr[:220],flush=True)
            if verify.returncode:continue
            with ZipFile(target/'fixture.zip','x') as z:
                for p in files+[target/'case.json',target/'manifest.json']:z.write(p,p.relative_to(target).as_posix())
if __name__=='__main__':freeze()

