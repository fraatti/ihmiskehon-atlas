import sys
from PIL import Image
o,*n=sys.argv[1:];I=[Image.open(f'kuvat/{x}.png') for x in n];w,h=I[0].size;c=3 if len(I)>4 else 2;O=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for k,i in enumerate(I): O.paste(i,(k%c*w,k//c*h))
O.save(f'kuvat/{o}.png')
