from gate53 import *
for k in ['B08','B06']:
 if (W/k/'video.json').exists():continue
 if time.time()-(W/k/'status.json').stat().st_mtime<125:continue
 collect(k)
