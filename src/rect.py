"""庑殿顶的四坡按举折曲线生成。大祀殿为文献约束下的体量推演。"""
from tiantan import *
from hipframe import framing
from rigging import firstropes
from stone import *
DSZ=3.38
P0=V(2.1,-11.5,DSZ)
def hip_point(r,dep,h,u,t,rise,flip=0):
    w=r-u*dep
    x=(2*t-1.)*w;y=-dep*(1.-u)
    z=h*(.47*u+.53*u**1.71)+rise*abs(2*t-1.)**5*(1-u)**1.3
    return V(x,y,z)
def beast(q,p,a,s,ma):
    b=Mesh()
    b.box((0,0,0),(.52,.33,.13),ma)
    b.rod((-.19,0,.141),(.185,0,.24),.123,ma,8,.095)
    b.rod((.09,0,.18),(.21,0,.45),.115,ma,8,.083)
    b.ball((.217,0,.427),(.174,.09,.108),ma,8,5)
    b.rod((-.127,0,.18),(-.286,0,.371),.057,ma,7,.019)
    q.add(b,T(p)@Rz(a)@S(s))
def hipstrip(r,dep,h,rise,t0,t1,ma,detail=0,under=False):
    q=Mesh('琉璃瓦坡' if not under else '望板')
    n=3 if not detail else 8
    u=6 if not detail else 12
    def P(a,t,dz=0):return hip_point(r,dep,h,a,t,rise)+Z*dz
    if not under:
        for i in range(n):
            a=lin(t0,t1,i/n);b=lin(t0,t1,(i+1)/n)
            for j in range(u):
                e=j/u;f=(j+1)/u
                q.face([P(e,a),P(e,b),P(f,b),P(f,a)],ma,[(i/n,4*e),((i+1)/n,4*e),((i+1)/n,4*f),(i/n,4*f)],light=.909+.022*cos(88*a))
            p=P(0,a);p1=P(0,b)
            for dh,w,m in [(-.24,.215,DEEP),(-.14,.092,GOLD if detail else RED),(-.08,.117,RIB[ma])]:
                q.beam(p+Z*dh,p1+Z*dh,w*.91,w,m)
        cols=max(2,int(round((2*r*(t1-t0))/(.238 if detail else .329))))
        for i in range(cols):
            k=lin(t0,t1,(i+.5)/cols)
            # 垂直瓦垄延伸至斜脊
            px=(2*k-1)*r
            end=min(1,(r-abs(px))/max(dep,.001))
            def rib(u):
                return P(u,.5+.5*px/max(.001,r-dep*u),.012)
            C=max(3,int(end*12)) if detail else 5
            points=[rib(end*j/C) for j in range(C+1)]
            if detail:
                q.tube(points,.077,RIB[ma],6)
                q.rod(points[0]-Y*.112-Z*.044,points[0]+Y*.16-Z*.044,.091,RIB[ma],9)
                q.rod(points[0]-Y*.121-Z*.044,points[0]-Y*.09-Z*.044,.053,ma,9)
            else:
                q.tube(points,.072,RIB[ma],4)
        if detail:
            for a in np.linspace(0,1,round(max(2,dep/.53))):
                pts=[P(a,t,.008) for t in np.linspace(t0,t1,4)]
                if np.linalg.norm(pts[-1]-pts[0])>.01:q.tube(pts,.013,RIB[ma],4)
    else:
        for i in range(n):
            a=lin(t0,t1,i/n);b=lin(t0,t1,(i+1)/n)
            for j in range(u):
                e=j/u;f=(j+1)/u
                q.face([P(e,a,-.171),P(e,b,-.171),P(f,b,-.171),P(f,a,-.171)],UMBER)
        for j in range(9):
            k=lin(t0,t1,(j+.5)/9)
            points=[P(i/6,k,-.244) for i in range(7)]
            q.tube(points,.085,RED if detail else UMBER,7)
            q.rod(points[0]-Y*.08,points[0],.063,TEAL,8)
    return q
