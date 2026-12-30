from detail import *
src=E/'scenes'
files=[next((src/'s3/groups/g1').glob('*/0*_'+k+'_*.png')) for k in ('bg25','bg30')]+[next((src/'s5/groups/g2').glob('*/0*_bg6_*.png'))]
ls=[cv2.resize(cv2.imdecode(np.fromfile(str(f),dtype=np.uint8),1),(508,286))for f in files]
cv2.imwrite(str(Z/'refs.jpg'),np.hstack(ls))
ls=[]
for k,x in [(4696,840),(4999,838),(5190,840),(5216,840),(7048,840),(7049,642),(7178,228),(7378,840),(7457,840),(7581,515),(7754,840),(7918,840)]:
 z=cv2.imread(str(Z/f'{k}.jpg'))
 crop=cv2.resize(z[:,x:x+440],(330,540));cv2.putText(crop,tm(k),(7,33),0,.8,(250,250,250),2,cv2.LINE_AA)
 ls.append(crop)
cv2.imwrite(str(Z/'post.jpg'),np.vstack([np.hstack(ls[i:i+6])for i in (0,6)]),[1,94])
