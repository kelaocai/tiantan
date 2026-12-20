"""工地的分层动作。器械与人物是解释性推演，未将具体工序归于某一历史人物。"""
from world import *
from carpentry import bench
from rigging import ringline,braid
W=random.Random(95004)
def bind(q,p,r=.123,ma=LASH):
    for i in range(3):q.torus(V(p)+Z*(i-.98)*.029,r,.017,ma,10,4)
def cyclic(fn,period,begin,end,offset=0,steps=6):
    dt=period/steps
    return Track([(begin+i*dt,fn(tau*i/steps+offset)) for i in range(ceil((end-begin)/dt)+1)])
@lru_cache(None)
def barrel():
    q=Mesh('木桶')
    q.cyl((0,0,.02),.338,.654,WOOD,18,.359)
    q.cyl((0,0,.68),.288,.024,UMBER,18)
    for z in [.124,.521]:q.torus((0,0,z),.347+z*.04,.028,BRONZE,18,5)
    return q
@lru_cache(None)
def timberpile(n=4,L=4.66):
    q=Mesh('待装木料')
    for x in [-L*.33,L*.33]:q.box((x,0,.092),(.174,n*.39+.184,.184),UMBER,.014)
    for j in range(n):
        for k in range(n-j):
            a=V(W.uniform(-.103,.103),.367*(k-(n-j-1)/2),j*.315+.364)
            q.rod(a-X*L*.5,a+X*L*.5,.181,W.choice([WOOD,TIMBER,PALE]),16)
            for s in [-1,1]:q.rod(a+X*s*L*.5,a+X*s*(L*.5+.01),.145,PALE,15)
    for x in [-L*.317,L*.317]:
        q.tube([(x,-.214*n,.066),(x,-.176*n,.398),(x,-.107,.152+n*.332),(x,.091,.152+n*.332),(x,.176*n,.398),(x,.214*n,.066)],.023,ROPE,7)
    return q
@lru_cache(None)
def trolley():
    q=Mesh('运材车')
    for j in range(6):q.box((0,j*.213-.532,.98),(2.87,.196,.133),WOOD,.012)
    for y in [-.426,.426]:
        q.box((1.107,y,.836),(5.181,.134,.177),TIMBER,.018)
        for x in [1.172,-1.179]:q.box((x,y*1.51,1.235),(.1,.127,.893),TIMBER,.018)
    q.rod((0,-1.126,.729),(0,1.126,.729),.113,UMBER,12)
    for i in range(4):
        q.rod((-1.802,i*.281-.421,1.163),(2.138,i*.281-.421,1.163),.136,WOOD if i%2 else PALE,12)
    for i in range(3):
        q.rod((-2.01,i*.281-.281,1.398),(2.381,i*.281-.281,1.398),.136,TIMBER,12)
    return q
@lru_cache(None)
def wheel():
    q=Mesh('车轮')
    q.torus((0,0,0),.666,.071,UMBER,28,7)
    q.torus((0,0,0),.716,.031,BRONZE,28,6)
    q.cyl((0,0,-.089),.145,.189,WOOD,15)
    for i,a in seq(12):q.beam(pol(.108,a),pol(.672,a),.042,.067,TIMBER)
    return q
def cart(p,a,life,travel=0):
    start,end=life;x,y,z=p
    length=travel
    with place(T(x,y,z)@Rz(a),life=life):
        mov=Track([(start,I),(end,T(length,0,0))],False)
        obj(trolley(),motion=mov)
        for s in (-1,1):
            def pose(t):return T(t*length,s*.917,.744)@Rx(pi/2)@Rz(-length*t/.744)
            n=max(1,ceil(abs(length)/.17))
            obj(wheel(),motion=Track([(lin(start,end,i/n),pose(i/n)) for i in range(n+1)],False))
        if travel:
            for s in [-1,1]:craft((3.288,s*.22,0),-pi/2,life,s+2,'walk',travel=travel)
