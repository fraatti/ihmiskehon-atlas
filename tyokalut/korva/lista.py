import json,zipfile,io,sys,requests
class RF(io.RawIOBase): # a zip on the server read in pieces
    def __init__(s,u):s.u=u;s.s=requests.Session();r=s.s.get(u,headers={'Range':'bytes=0-0'},timeout=30);assert r.status_code==206,r.status_code;s.n=int(r.headers['Content-Range'].split('/')[1]);s.p=0
    def seekable(s):return True
    def readable(s):return True
    def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def tell(s):return s.p
    def readinto(s,b):
        n=min(len(b),s.n-s.p)
        if n<=0:return 0
        r=s.s.get(s.u,headers={'Range':f'bytes={s.p}-{s.p+n-1}'},timeout=60);b[:n]=r.content;s.p+=n;return n
def op(k):return zipfile.ZipFile(io.BufferedReader(RF(f'https://zenodo.org/api/records/1473724/files/{k}.zip/content'),1<<20))
if __name__=='__main__':
    for k in sys.argv[1:]:
        z=op(k)
        for i in z.infolist():
            if not i.filename.lower().endswith(('.tif','.tiff','.dcm','.png','.jpg')):print(k,i.filename,round(i.file_size/1e6,1),round(i.compress_size/1e6,1))
        print(len(z.infolist()))
