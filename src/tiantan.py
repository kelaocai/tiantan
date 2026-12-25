"""祈谷坛主殿。各段时钟独立，明、清各期保留同一坐标原点。"""
from geom import *
from palette import *
from rigging import hoistrope
from waist import panelwaist,faces,nails,crest
from joinery import SEATS
H=5.72
CZ=5.20
OUTER=12.1
GOLDEN=8.22
CORE=3.56
def phased(t1,t2,d=.65,h=.8,x=0,y=0,b1=66,b2=125):
    return multi([t1,t2],d,h,x,y,[b1,b2])
def qpart(n): return '祈年殿 · '+n
@lru_cache(None)
def postbase(r):
    q=Mesh('柱础')
    q.box((0,0,.058),(r*2.68,r*2.68,.116),ST2,.022)
    q.lathe((0,0,0),[(0,.101),(r*1.26,.101),(r*1.28,.16),(r*1.26,.21),(r*1.13,.225),(r*1.06,.272),(r*1.07,.32),(0,.32)],ST,48)
    q.torus((0,0,.215),r*1.14,.0173,ST3,40,6)
    return q
@lru_cache(None)
def column(r,h,main=False,raw=False,hero=False):
    q=Mesh('龙井柱' if main else '楠木柱')
    m=WOOD if raw else RED
    # 侧面与端面单独展开，木纹沿柱轴。
    if hero:
        q.lathe((0,0,0),[(r-.0113,.315),(r-.003,.324),(r,.338),(r,h)],RAW,92,a=-pi,b=pi,uv=(1.31,2.47))
        knots=random.Random(330)
        for i in range(77):
            angle=knots.random()*tau
            rr=.454+knots.uniform(-.0006,.0012)
            z=.322+knots.uniform(.002,.011)
            q.tube([pol(rr-.006,angle,z),pol(rr,angle+.0007,z+.017),pol(rr+.00037,angle+.001,z+knots.uniform(.028,.145))],[.0004,knots.uniform(.00056,.00167),.00019],TIMBER if i%3 else PALE,4)
    else:q.lathe((0,0,0),[(r,.315),(r,h)],m,48,uv=(2,h/4))
    q.lathe((0,0,0),[(0,.315),(r,.315)],DARK,40)
    q.lathe((0,0,0),[(r,h),(0,h)],WOOD,40)
    q.box((0,0,h+.085),(.68*r,.65*r,.18),WOOD,.007)
    if not raw:
        for v,th,c in [(.32,.055,BRONZE),(.377,.02,GOLD),(h-.5,.072,GOLD),(h-.4,.27,TEAL),(h-.12,.05,GOLD)]:
            q.ring((0,0,v),.97*r,r+.017,th,c,48)
        if main:
            q.lathe((0,0,0),[(r+.002,.344),(r+.002,1.626)],SEA,112,uv=(1,1))
            q.lathe((0,0,0),[(r+.002,1.624),(r+.002,h-.367)],HUAG,112,uv=(1,5.14))
            q.lathe((0,0,0),[(r+.006,h-.682),(r+.006,h-.237)],HUAC,80,uv=(6,1))
    return q
def stepslot(q,x,y,z,w,h,bottom,top,matr):
    # 上宽下窄的斗口
    for i in range(4):
        def p(j,r,zz):
            return (x+(-.5 if j%4 in (0,3) else .5)*w*r,y+(-.5 if j%4<2 else .5)*w*r,z+zz)
        q.face([p(i,bottom,0),p(i+1,bottom,0),p(i+1,top,h),p(i,top,h)],matr)
    q.box((x,y,z+h+.021),(w*top*1.025,w*top*1.025,.052),matr,.008)
    q.box((x,y,z+.018),(w*bottom*1.06,w*bottom*1.06,.036),GOLD if matr==TEAL else CIN,.004)
def arm(l,h,w,ma=TEAL,decor=True,cut=0):
    """翘头立面。下沿呈卷杀形。"""
    q=Mesh('翘栱')
    p=[(-.5,1),(-.5,.56),(-.48,.39),(-.41,.37),(-.395,.25),(-.315,.25),(-.286,.1),(-.21,.10),(-.19,0),(.19,0),(.21,.10),(.286,.10),(.315,.25),(.395,.25),(.41,.37),(.48,.39),(.5,.56),(.5,1)]
    if cut:
        # 中心半榫，其余独立的翘按普通形制。
        a0,a1=(.13-.087)/l,(.13+.087)/l
        edge=[(-.19,0),(a0,0),(a0,.49),(a1,.49),(a1,0)]
        if cut<0:
            edge=[(-.19,0),(-.104/l,0),(-.104/l,.51),(.104/l,.51),(.104/l,0)]
        # 横栱在下半部挖槽，翘在上半部开槽。
        if cut<0:p=p[:8]+edge+p[9:]
        else:
            p=p[:9]+[(a0,0),(a1,0)]+p[9:]
    for i,(a,b) in enumerate(zip(p,p[1:]+p[:1])):
        if cut>0 and a[1]==1 and b[1]==1:continue
        q.face([(l*a[0],w*.5,h*a[1]),(l*b[0],w*.5,h*b[1]),(l*b[0],-w*.5,h*b[1]),(l*a[0],-w*.5,h*a[1])],ma if i not in (0,16) else GOLD)
    if cut>0:
        edge=[(-.5,1),(a0,1),(a0,.5),(a1,.5),(a1,1),(.5,1)]
        for a,b in zip(edge,edge[1:]):
            q.face([(l*a[0],-w*.5,h*a[1]),(l*b[0],-w*.5,h*b[1]),(l*b[0],w*.5,h*b[1]),(l*a[0],w*.5,h*a[1])],UMBER if a[1]<1 or b[1]<1 else ma)
    # 对两侧的凹多边形作分段三角化。
    for s in (-1,1):
        for a,b in zip(p,p[1:]):
            if b[0]-a[0]<.0001:continue
            high=.5 if cut>0 and abs(a[0]-a0)<.00001 else 1.
            pts=[a,b,(b[0],high),(a[0],high)][::-s]
            q.face([(u*l,s*w*.5,v*h) for u,v in pts],ARM if decor else ma,[(u+.5,v) for u,v in pts])
        if decor and cut<=0:q.box((0,s*(w*.5+.001),h*.91),(.98*l,.008,h*.055),GOLD)
    return q