@lru_cache(None)
def figure(c,pose,cap):
    # 朝向 +Y，主要拍背面。衣褶、动臂与躯干、支腿分离。
    q=Mesh('匠作 · 布衣');color=CLOTH[c%8];band=UMBER if c%2 else CLOTH[6]
    # 椭圆截面，圆肩收颈，腰下衣摆与绑腿分别建模。
    wrap=Mesh()
    wrap.lathe((0,0,0),[(0,-.198),(.238,-.198),(.246,-.174),(.228,-.117),(.187,.026),(.189,.113),(.204,.14),(.206,.239),(.227,.436),(.215,.497),(.181,.539),(.101,.574),(.083,.599),(.0,.599)],color,24,smoothp=True)
    wrap.lathe((0,0,0),[(.222,-.201),(.249,-.199),(.249,-.184),(.231,-.181)],band,24)
    for j in range(13):
        a=tau*(j+.15)/13
        wrap.tube([pol(.244,a-.067,-.163),pol(.231,a-.044,-.104),pol(.19,a,.033)],[.002,.009,.003],color,5,.921)
        wrap.tube([pol(.194,a,.109),pol(.214,a+.097,.179),pol(.217,a+.175,.339)],[.013,.008,.001],color,5,.831)
    for dz in [.038,.091]:wrap.torus((0,0,dz),.192,.011,band,24,5)
    wrap.cyl((0,0,.044),.195,.046,band,22)
    wrap.tube([(-.143,-.135,.074),(-.161,-.131,-.044),(-.21,-.139,-.151)],.018,band,6)
    wrap.tube([(-.142,-.132,.072),(-.135,-.176,-.064),(-.137,-.23,-.116)],.021,band,6)
    q.add(wrap,S(1,.779,1))
    q.torus((0,0,.582),.095,.019,band,16,6)
    q.cyl((0,0,.588),.072,.102,SKIN,12)
    q.ball((0,.019,.746),(.105,.117,.143),SKIN,12,6)
    q.ball((0,-.013,.786),(.115,.117,.118),HAIR,12,6)
    q.ball((0,.124,.74),(.021,.029,.029),SKIN,8,4)
    for s in (-1,1):
        q.ball((s*.102,.019,.747),(.023,.017,.035),SKIN,8,4)
        q.rod((s*.079,.045,.579),(-.071*s,.168,.317),.014,band,6,.011)
        q.rod((.017*s,.132,.772),(.084*s,.106,.773),.0056,HAIR,6,.004)
        q.ball((s*.045,.126,.759),(.014,.006,.004),HAIR,8,4)
    if cap:
        q.lathe((0,0,0),[(0,.831),(.286,.787),(.301,.806),(.133,.918),(.032,.965),(0,.97)],WOOD,20)
        q.torus((0,0,.807),.292,.012,ROPE,26,5)
        q.torus((0,0,.912),.139,.009,LASH,26,5)
        for i,a in seq(22):
            q.rod(pol(.04,a,.96),pol(.288,a,.812),.004,PALE if i%3 else LASH,5)
        for s in [-1,1]:q.rod((s*.181,0,.823),(0,.092,.611),.006,ROPE,5)
    else:
        q.cyl((0,0,.796),.122,.073,band,16,.104)
        q.ball((.006,-.071,.895),.063,HAIR,8,6)
        q.tube([(.014,-.11,.832),(.059,-.136,.617),(.084,-.191,.568)],.024,band,7)
    legs=[]
    for s in [-1,1]:
        a=Mesh('匠作 · 行步')
        # 上身原点在髋部。
        foot=V(s*.166,s*.108,-.795)
        knee=V(.142*s,.076+s*.061,-.394)
        a.rod((s*.113,0,0),knee,.11,CLOTH[5 if c%2 else 2],9,.087)
        a.rod(knee,foot,.082,CLOTH[4 if c%3 else 6],9,.052)
        a.ball(knee,.091,CLOTH[6],10,6)
        for k in range(4):
            v=lin(foot,knee,.183+.126*k)
            a.rod(v-Z*.006,v+Z*.009,.064+k*.005,CLOTH[3 if c%3==0 else 5],10)
        a.ball(foot+Y*.042,(.077,.153,.071),HAIR,10,6)
        a.box(foot+Y*.045-Z*.052,(.147,.268,.027),CLOTH[6],.01)
        legs.append(a)
    for s in [-1,1]:
        hand=Mesh('匠作 · 执具')
        elbow=V(.058*s,.177,-.252)
        target=V(-s*.12,.377,-.382)
        if pose=='walk':elbow=V(.046*s,.046,-.311);target=V(0,.155,-.529)
        if pose=='pull':elbow=V(.045*s,.253,-.156);target=V(-.073*s,.515,-.102)
        hand.ball((0,0,0),.084,color,9,5)
        hand.rod((0,0,0),elbow,.097,color,9,.077)
        hand.ball(elbow,.082,color,9,5)
        hand.rod(elbow,target,.083,color,9,.057)
        hand.ball(target,.059,SKIN,9,5)
        if pose=='work' and s==1:
            c0=target-Y*.104+Z*.09
            hand.rod(c0,c0+V(0,.467,-.133),.027,PALE,8)
            hand.rod(c0+V(0,.43,-.247),c0+V(0,.437,-.017),.074,TIMBER,8)
        legs.append(hand)
    return q,legs
