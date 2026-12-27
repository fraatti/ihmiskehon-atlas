import sys,glob,re
from PIL import Image
S='/tmp/claude-0/s/453578437598/scratchpad/shots/';p=sys.argv[1];n=int(sys.argv[2]);f=sorted(glob.glob(S+p+'[0-9]*.png'),key=lambda x:int(re.findall(r'(\d+)\.png',x)[0]));I=[Image.open(x).convert('RGB').crop((60,170,690,800)) for x in f];r=(len(I)+n-1)//n;o=Image.new('RGB',(n*630,r*630))
for i,a in enumerate(I):o.paste(a,(i%n*630,i//n*630))
o.save(S+p+'_lev.png');print(len(I),o.size)
