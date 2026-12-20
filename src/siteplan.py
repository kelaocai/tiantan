from rect import *
# 北端祈谷坛殿心为局部坐标原点。以丹陛桥实际长度控制南北两坛间距。
from measures import *
def walkway(q,x,y,w,d,h=.015,m=ROAD,rep=4):
    q.plane(x,y,h,w,d,m,(w/rep,d/rep))
@lru_cache(None)
def simple_hall(n=5,w=24.,d=10.,h=5.4,ma=BLUE,gate=False):
    q=Mesh('门庑')
    q.box((0,0,.235),(w+3.7,d+3.1,.49),ST2,.041)
    q.box((0,0,.51),(w+3.86,d+3.19,.161),ST,.021)
    if not gate:
        q.box((0,.283,h*.419+.42),(w-.783,d-1.45,h*.83),WALL)
        q.box((0,.332,.999),(w-.481,d-1.47,.843),BSH if ma==BLUE else BASE)
    for s in [-1,1]:
        for i in range(4):
            q.box((0,s*(d*.5+1.416+.353*i),.081*(4-i)),(w*.49,.414,.162*(4-i)),ST2)
    for i in range(n):
        u=w/n
        x=(i+.5)*u-w*.5
        if not gate or (abs(i-(n-1)*.5)>1.01):
            q.box((x,-d/2+.632,.5+h*.394),(u*.991,.281,h*.734),DEEP)
            for j in range(4):
                p=x+u*((j+.5)*.25-.5)
                q.box((p,-d/2+.468,h*.34+.557),(u*.243,.139,h*.657),RED)
                q.screen(p,-d*.5+.389,h*.31+.57,u*.208,h*.347,GRID)
                for z in [.098,.271,.652]:q.box((p,-d*.5+.368,h*z+.54),(u*.204,.062,.033),GOLD)
        for s in [-1,1]:
            sign=Rz(pi if s>0 else 0)
            q.add(Mesh().screen(x,-d*.5-.124,h-.85,u-.12,.61,HUAC,(2,1)),sign)
            for k in range(3):
                xx=x+(k-1)*u/3
                for j in range(3):
                    q.box((xx,s*(d*.5+.16*j),h-.01+j*.218),(.572+.218*j,.466,.185),INDIGO if j%2 else TEAL)
                    q.box((xx,s*(d*.5+.166*j),h+.091+j*.218),(.659+.22*j,.5,.039),GOLD)
    for i in range(n+1):
        x=(i-n*.5)*w/n
        for s in [-1,1]:
            q.cyl((x,s*d*.5,.572),.253,h-.551,RED,14)
            q.cyl((x,s*d*.5,.582),.39,.26,ST,12)
    q.box((0,0,h-.466),(w+.27,d+.18,.887),INDIGO)
    q.box((0,0,h+.478),(w+1.96,d+1.533,.414),DEEP)
    q.add(hip(w*.5+2.12,d*.5+1.926,min(5.776,d*.419),ma),T(0,0,h+.946))
    return q
@lru_cache(None)
def wall(lenx,h,ma=BLUE):
    q=Mesh('连檐坛墙')
    q.box((0,0,h*.47-.035),(lenx,1.029,.94*h+.109),WALL,uv=(max(1.,lenx/7),1))
    q.box((0,0,.31),(lenx,1.16,.666),BASE,uv=(lenx/3,.61))
    q.box((0,0,h-.177),(lenx,1.216,.292),DEEP)
    for s in [-1,1]:
        q.beam((-lenx/2,s*.629,h-.136),(lenx/2,s*.629,h-.136),.071,.086,ma)
        side=Mesh('瓦沿')
        side.box((0,0,0),(lenx,.855,.118),ma)
        q.add(side,T(0,s*.36,h+.038)@Rx(-s*.476))
        q.rod((-lenx/2,s*.744,h-.148),(lenx/2,s*.744,h-.148),.086,RIB[ma],7)
    q.rod((-lenx/2,0,h+.268),(lenx/2,0,h+.268),.143,RIB[ma],8)
    if lenx<106:
        for i in range(round(lenx/.322)):
            x=i*.322-lenx/2+.12
            for s in [-1,1]:q.rod((x,s*.756,h-.131),(x,0,h+.272),.076,RIB[ma],5)
    return q
