from gallery import reserved as gallery_reserved
from measures import *
"""林地、坛外城市剪影、远山。仅按场地尺度和景观类型布置。"""
from siteplan import *
R=random.Random(17195)
def crown(q,p,r,m,lobes,levels,amount,exposure):
    # 由树冠内层至梢端产生明度差，枝叶均为实体几何。
    x,y,z=p;rx,ry,rz=r
    base=len(q.v)//10
    offset=R.uniform(0,tau)
    for i in range(levels+1):
        v=pi*i/levels
        for k in range(lobes):
            a=(k+.34*(i%2))*tau/lobes+offset
            r1=1+amount*.72*R.uniform(-.87,1)
            r2=sin(v)*r1
            zz=-cos(v)*r1
            if i in [0,levels]:zz=-cos(v)
            px,py=cos(a)*r2,sin(a)*r2
            n=norm(V(px/rx,py/ry,zz/rz))
            pos=V(x+px*rx,y+py*ry,z+zz*rz)
            c=(.826+zz*.325+R.uniform(-.22,.2))*exposure
            q.v.extend((*pos,*n,px*.62+.36,zz*.5+.53,m,max(.253,c)))
        if i:
            off=base+lobes*(i-1)
            for k in range(lobes):
                j=off+k;b=off+(k+1)%lobes
                if i>1:q.f.extend((j,b,b+lobes))
                if i<levels:q.f.extend((j,b+lobes,j+lobes))
def foliage(q,p,size,az,spread,sh,level,light=1.):
    # 密枝分三档，沿枝条切向弯曲。多道边缘交叉而非面向相机。
    u=pol(1,az);side=pol(1,az+pi/2)
    t=norm(u*R.uniform(.42,1.32)+Z*sh)
    B=norm(cross(t,side))
    for i in range(level):
        theta=i*pi/level+R.uniform(-.37,.37)
        w0=(side*cos(theta)+B*sin(theta))*size*R.uniform(.71,1.21)*spread
        d=t*size*R.uniform(.84,1.27)
        start=p-d*.91+Z*size*.02
        tip=p+d*1.13+u*size*.237
        n=norm(u*.51+Z*(.48+sh*.41)+w0*.18)
        q.face([start-w0,start+w0,tip+w0,tip-w0],TWIG[R.randrange(6)],n=[norm(n-.324*t-w0*.3),norm(n-.396*t+w0*.3),norm(n+.413*t+w0*.194),norm(n+.431*t-.208*w0)],light=R.uniform(.748,1.287)*light)
