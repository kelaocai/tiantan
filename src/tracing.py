"""实景测线。所有建筑点按当帧虚拟镜头投影，文字和圆点有独立可读尺寸。"""
from math import pi,sin,cos,tau,sqrt,hypot,atan2,asin
from lettering import *
from measures import *
from cartography import illuminate,trimbypath
import cartography
TOPS=[(11.825,YH),(19.655,3.30),(27.455,1.67)]
DARKCY=(5,21,29)
def ringpath(r,z,cy=0.,a=-pi*.5,b=pi*1.5,n=195,cx=0):
    u=np.linspace(a,b,n)
    return np.stack([cx+r*np.cos(u),cy+r*np.sin(u),np.full_like(u,z)],axis=-1)
def vertex(r,az,z,cy=0.):
    return (r*cos(az),cy+r*sin(az),z)
def pin(c,x,y,a=1,col=BRIGHT,rad=9):
    if a<=.003:return
    c.glow(x,y,65,a*.862,col);c.ring(x,y,rad,col,4,a,True,True)
def measure(c,a,b,l,delay,op,col=BRIGHT,width=5,diam=False,spread=1.,length=32):
    a=np.array(a);b=np.array(b)
    mid=(b+a)*.5
    unit=(b-a)/max(1.,np.linalg.norm(b-a))
    side=np.array([-unit[1],unit[0]])*length
    g=sm((l-delay)/spread)
    if not g or not op:return
    frm=mid if diam else a
    p=mix(frm,a,g);q=mix(frm,b,g)
    c.line([p,q],col,width,op)
    for k,(r,sg) in enumerate([(p,1),(q,-1)]):
        c.line([r+side*g,r-side*g],col,width,op)
        if g<.98:pin(c,*r,op,col,6)
        else:
            t=r+unit*sg*length*.56
            c.line([t+side*.23,r,t-side*.23],col,3,op)
def leader(c,target,anchor,p,a=1,col=BRIGHT,w=3,intercept=75):
    """折线切至标志的字脚。用极细边光区分白石与蓝瓦。"""
    if p<=.01 or a<.002:return
    i,j=anchor;u,v=target
    q=i+(1 if u>i else -1)*intercept
    illuminate(c,[target,(q,j),(i,j)],p,col,w,a,False)
    pin(c,u,v,a*min(1.,p*4),col)
def legend(c,l,show,head,body,extra='',pos=(198,287),sz=119,al='left',col=BRIGHT,bodycol=PAPER):
    if show<.001:return
    x,y=pos
    k=1 if al=='left' else -1
    c.word(x,y,head,57,'Medium',col,show,6,al)
    c.line([(x,y+74),(x+k*135*sm(l/.51),y+74)],col,4,show)
    c.word(x,y+199,body,sz,'Normal',bodycol,show,4,al)
    if extra:c.word(x,y+351,extra,50,'Medium',BONE,show,2,al)
def canopy(c,s,t,cam):
    l=t-s.begin
    a=fade(l,.037,s.sec-.038,.365,.417)
    if not a:return
    # 测量色点在每层的筒瓦中下段。按当帧摄影机方位略偏向檐口右侧。
    c.corner(1182,2160,'right','edge',101,3840-1182,0,a)
    from tiantan import ROOFS,roof_pt
    v=atan2(cam.eye[1],cam.eye[0])+.878
    for j,(ab,desc,co) in enumerate([('青','象天',(141,203,255)),('黄','象地',(255,220,112)),('绿','象征万物',(140,239,187))]):
        el=l-[.002,2.47,4.83][j];p=sm(el/.78)
        if not p:continue
        q=roof_pt(ROOFS[2-j],.251 if j!=0 else .317,v,.057)
        q[2]+=5.72
        x,y=cam(q)
        b=sm((el-.404)/.412)*a
        i=3069;jy=477+413*j
        leader(c,(x,y),(i,jy+6),p,a,co,4,69)
        c.word(i+49,jy,ab,94,'Medium',co,b,1,'left')
        c.word(i+185,jy+8,desc,68,'Medium',PAPER,b,4,'left')
