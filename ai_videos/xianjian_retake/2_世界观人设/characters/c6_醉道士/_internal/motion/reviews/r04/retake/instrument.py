from evidence import *
import tempfile
pr=Path(tempfile.gettempdir())/'C6_J43_125/r04_copy8/C6Motion'
target=pr/'Assets/Editor/Export.cs'
assert 'r04_copy8' in target.resolve().parts
assert not (x/'injected.json').exists()
base=read(target)
with zipfile.ZipFile(A) as z:
 member=next(n for n in z.namelist() if n.endswith('Assets/Editor/Export.cs'))
 assert z.read(member).decode('utf-8-sig').replace('\r\n','\n')==base
assert len(list(x.glob('*_play.json')))==6
patch=base
def sub(a,b):
 global patch
 assert patch.count(a)==1,a
 patch=patch.replace(a,b)
sub('    public static void Boot()',read(x/'Probe8.cs.txt')+'\n    public static void Boot()')
sub('            Process(player,dest,mode,width);','            if(mode=="r04check"){ R04(player,dest);Debug.Log("C6 DONE "+key); continue; }\n            Process(player,dest,mode,width);')
sub('public void Png(string path) {Capture();File.WriteAllBytes(path,cpu.EncodeToPNG());}','public void Png(string path) {}')
sub('public void Jpg(string path) {Capture();File.WriteAllBytes(path,cpu.EncodeToJPG(96));}','public void Jpg(string path) {}')
sub('            Video(p,dest,w,false);Video(p,dest,w,true);','            File.WriteAllText(F("before-video.json"),JsonUtility.ToJson(p.layers));return;')
assert 'Video(p,' not in patch
record={'export_original':sha(target),'project':pr.name,'instrument':sha(x/'Probe8.cs.txt')}
target.write_text(patch,encoding='utf8')
record['export_instrumented']=sha(target)
put(x/'injected.json',record)
print(record)