def craft(xyz,a,life,c=1,pose='work',travel=0,scale=1):
    start,end=life
    phase=W.uniform(0,tau);per=W.uniform(1.313,2.434) if pose!='walk' else 1.041
    body,limbs=figure(c,pose,c%3==0)
    extra=T(xyz)@Rz(a)@S(scale)
    tm=Track([(start,I),(end,T(0,travel/scale,0))],False) if travel else None
    with place(extra,life=life):
        if pose in ('bench','plane'):
            bench(body,limbs,c,phase,per*.782,start,end,pose=='plane')
            return
        def lean(x):
            v=.5-.5*cos(x)
            if pose=='walk':return T(0,0,.885+.013*sin(2*x))@Rx(-.158)
            if pose=='pull':return T(0,0,.876)@Rx(-.251+.412*v)
            return T(0,0,.871)@Rx(-.346-.609*v)
        torso=cyclic(lean,per,start,end,phase,8)
        obj(body,motion=combine(tm,torso))
        for i,s in enumerate([-1,1]):
            legmo=cyclic(lambda x:T(0,0,.871+.045*max(0,s*sin(x)))@Rx(s*.344*cos(x)),per,start,end,phase,8) if travel else Track([(start,T(0,0,.862))])
            obj(limbs[i],motion=combine(tm,legmo))
            def armpos(x):
                u=.5-.5*cos(x)
                r=s*.18*cos(x) if travel else (-.386*u+.567 if pose=='pull' else .886+.61*(1.-u) if s==1 else .698)
                return lean(x)@T(.182*s,0,.491)@Rx(r)
            obj(limbs[i+2],motion=combine(tm,cyclic(armpos,per,start,end,phase,8)))
@lru_cache(None)
def ladder(l):
    q=Mesh('木梯')
    for i in [-1,1]:q.rod((.272*i,0,0),(.272*i,0,l),.047,WOOD,8)
    for t in np.arange(.248,l,.324):q.rod((-.299,0,t),(.299,0,t),.032,TIMBER,8)
    return q
def braced(q,p1,p2,fields,r=.083,full=True):
    for p in (p1,p2):
        q.rod(p,p+Z*(fields*2.373+.384),r,TIMBER,9,r*.854)
        if full:q.box(p+Z*.06,(r*4,r*4,.12),WOOD)
    for k in range(fields):
        a=p1+Z*(.031+k*2.373);b=p2+Z*(.031+k*2.373)
        q.rod(a+Z*2.304,b+Z*2.304,r*.763,WOOD,8)
        q.rod(a+Z*.151,b+Z*2.323,r*.589,TIMBER,8)
        if full:
            q.rod(b+Z*.151,a+Z*2.323,r*.542,TIMBER,8)
            for pt in [a,b]:bind(q,pt+Z*2.301,r*1.145)
@lru_cache(None)
def gantry(h=9,w=6):
    q=Mesh('起重架')
    for s in [-1,1]:
        p=V(w*.5*s,0,h)
        for u in (-1,1):
            base=V((w*.5+1.35)*s,u*1.732,0)
            q.rod(base,p+Z*.429,.161,TIMBER,12,.102)
            q.rod(base+Z*.182,V((w*.5+1.35)*s,-u*1.732,.164),.095,WOOD,9)
        q.rod((s*(w*.5+.22),.612,h-1.483),(s*(w*.5-1.44),0,h),.095,WOOD,9)
        for k in [-.18,-.097,.061,.158]:bind(q,p+Z*k,.217)
    q.rod((-w*.5-.547,0,h),(w*.5+.548,0,h),.178,WOOD,14)
    for v in [-1,1]:
        x=v*.246
        q.torus((x,0,h),.196,.044,ROPE,18,6)
        q.rod((x,0,h),(x,0,h-.65),.064,TIMBER,9)
    q.rod((-.319,0,h-.592),(.319,0,h-.592),.2,UMBER,20)
    return q
