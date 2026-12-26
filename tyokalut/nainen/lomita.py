import sys,glob
from PIL import Image
f=[x for d in sys.argv[1:] for x in sorted(glob.glob('shots/'+d+'/k*.png'))];n=len(f);c=min(4,n);im=Image.new('RGB',(c*500,((n-1)//c+1)*500))
for i,x in enumerate(f): im.paste(Image.open(x).convert('RGB').resize((500,500)),(i%c*500,i//c*500))
im.save('shots/G.png')
