from publish import *
from html import escape
site=p/'arc_v4_cast/linger8/card'
def render(partial=False):
 site.mkdir(exist_ok=True,parents=True)
 for f,k in [(src,'face.png'),(sheet,'views.png'),(view('front'),'front.png'),(video,'test.mp4')]:
  promote(f,site/k)
 sets=[];images=[];names={}
 def frame(i):
  rec=rows[i];url=f'stills/{i}.png';promote(get(i),site/url)
  label=rec['title'].split(' · ')[-1];code=rec['tag'].upper().replace('_',' / ')
  names[i]=f'EP{rec["n"]:02}_{rec["tag"]}_{i}.png'
  index=len(images)
  times=[k[2] for k in read(w/f'uses{rec["n"]}.json') if k[3]==i]
  assert times
  ts='、'.join(f'{int(v)//60:02}:{int(v)%60:02}'for v in times)
  images.append([url,code,label,ts,rec["n"]])
  return f'<button class="still" data-i="{index}"><img loading="lazy" alt="{escape(label)}" src="{url}"><span><small>{code}</small><b>{escape(label)}</b><time>{ts}</time></span></button>'
 links=''
 for n in range(1,11):
  ok=(new(n)/'audio_preview.json').is_file()
  if not ok and partial:continue
  assert ok,n
  title=read(new(n)/'audio_preview.json')['title'].split(' · ')[-1]
  url=host+link(n)
  links+=f'<a href="{url}" target="_blank">EP{n:02}　{escape(title)} ↗</a>'
  ks=[k for k in sorted(chosen)if rows[k]['n']==n]
  if not ks:continue
  sets.append(f'<section id="ep{n}" data-ep="{n}"><h2><small>EP{n:02}</small> {escape(title)} <a href="{url}" target="_blank">整集审看 ↗</a></h2><div class="grid">'+''.join(frame(i)for i in ks)+'</div></section>')
 navlinks=''.join(f'<a href="#ep{n}">EP{n:02}</a>' for n in range(3,11))
 dest=site/'ZL75.zip'
 with zipfile.ZipFile(dest,'w')as z:
  for k in ['face.png','front.png','views.png','test.mp4']:z.write(site/k,'ZL75/'+k)
  for f in [view('side'),view('back')]+sorted(vdir.glob('ZL75_???.png')):z.write(f,'ZL75/'+f.name)
  for k,nm in names.items():z.write(get(k),'分镜/'+nm)
 with zipfile.ZipFile(dest)as z:assert not z.testzip() and len(z.namelist())==len(images)+18
 template=(w/'folio.html').read_text(encoding='utf8')
 for k,v in dict(n=len(images),home=home,sections=''.join(sets),links=links,navlinks=navlinks,data=json.dumps(images,ensure_ascii=False)).items():template=template.replace('%%'+k+'%%',str(v))
 put(site/'index.html',template)
 print('folio',len(images),dest.stat().st_size)
if __name__=='__main__':render()