def oldtree(spec,level):
    q=Mesh('古柏' if spec<5 else '松')
    # 地下根系留出高差
    h=R.uniform(9.5,15.2)
    tall=spec in (0,1,6,9)
    wide=R.uniform(2.74,4.14) if not tall else R.uniform(1.581,2.62)
    off=R.uniform(-.73,.73);mx=R.uniform(-.42,.42)
    if level:
        q.tube([(0,0,-1),(0,0,.52),(.18,0,h*.28),(off,.2,h*.52),(.67*off,mx,h*.87)], [.61,.459,.35,.276,.118],BARK,8)
        for i,a in seq(7):
            q.tube([(.13,.018,1.13),pol(.417,a,.25),pol(.86,a,-.02)],[.143,.155,.064],BARK,5)
    else:q.rod((0,0,-.856),(off,0,h*.8),.411,BARK,5,.206)
    if level:
        # 树干上的捻棱、断枝与次生根
        for side in range(7):
            phi=.8967*side
            points=[]
            for j in range(13):
                v=j/12.
                vec=V(.23*v,.107*v,.22+.374*h*v)
                points.append(vec+pol(.421-.118*v+.053*R.random(),phi+v*1.268))
            q.tube(points,[.072-.046*j/12 for j in range(13)],BARK,5,light=R.uniform(.76,1.41))
        for side in range(3):
            ang=side*1.7863;a1=pol(.278,ang,h*(.29+.048*side));a2=a1+pol(R.uniform(.35,.72),ang,.432)
            q.rod(a1,a2,.095,BARK,7,.042)
    tone=R.choice([0,1,2,3,4,6,7])
    if spec==8:tone=R.choice([5,4,6])
    n=15 if level else 7
    for k in range(n):
        u=k/(n-1)
        a=k*2.3999+R.uniform(-.21,.21)
        r=wide*((1.-u)**.65 if tall else (.853+.2*sin(u*pi))*(1-u**4))*(R.uniform(.655,.964))
        z=h*lin(.44 if tall else .54,.918,u)
        p=V(off,0,z)+pol(r,a);w=wide*R.uniform(.43,.74)
        if level:
            b=V(off*.64,.15,z-R.uniform(1.42,2.86));c=.52*b+.48*p-Z*.47
            lateral=pol(1,a+pi*.5)
            q.tube([b,.5*(b+c)+lateral*.142,c,.44*c+.56*p-Z*.065,p],[.134,.122,.101,.082,.046],BARK,6)
            crown(q,p,(w*.66,w*.6,w*.794 if tall else w*.514),PINE[tone],7,5,.48,.621+u*.425)
            for j in range(6):
                ang=a+j*tau/6+.8
                p0=p+pol(w*R.uniform(.512,.935),ang,w*R.uniform(-.169,.664))
                dim=w*R.uniform(.408,.719)
                base=c*.56+p*.44
                elbow=p0*.52+base*.48-Z*dim*.168
                q.tube([base,elbow,p0],[.057,.036,.014],BARK,4)
                crown(q,p0,(dim*.764,dim*.667,dim*(.994 if tall else .523)),PINE[R.choice([tone,tone,1,3,6,7])],6,4,.41,.665+.398*u)
                for j1 in range(15):
                    a1=ang+j1*tau*.3819;dx=pol(dim*R.uniform(.38,.939),a1,dim*R.uniform(-.312,1.06 if tall else .685))
                    ex=p0+dx
                    foliage(q,ex,R.uniform(.351,.761)*dim,a1,R.uniform(.789,1.02),R.uniform(.16,1.23) if tall else R.uniform(-.112,.688),2 if j1<7 else 1,.905+.233*u)
        else:
            crown(q,p,(w*.99,w*.952,w*(1.239 if tall else .902)),PINE[tone],6,4,.41,.71+u*.359)
            for j in range(6):
                az=a+tau*j/6
                offshoot=p+pol(w*.843,az,w*R.uniform(-.157,.603))
                foliage(q,offshoot,w*.94,az,.95,1.167 if tall else .671,1,.844+.26*u)
            foliage(q,p+Z*w*.811,w,a,1.32,1.34,2,.96+.24*u)
    return q
def inside(x,y):
    if -119<y<73 and abs(x)<82.3:return True
    if 69<=y<=119 and abs(x)<46:return True
    if abs(x)<17.9 and -479<y<=-115:return True
    if abs(x)<8.5 and SOUTH-9<y<NORTH+8:return True
    if abs(x)<90.1 and abs(y-ROUND)<90:return True
    if hypot(x,y-VAULT)<35.14:return True
    if abs(x)<168 and abs(y-ROUND)<6.5:return True
    if XW-1<x<XE+1 and (abs(y-BRIDGE_S)<3.4 or abs(y-SOUTH)<4 or abs(y-NORTH)<4):return True
    if min(abs(x-XW),abs(x-XE))<3 and SOUTH<y<NORTH:return True
    if min(abs(x+1056),abs(x-647))<5.5:return True
    if min(abs(y-(NORTH+242)),abs(y-(NORTH+242-1657)))<4.8:return True
    if -1056<x<647 and (abs(y-(BRIDGE_S-46))<4. and abs(x)>110 or abs(y-ROUND)<3.8 and abs(x)>165 or abs(y+.7)<4. and abs(x)>82. or abs(x+456)<4.):return True
    if gallery_reserved(x,y) or abs(x)<33 and abs(y+274.63)<4:return True
    for sx,sy in [(-226,-393),(119,-605),(173,-741)]:
        if abs(x-sx)<(42 if sx<0 else 29) and abs(y-sy)<(58 if sx<0 else 35):return True
    return False
def terrainZ(x,y):
    return -.051 if abs(x)<167 and SOUTH<y<-485 else -2.76