def wallLine(a,b,h=3.75,ma=BLUE,**kwargs):
    p=V(a);v=V(b)-p
    obj(wall(round(hypot(*v[:2]),4),h,ma),T(p+v*.5)@Rz(atan2(v[1],v[0])),**kwargs)
@lru_cache(None)
def archgate(ma=BLUE):
    q=Mesh('三券门')
    w=16.98;h=5.16;d=3.16
    for a,b in [(-w*.5,-6.25),(-3.35,-1.77),(1.77,3.35),(6.25,w*.5)]:
        q.box(((a+b)*.5,0,h*.5),(b-a,d,h),WALL)
        q.box(((a+b)*.5,0,.344),(b-a,d+.167,.685),ST3)
    for x,r,z in [(-4.8,1.45,2.232),(0,1.77,2.671),(4.8,1.45,2.232)]:
        for u in range(20):
            a=u*pi/20;b=(u+1)*pi/20
            for sy in [-1,1]:
                yy=sy*d*.5
                p0=V(x+r*cos(a),yy,z+r*sin(a));p1=V(x+r*cos(b),yy,z+r*sin(b))
                q.face([p0,p1,V(p1[0],yy,h),V(p0[0],yy,h)],WALL)
                q.beam(p0+Y*sy*.07,p1+Y*sy*.07,.208,.182,ST2)
            q.face([p0,p1,p1-Y*d,p0-Y*d],ST2)
        for sx in [-1,1]:
            for sy in [-1,1]:
                q.box((x+sx*r,sy*(d/2+.069),z*.5),(.196,.198,z),ST)
        if x!=0:q.box((x,0,1.319),(r*1.991,.297,2.638),DEEP)
    q.box((0,0,h+.045),(w+.43,d+.52,.282),RED)
    q.add(hip(9.27,2.216,1.082,ma),T(0,0,h+.361))
    return q
@lru_cache(None)
def linggate(wide=False):
    q=Mesh('棂星门')
    w=4.41 if wide else 3.414
    h=5.76 if wide else 5.22
    for sign in (-1,1):
        x=w*sign*.5
        q.box((x,0,h*.5),(.467,.474,h),ST,.016)
        q.box((x,0,.23),(1.063,1.765,.462),ST2,.043)
        q.box((x,0,h-.223),(.617,.616,.244),ST,.034)
        q.lathe((x,0,h-.113),[(.311,0),(.362,.214),(.301,.386),(.098,.497),(0,.605)],ST,12)
        for s in [-1,1]:
            q.box((x,s*.491,.773),(.486,.433,.764),ST,.023)
            q.rod((x-.277,s*.542,1.09),(x+.277,s*.542,1.09),.23,ST,14)
            q.rod((x-.284,s*.55,1.09),(x+.284,s*.55,1.09),.161,ST2,12)
        q.box((x,0,h-.78),(.582,.585,.489),ST2,.012)
    q.box((0,0,h-1.43),(w+.5,.426,.42),ST,.019)
    q.box((0,0,h-.981),(w-.267,.245,.628),ST2,.014)
    q.box((0,0,h-.635),(w+1.46,.45,.244),ST,.021)
    q.box((0,0,h-.522),(w+1.586,.538,.099),ST,.012)
    q.add(Mesh().cyl((0,0,0),.611,.241,ST,32),T(0,.12,h-.652)@Rx(pi/2))
    q.screen(0,-.238,h-1.277,w-.62,.456,ST4,(4,1))
    return q
