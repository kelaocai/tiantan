"""解释性波前。沿弧多次反射、配殿和圆墙分途返回、圜丘短反射分开表现。
放慢的轨迹是几何示意，不承担实测频响的含义。"""
from tracing import *
CYAN=(162,231,240)
COLD=(179,210,251)
from cues import EV,SKY_T,RETURN,HEART,STONE_R,SIDE,ARC
RT=[10*v for v in RETURN]
def flare(c,x,y,u,a,col=BRIGHT,r=245):
    if not 0<=u<=1. or a<=.003:return
    v=1.-u
    c.glow(x,y,132,.896*v*a,col)
    c.ring(x,y,19+(1.-v*v)*r,col,6,v*a)
    c.ring(x,y,10+u*r*.85,col,4,v*a*.71)
def wall(c,s,t,cam):
    l=t-s.begin
    a=fade(l,0,s.sec-.01,.539,.484)
    if not a:return
    c.corner(1394,1002,'left','upper',169,0,0,a)
    c.word(212,242,'回音壁',105,'Medium',PAPER,a,10,'left')
    q=fade(l,.59,3.634,.498,.444)
    c.word(219,433,'直径',58,'Medium',GILT,q,5,'left')
    c.word(414,433,'61.5 米',92,'Medium',PAPER,q,3,'left')
    # 先顺墙看弧形，再看掠射的多边形折线路径。南门缺口不连线。
    r=ECHO_R-ECHO_W*.5
    e=math.asin(8.31/ECHO_R)
    outline=cam(ringpath(ECHO_R,3.72,VAULT,-pi/2+e,.871,158))
    illuminate(c,outline,ramp(l,.291,2.551),BRIGHT,4,a*(1.-ramp(l,2.393,3.36)))
    h=ramp(l,2.698,3.714)
    if h:
        c.darken(.273*h*a,(5,21,32))
        c.word(218,434,'沿墙多次反射',59,'Medium',CYAN,ramp(l,3.746,4.391)*a,5,'left')
        u=sm((l-2.771)/3.573)
        # 图线略抬到墙顶以下，避免俯视时被墙帽挡住。
        pts=cam(ringpath(r,2.084,VAULT,pi+.076,-.076,12))
        illuminate(c,pts,u,CYAN,6,a*.859)
        for j,(x,y) in enumerate(pts):
            v=(u*11-j)
            if v<0:continue
            pin(c,x,y,a*min(1.,v*2.274+.312),CYAN,9)
            c.ring(x,y,14,CYAN,3,a*.784)
            flare(c,x,y,v/1.6,a*.832,CYAN,102)
def slabs(c,s,t,cam):
    l=t-s.begin
    a=fade(l,.192,7.871,.318,.489)
    if a:
        for k in range(3):
            q=l-[.478,1.366,2.41][k];b=sm(q/.512)
            if b<=.001:continue
            y=VAULT+(2-k)*PATH_D;z=.021
            edge=.837;depth=.351
            rect=cam([(xx,y+yy,z) for xx,yy in [(-edge,depth),(edge,depth),(edge,-depth),(-edge,-depth),(-edge,depth)]])
            x0,y0=cam((0,y,z))
            col=BRIGHT if k==2 else PAPER
            power=a*(1.-sm((l-3.731)/.687)*(.783 if k<2 else 0.))
            illuminate(c,rect,sm(q/.694),col,6 if k==2 else 4,power,False)
            c.word(x0,y0,str(k+1),120 if k==2 else 93,'Medium',col,b*power)
    v=t-EV
    if v>=0:
        x,y=cam((0,VAULT,.021))
        for delay in (0.,*RETURN):
            p=(v-delay)/.538
            if not 0<=p<1:continue
            col=PAPER if not delay else BRIGHT if delay<.16 else CYAN
            pp=cam(ringpath(.051+2.974*p if not delay else .726*(1.-p)**2,.03,VAULT))
            c.line(pp,col,9 if not delay else 6,(1.-p)**1.35*(1. if not delay else .479))
            c.glow(x,y,147,(1-p)**4*.881,col)