@lru_cache(None)
def stage(a,b,h=2.371):
    # 环形外脚手架的一节，阶梯式脚手板越过檐口。
    q=Mesh('杉篙与挑板')
    for r in [a,a+1.16]:
        p=pol(r,-b/2);p1=pol(r,b/2)
        q.rod(p-Z*.05,p+Z*(h+.1),.071,TIMBER,8)
        for z in [.13,h-.119]:
            q.rod(p+Z*z,p1+Z*z,.057,WOOD,8)
            bind(q,p+Z*z,.086)
        if r==a:
            q.rod(p+Z*.123,p1+Z*(h-.112),.053,TIMBER,8)
        else:
            q.rod(p+Z*(h-.151),p1+Z*.137,.048,TIMBER,8)
            q.rod(p+Z*.921,p1+Z*.921,.038,WOOD,8)
    for k in range(4):
        r=a+.144+k*.279
        q.beam(pol(r,-b/2,h-.036),pol(r,b/2,h-.036),.244,.078,PALE if k%3==0 else WOOD,.005)
    for s in [-1,1]:q.rod(pol(a-.172,b*s/2,h-.127),pol(a+1.461,b*s/2,h-.127),.077,TIMBER,8)
    q.rod(pol(a,-b/2,.111),pol(a+1.164,-b/2,h-.066),.046,TIMBER,8)
    return q