def hipcrown(r,dep,h,rise,ma,detail=1,ridge=True,offset=0):
    q=Mesh('正脊与垂脊');m=RIB[ma];u=1 if detail else .61
    for sy in (-1,1):
        for sx in (-1,1):
            def P(t):
                p=hip_point(r,dep,h,t,1,rise)
                return V(p[0]*sx,(p[1]-offset)*sy,p[2])
            pts=[P(t)+Z*.118 for t in np.linspace(0,1,16)]
            q.tube(pts,.231*u,ma,8)
            q.tube([p+Z*.177*u for p in pts],.103*u,m,8)
            if detail:
                for j in range(9):
                    t=.037+j*.033
                    beast(q,P(t)+Z*.446,atan2(-sy,sx),.72+.046*j,m)
            else:beast(q,P(.1)+Z*.3,atan2(-sy,sx),.75,m)
            q.ball(P(0)+Z*.193,(.193,.173,.32),m,8,6)
    if ridge and r-dep>.1:
        L=r-dep
        q.box((0,0,h+.26*u),(2*L+.17,.56*u,.62*u),ma,.036)
        q.box((0,0,h+.588*u),(2*L+.21,.7*u,.163*u),m,.041)
        q.rod((-L,0,h+.761*u),(L,0,h+.761*u),.156*u,m,12)
        for sx in (-1,1):
            pts=[V(L*sx,0,h)+V(x*sx,0,z)*u for x,z in [(-.62,.47),(-.07,.448),(.242,.64),(.314,1.27),(.147,1.585),(-.27,1.847),(-.67,1.901)]]
            q.tube(pts,[.282*u,.566*u,.485*u,.39*u,.235*u,.171*u,.029*u],ma,10)
            if detail:
                q.rod(pts[2],pts[2]+Z*1.92,.061,GOLD,8)
                for j in range(3):
                    q.ball((sx*(L+.275),0,h+.9+j*.227),(.215,.536-j*.094,.123),m,10,6)
            q.ball(pts[1]-V(0,.432*u,0),.128*u,GOLD,10,5)
    return q
def roof_pieces(w,d,dep,h,rise,ma,n,detail=0,under=False):
    for i in range(4):
        r=w if i%2==0 else d
        shift=d if i%2==0 else w
        num=n if i%2==0 else max(1,round(n*d/w))
        for j in range(num):
            tf=Rz(i*pi*.5)@T(0,-shift+dep,0)
            q=hipstrip(r,dep,h,rise,j/num,(j+1)/num,ma,detail,under)
            yield i,j,num,tf,q
@lru_cache(None)
def hip(w,d,h,ma,detail=0):
    q=Mesh('单檐庑殿')
    for i,j,num,tf,b in roof_pieces(w,d,d,h,min(.745,h*.176),ma,1,detail):
        q.add(b,tf)
    q.add(hipcrown(w,d,h,min(.745,h*.176),ma,detail))
    q.box((0,0,-.175),(w*1.96,d*1.96,.207),DEEP)
    for s in [-1,1]:
        q.box((0,s*(d-.362),-.448),(w*1.934,.291,.215),INDIGO)
        q.box((0,s*(d-.362),-.443),(w*1.945,.328,.072),GOLD)
    return q
def first(t,close,h=.8,d=.49,u=.61,shift=(0,0,0)):
    return dict(life=(t,close),motion=Track([(t,T(V(shift)+Z*h)),(t+d,I),(close-u,I),(close,T(Z*h*.77))]))
