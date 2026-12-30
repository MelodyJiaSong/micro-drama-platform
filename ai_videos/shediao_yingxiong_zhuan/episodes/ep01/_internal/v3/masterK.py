"""第一集 · 同一时线审看。对白、混音同 J，补入反应和物件特写，画面独立保留。"""
from masterJ import *
def title(k):
 assert k in ('board','film','python')
 return P/(k+('_review'if k=='board'else'_first'))
def fp(k):return title(k)/(k+'.mp4')
def pair(k):return title(k)/'pair.mp4'
def gray(k='board'):return title(k)/'white.mp4'
def qc_pair(k):
 return V/'qc'/('board-K-pair.json' if k=='board' else k+'-J-pair-full.json')
def qc_reel(k):
 return V/'qc'/('board-K-reel.json' if k=='board' else k+'-J-reel.json')