"""镜头前的麻绳。扫出错开 120 度的三根独立绳股，绕桩时按螺距抬升。"""
from geom import *
from palette import *

def ringline(q,R,z,r,turns,step=0,origin=(0,0,0),phase=.32,high=True):
    # 每圈用整捻数，使首尾平顺。
    cycles=round(R*tau/(r*5.51))
    count=round(turns*cycles*(10 if high else 6))
    ts=np.linspace(0,turns,count+1)
    a=ts*tau+phase
    rr=R+r*(.125*np.cos(3*a+.05*ts)+.125*np.sin(5*a-.402*ts))
    h=z+step*ts+r*.19*np.sin(2*a+.718*ts)
    p=origin+np.stack([np.cos(a)*rr,np.sin(a)*rr,h],-1)
    for k in range(3):
        angle=k*tau/3+ts*cycles*tau+phase
        shift=r*.482*np.cos(angle)
        ctr=p+np.stack([shift*np.cos(a),shift*np.sin(a),r*.482*np.sin(angle)],-1)
        q.tube(ctr,r*.588,HEMP if k==0 else ROPE,6 if high else 5,1 if k!=2 else .92,uv=(1,turns*cycles*.52))
    if high:
        rnd=random.Random(round(z*1728))
        for j in range(round(turns*19)):
            ix=rnd.randrange(0,count-6)
            tangent=norm(p[ix+3]-p[ix]);normal=pol(1,a[ix])
            tip=p[ix]+normal*r*.84+Z*r*rnd.uniform(-.48,.48)
            q.tube([tip,tip+normal*r*.217+.009*tangent,tip+normal*r*rnd.uniform(.35,.78)+rnd.uniform(.015,.033)*tangent-Z*r*.12],[.00097,.00082,.00031],ROPE,4)

def braid(q,points,r,step=9):
    # 开放曲线采用平行移动标架，避免弯折处翻转。
    verts=np.array(points);lengths=np.r_[0,np.linalg.norm(np.diff(verts,axis=0),axis=1).cumsum()]
    pitch=r*5.393
    n=max(9,round(lengths[-1]/pitch*step))
    d=np.linspace(0,lengths[-1],n)
    pts=np.column_stack([np.interp(d,lengths,c) for c in verts.T])
    a=norm(pts[1]-pts[0]);u=norm(cross(Y if abs(a[2])>.85 else Z,a))
    us=[];vs=[]
    for j in range(n):
        w=norm(pts[min(j+1,n-1)]-pts[max(j-1,0)])
        u=norm(u-w*float(u@w))
        us.append(u);vs.append(cross(w,u))
    for k in range(3):
        phase=(d*tau/pitch+k*tau/3)[:,None]
        line=pts+.48*r*(np.cos(phase)*us+np.sin(phase)*vs)
        q.tube(line,r*.596,HEMP if k==0 else ROPE,6,1 if k!=2 else .92,uv=(1,lengths[-1]/pitch*.51))

def firstropes(r):
    q=Mesh('起柱 · 麻绳与回缠')
    for z in [.679,1.38]:
        ringline(q,r+.018,z,.0205,6.35,.041,phase=.276)
        # 单侧系结，绳尾自然下垂。
        for j in range(5):
            point=V(-.196-.007*j,-.459,z+.056+j*.034)
            q.add(Mesh().torus((0,0,0),.047,.018,HEMP if j%3==0 else ROPE,20,6),T(point)@Rz(.27)@Rx(.214))
        braid(q,[(-.202,-.504,z+.187),(-.248,-.481,z+.121),(-.253,-.436,z-.037),(-.26,-.414,z-.112),(-.246,-.413,z-.19)],.0151)
    for s in (-1,1):
        braid(q,[(s*.222,-.441,.68),(s*.243,-.424,.802),(s*.254,-.417,.937),(s*.31,-.369,1.532),(s*.26,-.43,2.26)],.023)
        braid(q,[(s*.196,-.442,.733),(s*.297,-.383,.857),(s*2.91,-.651,.796),(s*4.1,-.776,.813)],.0162,7)
        a=V(s*(r+.025),-.026,1.32)
        braid(q,[a,V(s*.717,-.008,2.874)],.026,7)
        q.rod((s*.717,-.008,2.874),(s*1.64,.036,8.881),.027,ROPE,9)
        q.rod((s*.092,-r-.027,1.326),(s*.092,-r-.027,1.671),.024,LASH)
        braid(q,[a,V(s*3.78,1.26,.365),V(s*6.28,1.8,.288)],.019,6)
    return q

def hoistrope(p,i,t,keys):
    # 两根溜绳与柱下的护绳一起移动，上端四道抱箍随柱就位。
    move=Track(keys)
    start=max(70.,t-1.94)
    end=t+.514
    q=Mesh('龙井柱 · 护绳')
    if i==3:
        ringline(q,.639,1.327,.018,3.94,.0364,phase=.323)
    else:
        for k in range(4):q.torus((0,0,1.332+k*.036),.636,.019,ROPE,40,7)
    for k in range(5):q.torus((0,0,17.52+k*.046),.626,.025,ROPE,32,6)
    for s in [-1,1]:
        for k in range(4):q.torus((s*.587,-.239,1.343+.026*k),.057,.016,ROPE if k%2 else HEMP,16,5)
    obj(q,T(p),life=(start,end),motion=move)
    for h in [0,1]:
        for s in [-1,1]:
            local=p+(V(s*.608,0,17.515) if h else V(s*.594,-.261,1.402))
            stop=p+(V(s*.157,0,22.34) if h else V(s*3.42,-1.461,.89))
            points=sorted(set([start,t-.4,t,end]+list(np.arange(start,end,.079))))
            def curve(t0,f):
                pt=(move.sample(t0)@np.r_[local,1])[:3]
                sag=.027 if h else .054+.125*smooth(max(0,min(1,(t0-t)/.38)))
                return lin(pt,stop,f)-Z*(4.*f*(1.-f)*sag)
            den=1 if h else 3
            for j in range(den):
                seg=Mesh('柱头吊索' if h else '柱脚溜绳')
                r=.029 if h else .015
                if i==3 and not h:
                    L=np.linalg.norm(curve(t,.0)-curve(t,1))/den
                    braid(seg,[(0,0,0),(0,0,L)],r)
                    seg=Mesh('柱脚溜绳').add(seg,S(1,1,1/L))
                else:seg.rod((0,0,0),(0,0,1),r,ROPE,8)
                track=[]
                for ti in points:
                    a,L=along(curve(ti,j/den),curve(ti,(j+1)/den))
                    track.append((ti,a@S(1,1,L+.004)))
                obj(seg,life=(start,end),motion=Track(track,False))
