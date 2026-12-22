from publish import *
out=c/'赵灵儿表情对照第三轮'
out.mkdir(exist_ok=True)
for name in ['index.html','lineup.jpg','faces.jpg','linger.zip']+[f.name for f in images()]:
 src=pub/name;dst=out/name
 if dst.exists():assert sha(src)==sha(dst)
 else:shutil.copyfile(src,dst)
assert all(sha(out/q.name)==sha(q)for q in images())
print('saved',out)

