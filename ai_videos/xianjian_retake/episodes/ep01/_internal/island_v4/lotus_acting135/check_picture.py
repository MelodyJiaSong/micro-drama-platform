from edit import *
from frames import cards
import cv2
v=u/'picture.mp4'
assert int(probe(v,'-show_entries','stream=nb_frames')['streams'][0]['nb_frames'])==total
sel=[12,13,14,15,16,17,18,19,21,22,23,24,25,26,27,28,29,30,31,32,34,35,37,36,38,39,40,44,45,46,47,48,50,51,53,54,55,56,57,59,60,61,62,63,64,65,67,68,69,70]
cards(v,[(str(n)+' '+label(n),*R[n]['timeline']) for n in sel],4,5,[0,.3,.7,1],299,'look')