def dasi():
    with place(T(0,0,DSZ),group='天地坛 · 十一间大祀殿',life=(-1,28.5)):
        for j in range(6):
            for i in range(12):
                x=(i-5.5)*4.2;y=(j-2.5)*4.6
                p=V(x,y,0);edge=j in [0,5] or i in [0,11]
                h=6.74 if edge else 12.15;r=.454 if edge else .49
                f=.48*abs(i-5.39)/5.61+.52*(5-j)/5
                t=3.475+2.91*f+.1*sin(i*32+j);off=27.74+.43*f
                front=(i==6 and j==0)
                obj(postbase(r),T(p),life=(-1,off+.11))
                if front:
                    tr=Track([(-.3,T(.081,-.018,1.28)),(1.28,T(-.05,.03,.825)),(2.41,T(.02,0,.417)),(3.18,I),(off-.374,I),(off,T(0,0,.81))])
                    obj(column(r,h,raw=True,hero=True),T(p),life=(-1,off),motion=tr,name='第一柱 · 落座')
                    ropes=firstropes(r)
                    obj(ropes,T(p),life=(-1,4.),motion=tr)
                else:obj(column(r,h,raw=True),T(p),**first(t,off,1.567,.641,.32))
                if edge:
                    obj(column(r+.004,h),T(p),**first(8.26+.763*f,27.22+.181*f,.38,.33,.21))
                if i<11:
                    h1=6.74 if j in (0,5) or i in [0,10] else 12.15
                    b=Mesh('大木 · 顺枋')
                    b.beam((x,y,h1-.447),(x+4.2,y,h1-.447),.533,.696,WOOD,.017)
                    b.beam((x,y,h1-.088),(x+4.2,y,h1-.088),.613,.131,DEEP,.008)
                    b.screen(x+2.1,y-.269,h1-.686,3.712,.484,HUAC,(2,1))
                    obj(b,**first(6.131+1.357*f,27.249+.366*f,.915,.69,.361))
                    if j in [0,5]:
                        for dx in [0,1.4,2.8]:
                            obj(bracket(),T(x+dx,y,h1)@Rz(pi if j==5 else 0)@S(.855),**first(8.107+f*.72,26.927+f*.141,.34,.29,.22))
                        obj(panel(3.6,4.21,i in (4,5,6),i==5),T(x+2.1,y+(1.92 if j==0 else -1.92),0)@Rz(pi if j==5 else 0)@S(1.164,1,1.407),**first(8.714+f,27.171+.162*f,.64,.351,.238))
                if j<5:
                    h2=6.74 if i in [0,11] or j in [0,4] else 12.15
                    b=Mesh('大木 · 进深')
                    b.beam((x,y,h2-.441),(x,y+4.6,h2-.441),.481,.636,WOOD,.019)
                    if i in [0,11]:
                        b.box((x+.58*(-1 if i>0 else 1),y+2.3,3.071),(.67,4.66,6.142),WALL)
                        b.box((x+.58*(-1 if i>0 else 1),y+2.3,.38),(.782,4.663,.76),BASE)
                    obj(b,**first(6.78+1.42*f,27.45+.137*f,.822,.561,.3))
        # 中间升高的殿身
        for s in [-1,1]:
            b=Mesh('重檐间壁')
            b.box((0,s*10.668,11.403),(43.28,.47,2.042),RED)
            b.box((s*21.647,0,11.403),(.43,21.01,2.042),WALL)
            for t in [10.744,11.287,12.185]:
                b.box((0,s*10.87,t),(43.417,.356,.265),TEAL)
                b.box((s*21.731,0,t),(.39,21.55,.265),TEAL)
            b.add(Mesh().screen(0,-11.059,10.857,43.31,1.25,HUAC,(24,1)),Rz(pi if s==1 else 0))
            obj(b,**first(9.72,26.51,.658,.571,.347))
            for i in range(23):obj(bracket(),T((i-11)*1.924,s*10.674,12.273)@Rz(pi if s==1 else 0)@S(1.045),**first(10.284+.239*cos(i),26.35,.541,.392,.29))
        for j,(w,d,dep,z,h,upturn) in enumerate([(26.88,15.24,4.777,8.163,2.708,1.05),(24.739,13.01,13.01,13.872,8.127,1.014)]):
            with place(T(0,0,z),group='大祀殿 · '+['下重檐','黄瓦庑殿顶'][j]):
                framing(w,d,dep,h,upturn,j,first)
                for board in (True,False):
                    for a,i,n,tf,b in roof_pieces(w,d,dep,h,upturn,YEL,15,1,board):
                        # 两长坡从西向东并进，东侧三角坡最后封口。
                        q=[i/n,.72+.28*i/n,1.-(i+1)/n,.185*i/n][a]
                        off=26.149-.926*j+.477*q+.348*board
                        t=9.84+1.614*j+1.553*q-.516*board
                        if a==2:t-=.059
                        obj(b,tf,**first(t,off,.704,.6,.356))
                cap=hipcrown(w,dep,h,upturn,YEL,1,j==1,d-dep)
                obj(cap,**first(11.655+j*1.702,25.987-j*.800,.651,.55,.167))
