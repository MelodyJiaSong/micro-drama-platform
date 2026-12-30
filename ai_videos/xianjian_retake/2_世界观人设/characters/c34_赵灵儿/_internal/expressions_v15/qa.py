from export import *
def pair(i):
 target=locate(i)
 ff('-i',base(i),'-i',target,'-filter_complex','[0:v]scale=460:690[a];[1:v]scale=460:690[b];[a][b]hstack','-frames:v',1,'-q:v',1,w/(name(i)+'.jpg'))
if __name__=='__main__':
 for k in sys.argv[1:]:pair(int(k))
