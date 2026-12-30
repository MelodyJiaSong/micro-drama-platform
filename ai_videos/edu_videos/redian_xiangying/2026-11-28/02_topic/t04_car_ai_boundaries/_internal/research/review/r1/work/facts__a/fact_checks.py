import hashlib,json,subprocess
from pathlib import Path
from html.parser import HTMLParser
from PIL import Image,ImageOps,ImageDraw
import fitz
root=Path('C:/workspace/micro-drama-platform')
base=root/'ai_videos/edu_videos/redian_xiangying/2026-11-28/02_topic/t04_car_ai_boundaries'
work=base/'research/review/r1/work/facts__a'
manifest=base/'research/review/r1/materials.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads(manifest.read_text(encoding='utf-8'))
rows=[dict(path=p,expected=h,actual=sha(root/p),match=sha(root/p)==h) for p,h in m.items()]
result={'manifest_sha256':sha(manifest),'count':len(rows),'matched':sum(r['match'] for r in rows),'rows':rows}
(work/'hash_check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('MANIFEST',result['manifest_sha256'],result['count'],result['matched'])
selection=json.loads((base/'selection.json').read_text(encoding='utf-8'))
print('MODULE1',json.dumps([dict(path=i['snapshot'],actual=sha(root/i['snapshot']),expected=i['sha256'],match=sha(root/i['snapshot'])==i['sha256']) for i in selection['inputs']]))
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.items=[];self.skip=0
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style'):self.skip+=1
 def handle_endtag(self,tag):
  if tag in ('script','style'):self.skip=max(0,self.skip-1)
 def handle_data(self,data):
  if not self.skip and data.strip():self.items.append(data.strip())
for p in (base/'research/sources').glob('*.html'):
 parser=Parser();parser.feed(p.read_text(encoding='utf-8'))
 (work/(p.stem+'.txt')).write_text('\n'.join(parser.items),encoding='utf-8')
for p in (base/'assets/source').rglob('*.pdf'):
 doc=fitz.open(p)
 (work/(p.stem+'.txt')).write_text('\n'.join('--- page '+str(i+1)+' ---\n'+page.get_text() for i,page in enumerate(doc)),encoding='utf-8')
 for i in ({'protocol_2024':[0,2,26],'marketing_and_user_information_2025':[0,1,3],'levels_2021_zf_mirror':[0]}[p.stem]):
  doc[i].get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(work/(p.stem+'_p'+str(i+1)+'.png'))
 print('PDF',p.name,len(doc))
ffprobe=r'C:\Users\light\AppData\Local\Microsoft\WinGet\Packages\yt-dlp.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-N-125365-g9a01c1cb6a-win64-gpl\bin\ffprobe.EXE'
ffmpeg=str(Path(ffprobe).with_name('ffmpeg.EXE'))
ledger=json.loads((base/'media_ledger.json').read_text(encoding='utf-8'))['items']
specs=[]
for item in ledger:
 p=base/item['local'];info=dict(id=item['id'],bytes=p.stat().st_size,sha256=sha(p),hash_match=sha(p)==item['sha256'],size_match=p.stat().st_size==item['bytes'])
 if item['kind']=='image':
  im=Image.open(p);im.load();info.update(width=im.width,height=im.height,format=im.format)
 elif item['kind']=='video':
  res=subprocess.run([ffprobe,'-v','error','-show_format','-show_streams','-of','json',str(p)],capture_output=True,text=True,encoding='utf-8');info['probe']=json.loads(res.stdout)
  for t in {'M02':[0,3,5.5],'M03':[24,27,29.5],'M04':[3,5.5,7.9],'M05':[4,8,11.9]}[item['id']]:
   dest=work/(item['id']+'_'+str(t)+'.jpg')
   subprocess.run([ffmpeg,'-v','error','-ss',str(t),'-i',str(p),'-frames:v','1','-vf','scale=1280:-1','-y',str(dest)],capture_output=True,check=True)
 specs.append(info)
(work/'media_check.json').write_text(json.dumps(specs,ensure_ascii=False,indent=2),encoding='utf-8')
print('MEDIA',json.dumps([{k:v for k,v in s.items() if k!='probe'} for s in specs]))
tiles=[]
for p in sorted(work.glob('M*.jpg')):
 im=Image.open(p).convert('RGB');im.thumbnail((640,360));tile=Image.new('RGB',(640,390),'white');tile.paste(im,(0,25));ImageDraw.Draw(tile).text((5,5),p.name,fill='black');tiles.append(tile)
sheet=Image.new('RGB',(1920,390*((len(tiles)+2)//3)),'white')
for i,tile in enumerate(tiles):sheet.paste(tile,((i%3)*640,(i//3)*390))
sheet.save(work/'own_contact_sheet.jpg')
