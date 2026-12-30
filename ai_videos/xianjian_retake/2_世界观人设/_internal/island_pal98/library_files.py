"""仙剑奇侠传 • 仙灵岛永久场景资产目录。交接实物由左栏实际版本投影；不让编辑工作副本改动登记原件。"""
import argparse,hashlib,json,os,shutil,uuid
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
drama=root.parents[2]
shelf=root.parents[1]/'background'/'xianling'/'pal98'
nav=root/'reconciliation'/'navigation'
gallery=nav/'gallery.json'
registry=drama/'_internal'/'asset_registry.json'
delivery=root/'deliveries.json'
report=nav/'library_files.json'
def rd(p):return json.loads(p.read_text('utf8'))
def sha(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def rel(p):return p.resolve().relative_to(Path.cwd()).as_posix()
def project(i,site,version):
    return shelf/site/i/version/(i+'.blend')
def specs(sel=()):
    groups=rd(gallery)['groups'];versions=rd(delivery);live=rd(registry)
    assets={a['id']:a for a in live['assets']};valid=set()
    for g in groups:
        i=g['id']
        if sel and i not in sel:continue
        assert i not in valid
        valid.add(i)
        b=live['buildings'][i];site=b['site'];v=versions[i];ref=b['blender']
        assert g['version']==ref['version']==v and ref['sha256']==g['sha']==assets[ref['id']]['sha256'],i
        folder=project(i,site,v).parent
        levels=rd(root/v/'lod'/i/'inspection.json')
        assert levels['instance']==i and not levels['issues'] and levels['project']==g['sha']
        for j in range(4):
            q=levels['levels'][str(j)]
            file=Path(q['file'])
            out=folder/file.name if j==0 else folder/'lod'/file.name
            if j==0:
                assert file.resolve()==Path(assets[ref['id']]['path']).resolve() and out==project(i,site,v)
                assert q['sha256']==g['sha']
            yield (i,'工程' if not j else '简模',g['url'],file,q['sha256'],out)
        for cam in g['cameras']:
            k=cam['id']
            assert len(cam['pairs'])==5
            env=live['environments'][k]
            item=env if env['instance']==i else env['variants'][i]
            for pair in cam['pairs']:
                name=pair['label'];ref=pair['photo'];file=Path(ref['path']);asset=item['views'][name]
                assert assets[asset['id']]['sha256']==asset['sha256']==ref['sha256']
                assert Path(assets[asset['id']]['path']).resolve()==file.resolve()
                yield (i,'原图',cam['url'],file,ref['sha256'],folder/'views'/k/(name+file.suffix.lower()))
    assert valid==(set(sel) if sel else set(versions))
    if not sel:assert len(valid)==13

def copy_checked(src,dst,target):
    assert src.resolve(strict=True).is_relative_to(root)
    assert dst.resolve().is_relative_to(shelf) and shelf.resolve().is_relative_to(drama)
    assert dst.suffix==src.suffix and src.suffix in ('.blend','.png','.jpg','.webp')
    dst.parent.mkdir(parents=True,exist_ok=True)
    tmp=dst.with_name('.'+uuid.uuid4().hex+'.tmp')
    try:
        shutil.copyfile(src,tmp)
        assert sha(tmp)==target,(src,dst)
        if dst.exists():assert sha(dst)==target,dst
        else:tmp.rename(dst)
    finally:
        if tmp.exists():tmp.unlink()

def run(sel=(),apply=False):
    data=list(specs(sel));last=sha(report)if report.exists()else None
    stats=Counter(row[1]for row in data)
    assert len({path for *_,path in data})==len(data),(len(data),stats)
    assert len({u for *_,u,src,sig,path in data})==stats['工程']+stats['原图']//5
    if not sel:assert stats=={'工程':13,'简模':39,'原图':210},stats
    print('交接范围',stats,flush=True)
    rows=[];working=None;missing=0
    for i,kind,url,source,sig,out in data:
        if working!=i:print('核对',i,flush=True);working=i
        assert source.resolve().is_relative_to(root) and source.is_file()
        assert out.resolve().is_relative_to(shelf)
        if not out.is_file():
            missing+=1
            if apply:copy_checked(source,out,sig)
            else:assert sha(source)==sig,source
        else:
            assert sha(source)==sig and sha(out)==sig,(source,out,'已存在的本机工作文件有变化，保留并另行核对。')
        rows.append(dict(instance=i,kind=kind,path=rel(out),source=rel(source),sha256=sig,url=url,bytes=source.stat().st_size))
    assert data==list(specs(sel))
    print('路径',str(shelf),'新增' if apply else '未放置',missing,'文件数',len(rows),'总字节',sum(t['bytes']for t in rows),flush=True)
    if not apply and missing:raise ValueError('仍有文件未存入场景目录')
    if not sel and apply:
        v=dict(counts=stats,files=rows,versions=rd(delivery))
        if report.exists() and rd(report)==v:return
        if last:
            prev=nav/'shelf_history'/(last+'.json');prev.parent.mkdir(exist_ok=True)
            if not prev.exists():shutil.copyfile(report,prev)
            assert sha(prev)==last
        tmp=nav/(uuid.uuid4().hex+'.tmp')
        tmp.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
        assert last==(sha(report)if report.exists()else None)
        os.replace(tmp,report)
    return rows
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--apply',action='store_true');a.add_argument('keys',nargs='*')
    opts=a.parse_args()
    run(opts.keys,opts.apply)
