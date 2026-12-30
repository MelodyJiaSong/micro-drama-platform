from basis import *
target=Path(tempfile.gettempdir())/'C6_J43_125/r04_probe9/C6Motion/Assets/Editor/Export.cs'
assert 'r04_probe9' in target.resolve().parts
assert not (x/'injected.json').exists()
base=read(target)
closed=js(x/'packages.json')['new']['C6Motion/Assets/Editor/Export.cs']
assert sha(target)==closed
probe=read(x/'Probe9.cs.txt')
probe=probe.replace('                    if(!main && active==fault)continue;','')
probe=probe.replace('        bool main=title=="k6002"||title=="k6003"||title=="a612";','')
probe=probe.replace(' Three named cues test both states for both paths.',' Both playback states run on both paths.')
(x/'probe-used.txt').write_text(probe,encoding='utf8')
patch=base
def sub(a,b):
 global patch
 assert patch.count(a)==1,a
 patch=patch.replace(a,b)
sub('    public static void Boot()',probe+'\n    public static void Boot()')
sub('            Process(player,dest,mode,width);','            if(mode=="r04fix"){ R04Measure(player,dest);Debug.Log("C6 DONE "+key); continue; }\n            Process(player,dest,mode,width);')
sub('public void Png(string path) {Capture();File.WriteAllBytes(path,cpu.EncodeToPNG());}','public void Png(string path) {}')
sub('public void Jpg(string path) {Capture();File.WriteAllBytes(path,cpu.EncodeToJPG(96));}','public void Jpg(string path) {}')
sub('            Video(p,dest,w,false);Video(p,dest,w,true);','            File.WriteAllText(F("before-video.json"),JsonUtility.ToJson(p.layers));return;')
sub('                    if(i>0)p.Advance(1f/Score.FPS);','                    if(i>0)p.Advance(1f/Score.FPS);\n                    if(r04Fail && i==1)throw new InvalidOperationException("r04 expected trace fault");')
assert 'Video(p,' not in patch
cut=lambda text:text[text.index('    public static void RenderSelected('):text.index('    // Verify edits against')]
assert cut(base)==cut(patch)
record={'export_original':sha(target),'method_sha256':digest(cut(base).encode('utf8')),'instrument':sha(x/'probe-used.txt')}
target.write_text(patch,encoding='utf8')
record['export_instrumented']=sha(target)
put(x/'injected.json',record)
print(record)
