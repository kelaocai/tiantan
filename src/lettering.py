"""4K 放映坐标。字幕、片名、年代、图解、出处与片尾均从本机 MiSans 原始字重排印。
手绘匾额与建筑装饰是模型的一部分，不进入字幕层。
"""
from pathlib import Path
import os, math, json, cv2, numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from bisect import bisect_right
from story import *
cv2.setNumThreads(2)
W=3840
H=2160
B=ROOT/'build'
FOLDER=Path(os.environ.get('MISANS_DIR',Path.home()/'Library'/'Fonts'))
PAPER=(255,251,241)
BONE=(238,235,224)
GILT=(248,208,137)
BRIGHT=(255,226,163)
LT=(186,219,218)
SEA=(134,202,207)
CARMINE=(179,81,53)
DARK=(9,13,19)
INK=(8,22,32)
def clip(x):return max(0.,min(1.,x))
def sm(x):
    a=clip(x)
    return a*a*(3-2*a)
def ramp(t,start,end):return sm((t-start)/(end-start))
def fade(t,a,b,d=.285,e=.276):return sm((t-a)/d)*sm((b-t)/e)
def mix(a,b,m):return a+(b-a)*m
def smooth(x):
    a=np.clip(x,0,1)
    return a*a*(3.-2.*a)
def card(r,g,b,a):
    im=Image.new('RGBA',(a.shape[1],a.shape[0]),(r,g,b,255))
    im.putalpha(Image.fromarray(np.clip(a,0,255).astype('uint8')))
    return im
@lru_cache(140)
def face(size,weight='Regular'):
    p=FOLDER/('MiSans-'+weight+'.ttf')
    f=ImageFont.truetype(str(p),int(size))
    assert f.getname()[0]=='MiSans',str(p)
    return f
def length(text,size,weight='Regular',space=0):
    f=face(size,weight)
    return f.getlength(text)+space*max(0,len(text)-1)
@lru_cache(288)
def setting(t,size,weight,space=0,stroke=0):
    """保留字身，标点遵循字体的原始度量。以汉字的视觉中线为坐标基准。"""
    f=face(size,weight)
    s=max(5,round(.17*size))
    w=round(length(t,size,weight,space))
    h=round(1.17*size)
    im=Image.new('L',(w+s*2,h+2*s),0)
    d=ImageDraw.Draw(im)
    y=(im.height-f.getbbox('中')[3]-f.getbbox('中')[1])*.5
    if t and not any('\u2e00'<=x<='\ua2df' for x in t):
        y=(im.height-f.getbbox('08')[3]-f.getbbox('08')[1])*.5
    if not space:d.text((s,round(y)),t,255,font=f,stroke_width=stroke)
    else:
        x=s
        for c in t:
            d.text((round(x),round(y)),c,255,font=f,stroke_width=stroke)
            x+=f.getlength(c)+space
    return im,w
def paint(dst,x,y,t,size,weight='Regular',color=PAPER,space=0,align='left',stroke=0,opacity=1.):
    m,w=setting(t,size,weight,space,stroke)
    if align=='left':x+=w*.5
    elif align=='right':x-=w*.5
    if opacity<.999:m=m.point(lambda a:a*opacity)
    p=Image.new('RGBA',m.size,color);p.putalpha(m)
    dst.alpha_composite(p,(round(x-m.width*.5),round(y-m.height*.5)))
    return w
def shadow(p,hard=3,soft=8,offset=(0,4),amount=.91):
    a=p.getchannel('A')
    aa=a.filter(ImageFilter.MaxFilter(1+2*int(hard))) if hard else a
    if soft:aa=aa.filter(ImageFilter.GaussianBlur(soft))
    black=Image.new('RGBA',a.size,(1,4,8,255))
    black.putalpha(aa.point(lambda a:a*amount))
    base=Image.new('RGBA',p.size)
    base.alpha_composite(black,offset)
    base.alpha_composite(p)
    return base
