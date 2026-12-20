"""北纬三十九度 · 天坛。以米为单位。X 东、Y 北、Z 上。"""
from pathlib import Path
from math import *
from contextlib import contextmanager
from functools import lru_cache
from array import array
import numpy as np, random, json, os, time
from collections import defaultdict
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'build'
OUT.mkdir(exist_ok=True)
random.seed(1430)
rng=random.Random(988725)
V=lambda *p:np.array(p[0] if len(p)==1 else p,dtype=float)
Z=V(0,0,1); X=V(1,0,0); Y=V(0,1,0)
I=np.eye(4)
def norm(a): return a/max(1e-15,sqrt(a[0]**2+a[1]**2+a[2]**2))
def cross(a,b):return V(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def pol(r,a,z=0):return V(r*cos(a),r*sin(a),z)
def T(*xyz):
    a=I.copy();a[:3,3]=xyz[0] if len(xyz)==1 else xyz;return a
def S(*s):
    a=I.copy()
    a[0,0],a[1,1],a[2,2]=(s[0],)*3 if len(s)==1 else s
    return a
def Rz(a):
    c,s=cos(a),sin(a);return V(((c,-s,0,0),(s,c,0,0),(0,0,1,0),(0,0,0,1)))
def Rx(a):
    c,s=cos(a),sin(a);return V(((1,0,0,0),(0,c,-s,0),(0,s,c,0),(0,0,0,1)))
def Ry(a):
    c,s=cos(a),sin(a);return V(((c,0,s,0),(0,1,0,0),(-s,0,c,0),(0,0,0,1)))
def basis(x,y,z,pos):
    a=I.copy();a[:3,0]=x;a[:3,1]=y;a[:3,2]=z;a[:3,3]=pos;return a
def along(a,b,normal=Z):
    a,b=V(a),V(b);d=norm(b-a)
    if abs(d@normal)>.998:normal=Y
    vx=norm(cross(normal,d)); vy=cross(d,vx)
    return basis(vx,vy,d,a),float((b-a)@d)
def arcpos(r,a,z=0):return T(pol(r,a,z))@Rz(a+pi/2)
def smooth(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
def lin(a,b,u):return a*(1-u)+b*u
def invsmooth(a,b,t):return smooth((t-a)/(b-a))
def seq(n,offset=0):return ((i,(i+offset)*tau/n) for i in range(n))
def span(n,a=-pi/2,b=pi*1.5):return ((i,a+(b-a)*i/n,a+(b-a)*(i+1)/n) for i in range(n))
def M12(m):return m[:3].reshape(-1).round(7).tolist()
MATS=[]; MATMAP={}
def mat(name,col,rough=.65,metal=0,tex='grain',bump=.2,shine=0,special=0):
    if name in MATMAP:return MATMAP[name]
    idx=len(MATS);MATMAP[name]=idx
    rgb=[int(col[i:i+2],16)/255 for i in (0,2,4)]
    MATS.append([name,rgb,rough,metal,tex,bump,shine,special]);return idx
class Mesh:
    """带独立法线、以左下角为UV原点的可复用模型。"""
    def __init__(self,name='件'):
        self.name=name; self.v=array('f');self.f=array('I');self.idx=-1
    def face(self,p,m,uv=None,n=None,light=1):
        k=len(p);a=len(self.v)//10
        if n is None:
            a0,b0,c0=p[0],p[1],p[-1]
            x,y,z=b0[0]-a0[0],b0[1]-a0[1],b0[2]-a0[2]
            X1,Y1,Z1=c0[0]-a0[0],c0[1]-a0[1],c0[2]-a0[2]
            xx,yy,zz=y*Z1-z*Y1,z*X1-x*Z1,x*Y1-y*X1
            d=max(sqrt(xx*xx+yy*yy+zz*zz),1.e-12);n=[(xx/d,yy/d,zz/d)]*k
        elif isinstance(n[0],(float,int,np.floating)):n=[n]*k
        if uv is None:uv=((0,0),(1,0),(1,1),(0,1)) if k==4 else [(i%2,i//2) for i in range(k)]
        for i in range(k):self.v.extend((*p[i],*n[i],*uv[i],m,light))
        for i in range(1,k-1):self.f.extend((a,a+i,a+i+1))
        return self
    def add(self,other,tf=I,light=1):
        if len(other.v)==0:return self
        n=len(self.v)//10
        v=np.frombuffer(other.v,dtype='f').reshape(-1,10).copy()
        m=tf[:3,:3];v[:,:3]=v[:,:3]@m.T+tf[:3,3]
        v[:,3:6]=v[:,3:6]@np.linalg.inv(m)
        v[:,9]*=light
        self.v.frombytes(v.tobytes());self.f.frombytes((np.frombuffer(other.f,dtype='I')+n).tobytes())
        return self
    def box(self,p,size,m,b=0,rot=0,light=1,uv=(1,1)):
        x,y,z=p; w,h,d=size;u,v=uv
        if b:
            mesh=bevelbox(round(w,5),round(h,5),round(d,5),m,round(min(b,min(size)*.485),5),uv)
            return self.add(mesh,T(p)@Rz(rot),light)
        w*=.5;h*=.5;d*=.5
        if rot:
            c,s=cos(rot),sin(rot)
            q=[(x+c*i-s*j,y+s*i+c*j,z+k) for k in (-d,d) for i,j in ((-w,-h),(w,-h),(w,h),(-w,h))]
        else:
            q=[(x+i,y+j,z+k) for k in (-d,d) for i,j in ((-w,-h),(w,-h),(w,h),(-w,h))]
        for a in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]:
            self.face([q[i] for i in a],m,((0,0),(u,0),(u,v),(0,v)),light=light)
        return self
    def beam(self,a,b,w,d,m,bevel=0,light=1,normal=Z):
        p,l=along(a,b,normal)
        if l<1e-5:return self
        return self.add(beamgeo(round(l,5),w,d,m,bevel),p,light)
    def rod(self,a,b,r,m,N=10,r1=None,light=1,caps=True):
        p,l=along(a,b)
        if l<1e-6:return self
        if r1==None:r1=r
        return self.add(rodgeo(r,r1,m,N,caps),p@S(1,1,l),light)
    def lathe(self,c,profile,m,N=48,a=-pi/2,b=pi*1.5,light=1,uv=(1,1),end=False,smoothp=False):
        x,y,z=c; u,v=uv
        if N<1:return self
        l=len(profile)
        length=[0]
        for i in range(l-1): length.append(length[-1]+hypot(profile[i][0]-profile[i+1][0],profile[i][1]-profile[i+1][1]))
        if length[-1]<1e-9:return self
        slope=[norm(V(profile[i+1][1]-profile[i][1],0,profile[i][0]-profile[i+1][0])) for i in range(l-1)]
        # 法线沿回转面连续。段间是否平滑由剖面控制。
        for j in range(l-1):
            s1=slope[j];s2=slope[j]
            if smoothp:
                if j>0:s1=norm(slope[j-1]+s1)
                if j+1<len(slope):s2=norm(slope[j+1]+s2)
            r1,z1=profile[j][:2];r2,z2=profile[j+1][:2]
            z1+=z;z2+=z;f0=v*length[j]/length[-1];f1=v*length[j+1]/length[-1]
            ma=m if len(profile[j])<3 else profile[j][2]
            a0=len(self.v)//10
            for i in range(N+1):
                ang=a+(b-a)*i/N; ca,sa=cos(ang),sin(ang);uu=u*i/N
                self.v.extend((x+ca*r1,y+sa*r1,z1,ca*s1[0],sa*s1[0],s1[2],uu,f0,ma,light))
                self.v.extend((x+ca*r2,y+sa*r2,z2,ca*s2[0],sa*s2[0],s2[2],uu,f1,ma,light))
                if i:
                    q=a0+(i-1)*2
                    if r1>.000001:self.f.extend((q,q+2,q+3))
                    if r2>.000001:self.f.extend((q,q+3,q+1))
        if end:
            for h,ang in enumerate([a,b]):
                pts=[(x+cos(ang)*p[0],y+sin(ang)*p[0],z+p[1]) for p in profile]
                if h:pts=pts[::-1]
                self.face(pts,m,light=light)
        return self
    def cyl(self,c,r,h,m,N=24,r2=None,bevel=0,light=1,uv=(1,1)):
        x,y,z=c;r2=r if r2==None else r2
        b=min(bevel,h*.49,r*.49,r2*.49)
        prof=[(0,0),(r-b,0)]
        if b:prof.extend([(r,b),(r2,h-b)])
        prof.extend([(r2-b,h),(0,h)])
        return self.lathe(c,prof,m,N,light=light,uv=uv)
    def ring(self,c,r1,r2,h,m,N=48,a=-pi/2,b=pi*1.5,bev=0,light=1,uv=(1,1)):
        e=bev
        p=[(r1,0),(r2,0),(r2,h),(r1,h),(r1,0)]
        if e:p=[(r1+e,0),(r2-e,0),(r2,e),(r2,h-e),(r2-e,h),(r1+e,h),(r1,h-e),(r1,e),(r1+e,0)]
        return self.lathe(c,p,m,N,a,b,light,uv,end=b-a<tau-.00001)
    def torus(self,c,r,s,m,N=48,n=8,a=0,b=tau,light=1):
        return self.lathe(c,[(r+s*cos(i*tau/n),s*sin(i*tau/n)) for i in range(n+1)],m,N,a,b,light,smoothp=True)
    def ball(self,p,r,m,N=16,n=8,light=1):
        rx,ry,rz=(r,r,r) if isinstance(r,(float,int,np.floating)) else r
        if abs(rx-ry)<1.e-7:
            return self.lathe(p,[(rx*sin(pi*i/n),-rz*cos(pi*i/n)) for i in range(n+1)],m,N,light=light,smoothp=True)
        return self.add(ballgeo(m,N,n),T(p)@S(rx,ry,rz),light)
    def tube(self,points,rs,m,N=8,light=1,caps=True,uv=(1,1)):
        ps=[V(i) for i in points];q=len(ps)
        if q<2:return self
        if isinstance(rs,(float,int,np.floating)):rs=[rs]*q
        u,v=uv
        prev=None
        for i,p in enumerate(ps):
            diff=ps[min(q-1,i+1)]-ps[max(0,i-1)];t=norm(diff)
            if prev is None:ex=norm(cross(Y if abs(t[2])>.85 else Z,t))
            else:ex=norm(prev-t*(prev@t))
            ey=cross(t,ex);prev=ex;rad=rs[i]
            a=len(self.v)//10
            for k in range(N+1):
                s,c=sin(k*tau/N),cos(k*tau/N);nn=c*ex+s*ey
                self.v.extend((*(p+nn*rad),*nn,u*k/N,v*i/(q-1),m,light))
                if i and k:
                    j=a+k-1;f=j-N-1
                    self.f.extend((f,f+1,j+1,f,j+1,j))
            if caps and (i==0 or i==q-1):
                for k in range(1,N-1):self.f.extend((a,a+k+1,a+k) if i==0 else (a,a+k,a+k+1))
        return self
    def screen(self,x,y,z,w,h,m,repeat=(1,1),light=1):
        x0=x-w/2;x1=x+w/2;u,v=repeat
        return self.face([(x0,y,z),(x1,y,z),(x1,y,z+h),(x0,y,z+h)],m,[(0,0),(u,0),(u,v),(0,v)],light=light)
    def plane(self,x,y,z,w,h,m,repeat=(1,1),light=1):
        x0=x-w/2;x1=x+w/2;y0=y-h/2;y1=y+h/2;u,v=repeat
        return self.face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m,[(0,0),(u,0),(u,v),(0,v)],light=light)
    def save(self):
        if self.idx<0:
            self.idx=len(MESHES);MESHES.append(self)
        return self.idx
@lru_cache(None)
def rodgeo(r,r1,m,N,caps):
    p=[(r,0),(r1,1)]
    if caps:p=[(0,0)]+p+[(0,1)]
    return Mesh().lathe((0,0,0),p,m,N)
@lru_cache(None)
def ballgeo(m,N,n): return Mesh().ball((0,0,0),1.,m,N,n)
@lru_cache(None)
def beamgeo(l,w,d,m,b):return Mesh().box((0,0,l*.5),(w,d,l),m,b)
@lru_cache(None)
def bevelbox(w,h,d,m,b,uv):
    out=Mesh()
    size=V(w,h,d)*.5
    # 切去十二条棱和八个角；立面材质按各面独立展开。
    for i in range(3):
        j,k=(i+1)%3,(i+2)%3
        for side in (-1,1):
            e=I[:3,:3];o=e[i]*size[i]*side
            ex=e[j]*(size[j]-b)*side;ey=e[k]*(size[k]-b)
            out.face([o-ex-ey,o+ex-ey,o+ex+ey,o-ex+ey],m,[(0,0),(uv[0],0),uv,(0,uv[1])])
            for s in (-1,1):
                p=e[i]*size[i]*side+e[j]*s*(size[j]-b)
                q=e[i]*(size[i]-b)*side+e[j]*s*size[j]
                t=e[k]*(size[k]-b)*s*side
                out.face([p-t,q-t,q+t,p+t],m,light=.99)
    for x in (-1,1):
        for y in (-1,1):
            for z in (-1,1):
                p=V(x,y,z)*(size-b);q=[p+V(x*b,0,0),p+V(0,y*b,0),p+V(0,0,z*b)]
                out.face(q[::x*y*z],m)
    return out
MESHES=[];OBJECTS=[];FP=[]; CAM=[]
STACK=[(I,'01 · 祈谷坛',[(-1,125)],None)]
def overlap(a,b):
    return [(max(i,k),min(j,l)) for i,j in a for k,l in b if max(i,k)<min(j,l)]
def spans(sp):
    if sp is None:return [(-1,125)]
    return [sp] if isinstance(sp[0],(int,float,np.floating)) else sp
class Track:
    def __init__(self,keys,sm=True):
        self.keys=sorted(keys,key=lambda p:p[0]);self.sm=sm
    def apply(self,l,r):return Track([(t,l@m@r) for t,m in self.keys],self.sm)
    def sample(self,t):
        if self.keys[0][0]>=t:return self.keys[0][1]
        for (a,m),(b,n) in zip(self.keys,self.keys[1:]):
            if t<=b:
                k=(t-a)/(b-a)
                return lin(m,n,smooth(k) if self.sm else k)
        return self.keys[-1][1]
def drop(t,d=.7,h=.6,offset=(0,0,0)):
    return Track([(t,T(V(offset)+Z*h)),(t+d,I)])
def up(t,d=.6,h=.9): return drop(t,d,-h)
def out(t,d=.6,h=.9):return Track([(t,I),(t+d,T(Z*h))])
def df(t,d=.8,h=.7,x=0,y=0):
    return dict(life=(t,125),motion=drop(t,d,h,(x,y,0)))
def multi(t,d=.8,h=.7,x=0,y=0,stop=125,leave=0):
    keys=[];life=[]
    for a,b in zip(t,stop if type(stop)==list else [stop]*len(t)):
        life.append((a,b));keys.extend([(a,T(x,y,h)),(a+d,I)])
        if leave:keys.extend([(b-d,I),(b,T(0,0,leave))])
        # 两次施工之间务必停在就位姿态，不能从上一期完工后就开始向下一期的起吊位置漂移。
        elif b<125: keys.append((b,I))
    return dict(life=life,motion=Track(keys))
def combine(a,b):
    if a is None:return b
    if b is None:return a
    times=sorted(set(t for t,m in a.keys+b.keys))
    return Track([(t,a.sample(t)@b.sample(t)) for t in times],a.sm and b.sm)
@contextmanager
def place(tf=I,group=None,life=None,motion=None):
    a,g,l,mo=STACK[-1]
    mo2=combine(mo,None if motion is None else motion.apply(a,np.linalg.inv(a)))
    STACK.append((a@tf,group or g,overlap(l,spans(life)),mo2))
    try:yield
    finally:STACK.pop()
def obj(mesh,tf=I,*,name=None,group=None,life=None,motion=None,light=1,lod=0):
    if not len(mesh.v):return
    a,g,l,mo=STACK[-1];alive=overlap(l,spans(life))
    if not alive:return
    matx=a@tf
    m=combine(mo,None if motion is None else motion.apply(a,np.linalg.inv(a)))
    an=[] if m==None else [[round(float(t),6),*M12(v@matx)] for t,v in m.keys]
    OBJECTS.append([mesh.save(),name or mesh.name,group or g,M12(matx),alive,an,1 if m==None or m.sm else 0,light,lod])
def save(cameras):
    t=time.time()
    names=[];vv=0;ff=0
    with (OUT/'scene.bin').open('wb') as f:
        for mesh in MESHES:
            n=len(mesh.v)//10;m=len(mesh.f);ff+=m;vv+=n
            points=np.frombuffer(mesh.v,dtype='f').reshape(-1,10)[:,:3];mn=points.min(axis=0);mx=points.max(axis=0)
            names.append([mesh.name,n,m,((mn+mx)*.5).tolist(),float(np.linalg.norm(mx-mn)*.5)])
            mesh.v.tofile(f);mesh.f.tofile(f)
    with (OUT/'scene.json').open('w') as f: json.dump(dict(meshes=names,items=OBJECTS,materials=MATS,cameras=cameras),f,ensure_ascii=False,separators=(',',':'))
    tr=sum(names[o[0]][2] for o in OBJECTS)//3
    print('写入',len(names),'个原型',len(OBJECTS),'个物件',vv,'顶点',ff//3,'独立三角形',tr,'含实例三角形',round(time.time()-t,2),'s')
