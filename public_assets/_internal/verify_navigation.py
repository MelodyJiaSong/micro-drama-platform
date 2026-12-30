"""从管理站左栏逐个进入公共场地，复核网页链接、原件与常设制作记录。

在仓库根运行 python public_assets/_internal/verify_navigation.py --resume
每个场地有独立断点。只读 5174 或 8766 上现有的界面，不登记入口，不访问外站。
"""
from __future__ import annotations

import argparse
from datetime import datetime
from hashlib import file_digest, sha256
import json
import re
from math import acos, atan, atan2, degrees, dist, isclose, remainder, tau
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlencode, urlsplit, urlunsplit, quote
from zipfile import ZipFile
from urllib.request import HTTPRedirectHandler, build_opener

from playwright.sync_api import expect, sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CLIENT = REPO/'projects/ai_video_management/apps/ui/src'
BASE = 'ai_videos/_shared/_internal/public_assets/'
WEB = REPO/BASE
NAV = 'ai_videos/public_assets'
CAT = WEB/'catalog.json'
GROUPS = ['Eval Suite', '审查单', '工作流', 'AI Videos', '_transient']
RECORDS = {'CHECKPOINT.md': '续做记录', 'progress.md': '工程快照'}


def navigation_scopes(catalog):
    common=dict.fromkeys(['制作记录','分区','图册','工程筛选','资料'])
    return {**common, **{s['id']:s for s in catalog['items']+catalog['studies']}}


def digest(path):
    with path.open('rb') as file:
        return file_digest(file, 'sha256').hexdigest()


def stamp():
    code = [Path(__file__), CLIENT/'lib/publicAssets.ts', CLIENT/'lib/publicSpaces.ts', CLIENT/'App.tsx']
    code += [CLIENT/'components'/name for name in (
        'Sidebar.tsx', 'TransientNav.tsx', 'PublicAssetsPage.tsx', 'PublicAssetsPage.css', 'PublicAssetBook.tsx', 'PublicSpacePanel.tsx')]
    spaces=[v['spaceIndex'] for v in json.loads(CAT.read_bytes())['items'] if 'spaceIndex' in v]
    for doc in spaces:
        assert doc['sha256']==digest(WEB/doc['file']),doc['file']
    return {'catalog': digest(CAT), 'code': {p.name: digest(p) for p in code}}