def mural(q,r,h,g,ma=BLUE,th=.88):
    h-=.196
    q.lathe((0,0,0),[(r-th/2,-.16),(r+th/2,-.16),(r+th/2,h-.316),(r-th/2,h-.316),(r-th/2,-.16)],WALL,7,-g/2,g/2,uv=(1,1))
    q.ring((0,0,-.01),r-.484,r+.484,.42,BASE,7,-g/2,g/2)
    for z,w,t,m in [(h-.394,1.02,.137,DEEP),(h-.286,1.286,.159,ma),(h-.126,.845,.125,ma),(h,.34,.196,RIB[ma])]:
        q.ring((0,0,z),r-.5*w,r+.5*w,t,m,7,-g/2,g/2)
    k=round(g*r/.267)
    for i in range(k):
        a=g*((i+.5)/k-.5)
        for s in [-1,1]:
            q.rod(pol(r+s*.711,a,h-.189),pol(r,a,h+.069),.065,RIB[ma],6)
def courtyard():
    with place(group='祈谷坛 · 砖城与配殿'):
        q=Mesh('祈谷坛院落')
        q.box((0,-22.7,-1.61),(158,187.5,3.18),BASE,uv=(30,.6))
        walkway(q,0,-22.7,157.947,187.46,-.013,ROAD,4.79)
        for sx in (1,-1):
            walkway(q,35.5*sx,0,69.58,5.29,.026,PAVE)
            walkway(q,35.5*sx,0,69.58,1.56,.032,ST2,2)
        for y in [(-116.448-32)*.5,47.3]:
            l=85 if y<0 else 46.74
            walkway(q,0,y,9.632,l,.033,PAVE)
            walkway(q,0,y,2.242,l,.041,ST2,1.94)
            for x in [-4.86,4.86]:walkway(q,x,y,.26,l,.037,ST2)
        obj(q)
        for s in [-1,1]:
            wallLine((s*78.66,8.25,0),(s*78.66,70.68,0),4.63,GREEN)
            wallLine((s*78.66,-8.25,0),(s*78.66,-116.45,0),4.63,GREEN)
            for y in [-116.42,70.53]:wallLine((s*8.25,y,0),(s*78.68,y,0),4.63,GREEN)
            obj(archgate(GREEN),T(s*78.66,0,-.085)@Rz(s*pi/2))
            obj(simple_hall(9,41.31,9.11,6.518,BLUE),T(s*61.338,-33.204,.012)@Rz(-s*pi/2),life=(51,125))
            obj(simple_hall(9,41.31,9.11,6.518,GREEN),T(s*61.338,-33.204,.012)@Rz(-s*pi/2),life=(-1,51))
            obj(simple_hall(7,31.42,8.762,6.074,GREEN),T(s*61.33,31.71,0)@Rz(-s*pi/2),life=(-1,51))
        for y in (-116.28,70.51):obj(archgate(GREEN),T(0,y,0))
        obj(simple_hall(5,29.5,10.88,7.22,BLUE,True),T(0,-85.66,.036),name='祈年门')
        for sx in (-1,1):wallLine((sx*14.416,-85.66,.019),(sx*78.67,-85.66,.019),3.21,GREEN)
        obj(simple_hall(5,25.0,12.51,6.54,BLUE),T(0,94.43,0),name='皇乾殿',life=(29,125))
        q=Mesh('皇乾殿前院')
        q.box((0,93.08,-1.474),(86,45.71,2.935),ST2)
        walkway(q,0,93.08,86,45.71,0)
        obj(q)
        for s in (-1,1):
            wallLine((s*42.67,70.38,0),(s*42.67,115.9,0),3.98,GREEN)
        wallLine((-42.8,115.9,0),(42.8,115.9,0),3.98,GREEN)
        from gallery import gallery
        gallery(simple_hall,wallLine,hip)
