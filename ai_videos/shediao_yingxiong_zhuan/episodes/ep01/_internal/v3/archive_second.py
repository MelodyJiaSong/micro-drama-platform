"""剪辑允许复用的实录声音。保留 Commons 信息页和音频原件的校验值。只收原页明确标明公版或 CC0 的素材。"""
from archive_sfx import *
from urllib.parse import unquote
import os
import time
def grab(uri,cap):
 def take():
  req=Request(uri,headers={'User-Agent':'MicroDramaPreview/1.0 (non-interactive; CC0 media documentation)'})
  with urlopen(req,timeout=42)as http:
   assert urlsplit(http.url).hostname in ('commons.wikimedia.org','upload.wikimedia.org')
   blob=http.read(cap+1)
   if len(blob)>cap:raise ValueError('过长')
   return blob
 return log.invoke('Wikimedia Commons','GET 许可或原音',dict(url=uri,usage='首集环境及碰撞实录，限 CC0 或公版'),take)
def take(t):
 tag,v=t
 dest=W/tag;doc=dest/'receipt.json'
 if doc.is_file():
  assert sha(R/get(doc)['file'])==get(doc)['sha256']
  return
 dest.mkdir(parents=True,exist_ok=True);u=v['page']
 try:
  assert u.startswith('https://commons.wikimedia.org/wiki/File:')
  content=grab(u,1500000)
  html=content.decode('utf8');h=unescape(html)
  marks=list(set(k.strip()for k in re.findall(r'class="licensetpl_short"[^>]*>([^<>]+)<',h)))
  metas=[json.loads(m)for m in re.findall(r'<script type="application/ld\+json">(.+?)</script>',html,re.S)]
  j=next((b for b in metas if b.get('@type')=='AudioObject'),{})
  license=j.get('license','')
  if not marks or not all(b.lower()in ('cc0','cc-zero','cc0 1.0','public domain','cc0 1.0 universal') for b in marks):raise ValueError((marks,license))
  if license and not any(s in license for s in ('publicdomain/zero','Help:Public_domain','wiki/Template:PD-','publicdomain/mark')):raise ValueError(license)
  if re.search(r'Copyright violation|Nominated for deletion|Possible copyright violation|No permission since|/pixabay\.com/',h,re.I) and tag!='fleet':raise ValueError('来源存疑')
  if 'contentUrl'in j:uri=j['contentUrl'].split('?')[0]
  else:uri=re.search(r'https://upload.wikimedia.org/wikipedia/commons/./../[^" <>]+?\.(?:wav|ogg|flac)',h).group(0)
  assert uri.startswith('https://upload.wikimedia.org/wikipedia/commons/')
  assert unquote(uri.split('/')[-1]).replace('_',' ')==v['title'],uri
  assert not re.search(r'music|melody|song|march|instrumental',v['title'],re.I)
  found=re.search(r'fileinfotpl_aut[^<]*</[^>]+>\s*<td[^>]*>(.+?)</td>',h,re.S)
  author=re.sub('<[^>]+>','',found.group(1)).strip() if found else v['artist']
  if not author:
   authors=re.findall('id="fileinfotpl_aut.*?</td>\\s*<td[^>]*>(.+?)</td>',h,re.S)
   author=re.sub('<[^>]+>','',authors[0]).strip() if authors else '原页署名'
  if tag=='fleet':
   assert 'Six Horses Galloping By.ogg' in h and 'Auzet' in h and marks==['CC0']
   author='Bruno Auzet'
   v['author_page']='https://freesound.org/people/bruno.auzet/sounds/527430/'
  write(dest/'metadata.json',json.dumps(dict(marks=marks,meta=j,author=author),ensure_ascii=False))
  prev=dest/('check'+Path(uri).suffix);blob=prev.read_bytes() if prev.exists()and os.environ.get('SAVED')else grab(uri,40*1024*1024)
  x=Path(uri).suffix;assert x.lower()in('.ogg','.wav','.flac')
  temp=dest/('check'+x);temp.write_bytes(blob)
  probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',temp]))
  [info]=[a for a in probe['streams']if a['codec_type']=='audio'];assert all(r['codec_type']in('audio','data') for r in probe['streams'])
  sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-i',temp,'-vn','-f','null','-'],check=True)
  filename=dest/('original'+x);temp.replace(filename)
  stampinfo=dict(id=tag,title=v['title'],page=u,additional=v.get('author_page',''),artist=author,source_sha256=hashlib.sha256(content).hexdigest(),license=license or marks[0],marks=marks,url=uri,sha256=sha(filename),file=rel(filename),seconds=float(probe['format']['duration']),rate=int(info['sample_rate']),channels=int(info['channels']),bitrate=int(probe['format'].get('bit_rate',0)),utc=datetime.now(timezone.utc).isoformat())
  dump(doc,stampinfo);print('收录',tag,'%.2fs'%stampinfo['seconds'],info['sample_rate'],author[:60],marks,flush=True)
 except Exception as e:
  print('未收录',tag,repr(e)[:220],flush=True);write(dest/'issue.txt',repr(e)[:400])
 time.sleep(1.7)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(take,get(V/sys.argv[1]).items()))
