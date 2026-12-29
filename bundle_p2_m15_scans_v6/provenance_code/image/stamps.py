"""Small pictures of the asteroids that were found, cut out of the scans by runtest.py. usage: stamps.py KEEP_FOLDER TARGET PLATE:ASTEROID ...   (8 bit gray PNG, dark = more light on the plate, as on the glass)"""
import sys,os,zlib,struct,numpy as np
K,T,*L=sys.argv[1:]; os.makedirs(T,exist_ok=True)
def png(a):
    h,w=a.shape; c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)); return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+c(b'IDAT',zlib.compress(b''.join(b'\0'+r.tobytes() for r in a),9))+c(b'IEND',b'')
for s in L:
    p,n=s.split(':'); I=np.load(f'{K}/{p}_stamps.npz')[n].astype('f8'); y,x=(v//2 for v in I.shape); I=I[max(0,y-80):y+80,max(0,x-80):x+80]; m=np.median(I); d=1.4826*np.median(np.abs(I-m)); a=(255-255*np.clip((I-m+2.5*d)/(12.5*d),0,1)).round().astype('u1')[::-1]
    open(f'{T}/{p}_{n}.png','wb').write(png(np.ascontiguousarray(a))); print(p,n,a.shape,os.path.getsize(f'{T}/{p}_{n}.png'))