def mingmeasure(c,s,t,cam):
    l=t-s.begin;show=fade(l,.954,s.sec-.059,.86,.47)
    if not show:return
    r=9.35;z=7.97
    c.darken(.242*show,DARKCY)
    illuminate(c,cam(ringpath(r,z,ROUND,-pi/2,1.5*pi)),ramp(l,.971,2.791),GILT,4,show)
    a,b=cam([(-r,ROUND,z),(r,ROUND,z)])
    measure(c,a,b,l,2.3,show,BRIGHT,5,True,.944)
    x,y=(a+b)*.5
    p=ramp(l,2.645,3.51)*show
    c.word(x,y-201,'上层直径',53,'Medium',GILT,p,7)
    c.word(x,y-91,'约 18.70 米',92,'Medium',PAPER,p,3)
    c.word(x,y+109,'五丈九尺',53,'Medium',BONE,p,7)
def draw(c,s,t,rc):
    cam=Optic(rc)
    cartography.draw(c,s,t,cam)
    if s.n==9:mingmeasure(c,s,t,cam)
    if s.n==13:oldsite(c,s,t,cam)
    if s.n==17:canopy(c,s,t,cam)

    if 22<=s.n<=36:
        from arithmetic_stone import draw_stone
        draw_stone(c,s,t,cam)
    if 43<=s.n<=59:
        from join_diagrams import draw_wood
        draw_wood(c,s,t,cam)
    if 73<=s.n<=77:
        from resonance import sound
        sound(c,s,t,cam)
    if s.n==78:sites(c,s,t,cam)
    if s.n==80:corridor(c,s,t,cam)
def sites(c,s,t,cam):
    l=t-s.begin
    a=fade(l,2.58,s.sec-.059,.568,.491)
    if not a:return
    c.darken(.279*a,(4,24,33))
    for idx,(label,point,col) in enumerate([('圜丘坛',(0,ROUND,YH+.062),BRIGHT),('祈谷坛',(0,0,35.417),LT)]):
        q=l-(3.014 if not idx else 4.138);g=sm(q/.85)
        if g<=.004:continue
        x,y=cam(point)
        top=y-235*g
        pin(c,x,y,a,col,11)
        c.ring(x,y,58,col,4,a*g)
        c.line([(x,y-58*g),(x,top)],col,4,a)
        c.word(x,top-92,label,99,'Medium',PAPER,sm((q-.28)/.543)*a,7)
        c.word(x,top-226,('南','北')[idx],58,'Medium',col,sm((q-.49)/.654)*a,7)
def corridor(c,s,t,cam):
    import gallery
    l=t-s.begin;a=fade(l,.147,s.sec-.064,.5,.41)
    c.darken(.213*a,DARKCY)
    c.corner(1322,1056,'left','upper',147,0,0,a)
    c.word(204,223,'东长廊',98,'Medium',PAPER,a,6,'left')
    c.word(212,388,'路线示意',51,'Medium',GILT,a,5,'left')
    path=np.array([(x,y,4.928) for x,y in [(gallery.A,0.),(gallery.B,0.),(gallery.B,gallery.C),(gallery.D,gallery.C),(gallery.D,gallery.E)]])
    g=ramp(l,.922,4.677)
    pts=cam(path)
    illum=[pts[0]]
    # 曲尺形廊道按开间数匀分进度。总间数有史料，转折点、各段长度与开间为复原估计。
    marks=[]
    for k,pt in enumerate(path[:-1]):
        n=gallery.RUNS[k]
        marks.extend(mix(pt,path[k+1],(j+.5)/n) for j in range(n))
    assert len(marks)==72
    dot=cam(marks)
    passed=trimbypath(path,g)
    if len(passed)>=2:
        line=cam(passed)
        c.line(line,GILT,6,a*.805)
        pin(c,*line[-1],a,BRIGHT,11)
    for j,(x,y) in enumerate(dot):
        v=sm((g*72-j)*.79)
        if v<=.001:continue
        c.ring(x,y,7,BRIGHT,3,a*v,True)
    m=sm((l-4.023)/.762)*a
    c.word(206,605,'72 间',136,'Normal',PAPER,m,5,'left')
    if m:
        x,y=pts[2]
        c.line([(x,y-41),(x,y-183*m-41)],BRIGHT,3,m)
        c.word(x,y-326,'北神厨',71,'Medium',PAPER,m,5)

