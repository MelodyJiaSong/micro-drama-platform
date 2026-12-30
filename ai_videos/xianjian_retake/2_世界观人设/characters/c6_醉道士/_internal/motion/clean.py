"""核实正式媒体下载内容，在没有 Library 的独立路径中解包。"""
from book import *
from pack import recover
from urllib.parse import quote
from urllib.request import urlopen
def download(rev,token):
    root=M/'takes'/rev
    check=load(root/'source.json')
    file=C/check['artifact']
    assert digest(file)==check['archiveSha']
    url=HOST+'/api/media?path='+quote(local(file))
    at=root/'download.zip'
    if not at.exists():
        with urlopen(url,timeout=240) as sock:
            assert sock.status==200
            data=sock.read()
        assert hashlib.sha256(data).hexdigest()==check['archiveSha']
        with at.open('xb')as f:f.write(data)
    assert digest(at)==check['archiveSha']
    project=recover(rev,token,at)
    textfile(root/(token+'-clean.json'),json.dumps(dict(downloadUrl=url,downloaded=digest(at),source=check['sourceFingerprint'],files=len(check['hashes']),day=datetime.datetime.now().astimezone().isoformat(),cache=(project/'Library').exists(),path=str(project)),indent=2,ensure_ascii=False))
    return project
if __name__=='__main__':print(download(*sys.argv[1:]))
