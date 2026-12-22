from screen import *
def check(n):
    p=next((scene/'shots'/('st%d'%n)/'renders').glob('20261219*/*.mp4'))
    sheet(p,'alt'+str(n),2,0,None,205,5)
with ThreadPoolExecutor(2) as t:list(t.map(check,[5,6,7,21]))

