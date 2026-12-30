"""锁定审核输入。只提供原始工程、照片、实测、现行登记和原片来源，不传递验收意见。"""
from district import *
from backlot import VIEWS,ART
from blindwalk import Blind,unique,RUN,now,proof,once
from explore import SEEDS
from PIL import Image,ImageDraw,ImageFont
from itertools import chain
import csv
DETAILS={
 'hill':dict(hill_topology='两支路全貌',town_edge='镇侧接口',slope_sign='岔路牌背山侧',branch_high='上岔高处',herb_violet='北坡紫花',herb_vermilion='山道红穗'),
 'temple':dict(temple_topology='庙坪及下层',gate_cross='正面门坎',broken_wood='山墙缺口',well_side='井沿石路',southern_bend='下层转折',rear='屋后及脊线',east_cut='东口回看'),
 'shrine_hall':dict(structure='檩椽和瓦下',altar_detail='后案及小像',lateral_walk='侧墙与门口',ceramics='香炉与旧砖',gate_cross='门内外同轴')}
def home_file(key,angle):return ART/key/(VIEWS[key][angle]+'.png')
def levels_for(k):return stage(k)/'levels'/SITES[k]/'checked.json'
def figures(k):
    folder=stage(k)
    return {title:folder/'scout'/(k+'_'+angle+'.png')for angle,title in ANG.items()}
def details(k):
    folder=stage(k)
    out={name:folder/'details'/(q+'.png')for q,name in DETAILS[k].items()}
    if k=='shrine_hall'and (folder/'fixture.json').is_file():
        out['西墙低处全貌']=folder/'close/west_wall.png'
        out['横灯与矮方木件']=folder/'close/west_foot.png'
    out['等身静态标尺 · 1.78 米']=folder/'clearance'/(k+'.png')
    out['实测方位与尺度']=folder/'clearance'/(k+'_map.png')
    for slot in ('alternate','panorama'):
        label=('清晨对照' if k=='hill'else '三更对照')if slot=='alternate'else '球面全景 · 勘景'
        out[label]=folder/slot/(k+'.png')
    return out
def locked(k):
    root=stage(k);site=SITES[k];h=sha(master(k))
    assert load(root/(site+'_walk.json'))['project']==load(root/(site+'_lenses.json'))['project']==h
    assert load(root/(site+'_verified.json'))['project']==h
    assert load(levels_for(k))['project']==h
    if site=='temple'and (root/'fixture.json').exists():
        fix=load(root/'fixture.json')
        assert fix['project']==h and fix['layout']==sha(layout(k))
        extra=load(root/'close/west.json')
        assert extra['project']==h and extra['layout']==fix['layout'] and extra['script']==sha(HERE/'focus743.py')
        assert set(extra['views'])=={'west_wall','west_foot'}
        for name,desc in extra['views'].items():
            assert sha(root/'close'/(name+'.png'))==desc['sha256']
    static=load(root/'clearance'/(k+'.json'))
    assert static['project']==h and not static['issues'] and not static['limit']
    assert static['figure']==proof(root/'clearance'/(k+'.png'))
    diagram=load(root/'clearance'/(k+'_map.json'))
    assert diagram['project']==h and diagram['figure']==proof(root/'clearance'/(k+'_map.png'))
    assert all(p==proof(REPO/p['path'])for p in diagram['inputs'])
    for ident in ('scout','details'):
        t=root/ident;data=load(t/(site+'.json'))
        assert data['source']==h
        seen=load(t/(site+'_done.json'))
        assert set(data['cameraNames'])==set(seen)
        for name,q in seen.items():
            assert q==dict(file=relative(t/(name+'.png')),sha256=sha(t/(name+'.png')))
    for slot in ('alternate','panorama'):
        q=load(root/slot/(k+'.json'))
        assert q['project']==h and q['area']==k and q['sha256']==sha(root/slot/(k+'.png'))
    assert load(ROOT/'joined.json')['instances'][site]==h
    if site=='temple':assert load(root/'threshold.json')['project']==h
    assert all(home_file(k,name).exists()for name in ANG)