def returnwave(c,cam,az,r,u,show,col,cy,alt,w=6,angle=.112):
    """波前沿选出的可见声束往返。只画抽样的路径，不穿过被遮挡部分。"""
    if not 0<=u<=1 or not show:return
    v=max(.02,1.-abs(1.-2*u))
    x,y=cam(vertex(r*v,az,alt,cy))
    alpha=show
    if u<.5:
        b=cam([vertex(r*k,az,alt,cy) for k in [0,v]])
    else:b=cam([vertex(r*k,az,alt,cy) for k in [1.,v]])
    c.line(b,col,4,alpha*.811)
    path=cam(ringpath(r*v,alt,cy,az-angle,az+angle,23))
    c.line(path,col,w+15,alpha*.23,False)
    c.line(path,col,w,alpha)
    pin(c,x,y,alpha,col,7)
    if .471<u<.655:
        px,py=cam(vertex(r,az,alt,cy));flare(c,px,py,(u-.471)/.184,alpha,col,112)
def triple(c,s,t,cam):
    l=t-s.begin;op=fade(l,.016,s.sec-.016,.266,.406)
    if not op:return
    c.darken(op*.427,(6,23,33))
    c.corner(1239,1321,'left','upper',134,0,0,op)
    c.word(208,221,'一掌三声',84,'Medium',PAPER,op,8,'left')
    c.word(212,367,'声路放慢示意',47,'Medium',GILT,op,5,'left')
    ox,oy=cam((0,VAULT,1.1))
    # 侧殿内向墙与墙基，另取两束避开建筑的斜向墙面回声。斜束先到圆墙再回到圆心。
    # 用一个约十倍拉长的图解时钟，保持同一个起声时刻。
    u=(l-.162)
    for j,(tag,word,end,col) in enumerate([('首声','东西配殿',RT[0],BRIGHT),('二声','圆墙',RT[1],CYAN),('三声','圆墙',RT[2],CYAN)]):
        delay=u-end
        fading=1.-ramp(delay,.016,.71)
        a=op*sm((u-(0,.91,1.764)[j])/.23)
        if a:
            yy=615+j*162
            c.word(226,yy,tag,62,'Medium',col,a,1,'left')
            c.word(522,yy,word,61,'Medium',PAPER,a,4,'left')
            g=ramp(delay,-.376,.086)
            c.line([(403,yy),(403+65*g,yy)],col,6,a)
        flare(c,ox,oy,delay/.387,op,col,128)
    for sign in [0,pi]:
        returnwave(c,cam,sign,SIDE,u/RT[0],op,BRIGHT,VAULT,1.099,9,.113)
    for az in [pi*.211,-pi*.317,.789*pi,1.317*pi]:
        for offset in [0.,RT[1]]:
            v=(u-offset)/RT[1]
            returnwave(c,cam,az,ARC,v,op*(.936 if not offset else .795),CYAN,VAULT,1.099,8,.069)
    pin(c,ox,oy,op,PAPER,13)
def whisper(c,s,t,cam):
    a=t-SKY_T
    if a<0 or a>.56:return
    for j,q in enumerate([.0,HEART]):
        p=(a-q)/.452
        if 0<=p<=1:
            pts=cam(ringpath(.025+.744*p,YH+.017,ROUND))
            c.line(pts,PAPER if not j else GILT,6,(1.-p)*.842)
def heart(c,s,t,cam):
    l=t-s.begin
    a=fade(l,.094,s.sec-.086,.576,.57)
    c.darken(.301*a,(7,23,36))
    c.corner(1275,1075,'left','upper',140,0,0,a)
    c.word(204,253,'石栏回声',87,'Medium',BRIGHT,a,9,'left')
    c.word(213,418,'声路放慢示意',51,'Medium',PAPER,a,4,'left')
    q=ramp(l,2.851,3.977)*a
    c.word(205,602,'约 0.07 秒',109,'Normal',PAPER,q,4,'left')
    c.word(211,752,'往返声程约 23 米',53,'Medium',GILT,q,3,'left')
    for j,delay in enumerate((.075,3.773)):
        u=(l-delay)/3.303
        if not 0<=u<1.3:continue
        x,y=cam((0,ROUND,YH+.657))
        if u<1:
            for k in range(4):
                angle=pi/4+k*pi/2
                col=GILT if u<.5 else CYAN
                returnwave(c,cam,angle,STONE_R,u,a,col,ROUND,YH+.657,6,.295)
            pin(c,x,y,a,PAPER,10)
        flare(c,x,y,(u-.956)/.231,a,CYAN,164)
    if l>6.898:
        x,y=cam((0,ROUND,YH+.657))
        c.glow(x,y,104,sm((l-6.844)/.418)*a,BRIGHT)
def sound(c,s,t,cam):
    [wall,slabs,triple,whisper,heart][s.n-73](c,s,t,cam)