def scaffolding():
    with place(T(0,0,CZ),group='工地 · 祈谷坛脚手架'):
        # 明代改建、乾隆改色、光绪重建三道工地有各自的起止时间。
        N=32;da=tau/N
        for j in range(8):
            r=17.241
            m=stage(r,da)
            for i,a in seq(N,.5):
                a-=pi/2
                if i in [0,1,30,31] and j>2: continue
                if i in (2,29) and j>4:continue
                k=abs(i-15.5)/15.5;o=.119*sin(i*3)
                p=Rz(a)@T(0,0,2.371*j)
                life=[];keys=[]
                for t,b in [(34.02+.214*j+.34*k,39.24-.169*j+.34*k),(51.37+.065*j+.118*k,56.32-.093*j+.216*k),(70.01+j*1.055+k*.39,108.447-.293*j+.397*k)]:
                    if 51<t<55 and j>3:continue
                    life.append((t,b))
                    keys.extend([(t,T(0,0,-.44)),(t+.286,I),(b-.298,I),(b,T(0,0,.61))])
                obj(m,p,life=life,motion=Track(keys))
        for i in range(9):
            a=(i+.75)*tau/9
            obj(ladder(7.91),arcpos(19.85,a)@Rx(-.25),life=[(35.39,39.17),(51.66,56.46),(72.76,108.34)])
        for i in range(23):
            a=tau*(i+.43)/23;k=(i*13+1)%7
            if sin(a)<-.88:continue
            craft(pol(17.806,a,2.371*(k+1)+.022),a+pi/2,(78.36+k*.32,106.),W.randrange(8),'work' if i%2 else 'pull')
        # 地面与四根大柱间搭门架。留出明间以便看柱脚安放。
        for x in [-1,1]:
            for y in [-1,1]:
                tf=T(CORE*x,CORE*y,.52)
                t0=70.0 if y>0 else 70.0
                obj(gantry(22.98,5.121),tf,life=(t0,74.96))
                p=V(CORE*x,CORE*y,.52)
                q=Mesh('引绳')
                for s in (-1,1):
                    q.rod(p+V(s*.156,0,22.61),p+V(s*x*9,6.423*y,.087),.027,ROPE,7)
                obj(q,life=(t0,74.96))
        # 独立临时井架，沿三面架空，顶端有真正支承的定滑轮。
        with place(life=(96.,106.)):
            base=Z*26.73
            for i,a in seq(6,.5):
                p1=pol(3.961,a,23.97);p2=pol(3.961,a+pi/3,23.97)
                q=Mesh('宝顶围架')
                q.rod(p1-Z*.64,p1+Z*3.028,.081,TIMBER,9)
                q.rod(p1+Z*2.219,p2+Z*2.219,.061,PALE,8)
                q.rod(p1+Z*1.974,p2+Z*1.974,.068,TIMBER,8)
                for j in range(4):
                    rr=3.304+.221*j
                    q.beam(pol(rr,a,26.289),pol(rr,a+pi/3,26.289),.21,.121,WOOD)
                q.rod(p1,p2+Z*2.23,.048,TIMBER,7)
                bind(q,p1+Z*2.22,.107)
                obj(q)
            obj(gantry(9.609,4.016),T(0,0,26.3))
            for i,a in seq(3):
                q=Mesh('宝顶缆索')
                a+=.147
                # 顶部绳索独立收放；至落座解除。
                if i==0:
                    for j in range(4):
                        q.torus((0,0,29.628+j*.032),.729+.018*j,.017,ROPE,82,7)
                    for j in range(2):
                        q.torus((0,0,30.902+j*.031),.98,.0167,ROPE,82,7)
                q.tube([pol(r,a,z) for r,z in [(.725,29.615),(.828,29.858),(.916,30.236),(.983,30.692),(.985,30.936),(.957,31.102),(.822,31.327),(.613,31.511),(.208,31.874)]],.026,ROPE,9)
                obj(q,life=(100.73,106.),motion=Track([(100.53,T(-.38,.06,3.021)),(102.26,T(-.14,.024,2.012)),(104.94,I)]))
                r=Mesh('滑轮引绳');r.rod((0,0,0),(0,0,1),.025,ROPE,8)
                tr=[]
                for t,tx,ty,tz in [(100.53,-.38,.06,3.021),(102.26,-.14,.024,2.012),(104.94,0,0,0)]:
                    pt=pol(.189,a,31.874)+V(tx,ty,tz)
                    ax,ll=along(pt,V(.122*(i-1),0,35.347))
                    tr.append((t,ax@S(1,1,ll)))
                obj(r,life=(100.53,106.),motion=Track(tr))
            for s in [-1,1]:
                craft((s*3.343,.416,26.35),s*pi/2,(100.21,106.55),int(s*2+3),'pull',scale=.981)
                r=Mesh('牵引绳');r.rod((0,0,0),(0,0,1),.019,ROPE,8)
                # 落座后工匠给绳，留至转场。两个端点仍然连接手和宝顶下沿。
                for j in range(10):
                    tr=[]
                    for t,tx,ty,tz,slack in [(100.53,-.38,.06,3.021,.021),(102.26,-.14,.024,2.012,.027),(104.94,0,0,0,.032),(105.21,0,0,0,.073),(105.78,0,0,0,.268),(106.,0,0,0,.262)]:
                        def sag(f):
                            return lin(V(s*2.831,.415,27.661),V(s*.746+tx,ty,29.687+tz),f)-Z*(4*f*(1-f)*slack)
                        ax,ll=along(sag(j/10),sag((j+1)/10))
                        tr.append((t,ax@S(1,1,ll+.002)))
                    obj(r,life=(100.53,106.),motion=Track(tr))
    with place(group='工地 · 建材与运送'):
        for era,start,stop,z in [(0,0,13.376,DSZ),(1,29.854,39.244,CZ),(2,70.0,109.79,CZ)]:
            dist=23 if era else 19.8
            for s in [-1,1]:
                for j in range(5):
                    x=s*(6.93+j*3.76)
                    y=-dist+W.uniform(-1.63,1.721)
                    if hypot(x,y)>32.526:y+=3.44
                    p=V(x,y,z+.014)
                    tm=start+max(0,W.uniform(-.4,.47))
                    # 调整退场时间，工人和小车此前的行进速度保持不变。
                    with place(life=(start,stop-(.721 if era==2 else 0)-.27*j)):
                        obj(timberpile(W.randint(2,4),W.choice([2.81,3.748,4.567])),T(p)@Rz(.426*s),life=(tm,stop-.27*j))
                        k=era*10+j+int(s>0)*3
                        offset=V(s*(.82+.312*cos(k*3.71)),-2.176-.322*sin(k*2.43),0.)
                        craft(p+offset,(-.32+.384*sin(1.77*k))*s,(tm,stop-.27*j),W.randrange(8),'bench' if j%2 else 'plane',scale=1.+.058*sin(1.42*k))
                        obj(barrel(),T(p+V(-s*1.325,-1.163,0)),life=(tm,stop-.27*j))
            with place(life=(start,stop-(.917 if era==2 else 0))):
                cart((-15.71,-dist-5.52,z+.016),0,(start,stop-.5),travel=15.68 if era!=2 else 30.5)
                cart((15.11,dist+.29,z+.016),pi,(start,stop-.6),14.3)
                for j in range(5):
                    a=j*1.186
                    p=pol(27.769,a,z+.015)
                    craft(p,a+.63,(start,stop-.65),j+1,'walk',6.4)
                    obj(timberpile(3,4.83),T(p+pol(2.67,a+.68))@Rz(a+.25),life=(start,stop-.71))
