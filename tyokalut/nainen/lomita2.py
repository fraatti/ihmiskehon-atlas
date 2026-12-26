from PIL import Image
import glob,sys
S='/tmp/claude-0/s/453578437598/scratchpad/shots/';f=[x for d in sys.argv[1:] for x in sorted(glob.glob(S+d+'/k*.png'))]
im=Image.new('RGB',(2000,625*((len(f)+1)//2) if len(f)<5 else 417*((len(f)+2)//3)));n,w,h=(2,1000,625) if len(f)<5 else (3,667,417)
for i,x in enumerate(f): im.paste(Image.open(x).convert('RGB').resize((w,h)),(i%n*w,i//n*h))
im.save(S+'G.png')
