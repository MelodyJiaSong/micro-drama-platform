from route12 import *
for i,idx in [(10,[1,6,13,19,25,28,32,35,38,42,46,49,52,56,60,64]),(2,[1,22,47,65,70,78,85,94,105,124,146,165]),(17,[335,344,351,359,366,379,383,389,395,401,408,412])]:
 p=ed[i]['source'];p=part(dict(path=p,sha=sha(p),frames=[0,max(idx)+1],count=max(idx)+1,key=ed[i]['key'],fx=''))
 sheet('more12_'+str(i),take(p,idx),[(k,str(k))for k in idx],4,311)
for key in ['s18_st15','s18_st16','s11_st1','s11_st2']:
 item=items1.get(key) or next(k for k in source['items']if k['chapter']+'_'+k['shot']==key)
 print(key,item['image'])
 p=cv2.imread(item['image']);cv2.imwrite(str(rd/(key+'_c.jpg')),cv2.resize(p,(572,322)))

