from geom import *
from stonework import ramp_relief, rail_relief
from palette import *
# 祈谷坛、皇穹宇与圜丘均用米；外壝和院落在 siteplan.py 内。
QIGU=[(45.15,1.69),(39.65,1.69),(34.10,1.82)]
from measures import MING as YUANM,QING as YUANQ,YH
@lru_cache(None)
def post(style=2,detail=1,seat=False):
    q=Mesh('望柱')
    m=BLITE if style<0 else ST
    for z,w,h in [(.12,.421,.24),(.259,.361,.066),(.59,.251,.629),(.884,.285,.049),(.944,.309,.069),(.995,.262,.064)]:
        if seat and z==.12:z,h=.092,.184
        if seat and z==.259:z,h=.230,.096
        q.box((0,0,z),(w,w,h),m,.008 if detail else 0)
    if seat:
        # 近处镶石的侧肩与望柱一起落位，按两相邻弦实际夹角稍留安装余量。
        for side in (-1,1):
            q.box((side*.158,0,.551),(.081,.145,.638),m,.006)
            q.box((side*.158,0,.891),(.081,.178,.112),m,.006)
    q.lathe((0,0,0),[(.103,1.009),(.108,1.063),(.151,1.117),(.158,1.21),(.139,1.298),(.093,1.36),(.044,1.371),(0,1.385)],m,20 if detail else 10,smoothp=True)
    if detail:
        q.torus((0,0,1.07),.108,.015,ST2 if style>=0 else BLUE,20,5)
        for i in range(4):
            a=i*pi/2
            if style>=0:
                scroll=Mesh('浮雕')
                scroll.screen(0,-.127,.314,.176,.514,ST4)
                q.add(scroll,Rz(a))
            q.tube([pol(.141+.017*cos(e*tau),a+e*2.83,1.13+e*.188) for e in np.linspace(0,1,10)],.018,m,5)
            if style==2:
                q.ball(pol(.151,a,1.172),.044,m,7,4)
                q.ball(pol(.13,a+.2,1.262),.036,m,7,4)
    return q
@lru_cache(None)
def rail(L,style=2,detail=1,seat=False):
    q=Mesh('寻杖栏板')
    m=BLUE if style<0 else ST2
    m1=BLITE if style<0 else ST
    # 尺寸为推演。可见吊装不许以柱心距代作栏板净长，底枋另避柱脚。
    u=L-(.406 if seat else .145)
    sill=L-.442 if seat else L
    q.box((0,0,.096),(sill,.297,.185),m,.014 if detail else 0)
    q.box((0,0,.428),(u,.154,.41),m,.014 if detail else 0)
    for z,w,d in [(.234,.218,.088),(.591,.206,.069),(.648,.254,.061)]:
        q.box((0,0,z),(u,w,d),m1,.009 if detail else 0)
    q.rod((-u*.5,0,.869),(u*.5,0,.869),.081,m1,12)
    for v in (-1,1):
        q.box((v*(u*.5-.216),0,.742),(.142,.154,.161),m,.012 if detail else 0)
        if detail:
            q.box((0,v*.086,.42),(u-.416,.025,.238),m1,.009)
            q.box((0,v*.107,.422),(u-.477,.02,.181),m)
            for r in [-1,1]:
                q.box((r*(u*.5-.193),v*.078,.413),(.089,.075,.291),m1,.007)
    if style>=0:
        if style==2 and detail and L>1.19:rail_relief(q,L-.261 if seat else L)
        q.screen(0,-.119,.306,u-.429,.227,ST4,(2,1))
        q.add(Mesh().screen(0,-.119,.306,u-.429,.227,ST4,(2,1)),Rz(pi))
    return q
