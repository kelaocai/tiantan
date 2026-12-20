"""以柱网和构件的实位标注。天象、时序的比附只标数目，避免把某根柱子指派给某个节气。"""
from tracing import *
from tiantan import H as FLOOR, CORE, OUTER, GOLDEN, ROOFS, roof_pt
RCORE=CORE*sqrt(2.)
JADE=(169,231,224)
HONEY=(255,208,121)
PEACH=(255,163,119)
def tall(c,s,t,cam):
    l=t-s.begin
    a=fade(l,.069,5.688,.45,.73)
    p=fade(l,.216,2.768,.467,.543)
    b=fade(l,1.764,5.662,.628,.826)
    if a<.003:return
    c.corner(1376,1129,'left','upper',164,0,0,a)
    c.word(207,232,'龙井柱',90,'Medium',PAPER,a,9,'left')
    for i,(label,v,op) in enumerate([('直径','1.2 米',a),('高','19.2 米',b)]):
        y=413+i*144
        c.word(216,y,label,56,'Medium',GILT,op,3,'left')
        c.word(843,y,v,104,'Normal',PAPER,op*sm((l-.44)/.48),3,'right')
    if p<.001:return
    pt=np.array([CORE,-CORE])
    # 透视下以两侧切点绘制标尺，平面上离轴的视角也不会缩短柱宽。
    d=cam.eye[:2]-pt
    v=atan2(d[1],d[0]);h=math.acos(.6/np.linalg.norm(d))
    z=8.14+.431*l
    A,B=cam([(*((pt+[.6*cos(j),.6*sin(j)])),z) for j in [v-h,v+h]])
    measure(c,A,B,l,.183,p,BRIGHT,6,True,.73,42)
def posts(j,z=None):
    n,r=[(4,RCORE),(12,GOLDEN),(12,OUTER)][j]
    if z is None:z=FLOOR+[19.2,11.9,5.87][j]
    return np.array([vertex(r,(i+.5)*tau/n,z) for i in range(n)])
def jewel(c,x,y,col,a,big=0.,r=19):
    if a<.004:return
    c.ring(x,y,r+big*15,col,4,a)
    c.glow(x,y,85+big*44,.698*a,col)
    c.ring(x,y,r*.5+big*3,col,4,a,True)
def four(c,s,t,cam):
    l=t-s.begin;a=fade(l,2.,s.sec,.727,.45)
    if not a:return
    c.darken(.261*a,DARKCY)
    c.corner(1374,1056,'left','upper',164,0,0,a)
    c.word(214,237,'龙井柱',82,'Medium',BRIGHT,a,9,'left')
    c.word(208,425,'4 根',125,'Normal',PAPER,a,1,'left')
    # 方框以柱顶实位为四角。四季在左侧顺次出现。
    pts=cam(posts(0));par=np.vstack([pts,pts[0]])
    illuminate(c,par,ramp(l,2.251,4.168),HONEY,4,a*.928)
    for j,(xy,name,delay) in enumerate(zip(pts,'春夏秋冬',[4.19,4.72,5.209,5.71])):
        p=sm((l-2.192-.451*j)/.454)
        u=sm((l-delay+.167)/.335)
        jewel(c,*xy,BRIGHT,p*a,sm((l-4.1)/1.831),27)
        c.word(253+j*134,655,name,77,'Medium',GILT,u*a,6)
def clockface(c,cx,cy,g,a):
    if a<.003:return
    c.corner(917,917,'left','center',165,int(cx-458),int(cy-458),a*.93)
    p=np.linspace(-pi*.5,-pi*.5+tau*g,180)
    for j,(r,w) in enumerate([(333,4),(207,3)]):
        c.line(np.stack([cx+r*np.cos(p),cy+r*np.sin(p)],axis=-1),LT,w,a*.92)
    # 地支子、丑、寅……按顺序绕行，只示时序。
    for k,name in enumerate('子丑寅卯辰巳午未申酉戌亥'):
        z=-pi/2+tau*k/12
        q=sm((g*13.-k)*.871)*a
        c.line([(cx+299*cos(z),cy+299*sin(z)),(cx+354*cos(z),cy+354*sin(z))],LT,4,q)
        c.word(cx+252*cos(z),cy+252*sin(z),name,57,'Medium',PAPER,q)
    c.word(cx,cy-51,'十二',72,'Medium',LT,g*a,6)
    c.word(cx,cy+63,'时辰',72,'Medium',PAPER,g*a,6)