def early():
    with place(T(0,0,DSZ),group='工地 · 大祀殿脚手架',life=(-1,14.5)):
        for s in [-1,1]:
            for i in range(13):
                x=-26.+i*4; y=s*16.38
                if s==-1 and i in (5,6,7):continue
                q=Mesh('棚架')
                braced(q,V(x,y,0),V(x+4,y,0),3)
                braced(q,V(x,y+s*1.28,0),V(x+4,y+s*1.28,0),3,.076,False)
                for j in (1,2,3):
                    for k in range(4):q.box((x+2,y+s*(.186+k*.318),2.373*j-.03),(4.04,.308,.087),WOOD)
                obj(q,life=(-1,12.214+W.random()*1.649))
                if i in [1,3,10,11] or s==1 and i%2==1:
                    craft((x+W.uniform(.72,3.21),y+s*.75,7.12),0 if s<0 else pi,(3.94,12.112),i%8,'pull')
            for i in range(6):
                x=s*27.93;y=(i-3)*5
                q=Mesh('侧架')
                braced(q,V(x,y,0),V(x,y+5,0),3,.086)
                obj(q,life=(-1,12.376+W.random()*1.14))
        obj(gantry(10.196,5.93),T(P0-V(0,0,DSZ)),life=(-1,7.4))
        for i in range(10):
            p=V((i-4.5)*4.12,6.39+W.uniform(-.733,.822),0)
            obj(timberpile(3,3.76),T(p),life=(-1,6.11))
            craft(p-Y*1.998,.343*sin(1.226*i),(-1,6.09),i%8,'bench' if i%3 else 'plane')
        for x in [-9.793,8.6,16.361]:
            obj(gantry(13.181,5.61),T(x,0,0)@Rz(pi/2),life=(-1,9.162))
        # 近景的木楔、卷绳和木屑
        with place(T(P0-V(0,0,DSZ)),life=(-1,4.81)):
            q=Mesh('木作杂物')
            for i in range(103):
                r=W.uniform(.911,2.377);a=W.uniform(0,tau)
                p=pol(r,a,.016)
                q.box(p,(W.uniform(.02,.236),W.uniform(.011,.042),.012),W.choice((WOOD,TIMBER,PALE)),rot=W.uniform(0,tau))
            ringline(q,.308,.036,.026,4.35,.051,(.972,.47,0),.22,False)
            ringline(q,.245,.034,.024,3.29,.049,(.979,.46,0),.82,False)
            braid(q,[(.788,.208,.042),(.64,.188,.033),(.626,.101,.027),(.701,.044,.027),(.92,.029,.03),(1.04,-.12,.026),(1.25,-.19,.026),(1.49,-.054,.026)],.019)
            w=Mesh('楔')
            for s in [-1,1]:
                w.face([(s*.092,-.26,.014),(s*.092,.19,.014),(s*.092,.19,.161),(s*.092,-.26,.029)][::s],WOOD)
            w.face([(-.092,-.26,.029),(.092,-.26,.029),(.092,.19,.161),(-.092,.19,.161)],PALE)
            for y,h in [(.19,.161),(-.26,.029)]:w.face([(-.092,y,.014),(.092,y,.014),(.092,y,h),(-.092,y,h)],TIMBER)
            q.add(w,T(-.721,-.323,-.012)@Rz(.231))
            q.box((-1.24,-.737,.042),(.641,.046,.043),WOOD,.006,rot=.296)
            q.rod((-.87,-.758,.041),(-1.13,-.026,.044),.038,PALE,12)
            p1=V(-1.342,-.129,.117);p2=V(-.921,.041,.117)
            q.rod(p1,p2,.106,TIMBER,24)
            for a,b in [(.091,.14),(.874,.919)]:q.rod(lin(p1,p2,a),lin(p1,p2,b),.109,BRONZE,20)
            q.rod(p2,p2+norm(p2-p1)*.007,.092,WOOD,20)
            for a in [.176,.21,.242,.276,.308]:
                r=V(-.87,-.758,.041);f=V(-1.13,-.026,.044)
                q.rod(lin(r,f,a),lin(r,f,a+.026),.043,HEMP,14)
            # 刨花
            for i in range(24):
                v=V(.699+.16*cos(i*.712)+.018*i,-.153-.126*sin(i*2.368),.022)
                if i%2:v[0]*=-1
                for j in range(11):
                    def chip(k,d):
                        a=(k/11)*6.819
                        return v+V(.012*cos(a)+k*.0013,d+.009*sin(k*.288),(.0181-.00043*k)*sin(a))
                    q.face([chip(j,0),chip(j,.012),chip(j+1,.012),chip(j+1,0)],PALE)
            obj(q)