@lru_cache(None)
def water(style=2):
    q=Mesh('出水口')
    if style==0:
        q.box((0,-.238,-.186),(.35,.836,.263),ST,.029)
        for i in (-1,1):
            q.ball((.124*i,-.69,-.201),(.113,.149,.106),ST2,10,6)
            q.tube([(.097*i,-.728-.11*cos(a),-.202-.086*sin(a)) for a in np.linspace(-2,2.5,14)],.019,ST,6)
        q.ball((0,-.818,-.176),(.097,.083,.096),ST,10,7)
        return q
    if style==1:
        q.box((0,-.23,-.192),(.349,.865,.27),ST,.036)
        q.ball((0,-.677,-.191),(.166,.229,.162),ST2,12,7)
        q.rod((0,-.791,-.189),(0,-.978,-.233),.084,ST,10,.019)
        for u in [-1,1]:
            q.ball((.096*u,-.806,-.161),.042,ST,7,4)
            for k in range(3):
                q.tube([(.064*u,-.73,-.127),(.12*u,-.62,-.080),((.093+.048*k)*u,-.41,-.025-.028*k)],[.029,.035,.012],ST,5)
        return q
    q.box((0,-.22,-.182),(.36,.884,.28),ST,.035)
    q.ball((0,-.589,-.235),(.201,.294,.166),ST2,12,6)
    q.box((0,-.763,-.245),(.256,.256,.089),ST,.021)
    q.box((0,-.851,-.229),(.154,.092,.043),ST3)
    for v in (-1,1):
        q.ball((v*.113,-.76,-.153),.061,ST,9,5)
        q.ball((v*.114,-.814,-.144),.029,ST3,10,5)
        q.ball((v*.113,-.838,-.142),.017,ST,8,5)
        q.tube([(v*.017,-.838,-.136),(v*.117,-.812,-.091),(v*.162,-.72,-.096),(v*.173,-.608,-.088)],.024,ST,7)
        for k in range(3):
            q.tube([(v*.088,-.874,-.228-k*.017),(v*(.153+.023*k),-.783,-.209-k*.02),(v*.197,-.651,-.265-k*.02),(v*.159,-.579,-.287-k*.018)],.014,ST,6)
        for k in range(5):
            q.ball((v*.153,-.544+k*.081,-.121),(.047,.046,.055),ST,7,4)
        q.rod((v*.108,-.62,-.181),(v*.183,-.45,-.046),.046,ST,8,.017)
    return q
@lru_cache(None)
def stair(h,w=4.2,run=3.6,count=9,main=False,style=2,detail=1):
    q=Mesh('出陛 · 御路' if main else '出陛')
    m=BLUE if style<0 else ST2;m1=BLITE if style<0 else ST
    dh=h/count;d=run/count
    # 从下往上，沿+Y抵达本层坛边。
    for i in range(count):
        top=dh*(i+1);y=(i-count+.5)*d
        q.box((0,y+.064,top/2-.015),(w,d+.16,top+.03),m)
        q.box((0,y-.018,top-.036),(w+.017,d+.046,.085),m1,.012 if detail else 0,light=.952+.04*cos(i*2))
    a=atan2(h,run);l=hypot(h,run);x=w*.5
    for s in [-1,1]:
        xx=s*(x+.099)
        for z,b,t,mm in [(0,.476,.21,m),(.14,.342,.085,m1),(.42,.138,.514,m),(.68,.24,.099,m1),(.873,.155,.141,m1)]:
            q.beam((xx,-run,z+.071),(xx,0,h+z+.071),b,t,mm,.016 if detail else 0)
        for j in range(5):
            u=j*.25
            if j%2==0:
                q.add(post(style,detail),T(xx,-run*(1-u),u*h+.048))
            else:q.box((xx,-run*(1-u),u*h+.815),(.158,.136,.219),m1)
    if main:
        we=min(2.32,w*.34)
        q.beam((0,-run-.13,.135),(0,.024,h+.155),we,.153,m1,.015)
        q.face([(-we*.46,-run-.03,.303),(we*.46,-run-.03,.303),(we*.46,.028,h+.271),(-we*.46,.028,h+.271)],ST2)
        ramp_relief(q,we,h,run,3 if count==14 else style)
        for s in [-1,1]:
            q.beam((s*we*.49,-run,.28),(s*we*.49,0,h+.28),.12,.139,m1,.012)
    return q
def terraceprof(r,h,blue=False):
    v=BLUE if blue else ST2;u=BLITE if blue else ST;g=BSH if blue else ST3
    return [(r-.21,0,v),(r-.11,.02*h,v),(r-.091,.107*h,u),(r-.067,.132*h,u),(r-.067,.155*h,v),(r-.127,.195*h,v),(r-.119,.239*h,g),(r-.223,.26*h,v),(r-.305,.357*h,g),(r-.323,.392*h,v),(r-.33,.629*h,g),(r-.25,.67*h,v),(r-.18,.74*h,u),(r-.102,.787*h,g),(r-.098,.813*h,v),(r-.035,.857*h,u),(r,.878*h,v),(r,.984*h,u),(r-.021,h,u),(r-.433,h,u),(r-.433,0,v)]
