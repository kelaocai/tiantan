"""两种比例分开处理。明代四郊是礼制方位图，外坛墙与内坛墙则跟随三维机位。
不画出没有建模或定测依据的先农坛街巷和殿宇。
"""
from math import sin,cos,pi,tau
from lettering import *
from measures import *
# 画宫城之意，不作北京历史测绘图。
@lru_cache(1)
def orient():
    S=1716;o=S//2
    img=Image.new('RGBA',(S,S))
    d=ImageDraw.Draw(img)
    def point(x,y):return tuple(round(q+o) for q in (x,y))
    def line(x,y,u,v,z=2,a=126,c=BRIGHT):
        d.line((*point(x,y),*point(u,v)),fill=c+(a,),width=z)
    def out(x0,y0,x1,y1,z=2,a=163,c=BRIGHT,fc=None):
        d.rectangle((*point(x0,y0),*point(x1,y1)),outline=c+(a,),width=z,fill=fc)
    for j in [737,746,625,524,455,290]:
        d.ellipse((*point(-j,-j),*point(j,j)),outline=GILT+((121 if j in (737,746) else 55),),width=2)
    for i in range(144):
        a=i*tau/144
        r=698 if not i%12 else 706 if not i%3 else 719
        line(r*cos(a),r*sin(a),736*cos(a),736*sin(a),4 if not i%3 else 2,114)
    for i in range(8):
        a=i*pi/4
        line(436*cos(a),436*sin(a),731*cos(a),731*sin(a),2,82)
    for k in [-1,1]:
        for j in range(6):
            for u in range(7):
                x=k*(211+23*j);y=(u-3)*72
                line(x,y-19,x,y+19,2,74,LT)
        for j in range(9):line(196*k,(j-4)*61,358*k,(j-4)*61,2,112)
    out(-379,-304,379,304,4,193)
    out(-370,-296,370,296,2,123)
    out(-181,-252,181,255,4,221)
    out(-168,-241,168,241,2,157)
    out(-111,-186,111,182,3,197)
    for i in [-1,1]:
        for j in [-1,0,1]:
            x=379*i;y=j*175
            out(x-17,y-31,x+17,y+31,3,216,BRIGHT,(31,47,52,225))
            line(x-6,y-18,x+6,y-18,3,170);line(x-6,y+18,x+6,y+18,3,170)
        for j in [0,1,-1]:
            x=229*j;y=304*i
            out(x-36,y-16,x+36,y+16,3,228,BRIGHT,(31,47,52,235))
            out(x-17,y-6,x+17,y+6,2,205)
        for j in range(4):
            x=138*i;y=-147+96*j
            out(x-13,y-24,x+13,y+24,2,181)
        for y,r in [(162,43),(117,56),(71,39)]:
            out(-r,i*y-14,r,i*y+14,2,163,BRIGHT,(171,86,47,122))
        line(0,i*177,0,i*727,2,146)
        line(i*195,0,i*720,0,2,146)
        line(0,i*177,0,i*309,7,141)
    for p in (-1,1):
        for q in (-1,1):
            xx=p*395;yy=q*322
            line(xx,yy,xx-p*51,yy,3,192)
            line(xx,yy,xx,yy-q*51,3,192)
    return img
def directions(c,s,t):
    l=t-SHOT['move'].begin
    show=ramp(l,-1.069,.756)*(1.-ramp(l,5.663,6.016))
    if show<.002:return
    c.darken(.872*show,(8,25,36))
    u=sm((l+1.179)/7)
    X,Y=1858-75*u,991
    c.im(orient(),X-858,Y-858,show)
    c.word(X,Y,'宫城',58,'Medium',PAPER,show,6)
    c.word(198,226,'京城四郊',95,'Medium',PAPER,show,10,'left','date')
    c.word(204,367,'嘉靖九年   ·   礼制方位示意',44,'Medium',GILT,show,2,'left','date')
    slots=[(0,1,'南郊','祭天'),(0,-1,'北郊','祭地'),(1,0,'东郊','祭日'),(-1,0,'西郊','祭月')]
    times=[1.612,2.421,3.292,4.204]
    for j,(dx,dy,dir,label) in enumerate(slots):
        g=sm((l-times[j]+.127)/.614)
        p=show*g
        rx=X+dx*741;ry=Y+dy*741
        ax=0. if dx else 1.
        c.ring(rx,ry,33,GILT,3,show*.871,False,False)
        c.ring(rx,ry,12,LT,2,show*.82,True,False)
        c.word(rx+dx*148+ax*169,ry-44,dir,48,'Medium',BONE,show*.953,5)
        if not p:continue
        x=X+dx*363;y=Y+dy*303
        c.line([(x,y),(mix(x,rx,g),mix(y,ry,g))],BRIGHT,5,p,False)
        c.glow(rx,ry,94,p*.821,BRIGHT)
        c.ring(rx,ry,18,BRIGHT,4,p,True,False)
        c.ring(rx,ry,49,GILT,3,p,False,False)
        c.word(rx+dx*148+ax*169,ry+45+12*(1-g),label,81,'Medium',BRIGHT,p,5)