@lru_cache(200)
def single(txt,size,weight,color,space,kind):
    pad=round(size*.56+18)
    im=Image.new('RGBA',(2*pad+math.ceil(length(txt,size,weight,space)),round(size*1.27)+2*pad))
    x=im.width*.5;y=im.height*.5
    if kind=='subtitle':
        paint(im,x,y,txt,size,weight,(4,6,10),space,'center',3,.81)
        im=shadow(im,2,5,(1,4),.93)
    elif kind=='letter':
        paint(im,x,y,txt,size,weight,(4,11,17),space,'center',2,.72)
        im=shadow(im,4,6,(0,3),.92)
    paint(im,x,y,txt,size,weight,color,space,'center')
    if kind=='title':im=shadow(im,4,16,(0,9),.967)
    if kind=='date':im=shadow(im,3,9,(0,3),.92)
    return im
@lru_cache(19)
def shade(w,h,side,shape,opacity):
    # 局部密度渐变。让影子停在字后，不绘制边框或底板。
    y,x=np.mgrid[:h,:w].astype('f')
    x/=w;y/=h
    if side=='right':x=1-x
    if shape=='upper':
        m=smooth((1.045-np.hypot(.994*x,.996*y))*1.376)
    elif shape=='corner':
        m=smooth((1.029-np.hypot(.963*x,.969*(1-y)))*1.87)*(.924+.076*y)
    elif shape=='speech':
        m=smooth((.572-np.abs(x-.5))*3.2)*smooth(1.289*y)
    elif shape=='center':
        m=np.maximum(1.-np.hypot((x-.5)*1.623,(y-.5)*1.332),0)
        m=smooth(m*1.68)
    elif shape=='edge':
        m=smooth((1.-x)*2.07)
    elif shape=='upperthird':
        m=smooth((1-x)*2.617)*smooth((.523-np.abs(y-.5))*3.95)
    elif shape=='full':
        m=np.ones_like(x)
    return card(4,11,18,m*opacity)