@lru_cache(None)
def bracketparts(fine=False):
    parts=[]
    q=Mesh('坐斗 · 斗耳与正面斗口')
    stepslot(q,0,0,.0,.54,.192,.66,1,TEAL)
    q.box((0,0,.223),(.551,.569,.072),INDIGO,.006)
    q.box((0,0,.258),(.552,.57,.009),GOLD)
    # 正面两耳净空0.206，翘宽0.202。横向留槽安正心栱。
    q.box((0,0,.2655),(.539,.56,.009),UMBER)
    for sx in (-1,1):
        for sy in (-1,1):
            cx=sx*.1885;cy=sy*.1855
            q.box((cx,cy,.3225),(.171,.197,.121),INDIGO,.005 if fine else 0)
            if fine:
                q.box((cx,cy,.383),(.164,.19,.0035),WOOD,.0015)
                q.box((sx*.1027,cy,.322),(.002,.183,.109),UMBER)
                q.box((cx,sy*.0867,.323),(.158,.002,.109),UMBER)
                q.box((cx,sy*.284,.362),(.16,.003,.009),GOLD,.001)
                q.box((cx,sy*.284,.289),(.16,.003,.005),GOLD,.001)
                q.box((cx,sy*.284,.326),(.139,.003,.053),TEAL,.001)
                q.rod((cx,sy*.285,.326),(cx,sy*.29,.326),.0189,GOLD,19)
                q.rod((cx,sy*.2901,.326),(cx,sy*.292,.326),.0104,INDIGO,17)
        if fine:
            for v in [-.19,-.063,.063,.19]:
                q.box((v,sx*.281,.217),(.049,.008,.009),GOLD,.001)
            q.add(Mesh().torus((0,0,0),.048,.004,GOLD,26,5),T(.116*sx,-.239,.129)@Rx(pi/2))
    if fine:
        # 斗底木纹及内角墨线。十字口贯通，不用图案代替槽口。
        for sx in (-1,1):
            q.box((sx*.095,0,.2704),(.0018,.558,.001),DARK)
            q.box((0,sx*.079,.2705),(.535,.0017,.001),DARK)
    parts.append(q)
    for layer in range(3):
        z=.27+layer*.338;y=-.426*layer;u=1.04+layer*.157
        a=Mesh('出跳 · 翘昂')
        a.add(arm(1.45+.16*layer,.217,.202,INDIGO,cut=int(layer==0)),T(0,y-.13,z)@Rz(pi/2))
        # 下昂，金色的昂嘴
        if layer>0:
            a.beam((0,y+.58,z+.39),(0,y-.99,z+.023),.148,.142,TEAL,.012)
            a.box((0,y-.99,z+.04),(.151,.104,.138),GOLD,.012)
            a.box((0,y-1.046,z+.04),(.1,.01,.09),CIN)
        if fine:
            # 近镜补咬合木销、出跳端的彩画和贴金线。
            a.box((0,y-.49,z+.235),(.121,.093,.071),PALE,.005)
            a.box((0,y+.254,z+.235),(.122,.092,.071),PALE,.005)
            for side in [-1,1]:
                v=y-.13+side*(1.45+.16*layer)/2
                a.box((0,v+side*.002,z+.167),(.176,.008,.079),INDIGO,.002)
                a.rod((0,v,z+.165),(0,v+.009*side,z+.165),.027,GOLD,16)
                for ss in [-1,1]:
                    a.box((.062*ss,v+side*.009,z+.165),(.032,.005,.009),GOLD,.001)
            if layer>0:
                a.rod((0,y-1.045,z+.04),(0,y-1.057,z+.04),.022,GOLD,14)
        parts.append(a)
        b=Mesh('横栱 · 散斗')
        if layer==0:
            b.add(arm(.916,.217,.166,TEAL,cut=-1),T(0,0,z))
            for side in (-1,1):stepslot(b,.351*side,0,z+.217,.175,.11,.69,1,TEAL)
        for yy,f in [(y-.49,1),(y+.248,.88)]:
            b.add(arm(u*f,.195,.166,TEAL),T(0,yy,z+.072))
            for s in (-1,1):
                xx=s*(u*f*.387)
                stepslot(b,xx,yy,z+.253,.196,.106,.69,1,TEAL if layer%2==0 else INDIGO)
                b.box((xx,yy-.102,z+.322),(.09,.008,.048),GOLD)
                if fine:
                    b.box((xx,yy-.108,z+.322),(.069,.009,.031),INDIGO,.002)
                    b.box((xx,yy-.114,z+.322),(.027,.006,.016),GOLD,.001)
                    for k in [-1,1]:
                        b.box((xx+.062*k,yy,z+.391),(.061,.174,.054),TEAL,.004)
                        b.box((xx+.062*k,yy-.09,z+.385),(.051,.01,.012),GOLD,.002)
        if layer==2:
            b.box((0,y-.52,z+.419),(1.53,.25,.12),CIN,.012)
            b.add(arm(1.4,.17,.18,INDIGO),T(0,y-.88,z+.29))
        parts.append(b)
    return parts
