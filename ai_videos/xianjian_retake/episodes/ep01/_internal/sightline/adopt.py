from current import *
q=l;keys=keys2
def store(u):
 k=key(u);p=q/'ledger'/(k+'.json');row=read(p)
 if row['status']=='stored':print(k,'already');return
 sid=row['sid'];path=q/'restore'/u/'4/verified.json'
 if not path.exists():print('waiting',u);return
 v=read(path);f=root/v['path'];assert v['sid']==sid and sha(f)==v['sha'] and not shot_take.media_problem(f,jobs()[k]['duration'])
 streams=probe(f)['streams'];assert any(s.get('width')==1280 and s.get('height')==720 for s in streams) and any(s['codec_name']=='aac' for s in streams)
 receipt=read(shot_take.pending_file(ep,k,sid,'final'))
 assert receipt['manifest']['prompt_sha256']==row['prompt']
 take=[t.parent for t in (live(k).parent/'renders').glob('*/generation.json')if read(t)['submit_id']==sid]
 folder=take[0]if take else shot_take.make_take(ep,k,sid,f,row['credits'],'seedance2.5',(receipt['prompt'],receipt['manifest']),meta=receipt['meta'])
 movie=folder/read(folder/'generation.json')['video'];assert sha(movie)==sha(f)
 row.update(status='stored',path=rel(movie),streams=streams,sha=sha(f),saved=stamp(),recovery=rel(path))
 save(p,row);print(stamp(),k,'stored')
for k0 in sys.argv[1:]:store(k0)