def ruins():
    with place(T(0,0,H),group='光绪 · 雷火后',life=(66,70)):
        q=Mesh('瓦砾与焦木')
        for i in range(650):
            r=W.uniform(1.6,16.417);a=W.uniform(-pi,pi)
            p=pol(r,a,-.509 if r>13.956 else -.33 if r>13.555 else -.16 if r>13.126 else .005);size=W.uniform(.17,.563)
            p[2]+=.035+.09*max(0,1.-r/12.)
            q.box(p,(size,W.uniform(.14,.366),W.uniform(.073,.31)),W.choice([BLACK,BLACK,BSH,UMBER,GREY]),rot=a*3.371)
        for i in range(145):
            a=W.uniform(0,tau);p=pol(W.uniform(0,10.869),a,W.uniform(.122,.416))
            q.rod(p,p+pol(W.uniform(.8,5.614),W.uniform(0,tau),W.uniform(-.024,.534)),W.uniform(.082,.286),BLACK,10)
        for i,a in seq(12,.5):q.cyl(pol(12.1,a,.16),.378,W.uniform(.36,2.77),BLACK,18,.256)
        for s in [-1,1]:
            for j in [-1,1]:q.cyl((s*CORE,j*CORE,.16),.512,W.uniform(.86,4.87),BLACK,22,.361)
        obj(q)
def workshop():
    early();scaffolding();ruins();swifts()

def swifts():
    # 雨燕顺檐掠过。翼的下拍与滑翔交替，躯干、左右翅各自变换。
    rr=random.Random(333)
    body=Mesh('雨燕 · 身')
    body.ball((0,0,0),(.089,.023,.026),BLACK,10,5)
    body.ball((.066,0,.007),(.034,.027,.026),HAIR,9,5)
    body.rod((.081,0,.001),(.113,0,.001),.011,HAIR,5,.001)
    ws=[]
    for side in (-1,1):
        body.face([(-.063,0,0),(-.05,side*.015,.009),(-.137,side*.043,.006),(-.094,0,0)],BLACK)
        q=Mesh('雨燕 · 翼')
        pts=[(.043,.008,.009),(.068,.064,.016),(.048,.126,.014),(-.006,.193,.007),(-.091,.264,-.022),(-.059,.165,-.014),(-.033,.085,-.003),(-.043,.009,-.009)]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            q.face([(0,side*.067,.012),(a[0],a[1]*side,a[2]),(b[0],b[1]*side,b[2])],HAIR)
        ws.append(q)
    with place(group='终景 · 雨燕',life=(119.513,120.798)):
        for i in range(11):
            v=rr.uniform(14.,17.5);k=rr.uniform(.93,1.18)
            offset=rr.uniform(-9,8);dy=rr.uniform(-3.,6.)
            dz=rr.uniform(-1.65,1.93);ph=rr.uniform(0,tau);freq=rr.uniform(4.09,5.47)
            def path(t):
                dt=(t-120.141)*6.751
                x=v*dt+offset
                y=-21.+dy+sin(1.06*dt+.19*offset)*3.46
                z=25.+dz+dt*.896+cos(.69*dt+ph*.462)*1.94+dy*.41
                return T(x,y,z)@Rz(.172*cos(1.06*dt+.19*offset))@Ry(-.067+.082*sin(.69*dt+ph*.462))@Rx(.39*sin(1.11*dt+ph))@S(k)
            obj(body,motion=Track([(t,path(t)) for t in np.linspace(119.513,120.798,149)],False))
            for q,s in zip(ws,[-1,1]):
                def wing(t):
                    u=smooth(.06+.9*sin((t-119.513)*22.544+ph))
                    a=.13+u*(.874*sin((t-119.513)*tau*freq*6.751+ph)+.13)
                    return path(t)@Rx(a*s)
                obj(q,motion=Track([(t,wing(t)) for t in np.linspace(119.513,120.798,457)],False))
