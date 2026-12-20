"""按母版 RGB 生成三维调色表。高光收肩，稍压暖色的纯度，蓝瓦和阴影分开处理。"""
from pathlib import Path
from scipy.interpolate import PchipInterpolator
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
def smooth(x):
    a=np.clip(x,0,1);return a*a*(3.-2*a)
def grade(rgb,strength=1.,storm=False):
    rgb=np.asarray(rgb,dtype='f')
    r,g,b=rgb[...,0:1],rgb[...,1:2],rgb[...,2:]
    l=rgb@np.array([.242,.682,.076],dtype='f')
    l=l[...,None]
    curve=PchipInterpolator([0,.042,.112,.22,.35,.50,.692,.87,.957,1.],
                 [.018,.034,.083,.173,.312,.497,.725,.898,.96,.986],extrapolate=True)
    yy=curve(l).astype('f')
    br=rgb.max(axis=-1,keepdims=True);mn=rgb.min(axis=-1,keepdims=True)
    sat=(br-mn)/(br+.0002)
    warm=smooth((r-b-.016)*3.8)
    yellow=warm*smooth((g-b)*4.)
    cool=smooth((b-r-.026)*3.9)
    cy=smooth((g-r-.077)*4.4)*smooth((b-r-.077)*4.4)
    mix=1.01-.074*smooth((sat-.25)*1.82)-.093*warm-.051*yellow-.087*cy+.011*cool
    mix*=.937+.063*smooth((l-.021)*4.)
    chroma=(rgb-l)*mix
    shadow=(1.-smooth((l-.022)*2.29))*(.57+.43*smooth((l-.007)*11.))
    sunlight=smooth((l-.43)*2.282)
    y=yy+chroma+shadow*np.array([-.004,.007,.017],dtype='f')+sunlight*np.array([.011,.004,-.011],dtype='f')
    y[...,1:2]-=yellow*.0067+cy*.006
    y[...,2:3]+=cool*.012
    y[...,0:1]-=cool*.007
    y+=warm*(1.-smooth((l-.62)*3.))*np.array([.007,.0,.003],dtype='f')
    return np.clip(rgb+(y-rgb)*(strength*(.604 if storm else 1.)),0,1)
def cube(name='day',strength=1.,storm=False,size=49):
    v=np.linspace(0.,1.,size,dtype='f')
    B,G,R=np.meshgrid(v,v,v,indexing='ij')
    rgb=grade(np.stack([R,G,B],axis=-1),strength,storm)
    with open(ROOT/'build'/(name+'.cube'),'w') as f:
        f.write('TITLE "Temple of Heaven '+name+'"\nLUT_3D_SIZE '+str(size)+'\n')
        np.savetxt(f,rgb.reshape(-1,3),fmt='%.7f')
def build():
    cube(strength=.967);cube('storm',.914,True);cube('inside',.696)
if __name__=='__main__':build()
