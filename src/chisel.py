"""正视稿坐标下的木雕工具。只使用人工给定的线和面。高程单位与稿格一致。
外廓走圆刃，沟线走 V 口，细鳞、羽轴和卷草另走窄刃。所有刀路另存为 SVG。
"""
import math,json,cv2,numpy as np
from math import pi,sin,cos,sqrt,atan2,hypot
from scipy.interpolate import CubicSpline,PchipInterpolator
from pathlib import Path
import xml.sax.saxutils as xml
R=Path(__file__).resolve().parents[1]
def curve(points,closed=False,step=1.55):
    a=np.array(points,np.float64)
    if closed and np.linalg.norm(a[0,:2]-a[-1,:2])>.001:a=np.r_[a,a[:1]]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1)**.71)]
    a=a[np.r_[True,np.diff(d)>.0001]];d=np.unique(d)
    if len(a)<2:return a
    t=np.linspace(0,d[-1],max(8,int(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1).sum()/step)))
    xy=CubicSpline(d,a[:,:2],bc_type='periodic' if closed else 'natural')(t)
    if a.shape[1]==3:return np.c_[xy,PchipInterpolator(d,a[:,2])(t)]
    return xy
def pathxy(x):
    if isinstance(x,str):return np.fromstring(x.replace(',',' '),sep=' ').reshape(-1,2)
    return np.array(x,float)
def ribbon(q):
    n=np.c_[-np.gradient(q[:,1]),np.gradient(q[:,0])]
    n/=np.maximum(1.e-6,np.linalg.norm(n,axis=1,keepdims=True))
    r=q[:,2:3]*n
    ab=q[:,:2]
    def cap(i,k):
        a=atan2(n[i,1],n[i,0]) + k
        t=a+np.linspace(0,pi,13)[1:-1]
        return ab[i]+q[i,2]*np.c_[np.cos(t),np.sin(t)]
    return np.vstack((ab+r,cap(-1,pi)[::-1],(ab-r)[::-1],cap(0,0)[::-1]))
def ovoid(x,y,rx,ry,a=0,n=60):
    t=np.linspace(0,2*pi,n,endpoint=False)
    return np.c_[x+rx*np.cos(t)*cos(a)-ry*np.sin(t)*sin(a),y+rx*np.cos(t)*sin(a)+ry*np.sin(t)*cos(a)]
