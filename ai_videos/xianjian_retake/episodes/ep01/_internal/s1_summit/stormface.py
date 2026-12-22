from nightfall import *
selected=eye/'X48B.png'
assert get(read(cc),'c1')['images'][0]['path']==rel(selected)
def redo(k):
 t=(folder/(k+'.txt')).read_text(encoding='utf8')
 t=t.replace('眼睛朝下瞥向锅铲','瞳孔略往下移而上眼睑抬高，眼睛睁圆了看锅铲，绝不能闭眼、半闭眼或低头')
 t+='眉弓、鼻翼宽度与下巴弧度均照图一。马尾根部的米白布带向下垂一尺，图一和图二是同一个人的不同角度。'
 imagejob(k+'B',folder,t,[selected,eye/'B/B_5.png',shot(16)])
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:list(pool.map(redo,['stop','reply']))

