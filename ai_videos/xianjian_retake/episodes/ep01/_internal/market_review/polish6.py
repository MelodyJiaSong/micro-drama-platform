from finals6 import *
base1=ep/'previews/ep01_gaze_cut'
master1=read(base1/'preview.json')
ed=read(base1/'_internal/edl.json')
def take(key):
 r=read(w6/'ledger'/('ep1_s'+key+'.json'));assert r['status']=='stored' and sha(root/r['path'])==r['sha']
 return r['path']
def picture():
 original=master1['video'];files=[original,ed['sources']['g5']['file'],take('4_g1'),take('6_g3')]
 assert sha(root/original)==master1['sha256']
 assert sha(root/files[1])==ed['sources']['g5']['sha256']
 changes=[
 (1244,1265,1,4,25,'crop=678:382:524:2,scale=1280:720:flags=lanczos,eq=saturation=.908:brightness=.004:contrast=1.003,colorbalance=rm=-.014:bm=.013','收在婶婶听到借口的眼神上，去掉门缝。'),
 (5373,5479,2,36,142,'eq=saturation=.93:brightness=.004','青衣手边只有一只白空杯，窗与床同一间。'),
 (5479,5587,2,154,264,'crop=1072:604:188:28,scale=1280:720:flags=lanczos,eq=saturation=.93:brightness=.004','敲桌朝门外喊，停在蓝巾脸上，喊完切楼下。'),
 (6379,6465,0,6379,6465,'crop=920:518:246:0,scale=1280:720:flags=lanczos','从客人胸口以上取双人中近景，去掉凭空多的菜碟。'),
 (6608,6701,0,6608,6701,'crop=1032:580:128:0,scale=1280:720:flags=lanczos','保留举鸡腿递给同伴的动作，匹配撤酒前的桌面。'),
 (6701,6780,0,6701,6780,'crop=1116:628:110:0,scale=1280:720:flags=lanczos','衔接接过的鸡腿，避开多出的碗。'),
 (6780,6824,0,6780,6824,'crop=748:420:138:38,scale=1280:720:flags=lanczos','切近手里的鸡腿，避开蓝巾旁边换了颜色的杯子。'),
 (8149,8166,3,0,17,'crop=820:462:200:0,scale=1280:720:flags=lanczos,eq=saturation=.935:brightness=.003','从背后看到他起身向院子追了一步。'),
 (8166,8200,3,63,97,'eq=saturation=.935:brightness=.003','肩后看空的院子，柳条、井台留在外面。'),
 (8200,8275,3,145,220,'crop=944:532:154:36,scale=1280:720:flags=lanczos,eq=saturation=.935:brightness=.003','反打向堂内拍，木桌柜台在逍遥身后，他望着院外。'),
 (8275,8319,3,220,264,'eq=saturation=.935:brightness=.003','听见背后的喊声，留在原地回看大堂。')]
 plan=[];last=0
 for a0,a1,idx,l,r,f,note in changes:
  if a0>last:plan.append((last,a0,0,last,a0,'','原片'))
  plan.append((a0,a1,idx,l,r,f,note));last=a1
 cmds=[];inputs=[];ops=[]
 for i,(l,r,idx,x,y,fs,note)in enumerate(plan):
  inputs+=['-threads','2','-ss',str(max(0,x-3)/24),'-t',str((y-x+9)/24),'-i',str(root/files[idx])]
  start=min(3,x);length=r-l
  ff=f'[{i}:v]fps=24,trim=start_frame={start}:end_frame={start+y-x},setpts=(PTS-STARTPTS)*{length}/{y-x},'
  ff+=(fs+','if fs else '')+f'fps=24,tpad=stop=4:stop_mode=clone,trim=end_frame={length},setsar=1,format=yuv420p[v{i}]'
  cmds.append(ff);ops.append(dict(start=l,end=r,key=files[idx],srcIn=x,srcOut=y,filters=fs,why=note))
 cmds.append(''.join('[v%d]'%i for i in range(len(plan)))+'concat=n=%d:v=1:a=0[vid]'%len(plan))
 out6=w6/'threshold.mp4'
 cmd=['ffmpeg','-y','-v','error','-filter_complex_threads','3',*inputs,'-i',str(root/original),'-filter_complex',';'.join(cmds),'-map','[vid]','-map',f'{len(plan)}:a','-map',f'{len(plan)}:s','-c:v','libx264','-threads','7','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-c:a','copy','-c:s','copy','-movflags','+faststart',str(out6)]
 save(w6/'edit_receipt.json',dict(sources={f:sha(root/f)for f in files},edits=ops,source=rel(base1/'_internal/edl.json'),audio='原版配音、游戏与服务配乐原码流'))
 subprocess.run(cmd,check=True)
 def mark(f):return ffcmd('-i',f,'-map','0:a','-c','copy','-f','hash','-')
 assert mark(root/original)==mark(out6)
 streams=probe(out6)['streams'];print(streams,flush=True);assert int(streams[0]['nb_frames'])==8319 and len(streams)==3
 ffcmd('-xerror','-i',out6,'-f','null','-')
 print('QA',stamp(),flush=True)
if __name__=='__main__':picture()