def trees():
    near=[oldtree(i,1) for i in range(12)]
    far=[oldtree(i,0) for i in range(23)]
    # 植栽时序。近景古柏分棵种植，远处复用树丛以控制内存。
    def plant(x,y,hi=0,size=1):
        if 72.<y<79.7 and abs(x)<84:y=80.3+(y-72)*.27
        if 117.<y<124.4 and abs(x)<47:y=125.5+(y-117)*.24
        if abs(x)<86.9 and -118<y<73 and abs(x)>80:x=copysign(86.9+(abs(x)-78)*.232,x)
        if y<-118 and y>-124.4 and abs(x)<82:y=-124.5+(y+118)*.59
        if inside(x,y):return
        p=terrainZ(x,y)
        r=R.uniform(.764,1.211)*size;th=R.random()*tau
        tf=T(x,y,p)@Rz(th)@S(r*R.uniform(.82,1.32),r,r*R.uniform(.866,1.148))
        obj(R.choice(near if hi else far),tf,light=R.uniform(.722,1.154))
    with place(group='坛域 · 古柏与松林'):
        for y in range(-1022,341,10):
            for x in range(-400,407,10):
                if R.random()<.156+.31*sin(y*.044)*cos(x*.054):continue
                xx=x+R.uniform(-4.8,4.8);yy=y+R.uniform(-4.8,4.8)
                high=((xx/116.)**2+(yy/152.)**2<1.32 or (xx/106)**2+((yy-VAULT)/134)**2<1.22 or (xx/166)**2+((yy-ROUND)/146)**2<1.01)
                if abs(xx)<36 and -482<yy<-115:continue
                high=high or (80<xx<220 and -30<yy<22) or abs(xx)<40 and abs(yy+275.)<40
                plant(xx,yy,high,rng.uniform(.956,1.269))
        for s in [-1,1]:
            for i in range(41):
                y=-123.42-i*8.62
                for j in range(2):plant(s*(19.634+j*8.41+R.uniform(-.7,.76)),y+R.uniform(-1,1),1 if j==0 or i<6 or i>31 else 0,1.1)
            for x in [88,97]:
                for i in range(22):plant(x*s,-106+i*8+R.random()*3,1,1.14)
            for i in range(22):plant(54*s+R.uniform(-2,2),y:=(-619+i*8.228),1,1.)
            for i in range(20):plant(s*89,ROUND-76+8*i,1,1.03)
            for i in range(19):
                plant(s*R.uniform(10.6,12.9),ROUND-89.-i*7.02,0,.963)
        for x in range(-90,94,8):
            for y in (80,92,129):
                plant(x+R.uniform(-2,2),y+R.uniform(-1.5,1.5),1,1.057)
        # 外坛形体。树群的疏密依据大面积林地轮廓组织，不对应某一年的逐株调查。
        def legal(x,y):
            if not (-1051<x<641 and NORTH+242-1651<y<NORTH+236):return False
            if y<=NORTH-179:return True
            u=max(-635.-x,x-226.,0.)
            return hypot(u,y-(NORTH-179))<=416.
        for i in range(-1056,646,12):
            for j in range(round(NORTH+242-1657),round(NORTH+242),12):
                if (-395<i<397 and -1020<j<334):continue
                z=i+R.uniform(-5.4,5.4);y=j+R.uniform(-5.4,5.4)
                if R.random()<.19+.171*sin(i*.026)*cos(.018*j):continue
                if legal(z,y):plant(z,y,0,R.uniform(1.23,1.51))
        path=Mesh('林间甬道 · 位置示意')
        for y in [0,ROUND,BRIDGE_S-46]:
            for side,l in [(-1,-1049),(1,643)]:
                p={0:(80 if side<0 else 355),ROUND:168,BRIDGE_S-46:110}[y]
                path.plane((l+side*p)*.5,y,-2.742,abs(l)-p,5.97,ROAD,(213,2))
        path.plane(-456,-391,-2.743,6.,1550,ROAD,(2,295))
        obj(path)