def trimbypath(p,u,v=0):
    a=np.array(p,dtype=float)
    u=clip(u);v=clip(v)
    if u<=v or len(a)<2:return []
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    dist/=max(.00000001,dist[-1])
    k=np.r_[v,dist[(dist>v)&(dist<u)],u]
    return np.stack([np.interp(k,dist,c) for c in a.T],axis=-1)
def illuminate(c,pts,g,col=BRIGHT,width=5,op=1,tip=True,edge=True):
    if g<.001 or op<.003:return
    a=trimbypath(pts,g)
    if len(a)<2:return
    c.line(a,col,width,op,edge)
    if tip and g<.994:
        x,y=a[-1];c.glow(x,y,75,op,BRIGHT);c.ring(x,y,8,BRIGHT,2,op,True)
def outlines(north,south,x0,x1,r,z):
    # 内外坛墙都是北边转角弧收。
    a0=np.linspace(0,pi*.5,38)
    pts=[(x0,south,z),(x1,south,z),(x1,north-r,z)]
    pts.extend((x1-r+cos(a)*r,north-r+sin(a)*r,z) for a in a0)
    pts.extend((x0+r-sin(a)*r,north-r+cos(a)*r,z) for a in a0)
    pts.append((x0,south,z))
    return pts
def land(c,s,t,cam):
    l=t-s.begin;show=fade(l,.086,9.,.778,.419)
    g=ramp(l,3.24,5.93)
    c.darken(show*(.281+.54*g),(9,25,35))
    ex=cam(outlines(NORTH+242,NORTH+242-1657,-1056.,647.,421.,1.452))
    inside=cam(outlines(NORTH,SOUTH,XW,XE,276.,2.926))
    illuminate(c,ex,sm((l-.21)/3.25),BRIGHT,6,show)
    illuminate(c,inside,sm((l-.847)/2.643),LT,3,show*.864)
    # 先显墙，再强调东西位置
    m=show*(1-sm((l-3.487)/.473))
    c.word(213,246,'天坛坛垣',95,'Medium',PAPER,m,9,'left')
    c.word(216,393,'北圆南方',56,'Medium',GILT,m,8,'left')
    if l>3.51:
        r=show*ramp(l,3.51,4.55);xx,yy=cam((X0,-331,0))
        c.word(xx,yy-71,'天坛',105,'Medium',PAPER,r,14)
        c.word(xx,yy+71,'东',61,'Medium',GILT,r,0)
        r2=show*ramp(l,4.76,5.789)
        a,b=cam((-1791.,-331.,0))
        m,no=cam((-1126.,-331.,0))
        if r2>0:
            c.word(a,b-71,'先农坛',105,'Medium',PAPER,r2,14)
            c.word(a,b+71,'西',61,'Medium',GILT,r2)
            c.line([(a+267,b-8),(mix(a+267,m-32,r2),mix(b-8,no-8,r2))],BRIGHT,3,r2)
            c.line([(xx-194,yy-8),(mix(xx-194,m+32,r2),mix(yy-8,no-8,r2))],BRIGHT,3,r2)
        r3=show*sm((l-5.782)/1.183)
        if r3>0:
            c.line([(m,no-9-(no-63)*r3),(m,no-9+(H-no-284)*r3)],GILT,5,r3)
            c.glow(m,no-9,68,r3)
            c.ring(m,no-9,13,GILT,3,r3,True)
            for j,q in enumerate('北京中轴线'):c.word(m-71,no-596+77*j,q,55,'Medium',BRIGHT,r3,1)
        c.word(207,187,'南段坛庙方位示意',48,'Medium',BONE,show*ramp(l,4.064,4.628),4,'left')
def draw(c,s,t,cam):
    if s.n in (6,7):directions(c,s,t)
    if s.n==85:land(c,s,t,cam)
