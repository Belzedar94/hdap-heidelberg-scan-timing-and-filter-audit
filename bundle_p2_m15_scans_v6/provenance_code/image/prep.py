"""One scan to one source list. usage: prep.py FOLDER PLATE"""
import sys,json,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import sources as S, gaia
GLIM={'G':14.5,'D':17.5,'B':16.5}
def main(d,n):
    z=np.load(f'{d}/{n}.npz'); H=json.loads(str(z['H'])); ny,nx=z['I'].shape; b=int(z['b']); CD=np.array([[H['CD1_1'],H['CD1_2']],[H['CD2_1'],H['CD2_2']]]); c=(np.array([nx/2*b-H['CRPIX1'],ny/2*b+int(z['y0'])-H['CRPIX2']])@CD.T); r,e=S.untan(*c,H['CRVAL1'],H['CRVAL2']); s=3600*np.hypot(CD[0,0],CD[1,0])
    w,h=(ny,nx) if abs(CD[0,1])>abs(CD[0,0]) else (nx,ny); w,h=w*b*s/3600+.3,h*b*s/3600+.3; g=f'{d}/{n}_gaia.npy'
    if not os.path.exists(g): np.save(g,gaia.field(float(r),float(e),w,h,GLIM[n[0]]))
    S.main(f'{d}/{n}.npz',g,f'{d}/{n}_src.npz',float(H['DATE-OBS'][:4])+.5)
if __name__=='__main__': main(*sys.argv[1:3])