@lru_cache(None)
def bracket():
    q=Mesh('斗栱攒')
    for p in bracketparts():q.add(p)
    return q
from carvingmesh import tablet
from interior import lattice,pavement,dais
from dome import frame_above,interior
@lru_cache(None)
def panel(width,h=4.19,door=True,opening=False):
    return lattice(width,h,door,opening,width<5.)
# 最外瓦当半径、收口半径、上下口相对殿坪高、弧线、分檐宽度。
ROOFS=[(16.36,10.48,7.81,10.07,1.56,48,9),(13.63,7.51,13.59,15.99,1.58,48,8),(10.38,1.42,19.97,27.18,2.2,48,7)]
def roof_pt(data,u,angle=0,dz=0):
    ro,ri,h0,h1,p,n,rib=data
    r=lin(ro,ri,u);z=lin(h0,h1,.39*u+.61*max(0,u)**p)
    return pol(r,angle,z+dz)
def lathedroof(data,u0,u1,dz,m,thick=.13,k=0,N=None,uv=None):
    ro,ri,h0,h1,p,n,rib=data
    q=Mesh('瓦垄底板')
    steps=max(1,ceil(16*(u1-u0)))
    pr=[roof_pt(data,lin(u0,u1,i/steps),0,dz) for i in range(steps+1)]
    a=k*tau/n;b=(k+1)*tau/n
    A=uv or (rib,(u1-u0)*6);fac=N or rib*2
    q.lathe((0,0,0),[(r,z) for r,_,z in pr],m,fac,a,b,uv=A,smoothp=True)
    if thick>0:
        q.lathe((0,0,0),[(r,z-thick) for r,_,z in pr[::-1]],m,fac,a,b,uv=A,smoothp=True,light=.67)
        for i in [0,-1]:
            r,_,z=pr[i]
            q.lathe((0,0,0),[(r,z-thick),(r,z)][::1 if i==0 else -1],m,fac,a,b)
        for az in (a,b):
            for u,v in zip(pr,pr[1:]):
                p0=pol(u[0],az,u[2]);p1=pol(v[0],az,v[2])
                q.face([p0,p1,p1-thick*Z,p0-thick*Z],m,light=.81)
    return q
def halfpipe(q,line,radius,m,L=7,axis=0,light=1):
    # 筒瓦向上凸起，横向截面半圆，纵剖面贴合举架。
    axisv=pol(1,axis+pi/2);n=len(line)
    for i,(p,r) in enumerate(zip(line,radius)):
        dir=norm(line[min(n-1,i+1)]-line[max(0,i-1)])
        if dir@pol(1,axis)>0:dir=-dir
        top=norm(cross(axisv,dir))
        a=len(q.v)//10
        for j in range(L+1):
            ang=j*pi/L;nn=axisv*cos(ang)+top*sin(ang)
            q.v.extend((*(p+nn*r),*nn,j/L,i/(n-1)*2,m,light))
            if i and j:
                f=a+j-L-2
                q.f.extend((f,f+L+1,f+1,f+1,f+L+1,f+L+2))