def ringstairs(r,h,z,stairs,style,kind,t,nine=9,detail=1):
    for i,(a,w) in enumerate(stairs):
        main=(kind in ('qigu','vault') and abs(a+pi/2)<.0001) or (kind=='qigu' and abs(a-pi/2)<.0001)
        run=3.79 if kind=='qigu' else 4.17 if kind=='vault' else 3.65
        m=stair(h,w,run,nine,main,style if style>=0 or kind!='yuan' else 0,detail)
        when=t+.463+.021*i
        obj(m,arcpos(r-.082,a,z),**df(when,.54,-.347))
@lru_cache(None)
def sling(length):
    q=Mesh('白石栏板 · 双兜绳')
    for v in (-1,1):
        x=v*(length*.325)
        for i in (-1,0,1):
            q.add(Mesh().torus((0,0,0),.089,.013,ROPE,24,7),T(x+i*.025,0,.862)@Ry(pi/2))
        for s in [-1,1]:
            q.tube([(x+s*.019,s*.076,.801),(x+s*.019,s*.092,.893),(x,s*.039,1.389),(.56*x,.02*s,2.114),(.16*x,.01*s,2.691)],.016,ROPE,8)
        for k in range(4):q.torus((x,0,1.016+.022*k),.083,.011,LASH,12,6)
        q.rod((.16*x,0,2.691),(.13*x,0,6),.019,ROPE)
    return q
def around(r,h,z,stairs,style,kind,t,detail=1,per=None):
    # 对称的栏板在各条出陛处断开。
    rr=r-.253
    count=0
    for i,(a,w) in enumerate(stairs):
        b,w1=stairs[(i+1)%len(stairs)]
        if b<=a:b+=tau
        a1=a+asin((w*.5+.119)/rr);a2=b-asin((w1*.5+.119)/rr)
        n=([11,27,11][i] if kind=="vault" else per) or max(2,round(rr*(a2-a1)/1.895))
        d=(a2-a1)/n
        L=round(rr*sin(d*.5)*2,4)
        for j in range(n):
            A=a1+j*d;B=A+d*.5
            start=t+.68+.99*((B+pi/2)%tau)/tau
            if kind=='yuan' and style>=0:start=41.59+style*.854+.479*((B+pi/2)%tau)/tau
            if kind=='qigu' and style==2:
                start=29.15+1.91*((B+pi/2)%tau)/tau
                if i==0:start=29.145+5.91*j/n
            pose=arcpos(rr*cos(d/2),B,z+h)
            near=kind=='qigu' and style==2 and i==0
            if near:
                put=start+.139
                obj(rail(L,style,detail,True),pose,**df(put,1.057,1.839))
                obj(sling(L-.144),pose,life=(put,put+1.532),motion=Track([(put,T(0,0,1.839)),(put+1.057,I),(put+1.233,I),(put+1.532,T(0,0,2.16))]))
                start=28.931+.456*j/n
            else:
                obj(rail(L,style,detail),pose,**df(start+.269,.721 if detail else .414,.85 if detail else .51))
            if j:
                obj(post(style,detail,near),arcpos(rr,A,z+h),**df(start,.501,.472))
                if style>=0 and j%2==1:obj(water(2 if kind=="yuan" else style),arcpos(r-.172,A,z+h),**df(start,.51,.338))
            count+=1
    return count
