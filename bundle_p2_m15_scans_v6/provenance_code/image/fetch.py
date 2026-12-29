"""Stream one HDAP scan, average blocks of pixels on the fly, keep the small picture and the header. No raw file is written.
usage: fetch.py ARCHIVE_PATH OUT.npz SCALE_ARCSEC [first_fraction last_fraction]"""
import sys,json,time,urllib.request,numpy as np
def cards(b):
    H={}
    for i in range(0,len(b),80):
        c=b[i:i+80].decode('latin1')
        if c.startswith('END'+' '*10): return H,i+80
        if c[8:10]=='= ':
            v=c[10:]; 
            if v.lstrip().startswith("'"): v=v.lstrip()[1:].split("'")[0].strip() if "''" not in v else v.lstrip()[1:].replace("''",'~').split("'")[0].replace('~',"'").strip()
            else:
                v=v.split('/')[0].strip()
                try: v=int(v) if '.' not in v and 'E' not in v else float(v)
                except ValueError: v={'T':True,'F':False}.get(v,v)
            H[c[:8].strip()]=v
    return None,0
def get(url,a,b): return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'research-client/1.0','Range':f'bytes={a}-{b}'}),timeout=180)
def main(p,out,scale,f0=0.,f1=1.):
    url='http://dc.g-vo.org/getproduct/lswscans/data/'+p; t0=time.time()
    with get(url,0,57599) as r: h=r.read()
    H,n=cards(h); assert H and H['BITPIX']==16; off=-(-n//2880)*2880; nx,ny=H['NAXIS1'],H['NAXIS2']; px=3600*np.hypot(H['CD1_1'],H['CD2_1']) if 'CD1_1' in H else None
    b=max(1,int(round(scale/px))); y0=int(ny*f0)//b*b; rows=(int(ny*f1)-y0)//b; mx=nx//b; I=np.empty((rows,mx),'u2'); row=2*nx*b; k=0; tries=0
    while k<rows and tries<6:
        try:
            with get(url,off+(y0+k*b)*2*nx,off+(y0+rows*b)*2*nx-1) as r:
                assert r.status==206
                while k<rows:
                    q=r.read(row)
                    if len(q)<row: raise OSError('short')
                    a=(np.frombuffer(q,'>i2').astype('i4')+32768).reshape(b,nx)[:,:mx*b]; I[k]=np.round(a.reshape(b,mx,b).mean((0,2))); k+=1
        except Exception as e: tries+=1; print('retry',repr(e)[:80],k,rows,flush=True); time.sleep(20)
    assert k==rows; np.savez(out,I=I,b=b,y0=y0,H=json.dumps(H)); print(p,'px %.3f bin %d'%(px,b),I.shape,'%.0f s'%(time.time()-t0),flush=True)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],float(sys.argv[3]),*map(float,sys.argv[4:]))
