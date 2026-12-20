"""按李乾朗《帝王的国度》图 11—14 与实物正仰照片，区分上架及其内部的小木作。
梁高、弧径、暗层进深均为视觉估值。小木作在光绪重建后表现，早期构造只作远观的连续体。"""
from geom import *
from palette import *
from carvingmesh import mirror
def phases(t,d=.4,h=.4,first=37.2):
    return multi([first,t],d,h,stop=[66,125])
def table(q,z0,z1,r0,r1,a,b=0,ma=PANEL,repeat=(1,1)):
    u,v=repeat
    q.face([pol(r0,a,z0),pol(r0,b,z0),pol(r1,b,z1),pol(r1,a,z1)],ma,[(0,0),(u,0),(u,v),(0,v)])
def band(q,r,z,th,m,dr=.081,n=144):
    q.ring((0,0,z),r-dr,r,th,m,n,bev=min(.0067,th*.19))
def rim(q,ri,ro,z,ma,n=36,sections=4,h2=0):
    for i,a,b in span(n):
        for k in range(sections):
            t=lin(a,b,k/sections);v=lin(a,b,(k+1)/sections)
            q.face([pol(ro,v,z),pol(ro,t,z),pol(ri,t,z+h2),pol(ri,v,z+h2)],ma,[((k+1)/sections,0),(k/sections,0),(k/sections,1),((k+1)/sections,1)])
def bandarc(q,z,h,r1,r2,angle,m,faces=18,inner=0,tiles=1):
    q.ring((0,0,z),r1,r2,h,m,faces,-angle/2,angle/2,bev=min(.012,h*.222))
    if inner:q.lathe((0,0,z),[(r1-.0017,h*.96),(r1-.0017,h*.04)],inner,faces,-angle/2,angle/2,uv=(tiles,1))
def frame_above(radius):
    # 四根长柱间先架井口梁。承接的弧梁跨过四角，圆周等分十二，四长八短。
    for i,a in seq(4,.5):
        x=pol(radius,a,14.468);y=pol(radius,a+pi/2,14.468)
        q=Mesh('井口梁 %d'%(i+1))
        q.beam(x,y,.632,.764,TEAL,.017)
        tr=arcpos(radius/sqrt(2),a+pi/4,14.472)
        for e in [0,pi]:
            q.add(Mesh().screen(0,-.318,-.353,radius*sqrt(2)-.41,.701,HUAC),tr@Rz(e))
        q.add(Mesh().plane(0,0,-.385,radius*sqrt(2)-.43,.62,HUAB),tr)
        for s in [-1,1]:
            q.beam(x+Z*.362*s,y+Z*.362*s,.658,.039,TYPEGOLD)
        obj(q,group='祈年殿 · 四根井口梁',**phases(78.266+.075*i,.316,.84,35.81+.043*i))
        q=Mesh('弧形大梁 %d'%(i+1))
        for z,h,d,m,fig in [(14.833,.066,.36,CIN,None),(14.886,.059,.395,GOLD,None),(14.939,.561,.367,INDIGO,HUAC),(15.477,.049,.375,TYPEGOLD,None),(15.523,.091,.388,TEAL,None)]:
            bandarc(q,z,h,radius-d,radius+d,pi/2,m,48,fig,3)
            if fig:q.lathe((0,0,z),[(radius+d+.002,.014),(radius+d+.002,h-.014)],fig,48,-pi/4,pi/4,uv=(3,1))
        obj(q,Rz(a+pi/4),group='祈年殿 · 四根弧形梁',**phases(78.852+.114*i,.314,.71,36.112+.044*i))
    n=0
    for i,a in seq(12,.5):
        if i%3==1:continue
        n+=1
        q=Mesh('童柱 %02d'%n)
        q.cyl((0,0,15.598),.311,3.594,RED,48,bevel=.011)
        for z,h,c in [(15.595,.106,GOLD),(15.695,.113,TEAL),(15.803,.024,TYPEGOLD),(18.226,.029,GOLD),(18.251,.152,INDIGO),(18.399,.049,GOLD)]:
            q.ring((0,0,z),.292,.326,h,c,36)
        obj(q,arcpos(radius,a),group='祈年殿 · 八根童柱',**phases(79.541+.082*(n-1),.315,.845,36.44+.039*n))
    assert n==8
    for i,a in seq(12):
        q=Mesh('龙井上枋')
        for z,h,d,m,tx in [(18.37,.095,.386,TEAL,None),(18.46,.034,.381,TYPEGOLD,None),(18.488,.477,.369,INDIGO,HUAB),(18.958,.053,.382,GOLD,None),(19.,.161,.399,TEAL,None)]:
            bandarc(q,z,h,radius-d,radius+d,pi/6,m,13,tx)
        obj(q,Rz(a),group='祈年殿 · 内圈上枋',**phases(80.397+.025*i,.32,.622,36.823+.01*i))
