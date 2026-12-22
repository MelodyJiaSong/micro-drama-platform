from boards import *
allf=folders[2];q=previous(allf);u=section(q,17,47)
part=[read(dest/(f.name+'.json'))for f in (src01,src02)]
offset=q['chapters'][16]['t'];length=sum(i['duration']for i in part)
total=length+u['duration']
f=allf/'_internal/inn_v2.m4a'
tail=d/'tail.m4a'
ffcmd('-y','-ss',offset,'-i',root/q['audio'],'-vn','-c:a','copy',tail)
files=[root/p['audio']for p in part]+[tail]
for x in files:
 assert subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=sample_rate,channels','-of','csv=p=0',x]).strip()==b'48000,2'
txt=d/'full.txt';txt.write_text(''.join("file '"+p.as_posix()+"'\n"for p in files),'utf8')
ffcmd('-y','-f','concat','-safe',0,'-i',txt,'-c:a','copy','-t',total,f)
print('concat',total,probe(f)['streams'][0]['duration'])
shift(part[1],part[0]['duration']);shift(u,length)
for key in ('items','cues','chapters'):q[key]=part[0][key]+part[1][key]+u[key]
q.update(duration=total,audio=rel(f),version=allf.name+'_inn2',notes=[dict(title='本轮更新',items=['第一集和第二集已同步。第十七场起保留上次预览内容和录音。','第十九场第二至第四镜、第二十场第五镜仍无临时对白。'])])
assert len(q['items'])==399 and len(q['chapters'])==47 and abs(total-float(probe(f)['streams'][0]['duration']))<.08
save(dest/(allf.name+'.json'),q)