def metrics(img):
    with Image.open(img)as im:
        f=im.convert('RGB')
        rgb=np.asarray(f,np.float64)
        ym=rgb @ np.array([.2126,.7152,.0722])
        hue=rgb.reshape(-1,3)
        mean=hue.mean(axis=0)
        rows={}
        for j,a in [('暗部',ym<6),('亮部',ym>249),('中间调',(ym>65)&(ym<150))]:
            rows[j]=round(float(np.mean(a)*100),3)
        return dict(**filelink(img),size=[im.width,im.height],meanRGB=mean.round(2).tolist(),lumaP01_10_50_90_99=np.round(np.percentile(ym,[1,10,50,90,99]),2).tolist(),percent=rows)
def camera_light(k):
    d={}
    for a,title in ANG.items():
        d[title+'写实']=home_file(k,a)
        d[title+'勘景']=figures(k)[title]
    d['球面全景']=stage(k)/'panorama'/(k+'.png')
    d['另一时段']=stage(k)/'alternate'/(k+'.png')
    raw=dict(basis='文件解码的 sRGB 码值。Y=0.2126R+0.7152G+0.0722B。暗部 <6，亮部 >249。同一场地五向、球面全景及两时段对照。',samples={a:metrics(f)for a,f in d.items()})
    pt=stage(k)/'color'/(k+'.json')
    once(pt,raw)
    return pt
def raw_assets(k):
    site=SITES[k];root=stage(k)
    row=load(REG);data=load(SPACES)
    home=row['environments'][k];assets={a['id']:a for a in row['assets']}
    def resource(ref):
        a=assets[ref['id']]
        assert assetlink(a)==ref
        q=REPO/a['path'];assert sha(q)==ref['sha256']
        return q
    assert resource(home['blender'])==master(k)
    assert resource(home['layout'])==layout(k)
    assert row['buildings'][site]['blender']==home['blender']
    assert home['master']==home['views']['正向']
    assert data['nodes'][NODES[k]]['area']==k
    documentation={}
    for angle,label in ANG.items():
        assert resource(home['views'][label])==home_file(k,angle)
        documentation[label]=dict(file=filelink(home_file(k,angle)),photo=assets[home['views'][label]['id']]['photo'])
    reg=ar.Registry.model_validate(row)
    space=ar.SpatialCatalog.model_validate(data)
    reg._space_ids=space.validate_assets(reg);reg._spatial=space
    entry=reg.environments[k]
    er.check_spatial_files(DRAMA,{z.id:z for z in reg.assets},space,NODES[k],entry)
    # 只向审查者提供原始坐标、正式的布局、图像引用、量测、页址。
    nodes=[NODES[k]]+[p for p in (site,'slope')if p!=NODES[k]]
    return dict(space=NODES[k],area=k,instance=site,deck=home['deck'],title=home['title'],stage=home['simulation'],
                fullURL='http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck='+home['deck']+'&id='+k+'&instance='+site,
                nodes={key:{name:val for name,val in data['nodes'][key].items() if name in ('title','parent','kind','area','site','states','placement')}for key in nodes},
                passages=[p for p in data['passages']if NODES[k] in (p['start'],p['end'])],
                fingerprint=ar.fingerprint(entry),spatial=er.spatial_fingerprint(space,NODES[k]),
                master=home['master'],files=documentation,project=proof(master(k)),layout=proof(layout(k)),
                catalog=reg.schemaVersion,rule=er.RULE)
def images_for(k):
    base=stage(k)
    group={}
    group['views']=list(chain.from_iterable([(v+' · 写实',home_file(k,a)),(v+' · 工程',figures(k)[v])]for a,v in ANG.items()))
    group['details']=list(details(k).items())
    # 涉及跨区视点也直接提供相邻场景的实渲和正式图。
    other={'hill':('temple',),'temple':('shrine_hall','hill'),'shrine_hall':('temple',)}[k]
    group['joins']=[(TITLES[q]+' · '+label,ref)for q in other for label,ref in [
        ('正向写实',home_file(q,'front')),('正向工程',figures(q)['正向']),('布局写实',home_file(q,'plan')),('布局工程',figures(q)['俯视布局'])]]
    if k=='temple':
        extra=images_for('shrine_hall')
        group['hall_views']=extra['views']
        group['hall_details']=extra['details']
    return group