def platform(k,r,h,z,kind='qigu',blue=False,t=-5,detail=1,per=None):
    if kind=='qigu':
        stairs=[(-pi/2+a,w) for a,w in [(0,7.34),(.667,3.84),(pi/2,3.89),(pi-.667,3.84),(pi,5.41),(pi+.667,3.84),(pi*1.5,3.89),(tau-.667,3.84)]]
    elif kind=='vault':stairs=[(-pi/2,5.84),(0,3.451),(pi,3.451)]
    else:stairs=[(i*pi/2-pi/2,4.186) for i in range(4)]
    style=-1 if blue else k
    top=BLT if blue else (PAVE if kind=='qigu' else GRA)
    # 无重复圆心 UV。由整座坛体承托独立砌块与墁地。
    if kind=='yuan' and k==2 and not blue:top=ST3
    q=Mesh('坛基')
    q.cyl((0,0,z-.021),r-.297,h-.02,BASE if not blue else BSH,180)
    if kind!='yuan' or blue:
        for j,a,b in span(224):
            fac=4.324 if kind!='yuan' else 3.744
            p0,p1=pol(r-.351,a,z+h),pol(r-.351,b,z+h)
            q.face([(0,0,z+h),p0,p1],top,[(0,0),(p0[0]/fac,p0[1]/fac),(p1[0]/fac,p1[1]/fac)])
    obj(q,**df(t,.816,-h-.03))
    blocks=48 if r>26 else 32
    q=Mesh('须弥座条石')
    q.lathe((0,0,z),terraceprof(r,h,blue),ST,6,0,tau/blocks-.000094,end=False,uv=(1,1))
    for i,a in seq(blocks):
        start=t+.106+.48*((i+blocks//4)%blocks)/blocks
        obj(q,Rz(a),light=.951+.048*rng.random(),**df(start,.611,-.9*h))
    ringstairs(r,h,z,stairs,style,kind,t,14 if kind=='vault' else 9,detail)
    return around(r,h,z,stairs,style,kind,t,detail,per)
def qigu():
    z=0
    for k,(r,h) in enumerate(QIGU):
        with place(group='祈谷坛 · '+['下成','中成','上成'][k]):
            platform(k,r,h,z,kind='qigu',t=[-5.4,-4.3,28.246][k])
        z+=h
    q=Mesh('殿前踏跺')
    for j in range(3):
        q.cyl((0,0,z+j*.174),13.954-j*.416,.174,ST2,152,bevel=.017)
    q.plane(0,0,z+.526,18.234,18.234,PAVE,(6,6))
    q.cyl((0,0,z+.527),1.16,.012,ST3,56)
    obj(q,group='祈谷坛 · 上成',**df(29.71,.79,-.554))
def tianxin():
    z=YH;ri=.475;ro=11.441;step=(ro-ri)/9
    foundation=Mesh('灰背')
    for j,a,b in span(128):
        p0,p1=pol(11.573,a,z-.037),pol(11.573,b,z-.037)
        foundation.face([(0,0,z-.037),p0,p1],ST3,[(.43,.64),(p0[0]/2.16+.43,p0[1]/2.16+.64),(p1[0]/2.16+.43,p1[1]/2.16+.64)])
    obj(foundation,**df(42.004,.816,-1.90))
    q=Mesh('天心石')
    q.cyl((0,0,z-.079),ri-.002,.094,ST2,90,bevel=.013)
    obj(q,**df(44.981,.742,.531))
    for k in range(27):
        if k==9:
            z=3.3;ri=11.616;ro=19.321;step=(ro-ri)/9
        elif k==18:
            z=1.67;ri=19.509;ro=27.108;step=(ro-ri)/9
        n=9*(k+1)
        a=tau/n
        r0=ri+(k%9)*step;r1=r0+step
        q=Mesh('第%d圈 · %d块'%(k+1,n))
        q.lathe((0,0,z),[(r1-.004,-.072),(r1-.004,-.009),(r1-.012,0),(r0+.012,0),(r0+.004,-.009),(r0+.004,-.072),(r1-.004,-.072)],GRA,max(3,27//(k+1)),.0035/(r0+.39),a-.0035/(r0+.39),end=True)
        for j,b in seq(n):
            # 解说中“第一圈九块”说完以前，只看见九块扇面石；其余各圈随后加速铺开。
            if k==0:start=45.877+.12*j;dur=.462
            elif k==1:start=47.971+.148*j/n;dur=.068
            elif k==2:start=48.196+.156*j/n;dur=.07
            elif k<9:start=48.555+(k-3)*.041+.071*j/n;dur=.09
            else:start=49.197+(k-9)*.038+.122*j/n;dur=.13
            obj(q,Rz(b-pi/2),light=rng.uniform(.901,1.123),**df(start,dur,.42+.08*rng.random()))
def mound(py):
    for isMing,profile,life in [(True,YUANM,(14.997,41)),(False,YUANQ,(41,125))]:
        with place(T(0,py,0),life=life,group='圜丘坛 · '+('嘉靖' if isMing else '乾隆')):
            z=0
            for i,(r,h) in enumerate(profile):
                platform(i,r,h,z,'yuan',isMing,(14.858+1.043*i if isMing else 40.352+i*.826),1 if not isMing else 0,[18,14,8][i] if isMing else [27,18,9][i])
                z+=h
            if not isMing:
                with place(group='圜丘坛 · 二十七圈扇面石'):tianxin()
if __name__=='__main__':
    from tiantan import hall
    hall();qigu();mound(-661);save([])
