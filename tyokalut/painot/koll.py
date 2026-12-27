import sys;from PIL import Image
o=sys.argv[1];n=int(sys.argv[2]);I=[Image.open(f).convert('RGB') for f in sys.argv[3:]];w,h=I[0].size;s=min(1,1900/(n*w));w=int(w*s);h=int(h*s);r=(len(I)+n-1)//n;W=Image.new('RGB',(n*(w+4),r*(h+4)))
for i,m in enumerate(I): W.paste(m.resize((w,h)),(i%n*(w+4),i//n*(h+4)))
W.save(o)