@lru_cache(None)
def tiles(data,m,u0=0.,u1=1.,detail=True,cap=False):
    ro,ri,h0,h1,p,n,rib=data;ang=tau/n
    q=lathedroof(data,u0,u1,0,m,.096) if not cap else Mesh()
    q.name='筒瓦与板瓦'
    total=max(8,round(hypot(ro-ri,h1-h0)/.43))
    cnt=max(1,round(total*(u1-u0)))
    for j in range(0 if cap else cnt):
        u=lin(u0,u1,j/cnt)
        v=u+(.045 if j==0 else .029)/max(3.,ro-ri)
        r,_,z=roof_pt(data,u);r1,_,z1=roof_pt(data,v)
        q.lathe((0,0,0),[(r+.001,z-.012),(r+.001,z+.016),(r1,z1+.001)],RIB[m],rib*2,0,ang,light=.78)
    for i in range(rib):
        a=ang*(i+.5)/rib
        r=min(.086,.296*ro*ang/rib)
        line=[];radius=[]
        for j in range(cnt):
            for dt,f in ((0,1.05),(.095,1),(.985,.936)) if detail else [(0,1)]:
                u=lin(u0,u1,(j+dt)/cnt)
                pc=roof_pt(data,u,a,.008)
                line.append(pc);radius.append(r*(1-(1-ri/ro)*u)**.94*f)
        line.append(roof_pt(data,u1,a,.008));radius.append(r*(1-(1-ri/ro)*u1)**.94)
        if cap:
            halfpipe(q,[p-.003*Z for p in line],[r*.852 for r in radius],BLUE,12,a,.683)
        halfpipe(q,line,radius,RIB[m],(12 if rib==1 else 7) if detail else 5,a,light=1-.028*cos(17*i))
        if rib==1 and detail:
            for s in (-1,1):
                q.tube([pt+pol(u*s,a+pi/2) for pt,u in zip(line,radius)],[u*.083 for u in radius],m,5)
            # 瓦头双沿。在抬起期间，筒口仍能看见窑烧后的胎厚。
            for e in (0,len(line)-1):
                y=pol(1,a+pi/2)
                dz=norm(cross(y,norm(line[-1]-line[0])))
                q.tube([line[e]+radius[e]*(cos(k*pi/11)*y+sin(k*pi/11)*dz) for k in range(12)],.006,BSH,6)
        nails(q,data,u0,u1,a,m,r,roof_pt)
        if u0<1.e-6:
            pt=roof_pt(data,0,a,-.053)
            q.rod(pt-pol(.15,a),pt+pol(.091,a),r*1.09,RIB[m],14)
            q.rod(pt+pol(.091,a),pt+pol(.11,a),r*.82,m,12)
            q.rod(pt+pol(.11,a),pt+pol(.12,a),r*.355,BSH if detail else m,11)
            if detail and rib>1:faces(q,pt,a,r,m)
            if detail and rib==1:
                for u,v in seq(9):
                    d=pol(1,a+pi/2)*cos(v)+Z*sin(v)
                    q.ball(pt+pol(.115,a)+d*.038,.008,RIB[m],8,4)
                q.add(Mesh().torus((0,0,0),r*.904,.0052,RIB[m],30,7),T(pt+pol(.11,a))@Rz(a+pi/2)@Rx(pi/2))
            if detail:
                for k,v in seq(6):
                    direction=pol(1,a+pi/2)*cos(v)+Z*sin(v)
                    p0=pt+pol(.116,a)+direction*(r*.537)
                    q.rod(p0,p0+pol(.009,a),.012,RIB[m],6)
            if cap:continue
            # 滴水尖
            ac=a+ang/rib*.5;t=pol(1,ac+pi/2);e=roof_pt(data,0,ac,-.079)+pol(.024,ac)
            q.face([e+t*.086,e-t*.086,e-Z*.135],m)
            q.rod(e-t*.086,e-Z*.135,.009,RIB[m],5);q.rod(e+t*.086,e-Z*.135,.009,RIB[m],5)
    return q

@lru_cache(None)
def pantile(data,u0,u1):
    # 相邻板瓦的接缝在筒瓦中线下。沿坡上片搭下片，端头为滴水。
    q=Mesh('板瓦')
    n=data[5];w=tau/n
    m=12
    rows=[(u0-.0024,.003),(u0,.008),(u0+.003,.004),((u0+u1)*.5,0.),(u1,-.012),(min(u1+.015,1.),-.018)]
    def pt(i,j,z=0):
        u,h=rows[i];v=2*j/m-1
        return roof_pt(data,u,w*.5*v,h-.034+.052*v*v+z)
    for i in range(len(rows)-1):
        for j in range(m):
            if i==len(rows)-2 and u1==1:continue
            for dz in [0.,-.025]:
                quad=[pt(i,j,dz),pt(i,j+1,dz),pt(i+1,j+1,dz),pt(i+1,j,dz)]
                q.face(quad,BLUE if dz or i>1 else BLITE,light=.711 if dz else .994)
        for j in [0,m]:
            q.face([pt(i,j),pt(i+1,j),pt(i+1,j,-.025),pt(i,j,-.025)],BSH)
    for i in (0,-2 if u1==1 else -1):
        for j in range(m):
            q.face([pt(i,j),pt(i,j+1),pt(i,j+1,-.025),pt(i,j,-.025)],BSH)
    if u0<1.e-6:
        e=roof_pt(data,0,0,-.055)+X*.024
        for j in range(m):
            q.face([pt(0,j),pt(0,j+1),e-Z*.151],BLUE)
        for s in [-1,1]:q.rod(e+Y*(s*.101)+Z*.038,e-Z*.151,.009,BLITE,6)
        q.rod(e,e+X*.006,.039,BLITE,12)
    return q
@lru_cache(None)
def eaves(data):
    ro,ri,h0,h1,p,n,rib=data;ang=tau/n
    q=Mesh('飞椽 · 檐口')
    for a,z,dz,c in [(.172,-.294,.147,RED),(.179,-.247,.012,GOLD),(.05,-.386,.069,NAVY),(.064,-.342,.025,JADE),(.075,-.14,.047,DEEP)]:
        q.ring((0,0,h0+z),ro-.347,ro-.182+a,dz,c,rib*2,0,ang)
    for i in range(rib):
        a=ang*(i+.5)/rib
        b=pol(ro-.17,a,h0-.38);e=pol(ro-1.83,a,h0-.07)
        q.beam(b,e,.1,.115,CIN)
        tf=arcpos(ro-.146,a,h0-.38)
        cap=Mesh()
        cap.box((0,0,0),(.106,.038,.115),GOLD)
        cap.box((0,-.022,0),(.093,.012,.102),TEAL)
        for t in range(4):
            arm=Mesh()
            arm.box((.022,-.031,0),(.044,.006,.0082),GOLD)
            arm.box((.039,-.031,.019),(.0082,.006,.038),GOLD)
            cap.add(arm,Ry(t*pi*.5))
        q.add(cap,tf)
    for i in range(5):
        a=ang*(i+.5)/5;t=pol(1,a+pi/2)
        b=pol(ro-.47,a,h0-.56);e=pol(ro-2.22,a,h0-.27)
        q.rod(b,e,.088,DEEP,10)
        q.rod(b,b+pol(.04,a),.088,LIME,10)
        q.rod(b+pol(.04,a),b+pol(.047,a),.074,PALE,23)
        q.rod(b+pol(.047,a),b+pol(.051,a),.045,INDIGO,21)
        q.rod(b+pol(.051,a),b+pol(.052,a),.039,TYPEGOLD,21)
        for j,theta in seq(5):q.rod(b+pol(.052,a)+pol(.02,a+pi/2)*cos(theta)+Z*.02*sin(theta),b+pol(.054,a)+pol(.02,a+pi/2)*cos(theta)+Z*.02*sin(theta),.01,PALE,6)
        for s in [-1,1]:q.rod(b+s*.055*t,e+s*.055*t,.012,GOLD,5)
    return q