def vault():
    # 泰神殿五开间庑殿顶。图纸未给出此处长宽和精确坐标，取示意尺度。
    with place(T(0,VAULT-23.8,0),group='嘉靖九年 · 天库',life=(15.26,19.95)):
        obj(simple_hall(5,17.2,7.53,5.14,GREEN),name='泰神殿 · 五开间',motion=Track([(15.36,T(0,0,-7.21)),(17.97,I),(19.69,I),(19.95,T(0,0,-9.75))]))
    with place(T(0,VAULT,0),group='皇穹宇 · 圆院',life=(19.95,125)):
        rr=ECHO_R;opening=asin(8.31/rr)
        n=68
        ground=Mesh('青砖地')
        walkway(ground,0,0,71,71,-.012,ROAD)
        walkway(ground,0,-15.1,4.15,34.86,.001,ST2)
        # 南阶外由北至南排石，第三块中心取圆垣几何中心。
        # 甬路共十八块。第三块为三音石，远端第十八块为对话石。
        # 末十五块的进深暂无逐块测绘表，按院内可用的距离不等分，南门槛留空。
        lengths=[PATH_D]*3
        rel=[1.24,1.35,1.42,1.77,1.99,1.73,1.61,2.,1.79,1.9,1.87,1.81,1.9,1.81,1.727]
        lengths.extend(a*(26.09-.5*PATH_D)/sum(rel) for a in rel)
        y0=2.5*PATH_D
        for k,step in enumerate(lengths):
            label=('第一音石','第二音石','三音石')[k] if k<3 else ('对话石' if k==17 else '甬道石板 %02d'%(k+1))
            stone=Mesh(label)
            stone.box((0,y0-step*.5,.004),(1.679,step-.009,.029),ST if k!=2 else ST2,.006)
            obj(stone,**df(20.397+.025*k,.473,-.17))
            y0-=step
        assert abs(y0+26.09)<1e-6
        obj(ground)
        for s in [-1,1]:
            for colo,dates0 in [(GREEN,(20,58.92)),(BLUE,(58.92,125))]:
                with place(life=dates0):obj(simple_hall(5,16.879,6.521,4.734,colo),T(s*19.85,-5.787,0)@Rz(-s*pi/2),**df(21.833,.686,-4.634))
        for era,ma,dur in [(0,GREEN,(20.,58.84)),(1,BLUE,(58.84,125))]:
            with place(life=dur):
                g=(tau-opening*2)/n
                q=Mesh('回音壁');mural(q,rr,ECHO_H,g,ma,ECHO_W)
                for i in range(n):
                    a=-pi/2+opening+(i+.5)*g
                    t=21.42+abs(i-n*.5)*.061
                    obj(q,Rz(a),**df(t,.52,-3.68))
                obj(archgate(ma),T(0,-rr+1.216,-.22),**df(23.642,.731,-5.834))
        with place(T(0,V_OFFSET,0)):
            platform(2,PLINTH_R,PLINTH_H,0,kind='vault',t=19.326,detail=1)
            q=Mesh('殿座贴地砖')
            q.cyl((0,0,PLINTH_H-.092),7.17,.094,ST2,112)
            obj(q,**df(20.114,.447,-.476))
            with place(T(0,0,PLINTH_H)):
                for i,a in seq(8,.5):
                    tf=arcpos(6.254,a)
                    for r in [6.254,3.652]:
                        obj(postbase(.35),arcpos(r,a),**df(20.569,.383,.197))
                        obj(column(.35,5.23),arcpos(r,a),**df(20.67+i*.069,.371,.831))
                    t=21.055+i*.061
                    a=pi*.25*i-pi/2;tf=arcpos(6.254*cos(pi/8),a)
                    q=Mesh('格心与灰砖围护')
                    if i==0:q.add(panel(4.431,4.16,True,True))
                    elif i in (1,7):q.add(panel(4.433,4.16,False,False))
                    else:
                        q.ring((0,0,.013),5.63,6.434,4.142,BASE,16,-pi/8,pi/8,uv=(1,1))
                        q.ring((0,0,.015),5.65,6.541,.442,ST3,16,-pi/8,pi/8)
                        tf=Rz(a)
                    obj(q,tf,**df(t,.496,-.82))
                    q=Mesh('双层彩枋')
                    for j in range(2):
                        z=4.084+j*.535
                        q.ring((0,0,z),5.72,6.353,.54,TEAL,16,-pi/8,pi/8)
                        q.lathe((0,0,0),[(6.368,z+.022),(6.368,z+.51)],HXD if j==0 else HXW,38,-pi/8,pi/8,uv=(2,1))
                        q.ring((0,0,z+.502),5.681,6.441,.056,GOLD,16,-pi/8,pi/8)
                    q.lathe((0,0,0),[(6.475,4.53),(6.475,4.705)],HXRED,48,-pi/8,pi/8,uv=(3,1))
                    q.ring((0,0,4.519),6.33,6.483,.014,GOLD,33,-pi/8,pi/8)
                    q.ring((0,0,4.699),6.33,6.483,.014,GOLD,33,-pi/8,pi/8)
                    for ig in [-1]:
                        q.lathe(pol(6.36,pi/8*ig,4.125),[(.24,0),(.24,.361)],HXU,24,-pi/2,pi*1.5)
                    obj(q,Rz(a),**df(t+.284,.473,.64))
                for i,a in seq(40):
                    obj(bracket(),arcpos(6.172,a,5.17)@S(.733,.84,.791),**df(21.858+i*.009,.341,.41))
                for era,ma,dur,roofs in [(0,GREEN,(20,58.996),[(7.8,5.25,6.397,8.13,1.41,32,6),(6.38,1.04,10.49,13.458,1.95,32,5)]),(1,BLUE,(58.86,125),[(VAULT_D/2,1.005,6.397,VAULT_H-PLINTH_H+.083-.72*(1.47+2.237),2.01,32,6)])]:
                    with place(group='皇穹宇 · '+['明代重檐','清代单檐'][era],life=dur):
                        if era==0:
                            q=Mesh('重檐围板')
                            q.ring((0,0,7.927),4.765,5.278,2.061,TEAL,80)
                            q.lathe((0,0,0),[(5.29,8.24),(5.29,9.601)],HUAC,96,uv=(14,1))
                            q.torus((0,0,9.898),5.482,.24,RED,96,8)
                            obj(q,**first(22.477,58.668,.47,.44,.32))
                        for l,data in enumerate(roofs):
                            q=Mesh('皇穹宇攒尖顶')
                            q.add(deck(data));q.add(tiles(data,ma,0.,1.,True));q.add(eaves(data))
                            for i,a in seq(data[-2]):
                                p=abs(i-16)/16
                                if era==0:
                                    obj(q,Rz(a-pi/2),**first(21.943+.85*l+.65*p,58.922-.588*l-.739*p,.495,.418,.36))
                                else:
                                    obj(q,Rz(a-pi/2),**df(58.814+1.597*p,.548,.593))
                        top=roofs[-1][3]
                        tf=T(0,0,top-.083)@S(.72)
                        ob=Mesh('皇穹宇宝顶');ob.add(lotusseat());ob.add(gilded(),T(0,0,1.47))
                        if era==0:obj(ob,tf,**first(23.69,57.41,.723,.543,.312))
                        else:obj(ob,tf,**df(60.658,.683,.846))
                obj(tablet(HQB,1.63,1.659),T(0,-7.586,4.851)@Rx(-.053),life=(115,125))