def yearly(c,s,t,cam):
    l=t-s.begin;isday=s.n==46
    a=fade(l,.049,s.sec-.038,.438,.439)
    c.corner(1446,1793,'left','upper',177,0,0,a)
    j=2 if isday else 1;col=JADE if isday else HONEY
    c.word(212,237,'檐柱' if isday else '金柱',82,'Medium',col,a,9,'left')
    u=ramp(l,.95,1.586)*a
    c.word(206,425,'12 根',125,'Normal',PAPER,u,1,'left')
    if isday:
        clockface(c,531,1021,ramp(l,1.911,4.064),a)
        return
    c.darken(.17*a,DARKCY)
    v=cam.rc[0]
    pts=cam(posts(1))
    for i,(x,y) in enumerate(pts):
        p=sm((v-(75.72+(i+1)*1.066/12+.247))/.048)
        jewel(c,x,y,HONEY,p*a,.227,21)
    part=clip((v-75.72-1.066/12-.262)/(1.066*11/12))
    if part>0:
        illuminate(c,cam(ringpath(GOLDEN,FLOOR+11.9,0.,pi/12,pi*2+pi/12)),part*11./12.+sm((v-77.047)/.032)/12.,HONEY,4,.753*a,False)
    g=ramp(l,2.461,3.216)*a
    c.word(211,648,'十二个月',70,'Medium',BRIGHT,g,9,'left')
def network(c,s,t,cam):
    l=t-s.begin
    star=s.n==48
    f=ramp(l,3.23,5.346) if star else 0.
    a=fade(t,293.,306.,.751,.691)
    if not a:return
    c.darken((.371+.369*f)*a,(4,17,33))
    c.corner(1302,1528,'left','upper',142,0,0,a)
    if not star:
        c.word(206,233,'金柱与檐柱',80,'Medium',PAPER,a,5,'left')
        g=fade(l,.494,5.929,.664,.35)
        c.word(211,437,'12 ＋ 12',101,'Normal',GILT,g,3,'left')
        q=fade(l,2.146,6.004,.617,.329)
        c.line([(214,567),(856,567)],GILT,4,q)
        c.word(212,720,'24 根',134,'Normal',PAPER,q,3,'left')
        c.word(212,931,'二十四节气',69,'Medium',GILT,fade(l,4.133,6.011,.513,.318),7,'left')
    else:
        p=fade(l,.051,s.sec-.013,.425,.613)
        c.word(205,234,'落地大柱',81,'Medium',PAPER,p,5,'left')
        c.word(210,437,'24 ＋ 4',101,'Normal',GILT,p,3,'left')
        q=p*ramp(l,1.651,2.509)
        c.line([(214,567),(856,567)],GILT,4,q)
        c.word(212,720,'28 根',134,'Normal',PAPER,q,3,'left')
        c.word(212,931,'二十八宿',72,'Medium',GILT,ramp(l,4.071,5.161)*p,7,'left')
    # 此处用落地柱础定点，避免从柱顶的透视收缩误读各圈相对位置。
    for j in ((1,2,0) if star else (1,2)):
        g=ramp(t,[299.042,293.012,294.076][j],[300.532,294.924,295.912][j])
        col=[PEACH,HONEY,JADE][j]
        base=cam(posts(j,FLOOR+.249))
        end=cam(posts(j))
        p=mix(base,end,.096*f)
        if j==0:pp=np.vstack([p,p[0]])
        else:pp=cam(ringpath(GOLDEN if j==1 else OUTER,FLOOR+.249,0,pi/12,pi/12+tau))
        illuminate(c,pp,g,col,5,a*(.886-.657*f),False)
        for i,(x,y) in enumerate(p):
            k=sm((g*len(p)-i)*1.516)
            if not k:continue
            jewel(c,x,y,col,a*k*(1.-.565*f),.06,22)
            if f>0:
                shine=1.+.159*cos(t*4.32+(i+1)*5.782+j)
                c.glow(x,y,119*shine,f*a,(255,231,196))
                c.ring(x,y,9,PAPER,3,f*a,True,False)
                for dx,dy in [(27*shine,0),(0,35*shine)]:
                    c.line([(x-dx,y-dy),(x+dx,y+dy)],PAPER,2,f*a*.831,False)
def draw_wood(c,s,t,cam):
    if s.n==43:tall(c,s,t,cam)
    if s.n==44:four(c,s,t,cam)
    if s.n in (45,46):yearly(c,s,t,cam)
    if s.n in (47,48):network(c,s,t,cam)

    if s.n==49:lintel(c,s,t,cam)
    if s.n==50:short(c,s,t,cam)
    if s.n==51:crown(c,s,t,cam)
    if s.n==53:fa(c,s,t,cam)
    if s.n==54:kou(c,s,t,cam)
    if 57<=s.n<=59:cladding(c,s,t,cam)
