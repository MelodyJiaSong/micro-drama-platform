"""对白以实际状态分开。把原录音的来源和逐条用处写给审看者。"""
from edition import *
from collections import Counter,defaultdict
from urllib.parse import quote
C=E/'cue';L=C/'_internal/v3';M=L/'mixE';sig=get(M/'binding.json');a=get(M/'sources.json');edit=get(M/'edits.json')
track=V/'soundtrack_E.m4a';waves=[V/'bed.wav',M/'field.wav',M/'spot.wav',M/'mix.wav']
def when(t):
 x=round(t*24)
 return '%02d:%02d:%02d'%(x//1440,x//24%60,x%24)
def md(path):return Path(os.path.relpath(path,C)).as_posix()
def clean(s):return str(s).replace('|','／').replace('[','［').replace(']','］').replace('\n',' ')
def credits():
 import os
 assert len(edit)==750 and Counter(x['layer']for x in edit)==dict(spot=697,field=53)
 assert sig['voices']==0 and sig['sampleCount']==18025*2000
 for f,d in sig['files'].items():assert sha(R/f)==d
 used=defaultdict(list);scores=defaultdict(list)
 for r in edit:used[r['file']].append(r)
 assert set(used)==set(a)and len(used)==49
 for r in get(V/'score-sources.json'):
  assert sha(R/r['asset'])==r['sha256']
  scores[r['asset']].append(r)
 assert len(scores)==6
 qc=get(L/'qc/score_field_E/scribe.json');assert qc['http_status']==200 and qc['source_sha256']==sha(track)and not qc['actual_transcription']['words']and not qc['actual_transcription']['text'].strip()
 plan=get(L/'sessions.json')
 assert not plan['ready_audio']
 out=['# 风雪惊变 · 第三剪声音审看','',
 '**有音乐、环境声和拟音，角色配音尚未取得。** 本页对应 12 分 31 秒的 E 版混音。207 条对白保留在画面字幕和[配音导演本](配音导演本.md)中。即梦未返回可用角色录音。分角色听审、语音对字、对白与环境声的最终平衡仍待完成。','',
 '## 在哪里听','',
 '审看页的故事板和彩色动画使用同一条节目声。独立白模静音。下面是同起点的编辑分轨，时间从第一帧算起，每秒 24 帧。','',
 '| 文件 | 对应内容 | 核验 |','| --- | --- | --- |']
 for p,name,n in zip(waves,['配乐','环境','近景动作','立体声合成'],['6 条即梦器乐录音，37 段剪辑','53 段江风、虫声、柴火、脚步等底声','697 个声点，含同一动作的多层叠录','不含对白']):
  x=json.loads(sp.check_output(['ffprobe','-loglevel','error','-select_streams','a:0','-show_streams','-of','json',str(p)]))['streams'][0]
  assert int(x['sample_rate'])==48000 and x['channels']==2 and int(x['duration_ts'])==sig['sampleCount'],(p,x)
  out.append('| [%s](%s) | %s | 48 kHz · %d bit · 2 声道 |'%(name,md(p),n,x['bits_per_sample']))
 out+=['','[节目声 AAC](%s)经整条检测，综合响度 %s LUFS，真峰值 %s dBTP，响度范围 %s LU。每条编辑分轨 36,050,000 个采样点。四轨均已按文件摘要对回本次混音。'%(md(track),sig['meter']['input_i'],sig['meter']['input_tp'],sig['meter']['input_lra']),'',
 '按段顺序回听过 E 版全长。箭声已换成短促的破风和绳响。郭啸天倒地后抽掉音乐，让现场的火声和衣料摩擦留下来。片尾扣碗处留出安静，能听见杯沿碰桌和两声余响。','',
 '经项目媒体服务提交[远程识别](%s)，返回空文本、零词。它只说明这条无对白混音没有检出可识别台词，不能代替演员配音验收，也不能排除底噪中的人群或模糊人声。'%md(L/'qc/score_field_E/scribe.json'),'',
 '## 配乐母带','',
 '均由本剧已有的即梦器乐任务取得。入点为首次用于剪辑的时码，最后两位是帧。实际音量包络和停乐位置另见[混音参数](%s)。'%md(M/'music.automation.json'),'',
 '| 母带 | 入点 | 剪辑段数 |','| --- | --- | --- |']
 for file,entries in sorted(scores.items(),key=lambda pair:pair[1][0]['start']):
  desc={'score':'江岸与故园','ride':'马队','ashes':'余烬','fraud':'疑云','farewell':'诀别','yard':'两家小院'}.get(Path(file).parent.name,'器乐')
  out.append('| [%s](%s) | %s | %s |'%(desc,md(R/file),when(entries[0]['start']),len(entries)))
 out+=['','## 录音出处与用处','',
 '采用 49 份实录素材。下表按第一次入点排序。现场声来自公开的 CC0 或公有领域录音，部分经过剪短、声像移动、变速、均衡和多层混合。每个文件都有来源页和本地留档。仅代表用于拟音的素材，不能据此推断历史环境和实际录制地点相同。','',
 '| 首次入点 | 音响用途 | 录音与作者 | 标记 |','| --- | --- | --- |']
 for k,entries in sorted(used.items(),key=lambda pair:min(e['time']for e in pair[1])):
  lib=a[k];raw=R/lib['file'];assert sha(raw)==lib['sha256'],k
  cues='、'.join(list(dict.fromkeys(e['cue']for e in entries))[:3])
  license=lib['license'];label='[CC0](https://creativecommons.org/publicdomain/zero/1.0/)' if 'zero/'in license else '[公有领域](%s)'%license
  assert 'zero/'in license or license.endswith('Help:Public_domain')
  desc=clean(lib['title']).replace('Freesound - ','').split(' by ')[0]
  out.append('| %s | %s | [%s](%s) · %s | %s |'%(when(min(e['time']for e in entries)),cues,desc,lib['page'].replace('(','%28').replace(')','%29'),clean(lib['artist']),label))
 out+=['','[逐条剪辑与采样位置](%s)　[来源与文件摘要](%s)　[配乐剪辑](%s)　[混音文件核验记录](%s)'%(md(M/'edits.json'),md(M/'sources.json'),md(V/'score-sources.json'),md(M/'binding.json')),'']
 target=C/'声音审看与出处.md';write(target,'\n'.join(out));print(target,len(used),len(scores),sha(target))
if __name__=='__main__':
 import os
 credits()
