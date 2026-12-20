"""大祀殿的支承框架按四坡庑殿关系补绘。榀数和举折是视觉推演。"""
from geom import *
from palette import *
def framing(w,d,dep,h,curb,k,install):
    # 各道檩围出的矩形随举架逐层缩小。上层最后一道收作正脊。
    def at(x,y,u,delta=0):
        b=max(0.,1-u);width=max(.01,w-dep*u);depth=max(.01,d-dep*u)
        st=min(1.,min(abs(x)/width,abs(y)/depth))
        z=h*(.47*u+.53*max(0.,u)**1.71)+curb*st**5*b**1.3+delta
        return V(x,y,z)
    def coord(u,sx=1,sy=1,dz=0):return at(sx*(w-u*dep),sy*(d-u*dep),u,dz)
    def put(q,u,late=0):
        t=(8.644 if not k else 9.913)+(.496 if not k else .691)*u+.062*late
        off=(26.97 if not k else 26.335)-.129*u-.066*late
        obj(q,**install(t,off,.286,.265,.163))
    levels=[.056,.294,.592,.862,1.] if not k else [.069,.232,.397,.555,.71,.837,.933,1.]
    for j,u in enumerate(levels):
        q=Mesh('檩木与随梁枋')
        for side in (-1,1):
            for xaxis in [False,True]:
                if not xaxis and d-u*dep<.01:continue
                if xaxis and j==len(levels)-1 and k and side>0:continue
                def Q(v):return coord(u,*((v,side) if xaxis else (side,v)),-.522)
                for i in range(10):
                    a,b=Q(i*.2-1),Q((i+1)*.2-1)
                    q.rod(a,b,.191 if k else .146,WOOD if j else TEAL,10)
                    q.beam(a-Z*.247,b-Z*.247,.219,.179,PALE if j else RED,.012)
        if k:
            # 顺脊排开的各榀抬梁。最下层搭在重檐间壁上，瓜柱逐层收进。
            r=d-dep*u;rd=d-dep*(levels[j-1] if j else u)
            span=w-dep*u-.1
            for x in [2.1+4.2*i for i in range(-6,6) if abs(2.1+4.2*i)<span]:
                if r>.001:q.beam(at(x,-r,u,-.761),at(x,r,u,-.761),.384,.337,WOOD,.029)
                for s in [-1,1]:
                    a=at(x,s*r,u,-.841)
                    b=at(x,s*r,levels[j-1],-.643) if j else V(x,s*10.65,-1.59)
                    if abs(b[2]-a[2])>.139:q.beam(b,a,.298,.267,TIMBER,.016)
                    if j>1 and j+1<len(levels):
                        q.beam(b-Y*s*.481,a+Z*.205,.123,.151,PALE,.01)
        else:
            for jj,side in enumerate([-1,1]):
                for i in range(12):
                    x=(i-5.5)*4.2
                    if abs(x)>w-dep*u:continue
                    y=side*(d-dep*u)
                    a=at(x,y,u,-.714)
                    b=V(x,side*min(abs(y),11.5),-1.124+.184*u)
                    q.beam(b,a,.232,.215,WOOD,.026)
        put(q,u)
    for sx in (-1,1):
        for sy in (-1,1):
            q=Mesh('老角梁与仔角梁')
            for j in range(12):
                a,b=coord(j/12,sx,sy,-.476),coord((j+1)/12,sx,sy,-.476)
                q.beam(a,b,.454,.51,TIMBER,.014)
                q.beam(a+Z*.221,b+Z*.221,.308,.146,RED,.01)
            put(q,.662,1)
    # 若只显示到半坡，仍能看到望板下方的木椽。
    for axis in [0,1]:
        R=w if axis==0 else d
        for side in (-1,1):
            q=Mesh('铺排椽木')
            count=round(2*R/.512)
            for i in range(count):
                pos=R*(2*(i+.5)/count-1)
                end=min(1.,(R-abs(pos))/dep)
                num=max(2,ceil(end*8))
                def pt(u):
                    x=pos if axis==0 else side*(w-dep*u)
                    y=pos if axis==1 else side*(d-dep*u)
                    return at(x,y,u,-.287)
                q.tube([pt(j/num*end) for j in range(num+1)],.089,WOOD if i%3 else TIMBER,7)
                q.rod(pt(0),pt(.084*end),.098,CIN,9)
            put(q,.798,1)
