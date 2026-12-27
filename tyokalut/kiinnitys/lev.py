import sys,glob,re
from PIL import Image
S='/tmp/claude-0/s/453578437598/scratchpad/shots/';p=sys.argv[1];n=int(sys.argv[2]);w=int(sys.argv[3]);f=sorted(glob.glob(S+p+'[0-9]*.png'),key=lambda x:int(re.findall(r'(\d+)\.png',x)[0]));I=[Image.open(x).convert('RGB') for x in f];h=int(I[0].height*w/I[0].width);r=(len(I)+n-1)//n;o=Image.new('RGB',(n*w,r*h))
for i,a in enumerate(I):o.paste(a.resize((w,h)),(i%n*w,i//n*h))
o.save(S+p+'_lev.png');print(len(I),o.size)