def save(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    tmp.replace(path)


def route(url, filtered=False):
    """Identity ignores user-entered selectors, never a room, instance, view or chapter."""
    parts = urlsplit(url)
    args = parse_qs(parts.query, keep_blank_values=True)
    if filtered:
        args.pop('q', None)
        if args.get('section')==['background']:args.pop('category',None)
        if 'id' in args:
            args.pop('model', None)
            args.pop('category', None)
    return urlunsplit(('', '', unquote(parts.path), urlencode(sorted(args.items()), doseq=True), unquote(parts.fragment)))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Visit:
    def __init__(self, browser, host, catalog, name, cache):
        self.page = page = browser.new_page(viewport={'width': 1440, 'height': 940})
        self.host, self.catalog, self.name, self.cache = host, catalog, name, cache
        self.requests = build_opener(NoRedirect())
        self.errors = []
        self.routes, self.media, self.anchors = {}, {}, set()
        self.raw_book = 0
        self.reloaded = []
        self.records = {}
        self.orbits = []
        self.thumbs = []
        page.set_default_timeout(160_000)
        page.on('pageerror', lambda err: self.errors.append(str(err)))
        page.on('response', lambda r: self.errors.append([r.status, r.url]) if r.status >= 400 else None)
        # Capture native destinations, including the source links, before opening a new tab.
        # Browser-created Markdown and coordinate blobs are downloaded normally.
        page.add_init_script("""
        window.navReceipts = [];
        document.addEventListener("click", ev => {
          const a=ev.target.closest("a");
          if (!a || a.href.startsWith("blob:")) return;
          if (a.download || a.target==="_blank") {
            ev.preventDefault();
            window.navReceipts.push([a.href,a.download]);
          }
        }, true);
        """)

    def home(self):
        p = self.page
        response = p.goto(self.host+'/', wait_until='domcontentloaded')
        assert response and response.ok
        nav = p.locator('nav.sidebar')
        expect(nav).to_be_visible()
        roots=nav.locator('[data-nav-root]')
        expect(roots).to_have_count(len(GROUPS))
        assert roots.evaluate_all('rs=>rs.map(r=>r.dataset.navRoot)') == GROUPS
        scope=nav.locator('.tree-item[data-path="ai_videos"]')
        expect(scope).to_be_visible()
        if scope.get_attribute('aria-expanded')=='false':
            scope.click()
        self.pick('', '/public-assets')
        expect(p.locator('.pa-tile')).to_have_count(len(self.catalog['items']))
        self.links()
        if self.name=='图册':
            self.covers(self.catalog['items'])
        if self.name in {'工程筛选','资料'}:
            self.pick('records',None)

    def sections(self):
        p=self.page
        labels={'guides':'制作指南与模板','background':'环境资产','characters':'人物资产','props':'道具资产','other':'其他资产'}
        for key,title in labels.items():
            node=self.node(key)
            expect(node).to_contain_text(title)
            self.pick(key,'/public-assets?section='+key)
            expect(p.locator('.pa-library h1')).to_have_text(title)
            if key in ('characters','props','other'):
                expect(p.locator('.pa-empty h2')).to_have_text('暂无已入库的'+title)
                expect(p.locator('.pa-tile')).to_have_count(0)
            elif key=='background':
                self.covers(self.catalog['items'])
                level=int(node.get_attribute('aria-level'))+1
                direct=p.locator(f'nav.sidebar [aria-level="{level}"][data-path^="{NAV}/background/"] .tree-label')
                assert direct.all_text_contents()==[r["name"] for r in self.catalog['items']],direct.all_text_contents()
            self.reload(key)
            expect(p.locator('.pa-library h1')).to_have_text(title)

    def decoded(self,selector,expected):
        photos=self.page.locator(selector)
        expect(photos).to_have_count(len(expected))
        sources=photos.evaluate_all("""async images=>Promise.all(images.map(async img=>{
            img.loading='eager';
            await img.decode();
            return [new URL(img.src).searchParams.get('path'),img.naturalWidth,img.naturalHeight];
        }))""")
        for [file,w,h],view in zip(sources,expected,strict=True):
            small=view.get('thumbnail',view)
            assert file==BASE+small['file'] and w>0 and h>0,(self.name,file,small)
            if 'thumbnail' in view:
                assert w==672 and abs(w/h-16/9)<.035,(view['file'],w,h)

    def covers(self,items):
        cards=self.page.locator('.pa-covers')
        expect(cards).to_have_count(len(items))
        for n,a in enumerate(items):
            # Cover and optional inset must come from the matching site.
            actual=cards.nth(n).locator("img").evaluate_all(
                "imgs=>imgs.map(i=>new URL(i.src).searchParams.get('path'))")
            options={BASE+v.get("thumbnail",v)['file'] for v in a['views']}
            assert 1<=len(actual)<=2 and set(actual)<=options,(a['id'],actual)
            assert actual[0]==BASE+a['views'][0].get("thumbnail",a['views'][0])['file']
        self.decoded('.pa-covers img:first-child',[a['views'][0] for a in items])

    def node(self, key):
        path=NAV+('/'+key if key else '')
        return self.page.locator('nav.sidebar .tree-item[data-path="'+path+'"]')

    def links(self, book=False):
        # Playwright enters shadow roots. model-viewer supplies an inert, hidden AR button even
        # with AR disabled. Keep any visible control or actual link, including shadow-root URLs.
        rows=self.page.locator('.pa-library a[href]').evaluate_all("""as=>as.flatMap(a=>{
            const host=a.getRootNode().host;
            if (host?.localName==="model-viewer" && !host.hasAttribute("ar") &&
                a.id==="default-ar-button" && a.getAttribute("role")==="button" &&
                a.href==="javascript:void(0);" && !a.hasAttribute("download") &&
                !a.checkVisibility() && !a.getClientRects().length) return [];
            return [[a.href,a.download]];
        })""")
        if book:
            self.raw_book=len(rows)
        self.anchors.update(tuple(r) for r in rows)

    def pick(self, key, addr, photo=None):
        p, node = self.page, self.node(key)
        expect(node).to_have_count(1)
        expect(node).to_be_visible()
        if addr is None:
            if node.get_attribute('aria-expanded')!='true':
                node.click()
            expect(node).to_have_attribute('aria-expanded','true')
            return
        node.click()
        expect(node).to_have_attribute('aria-selected','true')
        expect(p.locator('.tree-item[aria-selected=true]')).to_have_count(1)
        assert route(p.url)==route(addr),(key, p.url, addr)
        assert p.url.startswith(self.host+'/')
        self.routes[key]=route(addr)
        if key.startswith('README.md/'):
            expect(p.locator('.pa-book-body h2[id="'+key.split('/',1)[1]+'"]')).to_be_visible()
        if photo:
            sel='.pa-proof-image' if 'render=' in addr else '.pa-main-photo'
            element=p.locator(sel).last
            expect(element).to_be_visible()
            src=parse_qs(urlsplit(element.get_attribute('src')).query)
            assert src.get('path')==[BASE+photo], (key,src,photo)
            assert element.evaluate('async el=>{await el.decode();return el.naturalWidth>0 && el.naturalHeight>0}')
        expect(p.locator('.pa-library [role=alert]')).to_have_count(0)
        self.links()

    def reload(self, key):
        p=self.page
        response=p.reload(wait_until='domcontentloaded')
        assert response and response.ok
        expect(self.node(key)).to_have_attribute('aria-selected','true')
        expect(self.node(key)).to_be_visible()
        assert route(p.url)==self.routes[key]
        expect(p.locator('.pa-library h1,.pa-library h2,.pa-proof-image').first).to_be_visible()
        self.reloaded.append(key)
        self.links()

    def local(self, key, info):
        """Use the exact href produced by the click. Verify both its target and the bytes on the server."""
        dest=info['file']
        path=key+'/downloads/'+dest
        p=self.page
        node=self.node(path)
        expect(node).to_be_visible()
        node.click()
        url, name=p.evaluate('window.navReceipts.shift()')
        req=urlsplit(url)
        assert name==dest and url.startswith(self.host+'/api/media?'), (path,url,name)
        assert parse_qs(req.query).get('path')==[BASE+dest]
        with self.requests.open(url,timeout=360) as response:
            assert response.status==200
            stream=sha256()
            size=0
            while chunk:=response.read(1024*1024):
                stream.update(chunk)
                size+=len(chunk)
        assert stream.hexdigest()==info['sha256'] and size>0,(path,size)
        assert size==info.get('bytes',size), (path,size)
        self.media[path]={'file':dest,'bytes':size,'url':url,'sha256':stream.hexdigest()}

    def blob(self,key,name,item=None):
        path=key+'/downloads/'+name
        with self.page.expect_download() as pending:
            self.node(path).click()
        download=pending.value
        assert download.suggested_filename==(name if item else '公共资产库.md')
        body=download.path().read_bytes()
        if item:
            assert json.loads(body)==item['layout']
        else:
            md=body.decode('utf-8')
            assert '](background/' not in md and '/api/media?' in md and '## 制作与验收指南' in md
        self.media[path]={'file':name,'blob':True,'bytes':len(body)}

    def document(self,key,info,pack=None,member_path=None):
        name=info['file'].replace('_drawing.txt','.svg')
        path=key+'/downloads/'+name
        with self.page.expect_download() as pending:
            self.node(path).click()
        download=pending.value
        assert download.suggested_filename==name
        data=download.path().read_bytes()
        assert len(data)==info['bytes'] and sha256(data).hexdigest()==info['sha256']
        assert data==(WEB/info['file']).read_bytes()
        same=False
        if pack:
            root='public_assets/' if key=='README.md' else key.split('/')[-1]+'/'
            member=member_path or ('SHA256SUMS.txt' if name.endswith('_SHA256SUMS.txt') else name)
            with ZipFile(WEB/pack['file']) as z:
                assert data==z.read(root+member),path
            same=True
        self.media[path]={'file':name,'blob':True,'bytes':len(data),'sha256':info['sha256'],'zipMember':same}

    def category(self, study, name):
        pref='study/' if study else ''
        stage='stage=study&' if study else ''
        if not study:
            self.pick('background','/public-assets?section=background')
            # The landing page lists sites directly. Free text can still locate a category or room.
            search=self.page.locator('.pa-filter input[type=search]')
            expect(self.page.locator('.pa-filter .pa-tabs')).to_have_count(0)
            search.fill(name)
            expect(self.node('background')).to_have_attribute('aria-selected','true')
            self.page.wait_for_url(lambda url: parse_qs(urlsplit(url).query).get('q')==[name])
            matched=self.page.locator('.pa-tile').evaluate_all("ts=>ts.map(t=>new URL(t.href).searchParams.get('id'))")
            assert {r['id'] for r in self.catalog['items'] if r['category']==name}<=set(matched)
            if self.name=='ENV026':
                search.fill('临庭静室 起火')
                dest='/public-assets?id=ENV026&instance=ENV026-A&space=quiet&state=fire'
                expect(self.page.locator('.pa-results a')).to_have_count(1)
                expect(self.page.locator('.pa-results a')).to_have_attribute('href',dest)
                self.links()
            search.fill('')
            expect(self.page.locator('.pa-tile')).to_have_count(len(self.catalog['items']))
            return
        if study:
            self.pick('records',None)
            self.pick('study','/public-assets?stage=study')
            expect(self.page.locator('.pa-tile')).to_have_count(len(self.catalog['studies']))
        self.pick(pref+'category/'+name,'/public-assets?'+stage+'category='+quote(name))
        expect(self.page.locator('.pa-tile')).to_have_count(
            sum(r['category']==name for r in self.catalog['studies' if study else 'items']))
        self.links()

    def hierarchy(self,item,base_path,base_url):
        graph=item['spaces']
        instance=graph['instance']
        site=item['id']
        nodes=graph['nodes']
        views={v['key']:v for v in item['views']}
        photos={r['key']:r for r in item['renders'] if r['kind']=='lighting'}
        seen=set()
        p=self.page
        def descend(key):
            assert key not in seen
            seen.add(key)
            node=nodes[key]
            path=base_path
            url=base_url
            if key!=site:url+='&instance='+instance
            if key==instance:
                path+='/instance/'+instance
                self.pick(path,url)
                expect(p.locator('.pa-assembly')).to_contain_text(item['assembly']['file'])
                expect(p.locator('.pa-detail .pa-bundle')).to_have_count(1)
                expect(p.locator('.pa-info a[download$=".blend"]')).to_have_count(1)
            elif key!=site:
                path+='/room/'+key
                url+='&space='+key
                self.pick(path,url)
                expect(p.locator('.pa-detail h1')).to_have_text(node['title'])
            else:
                expect(p.locator('.pa-detail [download$=".blend"],.pa-detail [download$=".zip"]')).to_have_count(0)
            expect(p.locator('.pa-space-panel')).to_have_attribute('data-space',key)
            children=[k for k,v in nodes.items() if v['parent']==key]
            expect(p.locator('.pa-node')).to_have_count(len(children))
            if key not in (site,instance):
                expect(p.locator('.pa-detail [download$=".blend"],.pa-detail [download$=".zip"],.pa-detail [download$=".glb"]')).to_have_count(0)
                if node['parent']!=instance:
                    expect(p.locator('.pa-locator')).to_have_count(1)
            states=node['states']
            if len(states)>1:
                self.pick(path+'/states',None)
                for state,info in states.items():
                    target=path+'/state/'+state
                    self.pick(target,url+'&state='+state)
                    expect(p.locator('.pa-space-panel')).to_have_attribute('data-space',key)
                    expect(p.locator('.pa-states [aria-current="page"]')).to_have_text(info['title'])
                    if state=='normal':continue
                    expect(p.locator('.pa-state-detail')).to_have_attribute('data-state',state)
                    files=p.locator('.pa-state-image').evaluate_all("""async imgs=>Promise.all(imgs.map(async i=>{
                        await i.decode();
                        return [new URL(i.src).searchParams.get('path'),i.naturalWidth,i.naturalHeight];
                    }))""")
                    assert files and all(f[1:]==[1920,1080] for f in files)
                    names={row[0] for row in files}
                    for f in item.get('stateImages',[]):
                        if f['state']!=state:continue
                        if info['from']==key:
                            assert BASE+f['file'] in names and BASE+photos[f['camera']]['file'] in names
                            self.local(base_path,f)
                    if state=='fire' and key=='quiet':
                        self.reload(target)
                        expect(p.locator('.pa-state-image')).to_have_count(3)
            for k in node['cameras']:
                self.pick(base_path+'/view/'+k,url+'&view='+k,views[k]['file'])
                expect(p.locator('.pa-space-panel')).to_have_attribute('data-space',key)
                if key=='quiet':self.reload(base_path+'/view/'+k)
            for c in children:descend(c)
        descend(site)
        assert seen==set(nodes),(seen,set(nodes))
        # A direct bookmark must survive a fresh browser, including the instance and space ancestry.
        camera=next(reversed(views))
        key=base_path+'/view/'+camera
        if not self.node(key).count():
            p.goto(self.host+self.routes[key],wait_until='domcontentloaded')
        else:self.pick(key,self.routes[key],views[camera]['file'])
        self.reload(base_path+'/view/'+camera)

    def site(self, item):
        study=item['stage']=='study'
        self.category(study,item['category'])
        k=item['id']
        head='/public-assets?'+('stage=study&' if study else '')+'id='+k
        path='background/'+k
        self.pick(path,head)
        expect(self.page.locator('.pa-detail h1')).to_have_text(item['name'])
        self.decoded('.pa-strip img',item['views'])
        self.thumbs.extend(v['thumbnail']['file'] for v in item['views'] if 'thumbnail' in v)
        spec=item.get('layout',{}).get('structure')
        views={v['key']:v for v in item['views']}
        if spec:
            self.hierarchy(item,path,head)
        else:
            for v,row in views.items():
                self.pick(path+'/view/'+v,head+'&view='+v,row['file'])
            self.reload(path+'/view/'+v)
        if item.get('blender') and item.get('layout'):
            self.scout(item,path,head)
        checks=item.get('renders',[])
        plan=item.get('plan',{}).get('preview')
        if item.get('blender') or item.get('archive') or checks or plan:
            self.pick(path+'/documents',None)
            if pack:=item.get('archive'):
                self.local(path,pack)
                if pack.get("manifest"):self.document(path,pack["manifest"],pack)
                if 'spaceIndex' in item:
                    ident=spec['instance']
                    self.document(path,item['spaceIndex'],pack,'instances/'+ident+'/'+ident+'_spaces.json')
            if model:=item.get('blender'):
                self.local(path,model)
                self.local(path,model['preview'])
                if doc:=item.get('coordinates'):self.document(path,doc,pack)
                else:self.blob(path,k+'_layout.json',item)
            if plan:
                if vector:=item['plan'].get('vector'):self.document(path,vector,pack)
                self.pick(path+'/render/plan',head+'&render=plan',plan['file'])
            for kind in ('plates','lighting'):
                rows=[r for r in checks if r['kind']==kind]
                if rows and kind=='lighting':
                    self.pick(path+'/renders',None)
                for r in rows:
                    code=kind+'.'+r['key']
                    self.pick(path+'/render/'+code,head+'&render='+code,r['file'])
        if checks or plan:
            self.reload(path+'/render/'+(code if checks else 'plan'))
            self.pick(path+'/proofs',None)
            for info in ([plan] if plan else [])+checks:
                self.local(path,info)
        self.pick(path+'/originals',None)
        for v in views.values():
            self.local(path,v)

    def scout(self,item,path,head):
        """Verify the real viewer in the same document across the whole cinema camera list."""
        p=self.page
        site=item['id']
        layout=item['layout']
        cut=bool(layout.get('structure',{}).get('cutaway'))
        ids={c['id']:c for c in layout['cameras']}
        model=p.locator('.pa-scout model-viewer')
        node=path+'/scout/'
        def ready(code):
            expect(p.locator('.pa-scout')).to_have_attribute('data-scout',code)
            expect(model).to_have_js_property('loaded',True,timeout=270_000)
            expect(model).to_have_js_property('modelIsVisible',True,timeout=150_000)
            expect(model).to_be_in_viewport()
            expect(p.locator('.pa-scout [aria-pressed=true]')).to_have_count(1)
            expected=item['blender']['preview']['file']
            assert parse_qs(urlsplit(model.get_attribute('src')).query)['path']==[BASE+expected]
            expect(p.locator('.pa-library [role=alert]')).to_have_count(0)
        def read_pose():
            return model.evaluate("""async el=>{
                await el.updateComplete;
                await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
                const o=el.getCameraOrbit(), c=el.getCameraTarget();
                return {pose:[el.getFieldOfView(),o.theta,o.phi,o.radius,c.x,c.y,c.z],
                    layers:el.model.materials.filter(m=>m.name.startsWith('CUT_')).map(m=>[m.name,m.pbrMetallicRoughness.baseColorFactor[3]])};
            }""")
        for code in ['overview',*(['cut'] if cut else []),*ids]:
            url=head
            if graph:=item.get('spaces'):
                url+='&instance='+graph['instance']
                owner=next((k for k,n in graph['nodes'].items() if code in n['cameras']),None)
                if owner:url+='&space='+owner
            self.pick(node+code,url+'&scout='+code)
            ready(code)
            if code=='overview':
                model.evaluate('m=>window.scoutMaster=m')
            else:
                assert model.evaluate('m=>m===window.scoutMaster'),(site,code,'Model reloaded on viewpoint change')
            out=read_pose()
            if cut:
                assert out['layers'],site
                hidden=set(ids.get(code,{}).get('hideLayers',[]))
                seen=set()
                for name,alpha in out['layers']:
                    match=re.match(r'^CUT_LAYER([0-9]+)_',name)
                    index=int(match[1]) if match else None
                    if not alpha:seen.add(index)
                    assert alpha==int(code!='cut' and index not in hidden),(site,code,name,alpha)
                if code!='cut':assert hidden==seen,(site,code,hidden,seen)
            if code in ids:
                cam=ids[code]
                x,y,z=cam['target']
                a,b,c=cam['eye']
                radius=dist((x,y,z),(a,b,c))
                frame=model.bounding_box()
                assert frame and abs(frame["width"]/frame["height"]-16/9)<.006,(site,code,frame)
                reference=[degrees(2*atan(10.125/cam['lens'])),0 if (a,b)==(x,y) else atan2(a-x,y-b),acos((c-z)/radius),radius,x,z,-y]
                def matches(actual):
                    for j,(u,v) in enumerate(zip(actual,reference)):
                        if j==1:
                            if abs(remainder(u-v,tau))>.003:return False
                        elif not isclose(u,v,rel_tol=.001,abs_tol=.003):return False
                    return True
                if not matches(out['pose']):
                    out=read_pose()
                    assert matches(out['pose']),(site,code,out['pose'],reference)
                self.orbits.append(code)
        # Bookmarked 3D locations must reopen in view after a fresh browser navigation.
        self.reload(node+code)
        ready(code)
        self.links()

    def book(self):
        path='README.md'
        self.pick('guides','/public-assets?section=guides')
        self.pick(path,'/public-assets?book=1')
        expect(self.page.locator('.pa-book-body img.pa-book-plan')).to_have_count(len(self.catalog['items']))
        self.decoded('.pa-location-cover',[a['views'][0] for a in self.catalog['items']])
        self.links(book=True)
        headings=self.page.locator('.pa-book-body h2[id]').evaluate_all('items=>items.map(el=>[el.id,el.textContent])')
        assert len({id for id,_ in headings})==len(headings)>0
        if 'headings' in self.catalog['handbook']:
            assert self.catalog['handbook']['headings']==[name for _,name in headings]
        for slug,_ in headings:
            self.pick(path+'/'+slug,'/public-assets?book=1#'+quote(slug))
            heading=self.page.locator('.pa-book-body h2[id="'+slug+'"]')
            expect(heading).to_be_in_viewport()
            self.reload(path+'/'+slug)
            expect(heading).to_be_in_viewport()
        self.blob(path,path)
        bundle=self.catalog['handbook']['bundle']
        self.local(path,bundle)
        if bundle.get('manifest'):self.document(path,bundle['manifest'],bundle)

    def models(self):
        prefix='/public-assets?stage=study'
        self.pick('study',prefix)
        self.covers(self.catalog['studies'])
        with_model=[r for r in self.catalog['studies'] if r.get('blender')]
        if not with_model:
            expect(self.node('study/model')).to_have_count(0)
            return
        prefix+='&model=1'
        for c in ['', *dict.fromkeys(r['category'] for r in with_model)]:
            key='study/model'+('/category/'+c if c else '')
            self.pick(key,prefix+('&category='+quote(c) if c else ''))
            expected=[r['id'] for r in with_model if not c or r['category']==c]
            for reload in [False,True]:
                if reload:self.reload(key)
                expect(self.page.locator('.pa-filter input[type=checkbox]')).to_be_checked()
                tiles=self.page.locator('.pa-tile')
                expect(tiles).to_have_count(len(expected))
                assert tiles.evaluate_all("ts=>ts.map(t=>new URL(t.href).searchParams.get('id'))")==expected
                self.links()

    def sources(self):
        self.pick('sources',None)
        for label, (_,expected,_) in self.catalog['sources'].items():
            assert expected.startswith('https://')
            key='sources/'+label
            self.node(key).click()
            url,filename=self.page.evaluate('window.navReceipts.shift()')
            assert url==expected and not filename,(key,url,expected)
            self.media[key]={'external':url}

    def read_records(self):
        p=self.page
        active={route(v['href']) for v in p.request.get(self.host+'/api/navigation/transient').json()}
        for file,title in RECORDS.items():
            if file!=next(iter(RECORDS)):
                self.home()
            self.pick('records',None)
            a=p.locator('nav.sidebar .tree-item[data-path="'+BASE+file+'"]')
            expect(a).to_be_visible()
            expect(a).to_have_count(1)
            expect(a).to_contain_text(title)
            addr='/file/'+quote(BASE+file,safe='')
            assert route(addr) not in active,addr
            a.click()
            p.wait_for_url(lambda u: route(u)==route(addr))
            expect(a).to_have_attribute('aria-selected','true')
            response=p.reload(wait_until='domcontentloaded')
            assert response and response.ok and route(p.url)==route(addr)
            expect(a).to_have_attribute('aria-selected','true')
            expect(p.locator('nav.sidebar .tree-item[aria-selected=true]')).to_have_count(1)
            expect(p.locator('main[data-page-lifetime=permanent]')).to_be_visible()
            expect(p.locator('main h1,main .markdown-view p').first).to_be_visible()
            assert title in p.locator('main').inner_text()
            self.records[title]=route(addr)
            self.anchors.update(tuple(r) for r in p.locator('main .markdown-view a[href]').evaluate_all(
                'as=>as.map(a=>[a.href,a.download])'))

    def report(self):
        assert not self.errors,self.errors[:4]
        return {'group':self.name,'routes':self.routes,'media':self.media,'links':sorted(self.anchors),
                'rawBookLinks':self.raw_book,'modelViews':self.orbits,'thumbnails':self.thumbs,'reload':self.reloaded,'records':self.records,
                'time':datetime.now().astimezone().isoformat(timespec='seconds')}


def reconcile(groups,host,browser):
    routes, media, reloads, anchors, records = {}, {}, set(), set(), {}
    for row in groups:
        for k,v in row['routes'].items():
            assert k not in routes or routes[k]==v
            routes[k]=v
        for k,v in row['media'].items():
            assert k not in media
            media[k]=v
        reloads.update(row['reload'])
        anchors.update(tuple(pair) for pair in row['links'])
        records.update(row['records'])
    assert len(records)==len(RECORDS)
    lookup=set(routes.values())|set(records.values())
    assert len(lookup)==len(routes)+len(records),'Duplicate sidebar URL'
    remote={v['external'] for v in media.values() if 'external' in v}
    local={v['url']:v['file'] for v in media.values() if 'url' in v}
    blobs=[v['file'] for v in media.values() if 'blob' in v]
    assert len(local)+len(remote)+len(blobs)==len(media)
    guidelines={k for k in routes if k.startswith("README.md/") and any(v in k for v in ("指南","模板","空间、实例与状态"))}
    orphan=[]
    for href, filename in sorted(anchors):
        if href.startswith(host+'/api/media?'):
            if href not in local or (filename and local[href]!=filename):
                orphan.append([href,filename])
        elif href in remote:
            continue
        elif not href.startswith(host+'/') or route(href,filtered=True) not in lookup:
            orphan.append([href,filename])
    if orphan:
        raise ValueError(f'{len(orphan)} unrepresented links: {orphan[:5]}')
    assert len(guidelines)>=3,guidelines
    return dict(routes=len(routes),modelViews=sum(len(row['modelViews']) for row in groups),records=len(records),localSha=len(local),blobs=len(blobs),
                externalTargets=len(remote),reloaded=len(reloads),handbookLinks=sum(r['rawBookLinks'] for r in groups),
                thumbnails=sum(len(row["thumbnails"]) for row in groups),
                uniqueLinks=len(anchors),guidelines=len(guidelines),zipMatches=sum(bool(x.get("zipMember")) for x in media.values()),unmapped=0)


def main():
    if not __debug__:
        raise RuntimeError('This test needs assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,choices=[5174,8766],default=5174)
    parser.add_argument('--resume',action='store_true',help='复用同版本成功的整组记录')
    parser.add_argument('--only',nargs='+',help='选择分区、图册、工程筛选、资料、制作记录或场地编号，不会生成全量通过结论')
    args=parser.parse_args()
    before=stamp()
    catalog=json.loads(CAT.read_bytes())
    for item in catalog['items']:
        item['spaces']=json.loads((WEB/item['spaceIndex']['file']).read_bytes())
    host=f'http://127.0.0.1:{args.port}'
    ident=sha256(json.dumps(before,sort_keys=True).encode()).hexdigest()
    cache=REPO/'.cache/public_assets/navigation'/str(args.port)/ident[:16]
    cache.mkdir(exist_ok=True,parents=True)
    scopes=navigation_scopes(catalog)
    names=args.only or list(scopes)
    groups=[]
    expect.set_options(timeout=160_000)
    with sync_playwright() as driver:
        exe=next(f for f in [Path('C:/Program Files/Google/Chrome/Application/chrome.exe'),
                             Path(driver.chromium.executable_path)] if f.exists())
        browser=driver.chromium.launch(executable_path=str(exe),headless=True,args=['--use-angle=swiftshader'],timeout=150_000)
        try:
            for name in names:
                item=scopes[name]
                path=cache/(name+'.json')
                if args.resume and path.is_file() and name!='制作记录':
                    saved=json.loads(path.read_bytes())
                    if saved.get('binding')==ident and saved.get('group')==name:
                        print('resume',name,flush=True)
                        groups.append(saved)
                        continue
                print('visit',name,flush=True)
                visit=Visit(browser,host,catalog,name,cache)
                try:
                    visit.home()
                    if item:
                        visit.site(item)
                    elif name=='分区':
                        visit.sections()
                    elif name=='制作记录':
                        visit.read_records()
                    elif name=='图册':
                        visit.book()
                    elif name=='工程筛选':
                        visit.models()
                    else:
                        visit.sources()
                    record=visit.report()
                    record['binding']=ident
                    if digest(CAT)!=before['catalog']:
                        raise RuntimeError('The public catalog changed while testing')
                    save(path,record)
                    groups.append(record)
                    print('pass',name,len(record['routes']),len(record['media']),flush=True)
                except BaseException:
                    print('failed',visit.page.url,visit.errors[:3],flush=True)
                    if not visit.page.is_closed():
                        try:
                            visit.page.screenshot(path=str(cache/(name+'-failure.png')),timeout=15_000)
                        except Exception:
                            pass
                    raise
                finally:
                    visit.page.close()
            if args.only:
                return
            counts=reconcile(groups,host,browser)
            assert before==stamp(),'Catalog or UI changed'
            report={**before,'summary':counts,'server':host,'when':datetime.now().astimezone().isoformat(timespec='seconds')}
            save(HERE/('navigation_report_'+str(args.port)+'.json'),report)
            print('PASS',counts,flush=True)
        finally:
            browser.close()


if __name__=='__main__':
    main()
