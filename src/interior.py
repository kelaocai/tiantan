from geom import *
from palette import *
@lru_cache(None)
def screen_work(w,h,gild,small=False):
    q=Mesh('菱花 · 格心')
    # 棂条与边框是实体。对角格扇背面下第二层漫射窗纸，阴影图只投棂条。
    for s in [-1,1]:
        q.box((s*w*.5,0,h*.5),(.046,.082,h+.03),DEEP,.002)
        q.box((0,0,h*(s+1)/2),(w,.082,.047),DEEP,.002)
        if gild:
            q.box((s*(w*.5-.026),-.041,h*.5),(.012,.023,h),OLDGOLD)
            q.box((0,-.041,h*(s+1)/2),(w,.021,.012),OLDGOLD)
    col=max(3,round(w/.171));step=w/col;up=step*.923
    # 相交菱格，在每个大格中心加短花枝。
    for i in range(-col,ceil(h/up)+1):
        for flip in [1,-1]:
            bottom=max(0,-i*step);top=min(w,(h/up-i)*step)
            if top-bottom<.052:continue
            x0=flip*(bottom-w*.5);x1=flip*(top-w*.5)
            z0=(i+bottom/step)*up;z1=(i+top/step)*up
            q.beam((x0,flip*.011,z0),(x1,flip*.011,z1),.024,.018,DEEP)
    for i in range(col+1):
        x=-w*.5+i*step
        q.box((x,0,h*.5),(.018,.044,h),RED)
        if i and i<col:
            for j in range(1,int(h/up)):
                z=j*up
                q.box((x,-.008,z),(.076,.043,.018),DEEP)
                if (i+j)%2==1:
                    q.box((x,.017,z),(.018,.047,.052),CIN)
                    if gild:q.rod((x,-.027,z),(x,-.041,z),.0137,OLDGOLD,7)
    return q
@lru_cache(None)
def lattice(w,h,door,opening,isvault):
    q=Mesh('五抹隔扇门' if door else '三抹槛窗')
    q.box((0,0,.083),(w,.394,.166),DEEP,.013)
    top=h-.679
    for z,d,ma in [(top,.117,DEEP),(h-.043,.085,CIN)]:q.box((0,0,z),(w,.264,d),ma,.013)
    for i in range(4):
        u=w*(i/4-.375);v=w/4-.008
        q.box((u+.5*v,0,h-.346),(.081,.195,.591),RED,.004)
        q.add(screen_work(v-.096,.466,False,True),T(u,0,h-.584))
        q.add(screen_work(v-.096,.466,False,True),T(u,.088,h-.584)@Ry(0))
        q.screen(u,.047,h-.582,v-.098,.461,ICE)
        for z in [h-.585,h-.112]:
            q.box((u,0,z),(v,.179,.032),RED)
        if opening and i in (1,2):continue
        nt=Mesh()
        for s in [-1,1]:
            nt.box((s*(v/2-.051),0,top*.5+.112),(.088,.173,top-.176),RED,.0078)
            nt.box((s*(v/2-.093),-.087,top*.5+.119),(.019,.019,top-.218),DEEP)
        z1=1.536 if door else 1.649
        nt.box((0,0,.812),(v-.12,.158,1.284),RED,.007)
        if door:
            for s in [-1,1]:
                nt.box((0,s*.085,.84),(v-.231,.047,.861),DEEP,.01)
                nt.box((0,s*.103,.839),(v-.32,.041,.751),RED,.015)
                for sy in [-1,1]:
                    nt.box((sy*(v/2-.144),s*.11,.845),(.024,.019,.817),OLDGOLD)
                nt.box((0,s*.093,1.433),(v-.183,.051,.078),RED)
            nt.box(((1 if i%2 else -1)*(v*.5-.137),-.114,1.502),(.153,.038,.187),BRASS,.008)
            nt.ball(((1 if i%2 else -1)*(v*.5-.137),-.154,1.513),.043,TYPEGOLD,10,5)
            nt.add(Mesh().torus((0,0,0),.087,.012,BRASS,18,6),T((1 if i%2 else -1)*(v*.5-.137),-.174,1.457)@Rx(pi/2))
        else:
            nt.box((0,0,.801),(v+.008,.688,1.591),BSH)
            nt.box((0,0,1.579),(v+.011,.72,.106),BLUE,.01)
            nt.screen(0,-.349,.228,v-.086,1.149,HUAB,light=.416)
        for z in [.246,.363,1.326,z1,top-.056] if door else [z1,top-.239,top-.056]:
            nt.box((0,0,z),(v-.066,.191,.068),CIN,.004)
            nt.box((0,-.098,z+.021),(v-.108,.013,.013),GOLD)
        H=top-.13-z1
        nt.add(screen_work(v-.212,H,door),T(0,-.019,z1+.042))
        nt.add(screen_work(v-.212,H,door),T(0,.07,z1+.042))
        nt.screen(0,.032,z1+.042,v-.206,H,ICE)
        q.add(nt,T(u,0,0))
    if opening:
        for side in [-1,1]:
            q.box((side*(w/4-.059),.53,1.776),(.129,1.13,3.258),RED,.012)
    return q