@lru_cache(None)
def rafters(data,stave=None):
    ro,ri,h0,h1,p,n,rib=data;ang=tau/n
    q=Mesh('椽木')
    for i in (range(rib) if stave is None else [stave]):
        a=ang*(i+.5)/rib
        us=[.167/(ro-ri),.27,.59,.83,1]
        if i%2 and ri/ro<.25:us=us[:-2]
        for u,v in zip(us,us[1:]):
            q.beam(roof_pt(data,u,a,-.29),roof_pt(data,v,a,-.29),.144 if ri/ro>.4 else .106,.154,CIN if u==0 else WOOD)
    return q
@lru_cache(None)
def deck(data,course=None):
    q=Mesh('望板与拼缝')
    ro,ri,h0,h1,p,n,rib=data
    # 望板沿檐口铺排，坡上每一排有自己的端面与亮度。
    rows=ceil(hypot(ro-ri,h1-h0)/.321)
    for i in (range(rows) if course is None else [course]):
        u=i/rows;v=(i+.987)/rows
        q.add(lathedroof(data,u,v,-.159,WOOD if i%5 else TIMBER,.056,uv=(2.3,.539)))
    return q
@lru_cache(None)
def bedding(data):
    q=Mesh('灰背 · 灰面与背层')
    q.add(lathedroof(data,.002,1,-.119,MUD,.041,uv=(2.5,6)))
    q.add(lathedroof(data,.003,1,-.082,ASHBED,.038,uv=(1.64,4)))
    return q
