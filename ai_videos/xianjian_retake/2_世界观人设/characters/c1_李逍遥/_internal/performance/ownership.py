"""The public reader must belong to the C1 node, including on a deep link and reload."""
from nav_qa import *
from urllib.parse import quote
import collections
def audit(tag):
    out=home/'web'/tag
    out.mkdir(exist_ok=True,parents=True)
    root=rel(drama)+'/stages/continuity/library/角色/'
    key=root+'c1'
    raw=index.read_bytes();allroles=json.loads(raw)
    def entries(record):
        return set(rel(drama/(v if isinstance(v,str)else v[0]))for v in records(record))
    mine=entries(allroles[role.name])
    other=set().union(*(entries(v)for k,v in allroles.items() if k!=role.name))
    pr=rel(role)+'/'
    assert not other&mine
    assert not any(p.startswith(pr) for p in other)
    outside=sorted(x for x in mine if not x.startswith(pr))
    assert all(x.startswith(rel(drama)+'/2_世界观人设/characters/_internal/casting/') or x.startswith(rel(drama)+'/2_世界观人设/_internal/asset_library/c1/')for x in outside)
    assert not any('_transient' in x.split('/') for x in mine)
    cardset=allroles[role.name]['cards']
    assert len(cardset)==46 and all(x['character']=='李逍遥'for x in cardset.values())
    report=dict(entries=len(mine),originalReferences=outside,sharedWithOtherRoles=sorted(other&mine),misplaced=[],cards=len(cardset),visits=[])
    landing=base+'/asset-library?drama=xianjian_retake&category='+quote('角色')+'&subject=c1'
    with sync_playwright()as driver:
        b,v=chrome(driver)
        try:
            go(v,landing)
            def summary():
                header(v)
                c=v.locator('nav.sidebar .tree-active[data-path="'+key+'"]')
                c.wait_for()
                assert c.get_attribute('data-page-lifetime')=='permanent'
                assert '李逍遥' in c.inner_text()
                panel=v.locator('main .character-summary')
                panel.first.wait_for()
                assert len(panel.all())==1
                return panel
            panel=summary()
            report['landing']=panel.inner_text()
            if all('productionPassed' in item for item in cardset.values()):
                for hint,group in [('个人技能','k1'),('人物动作','k2')]:
                    rows=[x for k,x in cardset.items() if k.startswith(group)]
                    assert f"{hint} {sum(r['productionPassed'] for r in rows)}/{len(rows)}" in report['landing'],report['landing']
                assert '本人批准' in report['landing']
            hero=v.locator('main img[loading="lazy"]').first
            if hero.count():
                hero.evaluate('im=>im.decode()')
            v.screenshot(path=str(out/'人物入口.png'))
            # Opening the character directly must also load the link layout,
            # without a preceding visit to the comparison player.
            report['layout']={}
            for size in (1550,1280,1024):
                v.set_viewport_size({'width':size,'height':905})
                rects=summary().evaluate("""e=>{
                    const s=e.getBoundingClientRect(), links=[...e.querySelectorAll('a')];
                    const boxes=links.map(t=>t.getBoundingClientRect());
                    return {display:getComputedStyle(e.querySelector('p')).display,
                       count:links.length,inside:boxes.every(b=>b.width>0 && b.height>0 &&
                       b.left>=s.left && b.right<=Math.min(s.right,innerWidth)+1 && b.top>=s.top && b.bottom<=s.bottom+1),
                       separate:boxes.every((b,i)=>boxes.slice(i+1).every(q=>q.right<=b.left ||
                       q.left>=b.right || q.top>=b.bottom || q.bottom<=b.top))};
                }""")
                report['layout'][size]=rects
                assert rects==dict(display='flex',count=6,inside=True,separate=True),(size,rects)
            v.set_viewport_size({'width':1550,'height':1035})
            for title,src in [('人物主页',role/'c1_李逍遥.md'),('技能总览',role/'skills/README.md'),('人物动作',role/'actions/README.md'),('逐项进度',role/'skills/制作进度.md'),('验收分项',role/'actions/验收分项.md'),('表演与反例',role/'actions/表演与反例.md')]:
                panel=summary()
                node=panel.get_by_role('link',name=title,exact=True)
                assert node.get_attribute('href')==href(src)
                node.click()
                v.wait_for_url(route(src))
                label=at(v,src)
                v.reload(wait_until='domcontentloaded')
                assert at(v,src)==label
                report['visits'].append([rel(src),label])
                v.locator('nav.sidebar [data-path="'+key+'"] .tree-label').first.click()
                summary()
            # Inspect full reader subtree using the real c1 disclosure. Only nodes
            # with data-page-lifetime=permanent count in this walk.
            assert coverage(v,out,mine)
            paths=json.loads((out/'实际展开路径.json').read_bytes())['paths']
            assert paths[0][0]==key and '李逍遥' in paths[0][1]
            assert not any(p in other or '_transient' in p.split('/') for p,_ in paths)
            assert not any(p.startswith(root) and not (p==key or p.startswith(key+'/'))for p,_ in paths)
            report.update(verifiedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),owner=key,permanent=len(set(p for p,_ in paths)&mine))
            assert report['permanent']==len(mine)
            assert json.loads(index.read_bytes())[role.name]==allroles[role.name]
            write(out,'李逍遥导航归属.json',report)
            print('李逍遥',len(mine),'永久入口，主卡实点、刷新',len(report['visits']),'处。其他人物重叠 0，临时 0。')
        except Exception:
            v.screenshot(path=str(out/'归属待核对.png'))
            raise
        finally:b.close()
if __name__=='__main__':audit(sys.argv[1])