class Carver:
    def __init__(self,w=1080,h=1090,sc=2):
        self.w=w;self.h=h;self.sc=sc
        self.top=np.zeros((h*sc,w*sc),np.float32)
        self.tint=np.zeros_like(self.top)
        self.layers={};self.select('底')
    def select(self,key):
        self.key=key;self.layers.setdefault(key,[])
    def carve(self,P,r,lift,lip=0,*,mode='base',tone=0,foot=0,record=True):
        sc=self.sc; P=np.array(P);aa=np.rint(P*sc).astype(np.int32)
        if record:self.layers[self.key].append((mode,P,r,lift,lip,tone))
        x,y,w,h=cv2.boundingRect(aa)
        a,b=max(0,x-4),max(0,y-4);c,e=min(self.w*sc,x+w+5),min(self.h*sc,y+h+5)
        if c<=a or e<=b:return
        # 在局部包围盒建立剖面，不重复栅格化整面雕版。
        m=np.zeros((e-b,c-a),np.uint8)
        cv2.fillPoly(m,[(aa-[a,b]).astype(np.int32)],255)
        d=np.maximum(0.,cv2.distanceTransform(m,cv2.DIST_L2,5)-.35)/sc
        if r=='auto':r=max(.2,d.max())
        hgt=self.top[b:e,a:c];tonepic=self.tint[b:e,a:c]
        u=np.minimum(d/max(.08,r),1)
        v=np.sqrt(np.maximum(0.,u*(2-u)))
        edge=np.minimum(1.,d/max(.59,foot if foot>0 else min(5.,r*.235)))
        inc=lip*edge+lift*v
        if mode=='base':
            v0=inc>=hgt
            hgt[:]=np.maximum(hgt,inc)
            if tone!=0:tonepic[:]=np.where(v0&(d>0),tone*edge+tonepic*(1-edge),tonepic)
        elif mode=='add':
            hgt+=inc
            tonepic+=tone*edge
        elif mode=='cut':
            hgt-=inc
            tonepic-=abs(tone)*edge
        elif mode=='set':
            hgt[:]=np.where(d>0,hgt*(1-edge)+inc*edge,hgt)
    def relief(self,points,h0,h1,r='auto',smooth=True,**kw):
        p=pathxy(points)
        self.carve(curve(p,True) if smooth else p,r,h1-h0,h0,**kw)
    def pen(self,points,width,h0,h1=None,r='auto',**kw):
        xy=pathxy(points)
        if np.isscalar(width):width=np.ones(len(xy))*width
        if len(width)!=len(xy):raise ValueError((self.key,points,width))
        q=curve(np.c_[xy,width],False,step=max(.62,min(1.36,np.mean(width)*.46)))
        self.carve(ribbon(q),r,(h1-h0 if h1!=None else h0),h0 if h1!=None else 0,**kw)
    def drop(self,x,y,rx,ry,h0,h1,a=0,**kw):
        self.carve(ovoid(x,y,rx,ry,a),'auto',h1-h0,h0,**kw)
    def line(self,p,r,h,tone=.035,**kw):self.pen(p,r,h,mode='add',tone=tone,**kw)
    def incise(self,p,r,h,tone=.104,**kw):self.pen(p,r,h,mode='cut',tone=tone,**kw)
    def svg(self,name,view=None,clip=None):
        w,h=self.w,self.h
        out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+(view or f'0 0 {w} {h}')+'">','<title>天坛营造记 · 木雕分层线稿</title>']
        if clip:
            x,y,r,s=clip
            out+=['<clipPath id="m"><ellipse cx="%s" cy="%s" rx="%s" ry="%s"/></clipPath>'%(x,y,r,s),'<g clip-path="url(#m)">']
        for i,(key,lst) in enumerate(self.layers.items()):
            out.append('<g id="layer%d"><title>%s</title>'%(i,xml.escape(key)))
            for mode,P,r,lift,lip,tone in lst:
                q=cv2.approxPolyDP(P.astype('float32'),.168,True)[:,0]
                path=' '.join('%.2f,%.2f'%tuple(p) for p in q)
                c={'base':'#caa155','cut':'#462b1a','add':'#ffe59d','set':'#a97231'}[mode]
                out.append(f'<polygon points="{path}" fill="{c}" stroke="#61401a" stroke-width=".59"/>')
            out.append('</g>')
        if clip:out.append('</g>')
        out.append('</svg>')
        Path(name).write_text('\n'.join(out))
    def report(self):
        return {k:len(it) for k,it in self.layers.items() if it}
    def finish(self,sigma=.87,pitch=1):
        sc=self.sc
        f=cv2.GaussianBlur(self.top,(0,0),sigma*sc)
        # 槽底的旧金略暗，凸部磨光。与投射阴影分开。
        t=cv2.GaussianBlur(self.tint,(0,0),1.16*sc)
        shade=np.zeros_like(f)
        for rad,k in ((2,.19),(6,.31),(16,.36),(36,.22)):
            r=max(1,int(sc*rad*.21))
            b=cv2.resize(f,(self.w*sc//r,self.h*sc//r),interpolation=cv2.INTER_AREA)
            g=cv2.resize(cv2.GaussianBlur(b,(0,0),sc*rad/r),(f.shape[1],f.shape[0]),interpolation=cv2.INTER_CUBIC)
            shade+=np.clip((g-f)/rad,-.18,.8)*k
        return f,np.clip(np.exp(-1.47*shade)+np.clip(t,-.3,.18),.24,1.28)
def lightstudy(height,occlusion,sz,name,mask=None,depth=.71,lamp=(.44,-.43,.63)):
    hh=cv2.resize(height,sz,interpolation=cv2.INTER_AREA)
    ambient=cv2.resize(occlusion,sz,interpolation=cv2.INTER_AREA)
    y,x=np.gradient(hh*depth);d=np.dstack([-x,-y,np.ones_like(y)])
    d=d/np.linalg.norm(d,axis=2,keepdims=True)
    L=np.array(lamp);L=L/np.linalg.norm(L)
    H=L+[0,0,1];H=H/np.linalg.norm(H)
    direct=np.clip(d@L,0,1)
    w=np.power(np.clip(d@H,0,1),28)*.92
    lit=(.19+.854*direct**1.4+w)*ambient
    img=np.power(np.clip(lit[:,:,None]*[.99,.515,.109],0,1),.59)*248
    if mask is not None:img=np.where(mask[:,:,None],img,[14,19,25])
    cv2.imwrite(str(name),np.uint8(img[:,:,::-1]))
