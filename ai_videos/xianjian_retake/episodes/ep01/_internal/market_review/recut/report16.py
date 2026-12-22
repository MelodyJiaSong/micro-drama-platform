from research16 import *
f=out/'all.mp4'
o=read(out/'edit.json')
rec=read(out/'verified_all.json')
check(o);assert sha(f)==rec['sha']==read(out/'listening.json')['episode']==read(out/'screen.json')['sha']
assert o['cues']==prev['cues'] and len(o['items'])==57
bo=read(out/'boundaries.json');assert rec['sha']==bo['movie']and bo['dark']==bo['silence']==[]
assert bo['single_frames']==read(final/'boundaries.json')['single_frames']
pts=[(s,s+e)for s,e in bo['holds']]
q=take(f,sorted(set(i for pair in pts for i in pair)))
mov=[(s,t,round(float(cv2.absdiff(q[s],q[t]).mean()),2))for s,t in pts];assert all(d>.35 for s,t,d in mov)
p=json.loads((pg/'ep02_river_flow/preview.json').read_text('utf8'))
assert p['sha256']==rec['sha']==sha(p['video'])
assert all(Path(z['image']).exists()for z in p['items'])
assert p['video'] in read(out/'browser15.json')['checked']['ep02_river_flow'][2]
assert not read(out/'browser15.json')['errors']
assert all(Path(k['src']).exists() and sha(k['src'])==k['sha']for k in read(out/'picture.json')['cuts'])
def source(v,frame):
 z=next(z for z in v if z['at']<=frame<z['at']+z['count'])
 return (z['key'],z['frames'][0]+frame-z['at'],z['fx'])
changed=sum(source(o['clips'],j)!=source(C,j)for j in range(o['frames']))
assert [source(o['clips'],i)[1]for i in range(4848,4856)]==list(range(240,248))
assert source(o['clips'],4855)==source(C,4855)
assert len({source(o['clips'],j)[2] for j in range(4855,5150)})==1
assert source(o['clips'],3927)[1]==481
assert all(source(o['clips'],j)[1]+1==source(o['clips'],j+1)[1]for j in [3401,3927,3967,4007,4923,5012])
notes=['用现有正片素材重剪，保持原片台词、片长和九场顺序。','客栈交代两人的位置，只保留一次锅灶插镜。秀兰放下辣椒再进院门，井边水声先于换景。','井边从听者反应切到回答者。先听见小虎叫人再看见他，摊主接话之前保留孩子仰头等回答。','闪回内外各六帧叠化。河岸顺摇镜到船、空篓和码头，去掉鱼摊一帧错位。','码头从背影切到过肩，张四第二次入画保留起步七帧，脚步来自同一栈桥上的张四。','高差值段对应移动跟拍和奔跑转身。低差值段逐段核对可见动作，无连续定帧。','远端听校差异为语气字、同音字和口语儿化，保留实际录音；回听了各换场前后。']
save(out/'transition_review.json',dict(sha=rec['sha'],previous=sha(master),n_frames_with_different_source_or_crop=changed,slow=mov,cues=len(o['cues']),review=notes,browser=sha(out/'browser15.json'),remote=sha(out/'listening.json'),viewer=sha(out/'screen.json')))
print('checked',len(o['cues']),changed,rec['sha'],flush=True)
