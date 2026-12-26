import io,sys,zipfile,urllib.request
U='https://s3.eu-west-2.amazonaws.com/vradu.uk/mm-fit.zip';N=1742309258
class H(io.RawIOBase):
    p=0
    def seekable(s): return True
    def readable(s): return True
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else N+o; return s.p
    def tell(s): return s.p
    def readinto(s,b):
        n=len(b)
        if n==0 or s.p>=N: return 0
        r=urllib.request.Request(U,headers={'Range':f'bytes={s.p}-{min(N,s.p+n)-1}'});d=urllib.request.urlopen(r).read();s.p+=len(d);b[:len(d)]=d;return len(d)
z=zipfile.ZipFile(io.BufferedReader(H(),1<<20))
for i in z.infolist():
    if 'pose_3d' in i.filename or 'label' in i.filename or i.filename.lower().endswith(('.txt','.md')): print(i.filename,i.compress_size);
    if len(sys.argv)>1 and (('pose_3d' in i.filename and any('/w%02d/'%k in i.filename for k in (0,1,5,8,10)) or 'label' in i.filename)) and '__MACOSX' not in i.filename: z.extract(i,'mm')