def pavement():
    q=Mesh('殿心 · 黑色金砖')
    q.cyl((0,0,.008),11.77,.018,FLOOR,216)
    for k in range(16):
        r0=.711+.69*k;r1=r0+.691
        q.torus((0,0,.026),r0,.0025,ST3,180,5,light=.39)
        n=max(6,round((r0+r1)*pi/.892))
        for j,a in seq(n,k*.44):
            q.rod(pol(r0,a,.024),pol(r1,a,.024),.003,ST3,5,light=.41)
    q.cyl((0,0,.025),.706,.006,ST3,80,light=.68)
    obj(q,life=[(37.17,66),(94.71,125)],group='祈年殿 · 殿心')
def dais():
    # 依据实物神台体量和仪器概貌表达，不在小神牌上编造题词。
    q=Mesh('神台 · 座与屏')
    for j in range(3):
        q.box((0,2.167,.124+j*.212),(5.47-j*.129,3.793-j*.121,.231),ST,.019)
    for i in range(3):
        q.box((0,.187-i*.331,.094*(3-i)),(1.919,.362,.191*(3-i)),ST,.019)
        for s in (-1,1):q.box((s*1.07,.187-i*.331,.096*(3-i)),(.221,.363,.209*(3-i)),ST,.015)
    def altar(th):
        q=Mesh('绣案')
        for s in (-1,1):
            q.box((s*.615,0,.276),(.12,.921,.551),BRONZE,.017)
            q.box((s*.627,0,.651),(.118,.938,.697),UMBER,.011)
        q.box((0,0,.971),(1.531,.992,.115),BRONZE,.014)
        q.box((0,0,1.049),(1.659,1.081,.055),OLDGOLD,.013)
        for j in range(3):
            x=(j-1)*.498
            q.cyl((x,0,1.063),.107,.12,BRONZE,14)
            q.lathe((x,0,1.118),[(.072,0),(.13,.102),(.132,.208),(.159,.264),(.159,.278),(.144,.28),(.121,.143)],BRONZE,19,smoothp=True)
            q.torus((x,0,1.344),.159,.011,OLDGOLD,20,5)
        return q
    for side in [0,1,-1,2,-2]:
        a=side*.22;x=1.343*side;y=3.23-.208*side**2
        p=Mesh();p.box((0,0,2.76),(1.41,.162,4.409),DARKGOLD,.024)
        p.screen(0,-.087,.729,1.283,3.954,CAIS,light=.443)
        for s in [-1,1]:
            p.box((s*.647,-.089,2.714),(.086,.092,4.337),GOLD,.01)
            p.box((s*.599,-.103,2.714),(.028,.074,4.312),OLDGOLD)
        for j in range(11):
            xx=(j-5)*.122;p.ball((xx,-.077,4.965+.15*cos(xx*3)),(.111,.066,.155),BRASS,9,5)
        q.add(p,T(x,y,0)@Rz(-a*1.2))
    for j in [0,-1,1]:
        q.add(altar(1),T(j*1.663,1.388+.28*abs(j),.697)@Rz(-j*.132))
    for side in [-1,1]:
        q.beam((side*1.11,-.746,.616),(side*1.11,.624,1.265),.096,.078,CIN,.015)
        for j in range(4):
            q.cyl((side*1.11,-.682+.373*j,.057+j*.187),.063,.573,CIN,12)
            q.ball((side*1.11,-.682+.373*j,.647+j*.187),.074,BRASS,10,6)
    obj(q,group='祈年殿 · 神台',**multi([39.03,100.22],.474,.65,stop=[66,125]))
