from mix import *
out=w/'diction';temp=out/'patched.m4a';dest=board(3)/'_internal/review.m4a'
meta=read(w/'mix3.json')
tr=read(folder/'patch38_4ca0791a29.json')['actual_transcription']
assert sha(out/'detail.wav')[:10]=='4ca0791a29'and tr['text']=='心灵洞天。'
assert hz(read(folder/'diction38.json')['actual_transcription']['text'])=='仙灵洞天'
meta.update(output=sha(temp),diction=dict(key='038_1',source=sha(out/'g038_s1.wav'),start=337.45,screening='干声转写为仙灵洞天，混音转写为心灵洞天。实际回听首字为 xiān，保留补录。'))
shutil.copyfile(temp,dest)
save(w/'mix3.json',meta)
audit=read(w/'compare3.json')
audit['sha']=sha(dest);audit['patch']=tr['text'];audit['range']=[335,343]
for row in audit['lines']:
 if row[0]=='038_1':row[3:]=[tr['text'],.75]
save(w/'compare3.json',audit)
