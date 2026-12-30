from check import *
cv2.setNumThreads(1)
def grab(src,nums):
 a=av.open(str(src));s=a.streams.video[0];s.thread_type='AUTO'
 nums=set(nums)
 if min(nums)>25:a.seek(int(min(nums)/s.average_rate/s.time_base),stream=s)
 out={}
 for f in a.decode(s):
  n=round(f.pts*s.time_base*s.average_rate)
  if n in nums:out[n]=f.to_ndarray(format='bgr24')
  if n>=max(nums):break
 return out
if __name__=='__main__':
 sets=[[4566,4646,4696,4792,4832,4864,4999,5000,5120,5190,5216,5372],[6983,7008,7048,7049,7177,7178,7250,7284,7309,7378,7379,7456],[7457,7580,7581,7692,7754,7917,7918,8078,8079,8148,8149,8165]]
 for i,nums in enumerate(sets):
  a=grab(P,nums)
  sheet('detail'+str(i),list(a.items()),3,508)
  for k,f in a.items():cv2.imwrite(str(Z/f'{k}.jpg'),f,[1,95])