class Screen:
    """按 3840 × 2160 构图。预演和终印共用字形及构图，不保留逐帧位图缓存。"""
    def __init__(self,w):
        self.w=w;self.h=w*9//16;self.k=w/W;self.mats={};self.usage=set()
    def start(self,frame):
        self.frame=frame;self.usage.clear()
        assert frame.shape==(self.h,self.w,3) and frame.dtype==np.uint8
    def im(self,p,x,y,op=1,cache=True):
        if op<=.001:return
        x=round(x*self.k);y=round(y*self.k)
        key=id(p)
        if cache and key in self.mats:
            self.usage.add(key);_,src,ma,neg=self.mats[key]
        else:
            pp=p if self.k==1. else p.resize((max(1,round(self.k*p.width)),max(1,round(self.k*p.height))),Image.Resampling.LANCZOS)
            a=np.asarray(pp)
            src=np.ascontiguousarray(a[:,:,:3])
            ma=a[:,:,3].astype('f')*(1/255);neg=1.-ma
            if cache:
                self.usage.add(key);self.mats[key]=(p,src,ma,neg)
        h,w=ma.shape;x0=max(0,x);x1=min(self.w,x+w);y0=max(0,y);y1=min(self.h,y+h)
        if x0>=x1 or y0>=y1:return
        u=slice(x0-x,x1-x);v=slice(y0-y,y1-y)
        frac=ma[v,u]
        if op<.9998:
            frac=frac*op;inv=1.-frac
        else:inv=neg[v,u]
        rg=self.frame[y0:y1,x0:x1]
        cv2.blendLinear(rg,src[v,u],inv,frac,dst=rg)
    def done(self):
        for k in list(self.mats):
            if k not in self.usage:del self.mats[k]
        return self.frame
    def word(self,x,y,txt,size=54,weight='Medium',color=PAPER,op=1.,space=0,align='center',kind='letter'):
        if op<.004:return
        p=single(txt,size,weight,color,space,kind)
        if align=='left':x+=length(txt,size,weight,space)*.5
        elif align=='right':x-=length(txt,size,weight,space)*.5
        self.im(p,x-p.width*.5,y-p.height*.5,op)
    def darken(self,factor,colour=(5,11,17)):
        if factor<=.0005:return
        # 中性暗部保留一点蓝色，避免大块暗背景压成黑色
        if sum(colour)==0:cv2.multiply(self.frame,(1-factor,)*4,self.frame)
        else:
            if not hasattr(self,'flat') or self.flatkey!=colour:
                self.flat=np.empty_like(self.frame);self.flat[:]=colour;self.flatkey=colour
            cv2.addWeighted(self.frame,1.-factor,self.flat,factor,0.,self.frame)
    def corner(self,w,h,side,shape,mul,x,y,op=1):
        if op>.001:self.im(shade(w,h,side,shape,mul),x,y,op)
    def line(self,xy,col=GILT,width=3,opacity=1.,edge=True,closed=False):
        """空间位置已经按摄影机算出。以亚像素精度画出金线。"""
        if opacity<=.006 or len(xy)<2:return
        pp=np.array(xy,dtype='f')*self.k
        if not np.all(np.isfinite(pp)) or np.abs(pp).max()>1e6:return
        margin=math.ceil((width+8)*self.k)
        x0,y0=np.maximum(0,np.floor(pp.min(0))-margin).astype(int)
        x1,y1=np.minimum([self.w,self.h],np.ceil(pp.max(0))+margin).astype(int)
        if x0>=x1 or y0>=y1:return
        pts=[np.rint((pp-[x0,y0])*32).astype(np.int32)]
        area=self.frame[y0:y1,x0:x1]
        over=area.copy() if opacity<.998 or edge else area
        k=max(1,round(width*self.k))
        if edge:
            cv2.polylines(over,pts,closed,(11,23,30),k+max(1,round(4.1*self.k)),cv2.LINE_AA,5)
            cv2.addWeighted(area,.43,over,.57,0.,over)
        cv2.polylines(over,pts,closed,col,k,cv2.LINE_AA,5)
        if opacity<.998:cv2.addWeighted(area,1.-opacity,over,opacity,0.,area)
        elif edge:area[:]=over
    def ring(self,x,y,r,c=GILT,w=4,op=1.,fill=False,edge=True):
        if op<.006 or r<=0:return
        x*=self.k;y*=self.k;r*=self.k
        margin=math.ceil((w+9)*self.k)
        x0=max(0,math.floor(x-r)-margin);x1=min(self.w,math.ceil(x+r)+margin)
        y0=max(0,math.floor(y-r)-margin);y1=min(self.h,math.ceil(y+r)+margin)
        if x0>=x1 or y0>=y1:return
        area=self.frame[y0:y1,x0:x1];q=area.copy()
        p=(round(32*(x-x0)),round(32*(y-y0)))
        k=-1 if fill else max(1,round(w*self.k))
        if edge:
            cv2.circle(q,p,round(r*32),DARK,max(1,round(w*self.k)+max(1,round(5*self.k))),cv2.LINE_AA,5)
            cv2.addWeighted(area,.419,q,.581,0.,q)
        cv2.circle(q,p,max(1,round(32*r)),c,k,cv2.LINE_AA,5)
        cv2.addWeighted(area,1.-op,q,op,0.,area)
    def glow(self,x,y,r=41,op=1,c=GILT):
        if op<.005:return
        im=halo(max(7,round(r)),c)
        self.im(im,x-im.width*.5,y-im.height*.5,op)
@lru_cache(32)
def halo(r,c):
    y,x=np.ogrid[-r:r+1,-r:r+1]
    a=(x*x+y*y)/r**2
    return card(*c,245*(.725*np.exp(-a*24.)+.253*np.exp(-a*5.22)))
class Optic:
    def __init__(self,rc):
        self.rc=rc;self.eye=np.array(rc[1:4],float)
        def unit(x):return x/np.linalg.norm(x)
        forward=unit(np.array(rc[4:7])-self.eye)
        right=unit(np.cross(forward,rc[10:13]));up=np.cross(right,forward)
        self.m=np.vstack([right,-up,forward]).T
        self.focal=rc[7]*W/36.
    def __call__(self,pt):
        q=(np.array(pt)-self.eye)@self.m
        if q.ndim==1:return np.array([W/2.,H/2.])+q[:2]*(self.focal/max(.0001,q[2]))
        return np.array([W/2.,H/2.])+q[...,:2]*self.focal/np.maximum(q[...,2:],.00001)
    def point(self,pt):
        a=self(pt)
        return tuple(float(x) for x in a)