def coffer():
    # 外间、中间与方井周缘。中间的格井是一间五格、进深两格，共 120 井。
    for j,(ro,ri,z0,z1,count) in enumerate([(11.9,8.135,5.943,6.093,60),(8.35,4.994,11.433,11.719,60),(7.376,4.966,17.682,17.977,48)]):
        q=Mesh(['外檐井格','中层格井 · 两进','内层井格'][j]);a=tau/count
        for k in range(2):
            r0,r1=lin(ro,ri,k/2),lin(ro,ri,(k+1)/2)
            h0,h1=lin(z0,z1,k/2),lin(z0,z1,(k+1)/2)
            table(q,h0,h1,r0,r1,a,ma=FLOW)
            for v,z in [(.064,-.058),(.026,-.109)]:q.beam(pol(r0,0,h0+z),pol(r0,a,h0+z),v,v*1.15,RED if v>.044 else GOLD)
        q.beam(pol(ro,0,z0-.034),pol(ri,0,z1-.034),.061,.106,TEAL)
        q.beam(pol(ro,0,z0-.092),pol(ri,0,z1-.092),.022,.023,GOLD)
        for i,az in seq(count):obj(q,Rz(az),**phases(95.851+j*.227+.115*abs(cos(az)),.314,-.241))
        q=Mesh('环枋金线')
        for z,c,s in [(z1-.04,TEAL,.095),(z1-.126,GOLD,.039),(z1-.153,RED,.041)]:
            q.torus((0,0,z),ri,s,c,144,8)
        obj(q,**phases(95.911+j*.226,.312,-.199))
def corbel(thick):
    # 两层叠涩斗栱。宽翘下沿灰绿，间以细青白昂，各自带两层穿枋。
    q=Mesh('绿昂' if thick else '蓝昂');a=.158 if thick else .054
    pine=CELADON if thick else LIGHTBLUE
    ink=DEEPJ if thick else NAVY
    for j,(r,z) in enumerate([(4.581,19.632),(3.822,20.159)]):
        W=a*(1. if not j else .917)
        for k in range(2):
            lead=r-.381*k;hei=z+.225*k
            w=W*(.953-.035*k);L=.681+.043*j
            begin=V(lead+.211,0,hei);end=V(lead-L,0,hei+.178)
            q.beam(begin,end,w,.134 if thick else .091,pine,.006)
            q.beam(begin-Z*(.072 if thick else .051),end-Z*(.072 if thick else .051),w*.678,.024,ink)
            for s in [-1,1]:
                q.beam(begin+Y*s*w*.472-Z*.061,end+Y*s*w*.472-Z*.061,.013,.023,PALE if thick else LIME)
            q.box(end+V(.099,0,.024),(.198,w*1.615,.176 if thick else .114),pine,.008)
            for s in (-1,1):
                mt=INDIGO if not thick else TEAL
                tmp=V(lead-.212,s*lead*.075,hei+.061)
                q.beam(V(lead-.214,0,hei+.075),tmp,.07,.119,mt,.004)
                q.beam(V(lead-.214,0,hei+.022),tmp-Z*.048,.058,.026,LIGHTBLUE)
                q.box(tmp+Z*.072,(.113,.11,.10),mt,.006)
                q.box(tmp+Z*.131,(.117,.126,.023),CELADON)
            q.box(end+V(.073,0,-.097),(.132,w*1.039,.022),ink)
            for x,h,rw in [(.027,.013,.79),(.056,.026,.987),(.125,.02,.74)]:
                q.box(end+V(x,0,.047),(.026,w*1.648,h),GOLD if thick else BLITE)
            q.box(end+V(.151,0,.16),(.112,.235 if thick else .094,.114),CIN,.009)
            q.box(end+V(.158,0,.217),(.165,.241 if thick else .118,.015),GOLD)
        if thick:
            q.beam(V(r+.145,0,z-.109),V(r-.831,0,z+.082),.233,.074,CELADON,.009)
            q.beam(V(r+.061,0,z-.159),V(r-.746,0,z+.001),.069,.018,DEEPJ)
    return q
def interior():
    with place(group='祈年殿 · 藻井'):
        coffer()
        with place(S(.898,.898,1)): _painted()
