from kuva import *
for dn in sys.argv[1:]:
    d=D(dn);S=[[(d,p,(-150,-60,1420),420,a,b) for p in('kasi 145/90','ojentajat|0|skin','kasi 120/45') for a,b in((200,10),)]]
    sheet(d,S,H+'kuvat/v9_%s.png'%dn)
from PIL import Image
I=[Image.open(H+'kuvat/v9_%s.png'%n) for n in sys.argv[1:]];w,h=I[0].size;o=Image.new('RGB',(w,3*h));[o.paste(i,(0,j*h)) for j,i in enumerate(I)];o.save(H+'kuvat/v9.png')
