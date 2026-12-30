"""Poly Haven CC0 材质。只下载公开静态文件，含日志、实测像素和 SHA。"""
from picture import ROOT,ART,RequestLog,write,sha,Image,ThreadPoolExecutor
import sys
from urllib.error import HTTPError
FOLDER=ART/'_build/pbr'
def texture(args):
    key,channel=args
    res='2k'
    url=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{res}/{key}/{key}_{channel}_{res}.jpg'
    f=FOLDER/f'{key}_{channel}.jpg'
    if not f.is_file():
        try: RequestLog(f).download('Poly Haven CC0',url,f,timeout=75)
        except Exception as ex:
            print(url,str(ex),flush=True);return None
    with Image.open(f)as im:
        im.verify()
        print(f.name,im.size,flush=True)
    return dict(asset=key,channel=channel,license='https://polyhaven.com/license',page='https://polyhaven.com/a/'+key,url=url,file=f.name,sha256=sha(f),size=im.size)
if __name__=='__main__':
    keys=['rough_wood','tree_bark_03','rock_face_03','forest_ground_04','brown_mud_leaves_01','aerial_grass_rock']
    jobs=[(k,c)for k in keys for c in ['diff','rough','nor_gl','disp']]
    with ThreadPoolExecutor(3)as pool:
        result=[r for r in pool.map(texture,jobs)if r]
    write(ART/'cc0_materials.json',result)