def _painted():
        # 斗栱口外十二段，四长八短柱头延伸至同一圆环，金线收边。
        for i,a in seq(12,.5):
            q=Mesh('红柱头 · 如意云')
            r=4.762
            q.cyl((r,0,18.748),.241,1.239,BROCADE,36,uv=(1,1.32))
            for z,hh,d,m in [(19.132,.053,.247,GOLD),(19.177,.061,.257,INDIGO),(19.234,.024,.256,TYPEGOLD),(19.771,.044,.247,INDIGO),(19.81,.069,.258,TEAL)]:
                q.ring((r,0,z),.201,d,hh,m,36)
            q.box((r+.091,0,18.753),(.671,.416,.181),CELADON,.016)
            q.box((r+.092,0,18.64),(.492,.314,.013),DEEPJ)
            q.box((r+.091,0,18.81),(.7,.454,.079),TYPEGOLD,.011)
            obj(q,Rz(a),**phases(96.316+i*.013,.326,-.212))
        q=Mesh('井口环壁')
        for z,r,h,d,c,tx in [(19.024,5.04,.211,.57,RED,None),(19.221,5.05,.521,.38,CIN,SHAPED),(19.768,4.502,.31,.416,RED,None),(20.056,4.092,.36,.636,DEEP,None),(20.4,3.598,.478,.667,RED,None)]:
            q.ring((0,0,z),r,r+d,h,c,168)
            if tx:q.lathe((0,0,z),[(r-.002,h),(r-.002,0)],tx,192,uv=(24,1))
            q.torus((0,0,z),r,.027,GOLD,168,7)
        for r,z,ma in [(4.604,19.741,CIN),(4.12,20.02,RED),(3.786,20.269,RED),(3.397,20.484,RED),(3.065,20.774,RED)]:
            band(q,r+.19,z,.153,ma,.255)
            band(q,r+.17,z-.013,.018,OLDGOLD,.023)
            band(q,r+.149,z+.141,.036,TEAL,.213)
        rim(q,4.776,5.885,18.996,HUAC,12,11,.055)
        obj(q,**phases(96.367,.39,-.257))
        for j in range(2):
            q=corbel(j==0)
            for i,a in seq(36,.5):
                if (i%3==1)!=(j==0):continue
                obj(q,Rz(a),**phases(96.812+.071*j+.162*(1+sin(a)),.417,-.391))
        for j,(ro,ri,z0,z1) in enumerate([(3.237,2.445,20.779,21.299),(2.445,1.805,21.299,21.859),(1.805,1.327,21.859,22.139)]):
            q=Mesh('格井 · 第%d圈'%(j+1));a=tau/36
            table(q,z0,z1,ro,ri,a,ma=PANEL)
            q.beam(pol(ro,0,z0-.014),pol(ri,0,z1-.014),.041,.059,DEEPJ,.003)
            q.beam(pol(ro,0,z0-.05),pol(ri,0,z1-.05),.011,.02,BRASS)
            q.beam(pol(ro,0,z0-.021),pol(ro,a,z0-.021),.045,.062,TEAL,.004)
            q.beam(pol(ro,0,z0-.057),pol(ro,a,z0-.057),.018,.017,TYPEGOLD)
            q.ball(pol(ro,0,z0-.067),(.069,.064,.046),OLDGOLD,9,6)
            for i,a in seq(36):obj(q,Rz(a),**phases(97.465+j*.258+i*.007,.353,-.27))
        q=Mesh('小井与明镜座')
        rim(q,1.061,1.352,22.085,PALMETTE,18,11,.005)
        for r,z,w,c in [(1.34,22.084,.024,TEAL),(1.312,22.07,.011,GOLD),(1.08,22.082,.021,BRASS),(1.037,22.09,.034,INDIGO),(1.041,22.11,.011,TYPEGOLD)]:
            q.torus((0,0,z),r,w,c,168,8)
        for r,z,w,h,ma in [(1.19,22.096,.114,.24,INDIGO),(1.067,22.291,.181,.169,CIN),(.919,22.447,.177,.163,TEAL),(.776,22.591,.18,.145,RED)]:
            band(q,r,z,h,ma,w)
            band(q,r,z,.018,GOLD,.019)
        for i,a in seq(12):
            for j in range(3):
                p=pol(1.126-j*.177,a,22.14+j*.152);e=pol(.876-j*.173,a,p[2]+.062)
                q.beam(p,e,.055,.055,CELADON,.006)
                q.beam(p-.03*Z,e-.03*Z,.031,.014,INDIGO)
                q.box(e,(.064,.064,.076),GOLD,.006,a)
                d=pol(.97-j*.173,a,p[2]+.118)
                q.box(d,(.119,.153,.091),TEAL,.012,a)
                q.box(d+.035*Z,(.11,.169,.019),GOLD,.003,a)
            q.rod(pol(.524,a,22.621),pol(.8,a,22.47),.01,GOLD,8)
        q.cyl((0,0,22.649),.757,.103,CELADON,116)
        q.torus((0,0,22.627),.546,.0133,TYPEGOLD,192,11)
        obj(q,**phases(98.481,.542,-.341))
        obj(mirror(),T(0,0,22.647),lod=24.8,**phases(98.937,.827,-.527,38.2))
