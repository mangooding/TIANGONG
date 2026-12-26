from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.lib'))
from scipy.ndimage import gaussian_filter
import numpy as np
r=np.random.default_rng(3750)
a=r.standard_normal((1024,1024),dtype='f4')
clouds=np.zeros_like(a)
for step,w in ((36,.55),(15,.29),(6,.18),(2.5,.1),(.8,.05)):
    b=gaussian_filter(a,step,mode='wrap')
    clouds+=w*b/b.std()
nz=np.stack((clouds*65+128,gaussian_filter(a,(.58,3.8),mode='wrap')*415+128,a*48+128),axis=-1)
Path(__file__).with_name('noise.bin').write_bytes(np.clip(nz,0,255).astype('u1').tobytes())