def lintel(c,s,t,cam):
    l=t-s.begin
    a=fade(l,1.41,s.sec-.013,.58,.281)
    if not a:return
    net=cam(posts(0,FLOOR+14.853));v=cam.rc[0]
    p=ramp(l,1.603,3.566)
    dusk=1.-.634*ramp(l,4.16,5.6)
    q=ramp(l,4.337,7.51)
    c.darken(.164*a,DARKCY)
    illuminate(c,np.vstack([net,net[0]]),p,GILT,6,a*dusk)
    circle=cam(ringpath(RCORE,FLOOR+15.631,0,0,tau))
    illuminate(c,circle,q,JADE,6,a)
    b=fade(l,3.486,s.sec-.017,.473,.361)
    # 前一行淡出时接上衬底，待字迹消失后再显示弧梁名称。
    c.corner(1339,876,'left','upper',156,0,0,fade(l,2.913,s.sec-.017,.447,.361))
    c.word(208,235,'弧形大梁',87,'Medium',JADE,b,7,'left')
    c.word(216,386,'四根合围成圆',58,'Medium',PAPER,b,4,'left')
def eight(z):
    return [vertex(RCORE,(i+.5)*tau/12,FLOOR+z) for i in range(12) if i%3!=1]
def short(c,s,t,cam):
    l=t-s.begin
    a=fade(l,2.673,s.sec-.072,.522,.39)
    if a<=.002:return
    c.corner(1092,815,'left','upper',162,0,0,a)
    legend(c,l-2.706,a,'弧梁上方','童柱',pos=(206,222),sz=110)
    # 选近侧的短柱，随镜头移动到它的下口。
    v=sm((l-4.197)/1.738);i=8
    az=(i+.5)*tau/12
    r=RCORE+.33
    x,y=cam(vertex(r,az,FLOOR+mix(17.281,15.696,v)))
    g=sm((l-2.797)/.634)
    end=(3307,728)
    leader(c,(x,y),end,g,a,BRIGHT,4,122)
    c.word(3405,601,'柱身' if l<4.93 else '柱脚',71,'Medium',PAPER,a*g*(1.-fade(l,4.779,5.163,.151,.204)),3)
def crown(c,s,t,cam):
    l=t-s.begin
    q=fade(l,.011,s.sec-.041,.387,.355)
    if q<.002:return
    c.darken(.232*q,DARKCY)
    c.corner(1343,1127,'left','upper',170,0,0,q)
    c.word(207,237,'落地柱与童柱',69,'Medium',GILT,q,5,'left')
    c.word(213,407,'28 ＋ 8',97,'Normal',PAPER,q,4,'left')
    a=fade(l,1.891,s.sec-.029,.714,.341)
    c.line([(214,519),(752,519)],GILT,3,a)
    c.word(209,675,'36 根',133,'Normal',BRIGHT,a,2,'left')
    c.word(212,889,'三十六天罡',70,'Medium',PAPER,ramp(l,3.731,4.543)*a,4,'left')
    for j,(x,y) in enumerate(cam(eight(19.207))):
        g=sm((l-.286-j*.19)/.437)*q
        jewel(c,x,y,JADE,g,.46,29)
def fa(c,s,t,cam):
    l=t-s.begin
    a=fade(l,.438,s.sec+.003,.86,.51)
    if not a:return
    c.darken(.619*a,(8,19,29))
    # 卷四原文节引，不给宋式“材”与清式“斗口”套换算关系。
    c.word(1920,495,'北宋   ·   李诫',57,'Medium',GILT,a,8)
    c.word(1920,691,'《营造法式》',101,'Medium',PAPER,a,13)
    c.word(1920,869,'卷四    大木作制度',56,'Medium',BONE,a,8)
    g=ramp(l,1.915,3.331)
    for k in (-1,1):
        c.line([(1920+k*43,1007),(1920+k*(43+593*g),1007)],GILT,3,g*a)
    c.ring(1920,1007,8,GILT,3,a*g,True)
    # 注者与原句分时占用同一行，淡出与下一次落字之间空两格。
    p=fade(l,2.703,5.132,.453,.388)
    c.word(1920,1243,'梁思成   注释',88,'Medium',PAPER,p,9)
    for i,letter in enumerate('皆以材为祖'):
        q=ramp(l,5.214+i*.114,5.862+i*.114)
        c.word(1920+(i-2)*226,1274+23*(1-q),letter,187,'Normal',GILT if i==2 else PAPER,a*q,0,'center','title')