def gates():
    for era,(r,l,ih,oh,iw,ow),dur,start in [(0,WEI_M,(14.93,41),16.72),(1,WEI_Q,(41,125),41.976)]:
        with place(T(0,ROUND,0),group='圜丘坛 · 壝墙与棂星门',life=dur):
            for i,az in seq(4):
                with place(Rz(az)):
                    g0=asin((8.23 if i==0 or era else 2.674)/r)
                    g1=asin((8.23 if (i+1)%4==0 or era else 2.674)/r)
                    n=21;g=(pi/2-g0-g1)/n
                    q=Mesh('圜丘内壝')
                    mural(q,r,ih,g,GREEN if not era else BLUE,iw)
                    for j in range(n):
                        angle=-pi/2+g0+(j+.5)*g
                        obj(q,Rz(angle),**df(start-.75+.026*j,.62,-ih-.05))
                    width=8.013 if i==0 or era else 2.687
                    for s in (-1,1):
                        q=wall(round(l-width,4),oh-.411,GREEN if not era else BLUE)
                        obj(q,T(s*(l+width)*.5,-l,0)@S(1,ow/1.029,1),name='圜丘外壝',**df(start-.73,.75,-oh-.055))
                    for j,y in enumerate((r,l)):
                        for k in range(-1,2):
                            if k!=0 and not era and i!=0: continue
                            # 南北居中神门较高，另两座朝向东侧者略高；门高差示意。
                            rank=(1. if not k or i%2 else (.984 if (k>0)==(i==0) else .926))
                            obj(linggate(k==0),T(k*5.253,-y,.006)@S(1,1,rank),name='棂星门 · '+('内' if not j else '外')+'壝'+'南东北西'[i]+'向'+str(k+2),**df(start+.91*j+.234*(k+1)+i*.168,.531,-5.89))
