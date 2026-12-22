from current import *
def copy(a,b,pairs):
 z=(oldq/(a+'.py')).read_text('utf-8-sig')
 for u,v in pairs:assert u in z,u;z=z.replace(u,v)
 (l/(b+'.py')).write_text(z,'utf8')
copy('film3','film4',[
 ('from make3 import *','from current import *\nq=l'),
 ("full='ep01_midnight_cut';inn='s2_welcome_cut'","full='ep01_gaze_cut';inn='s2_gaze_cut'"),
 ("else q/('edit'","else (q if n in (0,2) else oldq)/('edit'"),
 ("q/'seated' if u=='s6g1' else q","oldq/'seated' if u=='s6g1' else q if k in keys2 else oldq"),
 ("else q/'transcripts'","else (q if key(u) in keys2 else oldq)/'transcripts'"),
 ("v=q/'seated","v=oldq/'seated")])
tags=[('welcome_viewer_','sightline_frame_'),('episode_midnight_','episode_sightline_')]
copy('asr3','asr4',[('用户授权第二场重拍和EP01剩余场次出片剪辑、复核，远程核对对白、字幕和时间。','用户授权第二场视线修复补拍一轮及剪辑复核，本次远程核对对白、字幕和时间。')])
copy('publish3','publish4',tags+[
 ('from film3','from film4'),('asr3','asr4'),('inn_v3','inn_v4'),('_inn3','_inn4'),('客房门口的迎客方向、赏钱的交接和从楼上到门槛的走位。','留意大娘从招呼客人转回逍遥的一刻，以及黑衣客递钱时在看谁。'),
 ('从梦醒到三更之约。第二场重剪，第三至六场新拍。可点时间线回看任意一镜。','从梦醒到三更之约。本次补拍了第二场的迎客和赏钱两段，点时间线可回看任意一镜。'),
 ('看老板娘请客进门、客人交代包店、交钱到下楼是否读得懂。','重点看称呼与朝向、请客进门、包店、递钱时说话对象以及下楼衔接。视线是否自然，有无人对着观众讲话，区分确凿问题与无法从缩略帧判断的细节。'),
 ('(2,0,31,2,','(2,0,31,2.45,'),('2,31,42,2,','2,31,42,2.35,'),
 ('h,r,a,b,197,6','h,r,a,b,292 if n==2 else 197,5 if n==2 else 6')])
copy('web3','web4',[('from publish3','from publish4'),('review_inn3','review_inn4')])
copy('left3','left4',[('ep01_midnight_cut','ep01_gaze_cut')])
copy('twins','twins4',[('from make3 import q as d','from current import l as d'),('review_inn3','review_inn4')])
copy('release3','release4',tags+[('from publish3','from publish4'),('review_inn3','review_inn4'),('s2_inn_cut','s2_welcome_cut'),('05:44','05:48'),("txt=f.read_text('utf8').replace","txt=f.read_text('utf8').replace('ep01_midnight_cut',full).replace"),('.midnight.tmp','.sightline.tmp')])
f=l/'release4.py';z=f.read_text('utf8')
i=z.index("  v['notes'].append");j=z.index('  for proj in',i)
z=z[:i]+"""  out[folder/'preview.json']=v
  log=read(q/'final_review.json')
  out[folder/'_internal/delivery.json']=dict(status='pending_director_review',open_issues=log['limitations'],review=rel(q/'final_review.json'),generation_hold='仅第二场两组各补拍一次，其他涉及苗人角色的生成仍暂停',title=v['title'],duration=v['duration'],sha256=v['sha256'],preflight=rel(q/'ready.json'),scope_record=rel(q/'scope.json'),independent=rel(cold),speech=rel(stg(n)/'speech.json'),scope='ep01/s2'if n else 'ep01/s1-s6',authorization=auth,credits_this_round=sum(read(f)['credits']for f in (q/'ledger').glob('*.json')),cuts=rel(folder/'_internal/edl.json'),check=rel(folder/'_internal/qc.json'),audio='同期声、游戏原声、既有服务配乐。本次只作内部审看。')
"""+z[j:]
f.write_text(z,'utf8')

