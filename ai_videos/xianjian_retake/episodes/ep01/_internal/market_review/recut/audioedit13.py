from route13 import *
a=out/'dialogue.wav';d=sf.read(a,dtype='float32')[0]
def sub(a,b):return slice(round(a*48000),round(b*48000))
# Use the same actors' recorded lines in this take. Repair two clipped consonants in the temporary dialogue track.
def cut(d):
 d[sub(186.344,186.434)]=smooth(d[sub(194.637,194.727)].copy()*amp(3.9),.006,.004)
 beg=199.276;tail=199.997
 src=d[sub(182.567,182.567+tail-beg)].copy()
 d[sub(beg,tail)]=smooth(src*amp(-4),.009,.111)
 return d
sf.write(out/'try13.wav',cut(d)[sub(181.65,201.44)],48000,subtype='FLOAT')