def route():
    # 连接南北两坛，南低北高
    with place(group='天坛 · 南北轴线'):
        q=Mesh('丹陛桥 · 360米')
        def slab(x,w,z,ma):
            q.face([(x-w*.5,-476.45,z-1.7),(x+w*.5,-476.45,z-1.7),(x+w*.5,-116.45,z),(x-w*.5,-116.45,z)],ma,[(0,0),(w/3.24,0),(w/3.24,108),(0,108)])
        slab(0,29.0,0,ROAD);slab(0,2.288,.077,ST2)
        for s in (-1,1):
            slab(14.237*s,.54,.043,ST2);slab(5.51*s,3.4,.051,PAVE)
            # 桥下的横向券道，示意高度随路面位置平顺过渡。
            x=14.499*s
            def high(y):return (y+116.45)/360.*1.7
            cy=-274.63;rad=1.47;cz=-2.871
            for u,v in [(-476.45,cy-rad),(cy+rad,-116.45)]:
                q.face([(x,u,high(u)),(x,u,-4.36),(x,v,-4.36),(x,v,high(v))],MASON,[(0,0),(0,1),((v-u)/4,1),((v-u)/4,0)])
            for j in range(24):
                a,b=j*pi/24,(j+1)*pi/24
                def corner(ang):return V(x,cy+rad*cos(ang),cz+rad*sin(ang))
                u,v=corner(a),corner(b)
                q.face([u,v,(x,v[1],high(v[1])),(x,u[1],high(u[1]))],MASON)
                q.beam(u,v,.244,.205,ST3 if j%3 else ST2,.005)
                if s>0:q.face([u,v,v-X*28.998,u-X*28.998],MASON,light=.47)
            for side in (-1,1):
                y=cy+rad*side
                q.box((x,y,-3.59),(.279,.216,1.543),ST2,.011)
                if s>0:q.box((0,y+.109*side,-3.59),(28.98,.212,1.478),MASON)
            for t in range(9):
                x0=s*(14.48+t*1.952);x1=s*(14.48+(t+1)*1.952)
                z0=-4.272+t*1.512/9;z1=z0+1.512/9
                q.face([(x0,cy-1.64,z0),(x1,cy-1.64,z1),(x1,cy+1.64,z1),(x0,cy+1.64,z0)],ROAD)
                for side in (-1,1):
                    y=cy+1.671*side
                    q.box(((x0+x1)*.5,y,(z0-2.348)*.5),(1.954,.31,-2.279-z0),MASON)
                    q.box(((x0+x1)*.5,y,-2.288),(1.969,.381,.107),ST2)
        q.plane(0,cy,-4.275,29,2.953,PAVE,(10,1))
        obj(q)
        # 坛域轮廓按图五比例布置。未取得逐段测绘坐标的曲线取四分之一圆过渡。
        def walls(north,south,x0,x1,r,depth,ma):
            base=-2.681
            for j,(edge,cx,sgn) in enumerate(((x0,x0+r,-1),(x1,x1-r,1))):
                wallLine((sgn*8.336,north,base),(cx,north,base),depth,ma)
                wallLine((sgn*8.336,south,base),(edge,south,base),depth,ma)
                wallLine((edge,south,base),(edge,north-r,base),depth,ma)
                for k in range(24):
                    def point(a):return (cx+sgn*r*sin(a),north-r+r*cos(a),base)
                    wallLine(point(k*pi/48),point((k+1)*pi/48),depth,ma)
        for y,label in ((NORTH,'北天门'),(SOUTH,'昭亨门')):
            obj(archgate(BLUE),T(0,y,-2.676),name=label)
        walls(NORTH,SOUTH,XW,XE,276,5.454,GREY)
        walls(NORTH+242,NORTH+242-1657,-1056.,647.,421,4.08,GREY)
        for y in (NORTH+242,NORTH+242-1657):
            wallLine((-8.35,y,-2.681),(8.35,y,-2.681),4.08,GREY)
        for y,life in [(VAULT,(0,19.94)),(BRIDGE_S,(19.94,125))]:
            with place(life=life):
                obj(archgate(BLUE),T(0,y,-1.734),name='成贞门' if y==BRIDGE_S else '旧南天门')
                for edge in [XW,XE]:
                    wallLine((copysign(8.336,edge),y,-2.681),(edge,y,-2.681),5.454,GREY)
        q=Mesh('圜丘坛院落')
        q.box((0,(SOUTH-484.75)*.5,-1.42),(336,-484.75-SOUTH,2.79),EARTH,uv=(43,69))
        walkway(q,0,ROUND,2*WEI_Q[1],2*WEI_Q[1],-.017,ROAD,4.86)
        walkway(q,0,ROUND,328.714,7.98,-.009,PAVE,3.43)
        walkway(q,0,(SOUTH-496)*.5,9.52,-496-SOUTH,-.008,PAVE,3.703)
        walkway(q,0,(SOUTH-496)*.5,2.334,-496-SOUTH,-.001,ST2,2.517)
        obj(q,life=(15,125))
        # 西面斋宫的院落作远景体量。
        for sx,sy in [(-226,-393),(119,-605),(173,-741)]:
            with place(T(sx,sy,-1.721),group='坛域 · 附属院落'):
                w,d=(39,55) if sx<0 else (26,31)
                q=Mesh('院地')
                q.box((0,0,-.71),(w*2,d*2,1.36),ROAD,uv=(13,16));obj(q)
                for k in (-1,1):
                    wallLine((k*w,d,0),(k*w,-d,0),3.41,GREY)
                    wallLine((-w,d*k,0),(w,d*k,0),3.41,GREY)
                    obj(simple_hall(5,20.,8.,4.72,GREEN),T(k*(w-6),0,0)@Rz(-k*pi/2))
                obj(simple_hall(5,24.,10.,5.5,BLUE),T(0,d-9,0))
def site():
    courtyard();route();gates();vault()
    q=Mesh('地表')
    hole=-274.63
    for lo,hi,x1,x2 in [(-3000,hole-1.675,-3000,3000),(hole+1.675,3000,-3000,3000),(hole-1.675,hole+1.675,-3000,-32.),(hole-1.675,hole+1.675,32.,3000)]:
        q.plane((x1+x2)*.5,(lo+hi)*.5,-2.773,x2-x1,hi-lo,GRASS,((x2-x1)/19.355,(hi-lo)/19.355))
    obj(q,group='地景 · 林野')
