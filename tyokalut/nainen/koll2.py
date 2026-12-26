from PIL import Image;import glob,sys
f=[x for a in sys.argv[1:] for x in sorted(glob.glob('shots/'+a+'*.png'))];I=[Image.open(x).convert('RGB') for x in f];h=min(900,max(i.height for i in I));I=[i.resize((i.width*h//i.height,h)) for i in I];im=Image.new('RGB',(sum(i.width+8 for i in I),h));x=0
for i in I: im.paste(i,(x,0));x+=i.width+8
im.save('shots/G.png');print(len(f))
