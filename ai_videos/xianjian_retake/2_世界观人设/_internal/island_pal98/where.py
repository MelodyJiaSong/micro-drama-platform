from pathlib import Path
from collections import OrderedDict
rooms={'lotus':'stonepair lotuslake courtyard bridgeback lotusclose','island':'landing path forest willow spark','island_robe':'willow','maze':'lotusmaze mazeleaf mazestart leafboard leafride leafturn mazepost guardianward','maze_six':'mazepost guardianward','maze_open':'lotusmaze mazepost','mercy':'mercy','tomb':'tomb','tomb_after':'tomb'}
dirs='front reverse side wide plan'.split()
def prefix(k,c):
 return dict(maze_six='six_',maze_open='risen_',tomb_after='funeral_',island_robe='robe_').get(k,'')+c
def positions(k):return {c:prefix(k,c) for c in rooms[k].split()}
def address(k):return k.split('_')[0]
def critical(k):return dict(lotus='courtyard',island='landing',island_robe='robe_willow',maze='lotusmaze',maze_six='six_guardianward',maze_open='risen_mazepost',mercy='mercy',tomb='tomb',tomb_after='funeral_tomb')[k]+'_front'
def region(k):return 'north'if k in ('lotus','tomb','tomb_after')else 'pond'if k in ('maze','maze_six','maze_open','mercy')else 'all'