def hills():
    with place(group='远景 · 西山与林线'):
        for idx,d in enumerate([3261,4092,5137]):
            q=Mesh('山影')
            def height(a):
                return (.39+.221*cos(a-2.32))*(d*(.036+.014*sin(11*a+idx*1.31)+.0095*cos(a*23)+.0056*cos(37*a+idx)+.0035*sin(a*116)+.00176*cos(a*352))*(1+idx*.344))+2
            for j,a,b in span(1152):
                q.face([pol(d,b,-5),pol(d,a,-5),pol(d,a,height(a)),pol(d,b,height(b))],FAR,light=.71 if idx==0 else .626)
            obj(q,T(0,-166,0))
        # 远处低矮的灰瓦院舍
        q=Mesh('灰瓦房屋')
        q.box((0,0,1.86),(11.57,6.32,4.27),ST3)
        for s in [-1,1]:
            q.add(Mesh().box((0,0,0),(12.7,4.121,.227),GREY),T(0,s*1.794,4.63)@Rx(-s*.47))
        q.rod((-6.27,0,5.6),(6.284,0,5.6),.255,GSL,6)
        # 灰瓦巷景压低对比度，仅表示外部建成区；坛内不置民居。
        blocks=[]
        for j in range(7):
            block=Mesh('远景街巷 · 灰瓦')
            block.box((0,0,-.131),(117,95,.326),BASE,uv=(8,8))
            for y1 in range(-40,42,15):
                for x1 in range(-49,56,22):
                    if R.random()<.167:continue
                    block.add(q,T(x1+R.uniform(-1.3,1.3),y1+R.random(),0)@S(R.uniform(1.1,1.62),R.uniform(1.,1.5),R.uniform(.83,1.85)),light=R.uniform(.54,1.17))
                if R.random()>.372:
                    x1=R.uniform(-40,42)
                    block.rod((x1,y1+6,0),(x1,y1+6,7),.29,BARK,5)
                    crown(block,V(x1,y1+6,7.764),(4.,4.,4.),PINE[R.choice((1,3,4,6))],6,3,.42,.96)
            blocks.append(block)
        ny=NORTH+242
        for x in range(-3117,2610,126):
            for y in range(-2223,1736,103):
                if -1143<x<716 and -1224<y<558:
                    if y<=ny-421:continue
                    dx=max(-635-x,x-226,0.)
                    if hypot(dx,y-(ny-421))<506:continue
                # 中轴以西的先农坛在示意图中另行交代。
                if -2380<x<-1245 and -872<y<292:continue
                obj(R.choice(blocks),T(x,y,-2.767),light=R.uniform(.722,1.21))
def lantern(scale=1):
    q=Mesh('金炉罩')
    q.cyl((0,0,0),.748,.082,ST2,10)
    for i,a in seq(6,.5):
        q.cyl(pol(.563,a),.046,2.114,RED,9)
        p=pol(.56,a,.67);q.rod(p,pol(.56,a+tau/6,.67),.056,RED,8)
        q.add(Mesh().screen(0,-.006,.754,.519,1.252,GRID),arcpos(.484,a+tau/12))
    q.cyl((0,0,.676),.621,.074,RED,6)
    q.cyl((0,0,2.048),.669,.116,RED,6)
    q.lathe((0,0,2.144),[(0,0),(.84,0),(.84,.054),(.44,.241),(.071,.564),(0,.605)],CIN,6)
    for i,a in seq(6):
        q.rod(pol(.834,a,2.182),pol(.107,a,2.676),.041,RED,7)
    q.ball((0,0,2.759),.082,BRASS,12,7)
    return q
def incense():
    q=Mesh('铜炉')
    q.cyl((0,0,.02),.68,.117,ST3,12)
    for i,a in seq(3):
        q.rod(pol(.395,a,.115),pol(.324,a,.474),.068,BRONZE,9,.088)
    q.lathe((0,0,0),[(0,.312),(.371,.349),(.539,.494),(.576,.776),(.531,.819),(.604,.911),(.621,.987),(.431,1.013),(.261,1.226),(0,1.248)],BRONZE,27)
    for i in (-1,1):q.tube([(i*.51,0,.834),(i*.72,0,.889),(i*.77,0,1.28),(i*.617,0,1.263),(i*.621,0,1.124)],.051,BRONZE,8)
    q.ball((0,0,1.318),.116,BRASS)
    return q
def furnishings():
    with place(group='祈谷坛 · 炉与灯罩',life=[(39.97,66),(108.76,125)]):
        a=lantern();b=incense()
        for s in [-1,1]:
            for x in (12.714,18.546,26.614):
                obj(a,T(s*x,-sqrt(48.81**2-x**2),.014)@S(1.123))
            for x in (7.129,15.636):
                obj(b,T(s*x,-sqrt(48.31**2-x**2),.04))
def world():
    trees();hills();furnishings()