def sources(k):
    root=stage(k);s=SITES[k]
    extra=[]
    if REV in ('m10','m11'):
        if s=='hill':extra=[HERE/'m09/plants.json',root/'surface.json'] if REV=='m11' else [root/'plants.json']
        else:
            extra=[HERE/'evidence/resume730/stone/walk.json',HERE/'m09/terrace.json',root/'stone_landings.json',HERE/'m10/slabs_uv.json']
            if REV=='m11':
                extra.append(root/'west.json')
                if (root/'fixture.json').is_file():
                    extra.extend([root/'fixture.json',root/'close/west.json',HERE/'evidence/resume743/west_wood/walk.json'])
    return [layout(k),levels_for(k),ROOT/'joined.json',
            *extra,
            *(root/(s+'_'+n+'.json')for n in ('verified','lenses','walk','anchors','cues')),
            *([root/'threshold.json',root/'spill.json'] if s=='temple' else []),
            HERE/'game/sweep'/k/'grid.json',root/'color'/(k+'.json'),root/'clearance'/(k+'.json'),
            root/'clearance'/(k+'_map.json'),root/(k+'_landings.json'),
            root/'panorama'/(k+'.json'),root/'alternate'/(k+'.json'),root/'说明'/(k+'.md')]
def filmstrip(target,items,max_rows=3,cols=2,width=676):
    target.parent.mkdir(parents=True,exist_ok=True)
    files=[]
    height=round(width*9/16)
    stride=max_rows*cols
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
    for first in range(0,len(items),stride):
        pair=items[first:first+stride]
        out=Image.new('RGB',((width+8)*cols,((len(pair)+cols-1)//cols)*(height+42)),'#151919')
        pen=ImageDraw.Draw(out)
        for i,(label,file)in enumerate(pair):
            x=(i%cols)*(width+8);y=i//cols*(height+42)
            with Image.open(file)as pic:
                pic=pic.convert('RGB');pic.thumbnail((width,height),Image.Resampling.LANCZOS)
                out.paste(pic,(x+(width+8-pic.width)//2,y+35+(height-pic.height)//2))
            pen.text((x+8,y+3),label,font=font,fill='#ebddbc')
        name=target.with_name(target.name+'-%02d.jpg'%(1+first//stride))
        out.save(name,quality=96,subsampling=0)
        files.append(name)
    return files
def visible(ticket):
    ticket.verify()
    here=ticket.w;k=ticket.k
    assert ticket.start['version']==REV
    locked(k)
    observed=raw_assets(k)
    once(here/'registry.json',observed)
    source=images_for(k)
    rows=[];sheets={}
    for group,pics in source.items():
        files=filmstrip(here/'sheets'/group,pics)
        print(group,'\n  '+'\n  '.join(str(f)for f in files))
        sheets[group]=[proof(f)for f in files]
        rows.extend((name,loc)for name,loc in pics)
    rows.extend([(f.name,f)for f in sources(k)])
    if k=='temple':
        locked('shrine_hall')
        once(here/'registry_hall.json',raw_assets('shrine_hall'))
        rows.append(('殿内登记字段',here/'registry_hall.json'))
        rows.extend([('殿内 '+f.name,f)for f in sources('shrine_hall') if f not in sources(k)])
    rows.append(('登记字段',here/'registry.json'))
    once(here/'bundle.json',[[x,relative(f)]for x,f in rows])
    once(here/'offered.json',dict(baseline=sha(here/'sealed.json'),time=now(),bundle=sha(here/'bundle.json'),
        files=[proof(f)for _,f in rows],sheets=sheets))
    print('主页',observed['fullURL'])
    print('实际工程',master(k),'布局',layout(k))
    print('重开测点用 PAL 坐标。相机与射线参数用工程坐标。',k)
    print('勘景',list(load(layout(k))[k]['views']))
    print('地标',[(label,pos[1:])for label,pos in load(layout(k))[k]['anchors'].items()])

if __name__=='__main__':
    for k in sys.argv[1:]:
        locked(k);print(camera_light(k))
