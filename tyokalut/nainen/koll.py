import sys
from PIL import Image
n=sys.argv[1:];k=[Image.open(f'shots/{i}.png').convert('RGB') for i in n];w,h=k[0].size;c=2 if len(n)<7 else 3
im=Image.new('RGB',(c*w,(len(n)+c-1)//c*h))
for i,x in enumerate(k): im.paste(x,(i%c*w,i//c*h))
im.thumbnail((2000,2000));im.save('shots/G.png')