def roof_set(k,data):
    ro,ri,h0,h1,p,n,rib=data
    old=[GREEN,YEL,BLUE][k]
    g=qpart(['下檐','中檐','上檐'][k])
    # 环檩分层安装，椽木与望板分开。
    with place(group=g+' · 环檩'):
        tr=Mesh('上架 · 由戗')
        for j in range(4):
            a=roof_pt(data,j*.25,0,-.731)
            b=roof_pt(data,(j+1)*.25,0,-.731)
            if not j:a=.432*a+.568*b
            tr.beam(a,b,.216,.284,WOOD,.012)
            if j and k==2 and a[0]>4.49:
                tr.cyl((a[0],0,19.32),.116,max(.12,a[2]-19.32),RED,12)
                tr.rod((a[0]+.681,0,19.36),a,.071,UMBER,9)
        for j,a in seq(16):
            obj(tr,Rz(a),**phased(35.18+k*.795,85.995+k*.587+.06*cos(a),.34,.27))
        for i,u in enumerate([.129,.335,.57,.8,1]):
            r,_,z=roof_pt(data,u,0,-.522)
            q=Mesh('环檩')
            q.torus((0,0,z),r,.172,RED if i<1 else WOOD,144,10)
            q.torus((0,0,z-.142),r,.044,TEAL,144,8)
            obj(q,**phased(35.34+k*.77+i*.05,86.07+k*.61+i*.116,.39,.36))
    for i in range(n):
        # 沿圆周分段，先装远侧，再向正面合龙。
        a=-pi/2+i*tau/n;tf=Rz(a)
        f=abs(i+.5-n/2)/(n/2)
        phase=f+.035*sin(i*3.42)
        t1=35.81+k*.985+phase*.77
        t2=86.27+k*.94+phase*1.71
        if k==0 and (i<6 or i>=n-6):
            # 南面十二扇同蓝瓦近镜。光绪复建的一次铺装拆成单椽、单排望板。
            # 别的年代与完成态仍用整扇，拼缝、UV 和几何完全一致。
            j=i if i<6 else i-n
            x0=89.61
            for part,desc,tm,dur,dz in [(rafters(data),'椽',t1,.38,.32),(deck(data),'望板',t1+.163,.31,.26)]:
                obj(part,tf,group=g+' · '+desc,life=[(tm,66),(x0,125)],motion=drop(tm,dur,dz))
            def later(u):return smooth((4.73-u)/7.79)
            for r in range(rib):
                x=j+(r+.5)/rib
                start=87.272+later(x)*.662
                obj(rafters(data,r),tf,name='椽木 %03d'%(i*rib+r+1),group=g+' · 椽',
                    life=(start,x0),motion=drop(start,.317,2.93))
            rows=ceil(hypot(ro-ri,h1-h0)/.321)
            delay=later(j+.5)
            for r in range(rows):
                start=88.038+.269*delay+.335*(rows-1-r)/(rows-1)
                obj(deck(data,r),tf,name='望板 %02d · %02d'%(i+1,r+1),group=g+' · 望板',
                    life=(start,x0),motion=drop(start,.213,.81))
            obj(bedding(data),tf,group=g+' · 灰背',**phased(t1+.22,88.91+delay*.374,.245,.149))
            obj(eaves(data),tf,group=g+' · 飞檐',**phased(t1+.201,88.566+delay*.231,.27,.24))
        else:
            # 旧朝代保持原扇面与构件地址；光绪落成后的椽、望板逐件可选。
            obj(rafters(data),tf,group=g+' · 椽',life=(t1,66),motion=drop(t1,.38,.32))
            obj(deck(data),tf,group=g+' · 望板',life=(t1+.163,66),motion=drop(t1+.163,.31,.26))
            for r in range(rib):
                obj(rafters(data,r),tf,name='椽木 %03d'%(i*rib+r+1),group=g+' · 椽',
                    life=(t2,125),motion=drop(t2,.32,.32))
            rows=ceil(hypot(ro-ri,h1-h0)/.321)
            for r in range(rows):
                obj(deck(data,r),tf,name='望板 %02d · %02d'%(i+1,r+1),group=g+' · 望板',
                    life=(t2+.43,125),motion=drop(t2+.43,.26,.26))
            obj(bedding(data),tf,group=g+' · 灰背',**phased(t1+.22,t2+.856,.245,.149))
            obj(eaves(data),tf,group=g+' · 飞檐' ,**phased(t1+.201,t2+.61,.34,.24))
        sw=51.27+1.32*k+phase*2.14
        if k<2:
            obj(tiles(data,old,0.,1.,False),tf,group='大享殿 · 三色瓦',life=(t1+.257,sw),motion=Track([(t1+.257,T(0,0,.31)),(t1+.53,I),(sw-.21,I),(sw,T(0,0,.16))]))
        tm=sw if k<2 else t1+.257
        # 瓦当排到合瓦。前檐近镜单独分成数排，明代及乾隆年间按整垄处理。
        if k==0 and (i<6 or i>=n-6):
            obj(tiles(data,BLUE),tf,group=g+' · 蓝瓦',life=(tm,66),motion=drop(tm,.32,.19))
            j=i if i<6 else i-n
            # 对近处每一块瓦各给定一个落位时间，相邻两垄略有交错。
            fine=(ro,ri,h0,h1,p,n*rib,1)
            obj(lathedroof(data,0,1,0,BLUE,.096),tf,group=g+' · 瓦胎',
                life=(90.982,125),motion=drop(90.982,.451,.134))
            for l in range(14):
                piece=tiles(fine,BLUE,l/14,(l+1)/14,cap=True)
                plate=pantile(fine,l/14,(l+1)/14)
                for tile in range(rib):
                    idx=j*rib+tile
                    install=90.982+.175*l+idx*.0112+.053*sin(idx*1.26+.42*l)
                    cap=92.155+.185*l+idx*.0103+.069*cos(idx*.648-.573*l)
                    place_tf=tf@Rz(tile*tau/(n*rib))
                    obj(plate,place_tf,name='板瓦 · %03d垄%02d排'%(idx+55,l+1),group=g+' · 光绪板瓦',light=.987+.035*cos(idx*5.68+l*2.7),**df(install,.451,.134,-.018,.064))
                    obj(piece,place_tf,name='筒瓦 · %03d垄%02d排'%(idx+55,l+1),group=g+' · 光绪筒瓦',light=.992+.029*cos(idx*2.187+l*1.475),**df(cap,.49,.187,-.024,.039))
        else:
            install=[90.27,92.46,93.14][k]+phase*[1.64,1.57,1.96][k]
            obj(tiles(data,BLUE),tf,group=g+' · 蓝瓦',life=(tm,66),motion=drop(tm,.32,.27))
            # 共用逐片原型，按垄和排独立实例化；不复制大块扇面覆盖单瓦。
            fine=(ro,ri,h0,h1,p,n*rib,1)
            obj(lathedroof(data,0,1,0,BLUE,.096),tf,group=g+' · 瓦胎',
                life=(install,125),motion=drop(install,.27,.27))
            for row in range(14):
                u0=row/14;u1=(row+1)/14
                plate=pantile(fine,u0,u1)
                barrel=tiles(fine,BLUE,u0,u1,cap=True)
                for tile in range(rib):
                    index=i*rib+tile+1
                    tile_tf=tf@Rz(tile*tau/(n*rib))
                    for mesh,kind in ((plate,'板瓦'),(barrel,'筒瓦')):
                        obj(mesh,tile_tf,name='%s · %02d扇%03d垄%02d排'%(kind,i+1,index,row+1),
                            group=g+' · 光绪'+kind,life=(install,125),
                            motion=drop(install,.27,.27))
def gilded(s=1):
    q=Mesh('鎏金宝顶')
    q.lathe((0,0,0),[(0,0),(.67,0),(.776,.06),(.795,.142),(.759,.194),(.63,.23),(.558,.31),(.586,.41),(.738,.552),(.869,.92),(.959,1.41),(.958,1.66),(.9,1.848),(.767,2.02),(.56,2.139),(.31,2.209),(.1,2.235),(0,2.237)],BRASS,84,smoothp=True)
    for h,r,th in [(.07,.77,.034),(.235,.648,.027),(.492,.701,.024),(2.206,.25,.026)]:q.torus((0,0,h),r,th,GOLD,70,7)
    for i,a in seq(48):
        q.tube([pol(r,a,z) for r,z in [(.634,.46),(.777,.63),(.91,1.2),(.959,1.59),(.888,1.863),(.667,2.07),(.39,2.184)]],.008,BRASS,5)
    return q
