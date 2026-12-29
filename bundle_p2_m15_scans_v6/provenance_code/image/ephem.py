"""Places of the brighter asteroids 1889 to 1963 (own integration), seen from Heidelberg."""
import sys,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','run2','code'))
import astclock as A
_y=np.arange(1890,1970,5.); _d=np.array([-5.88,-6.47,-2.72,3.86,10.46,17.20,21.16,23.62,24.02,23.93,24.33,26.77,29.15,31.07,33.15,35.73])
A.dT=lambda jd:np.interp(2000+(np.asarray(jd)-2451544.5)/365.25,_y,_d)
LON,LAT=8.7217,49.3984
def eph(): return A.Eph(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','eph'))
