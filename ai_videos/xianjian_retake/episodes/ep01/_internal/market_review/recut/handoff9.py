from shoot9 import *
def main():
 current=read(drama/'production_checklist.json');check=read(rd/'ready.json')
 assert current['inputs']!=check['inputs']or current==check
 bad=[name for name,h in check['inputs'].items()if not(root/name).is_file()or sha(root/name)!=h]
 assert not bad,bad
 changed=[name for name,h in check['source_snapshot'].items()if not(root/name).is_file()or sha(root/name)!=h]
 pre=read(rd/'precheck.json');jobs={}
 for key in keys:
  p=pack6(key);m=read(p/'manifest.json');job,sd=shot_take.shot_info(ep,key)
  state=shot_pack.state(p,job);bad=reference_use.inspect_pack(root,ep,p,m)
  assert state=='ok'and not bad and sha(p/'manifest.json')==pre['packs'][key]
  assert (p/'prompt.txt').read_text('utf8').strip()==shot_pack.filled(job['text'],job['refs']).strip()
  jobs[key]=dict(state=state,material=sha(p/'manifest.json'),ledger=sha(rd/'ledger'/(key+'.json')))
 data=read(rd/'decode.json');review=read(rd/'review.json');assert review['sha']==read(rd/'listening.json')['episode']==data['episode']['sha']
 assert review['result']['conclusion'].startswith('通过')and not read(rd/'browser9.json')['errors']
 assert data['board']==sha(ep/'previews/ep02_arc_v3/audio_preview.json')
 for frame in read(rd/'boardlist.json')['list']:assert sha(root/frame['src'])==frame['sha']
 for key,target in [('episode','ep02_recut_v3'),('market','ep02_market_recut')]:
  info=read(ep/'previews'/target/'preview.json')
  assert sha(root/info['video'])==data[key]['sha']==info['sha256']
  assert all((root/i['image']).is_file()for i in info['items'])
  assert any(i['path'].endswith('/'+target) for i in read(nav)['sceneCuts'])
 save(rd/'handoff.json',dict(at=stamp(),packs=jobs,changed_after_submission=changed,scoped_inputs=len(check['inputs']),changed_inputs=[],latest_checklist_is_other_scope=current['inputs']!=check['inputs'],web=read(rd/'browser9.json'),cuts=data,listen=sha(rd/'listening.json'),review=sha(rd/'review.json'),release='导演审看。后六场有声分镜，保留字幕占位，未锁片。'))
 print('scoped check',len(jobs),len(check['inputs']),changed[:6])
if __name__=='__main__':main()