def lotusseat():
    q=Mesh('宝顶莲座')
    crest(q)
    q.lathe((0,0,0),[(0,-.39),(1.5,-.39),(1.51,-.22),(1.337,-.11),(1.26,.21),(1.205,.53),(.9,.7),(.755,.73),(.762,.87),(.567,.95),(.522,1.16),(.6,1.33),(.744,1.425),(.735,1.469),(0,1.47)],BLUE,84)
    for z,r,c,th in [(-.246,1.503,BLITE,.051),(-.1,1.326,BSH,.062),(.5,1.19,BSH,.094),(.63,1.03,GOLD,.033),(.727,.811,BLITE,.067),(.923,.612,GOLD,.063),(1.4,.727,GOLD,.06)]:
        q.torus((0,0,z),r,th,c,72,8)
    for i,a in seq(30):
        pt=[(1.33,.01),(1.35,.225),(1.232,.431)]
        q.tube([pol(r,a,z) for r,z in pt],[.055,.121,.046],BLITE,8)
        q.ball(pol(.566,a,1.16),(.068,.068,.206),GOLD,8,6)
    return q
def pillars():
    for j,(n,r,w,h,lbl) in enumerate(((4,CORE*sqrt(2),.60,19.2,'龙井柱'),(12,GOLDEN,.398,11.9,'金柱'),(12,OUTER,.40,5.87,'檐柱'))):
        for i,a in seq(n,.5):
            p=pol(r,a);tf=T(p)@Rz(a+pi/2)
            # 东南柱率先落位。
            rate=(i+1)/n
            t= [70.06,75.72,77.02][j]+rate*[3.51,1.066,.769][j]
            if not j:t=71.864+(3-i)*.927
            with place(group=qpart(lbl)):
                obj(postbase(w),tf,**df(34.47+j*.105+i*.023,.31,.38))
                m=column(w,h,j==0)
                if j==0:
                    keys=[(35.01+i*.08,T(0,0,1.13)),(35.49+i*.08,I),(66.,I),
                          (t-1.94,T(p)@T(0,0,2.54)@Rx(.057)@T(-p)),(t-.4,T(0,0,.24)),(t,I)]
                    hoistrope(p,i,t,keys)
                    obj(m,tf,name=lbl+' %02d'%(i+1),life=[(35.01+i*.08,66),(max(70.,t-1.94),125)],motion=Track(keys))
                else:obj(m,tf,name=lbl+' %02d'%(i+1),**phased(35.16+i*.046,t,.301,1.79))
        # 上部内圈另用四根井口梁和弧梁，不重叠第二套方梁。
        if j==0: continue
        # 槛框、额枋。
        for i,a in seq(n,.5):
            p1=pol(r,a,h-.485);p2=pol(r,a+tau/n,h-.485);v=norm(p2-p1)
            w1=.53 if j else .864
            q=Mesh('上口横枋' if j==0 else '额枋')
            q.beam(p1,p2,w1,w1*.94,TEAL,.034)
            mid=arcpos(r*cos(pi/n),a+pi/n,h-.485);l=np.linalg.norm(p2-p1)
            dec=Mesh().screen(0,-w1*.508,-w1*.407,l-w*.65,w1*.811,HUAC,(3 if j==2 else 1,1))
            soff=Mesh().plane(0,0,-w1*.5035,l-w*.73,w1*.79,HUAC,(3 if j==2 else 1,1))
            q.add(soff,mid)
            for side in [1,-1]:
                q.add(dec,mid@Rz(pi if side==1 else 0))
                q.beam(p1+Z*w1*.45*side,p2+Z*w1*.45*side,w1*1.027,.045,GOLD)
            obj(q,group=qpart('井口梁与环枋'),**phased(35.72+i*.018,77.46+j*.496+i*.069,.51,.72))
            if j in [1,2]:
                a1=pol(r,a,h-1.15);a2=pol(GOLDEN if j==2 else 5.11,a,h-1.15)
                q=Mesh('穿插枋')
                q.beam(a1,a2,.38,.495,INDIGO,.021)
                q.beam(a1-Z*.211,a2-Z*.211,.4,.064,GOLD)
                q.beam(a1+Z*.216,a2+Z*.216,.4,.064,TEAL)
                obj(q,group=qpart('井口梁与环枋'),**phased(35.69+i*.028,78.5+i*.081,.41,.44))