def kou(c,s,t,cam):
    l=t-s.begin
    a=fade(l,2.963,6.763,.51,.392)
    if l<2.918:return
    # 主体的平身科与建模单位间存在非等比变换，取模板正面两耳的内角。
    x=.103*.91;y=-12.27-.284*1.24;z=11.697+.383*.921
    left,right=cam([(-x,y,z),(x,y,z)])
    for corner in (left,right):
        pin(c,*corner,a,BRIGHT,8)
        c.line([corner,corner+[0,-175]],BRIGHT,3,a*.923)
    measure(c,left-[0,145],right-[0,145],l,3.591,a,BRIGHT,6,True,.804,39)
    mid=(left+right)*.5
    c.word(mid[0],mid[1]-261,'斗口',81,'Medium',PAPER,ramp(l,4.268,4.872)*a,7)
    p=fade(l,3.348,7.941,.516,.365)
    c.corner(1415,812,'left','upper',152,0,0,p)
    c.word(208,241,'清工部《工程做法》',66,'Medium',PAPER,p,5,'left')
    c.word(211,373,'卷二十八    平身科',53,'Medium',GILT,p,3,'left')

def roofline(k,u,a,dz=.01):
    return roof_pt(ROOFS[k],u,a,dz)+[0,0,FLOOR]
def cladding(c,s,t,cam):
    l=t-s.begin
    if s.n==57:
        a=fade(l,.093,s.sec-.095,.395,.446)
        c.corner(1028,845,'left','upper',156,0,0,a)
        for j,(text,t0,t1,tag) in enumerate([('椽',.06,1.982,'檩上架椽'),('望板',2.081,4.021,'覆在椽上'),('灰背',4.125,6.978,'瓦下灰层')]):
            g=fade(l,t0,t1,.462,.299)
            if not g:continue
            c.word(211,233,text,108,'Medium',PAPER,g,9,'left')
            c.word(218,424,tag,54,'Medium',GILT,g,6,'left')
            c.line([(216,341),(216+123*sm((l-t0)/.5),341)],GILT,4,g)
    if s.n==58 and l>1.09:
        # 以每垄的板瓦凹槽为一路，取中间一垄。按同一机位的空间坐标投影，金线在筒瓦上。
        angle=-pi/2-4*tau/432
        p=fade(l,1.152,3.987,.446,.724)
        for sign in (-1,1):
            a=angle+sign*pi/432
            pp=cam([roofline(0,x,a,.078) for x in np.linspace(.018,.208,33)])
            illuminate(c,pp,ramp(l,1.484,2.857),BRIGHT,4,.691*p,False)
        pts=cam([roofline(0,x,angle,-.014) for x in np.linspace(.487,.002,59)])
        for i in range(3):
            u=(l-2.602-.434*i)/1.347
            if 0<u<1.307:
                a=fade(u,0,1.303,.132,.336)
                X=trimbypath(pts,clip(u),clip(u-.34))
                if len(X)<2:continue
                c.line(X,(108,195,246),13,a*.28,False)
                c.line(trimbypath(X,1,.35),(179,232,254),7,a*.92,True)
                x,y=X[-1]
                c.glow(x,y,99,a*.941,(166,223,255))
                c.ring(x,y,8,PAPER,2,a,True,False)
        a=fade(l,1.54,4.973,.527,.368)
        c.corner(971,684,'left','upper',117,0,0,a)
        c.word(213,241,'瓦间水路',81,'Medium',PAPER,a,5,'left')
    if s.n==59:
        p=fade(l,5.24,7.992,.544,.399)
        if p<.002:return
        c.darken(.162*p,DARKCY)
        # 同一组瓦垄上的纵线共趋于顶，不标施工图没有给定的绝对瓦宽。
        angles=[-pi/2+(i+.5)*tau/(48*7) for i in (27,36)]
        u=sm((l-5.268)/1.713)
        for a in angles:
            path=cam([roofline(2,y,a,.031) for y in np.linspace(.721,.953,35)])
            illuminate(c,path,u,BRIGHT,5,p)
        for j,h in enumerate([.721,.953]):
            a=cam([roofline(2,h,ang,.031) for ang in np.linspace(*angles,14)])
            g=ramp(l,5.119+j*1.561,5.719+j*1.561)
            illuminate(c,a,g,BRIGHT,4,p,False)
        c.corner(1254,878,'left','upper',152,0,0,p)
        c.word(217,241,'上檐瓦垄',88,'Medium',PAPER,p,6,'left')
        c.word(220,411,'自下而上逐渐收窄',54,'Medium',GILT,p,4,'left')
