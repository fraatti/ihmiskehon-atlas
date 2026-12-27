from lista import op
import sys
z=op(sys.argv[1])
for i in z.infolist():
    if '3D_Models/' in i.filename:print(i.filename,round(i.file_size/1e6),round(i.compress_size/1e6),flush=True)
i=[i for i in z.infolist() if '3D_Models/' in i.filename and 'one' in i.filename and i.filename.endswith('.ply')][0]
with z.open(i) as a,open(f'm/{sys.argv[1]}_luu.ply','wb') as b:
    while c:=a.read(1<<22):b.write(c)
print('valmis')
