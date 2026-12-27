import zipfile,io,requests,sys,os
class RF(io.RawIOBase):
    def __init__(s,u):s.u=u;s.s=requests.Session();r=s.s.get(u,headers={'Range':'bytes=0-0'},timeout=30);assert r.status_code==206,r.status_code;s.n=int(r.headers['Content-Range'].split('/')[1]);s.p=0
    def seekable(s):return True
    def readable(s):return True
    def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def tell(s):return s.p
    def readinto(s,b):
        n=min(len(b),s.n-s.p)
        if n<=0:return 0
        r=s.s.get(s.u,headers={'Range':f'bytes={s.p}-{s.p+n-1}'},timeout=60);b[:n]=r.content;s.p+=n;return n
z=zipfile.ZipFile(io.BufferedReader(RF(sys.argv[1]),1<<20))
if len(sys.argv)==2:
    for i in z.infolist():print(i.filename,i.file_size,i.compress_size)
else:
    for n in sys.argv[3:]:
        out=os.path.join(sys.argv[2],n.replace('/','_').replace('..','_'))
        open(out,'wb').write(z.read(n));print(out,os.path.getsize(out))