def oldsite(c,s,t,cam):
    """交代方整柱列如何换成圆形柱网。两期只给出相对位置，不作实测图。"""
    from tiantan import CORE,OUTER,GOLDEN
    l=t-s.begin
    show=fade(l,0,s.sec,.39,.541)
    if show<.001:return
    c.darken(.398*show,DARKCY)
    c.corner(1376,1170,'left','upper',127,0,0,show)
    # 先给出旧殿外槽。平面示意统一投到本镜的台面上。
    z=5.235
    x=.5*11*4.2;y=.5*5*4.6
    aa=show*(1.-ramp(l,1.636,2.773))
    a=ramp(l,.091,.776)
    c.word(200,242,'大祀殿',112,'Medium',PAPER,aa*(1-ramp(l,1.827,2.154)),12,'left','date')
    bb=show*ramp(l,2.189,2.645)
    c.word(200,242,'大享殿',112,'Medium',PAPER,bb,12,'left','date')
    c.line([(205,348),(205+128*show,348)],GILT,4,show,False)
    c.word(204,429,'原址   ·   柱位推演',54,'Medium',GILT,show,4,'left','date')
    if aa>.001:
        for j in range(6):
            r=-y+4.6*j
            b=ramp(l,.008+.058*j,.729+.058*j)
            c.line(cam([(-x*b,r,z),(x*b,r,z)]),BONE,4 if j in (0,5) else 2,aa*(.873 if j in (0,5) else .459),False)
        for i in range(12):
            u=-x+4.2*i
            c.line(cam([(u,-y*a,z),(u,y*a,z)]),BONE,4 if i in (0,11) else 2,aa*(.874 if i in (0,11) else .42),False)
            for j in range(6):
                r=-y+4.6*j
                p=sm((l-.168-.438*abs(u/x)-j*.045)/.273)
                if not p:continue
                X,Y=cam((u,r,z))
                c.ring(X,Y,13*p,PAPER,4,aa*p,True)
    # 原地不动的圆心由两条施工轴线交会确定。木构圆周从南侧起笔。
    a=show*ramp(l,1.291,1.937)
    if a<.001:return
    for q in (0,pi/2):
        c.line(cam([vertex(19.654*a,q,z),vertex(19.654*a,q+pi,z)]),BRIGHT,3,.673*a,False)
    X,Y=cam((0,0,z));pin(c,X,Y,a,GILT,7)
    for j,r in enumerate((OUTER,GOLDEN,CORE*sqrt(2))):
        count=12 if j!=2 else 4
        start=1.711+.36*j
        k=ramp(l,start,start+1.419);alpha=show*min(1.,k*5)
        if k<.001:continue
        if j!=2:
            illuminate(c,cam(ringpath(r,z)),k,BRIGHT if not j else LT,5,alpha)
        pts=cam([vertex(r,tau*(i+.5)/count-pi*.5,z) for i in range(count)])
        if j==2:illuminate(c,np.vstack([pts,pts[0]]),k,GILT,5,alpha)
        for i,(px,py) in enumerate(pts):
            u=sm((k*count-i-.11)*1.71)
            if u<=.01:continue
            c.ring(px,py,16 if j!=2 else 21,[BRIGHT,LT,GILT][j],5,u*alpha,True)
            c.ring(px,py,28 if j!=2 else 33,[BRIGHT,LT,GILT][j],3,u*alpha*.773)