def eaveframe():
    for j,(r,h,z0,n) in enumerate([(12.27,5.89,4.13,60),(10.5,11.81,9.77,60),(7.52,18.12,15.7,48)]):
        # 井口之上的弧梁及短柱，同外檐分开。
        z0=[4.125,9.74,15.65][j]
        group=qpart(['下檐','中檐','上檐'][j])
        for i in range(12):
            a=i*tau/12-pi/2;half=pi/12
            q=Mesh('彩枋 · 围板')
            t1=35.7+j*.784+i*.046
            # 井口内架与童柱先合拢，外侧的彩枋接着封装。
            t2=(81.196 if j==2 else 79.22+j*.48)+i*.067
            if j>0:
                panelwaist(q,i,j,r,z0,h,half,n)
            else:
                q.ring((0,0,z0),r-.54,r,h-z0-.12,TEAL,18,-half,half)
                for k in range(2):
                    z=z0+.105+k*.698
                    q.lathe((0,0,0),[(r+.022,z),(r+.022,z+.604)],(HXD if k==0 else HXW) if i%2 else (HXW if k==0 else HXD),48,-half,half,uv=(2,1))
                    q.lathe((0,0,0),[(r-.544,z+.604),(r-.544,z)],HUAC,18,-half,half,uv=(2,1))
                    for t in [z,z+.595]:q.ring((0,0,t),r-.282,r+.038,.024,GOLD,18,-half,half)
                q.cyl(pol(r,half,z0+.02),.147,1.65,INDIGO,16)
                # 落地隔扇，次间带槛墙
                tfn=arcpos(OUTER*cos(half),a)
                obj(panel(2*OUTER*sin(half)-.4,4.174,i in [11,0,1],i==0),tfn,group=qpart('隔扇 · 槛墙'),**phased(t1+.194,89.7+i*.206,.55,.55))
            for dz,w,c in [(-.205,.151,INDIGO),(-.06,.035,GOLD),(-.024,.135,CIN)]:
                q.ring((0,0,h+dz),r-.627,r+.196,w,c,20,-half,half)
            obj(q,Rz(a),group=group+' · 额枋',**phased(t1,t2,.54,.68))
        for i,ai in seq(n):
            a=ai-pi/2
            tf=arcpos(r,a,h+.087)@S(.91 if j<2 else .765,.956 if j else 1.24,[.921,.881,.94][j])
            t=35.86+j*.95+.26*cos(a)+.13
            u=81.45+j*1.034+(1+sin(a))*.69+sin(a*8)*.273
            if i==0 and j==0:
                for k,q in enumerate(bracketparts(True)):
                    start,finish,travel=SEATS[k]
                    # 改变光绪重建时的工序，明代的落座轨迹独立保留。
                    tt=t+k*.06
                    path=Track([(tt,T(0,0,.566)),(tt+.568,I),(66.,I),(start,T(0,0,travel)),(finish,I)])
                    obj(q,tf,group='特写 · 平身科斗栱',life=[(tt,66.),(start,125.)],motion=path)
            else:
                obj(bracket(),tf,group=group+' · 斗栱',life=(t,66),motion=drop(t,.39,.377))
                for part_index,part in enumerate(bracketparts()):
                    obj(part,tf,name='斗栱 %02d · %02d件'%(i+1,part_index+1),
                        group=group+' · 光绪斗栱',life=(u,125),motion=drop(u,.377,.377))
        # 檐檩、连檐、彩画外箍
        zz=[7.18,12.96,19.34][j]
        rr=ROOFS[j][0]-1.37
        q=Mesh('挑檐檩')
        for z,w,d,c in [(zz-.15,.119,.225,TEAL),(zz-.033,.069,.253,GOLD),(zz+.029,.131,.349,RED),(zz+.152,.113,.31,NAVY)]:
            q.ring((0,0,z),rr-d,rr+.034,w,c,216)
        q.torus((0,0,zz-.143),rr,.055,LIME,216,8)
        obj(q,group=group+' · 连檐',**phased(36.35+j*.8,86.155+j*.371,.41,.35))
def caisson():
    frame_above(CORE*sqrt(2))
    interior()
    pavement()
    dais()
def hall():
    with place(T(0,0,H)):
        pillars();eaveframe();caisson()
        for j,data in enumerate(ROOFS):roof_set(j,data)
        with place(group=qpart('宝顶')):
            obj(lotusseat(),T(0,0,27.12),**phased(38.847,95.32,.557,.607))
            tf=T(0,0,28.59)@S(1,1,2.49/2.237)
            keys=[(39.047,T(0,0,.98)),(39.723,I),(66.,I),(100.53,T(-.38,.06,3.021)),(102.26,T(-.14,.024,2.012)),(104.94,I)]
            obj(gilded(),tf,life=[(39.047,66),(100.53,125)],motion=Track(keys))
        with place(group=qpart('匾额')):
            # 额面位于三重檐和二重檐之间。匾框和龙纹的外沿也计入净空。
            pose=T(0,-9.545,17.269)@Rx(-.044)
            def plaque(label):
                # 2005 年王佳琳报道，匾身连同上沿的展开外框最宽 4.1 米、高 4.3 米。
                raw=tablet(label,2.606,3.624)
                vertices=np.frombuffer(raw.v,'f').reshape(-1,10)[:,:3]
                extent=np.ptp(vertices,axis=0)
                centre=vertices.max(0)*.5+vertices.min(0)*.5
                q=Mesh(raw.name)
                q.add(raw,S(4.10/extent[0],1.06,4.3/extent[2])@T(-centre[0],0,-centre[2]))
                for x in (-.804,.804):
                    for z in (-1.291,1.291):
                        q.box((x,1.016,z),(.105,1.844,.123),INDIGO,.012)
                return q
            # 明代题额无可靠形制，采用侧后取景。
            obj(plaque(QCO),pose,**phased(61.92,105.7,.84,0.,0,-.219,b2=115))
            obj(plaque(QNB),pose,life=(115,125))
    import raised_line
    raised_line.work()
if __name__=='__main__':
    hall();save([])
