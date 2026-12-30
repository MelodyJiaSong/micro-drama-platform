"""冻结预览设置补丁。仅从验证过的 v008 派生，重开不触碰工作目录。"""
from pathlib import Path
import json,sys,os,hashlib,tempfile
import edition,pack
from book import C,M,load,digest,textfile
src=load(M/'takes/v008/source.json')
assert digest(C/src['artifact'])==src['archiveSha']=='96595ad3caf0726d014f7cc1ae01f70402787a565ee6c22ef6bd39139e8eb88b'
key='v009'
mark='c6_129_desks9'
work=Path(tempfile.gettempdir())/'C6_J43_125'/mark/'C6Motion'
if not work.exists():assert pack.recover('v008',mark)==work
d=M/'takes'/key
if not (d/'source.json').is_file():
    assert not pack.zipfile_name(key).exists()
    f=work/'Assets/Editor/Export.cs'
    assert digest(f)==src['hashes']['Assets/Editor/Export.cs']
    source=f.read_text(encoding='utf-8-sig')
    def swap(before,after):
        global source
        assert source.count(before)==1,before
        source=source.replace(before,after)
    swap('public static void RenderSelected(C6Player p,string path){','''public static void RenderSelected(C6Player p,string path){
        RenderWithPreview(p,path,"export");
    }
    static void RenderWithPreview(C6Player p,string path,string mode){
        float speed=p.playbackSpeed;bool loop=p.loop;''')
    swap('Process(p,path,"export",1280);','Process(p,path,mode,1280);')
    swap('p.layers=layer;p.angle=angle;p.Go(frame);if(was)p.Play();','''p.Pause();
            p.layers=layer;p.angle=angle;p.playbackSpeed=speed;p.loop=loop;
            if(was)p.Play();
            p.Go(frame);''')
    swap('Process(player,test,"trace",width);','''int at=key=="k6003"?250:player.Cue.peak;
                bool active=key!="a612";
                player.Go(at);player.loop=true;player.playbackSpeed=.25f;
                if(active)player.Play();else player.Pause();
                RenderWithPreview(player,test,"trace");
                if(player.frame!=at || player.playbackSpeed!=.25f || !player.loop || player.playing!=active)
                    throw new Exception("Preview state after export "+key);
                File.WriteAllText(Path.Combine(test,"preview.txt"),key+" "+at+" "+N(player.playbackSpeed)+" "+player.loop+" "+player.playing);
                player.Pause();player.playbackSpeed=1;player.loop=false;''')
    f.write_text(source,encoding='utf8',newline='\n')
    note=work/'README.md'
    assert digest(note)==src['hashes']['README.md']
    note.write_text(note.read_text(encoding='utf8').replace('## v008 局部改动作','## v009 局部改动作').replace('v008 专门修正编辑时的手位与视线。','v009 保留手位与视线修正，导出后也恢复预览帧、播放速度、循环开关与暂停状态。'),encoding='utf8',newline='\n')
    assert {name for name,h in src['hashes'].items() if digest(work/name)!=h}=={'Assets/Editor/Export.cs','README.md'}
    pack.U=work;edition.U=work
    edition.snap(key)
    print(digest(pack.zipfile_name(key)),flush=True)
assert not (M/'takes/v009_clean').is_dir()
edition.run(key,edition.SET7+edition.KEEP,True)
