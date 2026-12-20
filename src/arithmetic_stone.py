"""沿实际的直径、石缝、栏板布置图线，计数从天心石外第一块开始。"""
from tracing import *
def rulers(c,s,t,cam):
    l=t-s.begin
    a=fade(l,.77,7.99,.833,.355)
    if not a:return
    c.corner(2870,1002,'left','upper',178,0,0,a)
    c.word(200,206,'圜丘放样',89,'Medium',PAPER,a,8,'left')
    for j,(name,cm,desc,hue) in enumerate([('古尺',26,'直径',BRIGHT),('营造尺',32,'高度',LT)]):
        q=a*ramp(l,1.722+j*2.702,2.356+j*2.702)
        start=743;end=start+cm*40
        g=ramp(l,2.145+j*2.728,3.592+j*2.728)
        y=411+j*178
        c.word(208,y,name,72,'Medium',hue,q,5,'left')
        c.line([(start,y+11),(mix(start,end,g),y+11)],hue,4,q)
        for i in range(51):
            p=sm((g*52-i)*.61)
            if p<=0:continue
            x=mix(start,end,i/50);m=55 if i%5==0 else 24
            c.line([(x,y+11),(x,y+11-p*m)],hue,4 if m==55 else 2,q)
        c.word(end+53,y,'一尺约 %d 厘米'%cm,56,'Medium',PAPER,sm((g-.72)/.271)*q,2,'left')
        c.word(577,y,desc,53,'Medium',BONE,a*ramp(l,3.26+2.16*j,3.88+2.16*j),2)
def plan(c,s,t,cam):
    l=t-s.begin;a=fade(l,.005,s.sec-.011,.521,.381)
    if a<.001:return
    c.darken(.321*a,DARKCY)
    c.corner(1476,1659,'left','upper',117,0,0,a)
    c.word(200,230,'鸳鸯尺',118,'Medium',PAPER,a,8,'left')
    c.word(208,395,'三层直径   ·   按古尺',52,'Medium',GILT,ramp(l,1.397,2.045)*a,2,'left')
    for j,((r,z),num) in enumerate(zip(TOPS,[9,15,21])):
        col=(BRIGHT,LT,(253,190,128))[j]
        delay=1.496+j*.986
        path=cam(ringpath(r,z,ROUND,-.46*pi,1.54*pi))
        illuminate(c,path,ramp(l,delay,delay+1.498),col,5,a*.976)
        # 测线穿过中心。三个方向的线各取对应圆的对径。
        v=pi*(-.078+j*.333333)
        A,C=cam([vertex(r,v,z,ROUND),vertex(r,v+pi,z,ROUND)])
        delay=[3.747,4.639,5.648][j]
        measure(c,A,C,l,delay,a,col,5,True,.723,21)
        p=a*ramp(l,delay+.17,delay+.71)
        y=624+169*j
        c.line([(206,y),(296,y)],col,6,p)
        c.word(355,y,['上层','中层','下层'][j],62,'Medium',col,p,6,'left')
        c.word(798,y,'%d 丈'%num,97,'Normal',PAPER,p,4,'right')
    q=a*ramp(l,6.967,7.684)
    c.line([(206,1092),(799,1092)],GILT,3,q)
    c.word(206,1248,'合',69,'Medium',BRIGHT,q,1,'left')
    c.word(798,1240,'45 丈',129,'Normal',BRIGHT,q,3,'right')
def real(c,s,t,cam):
    l=t-s.begin;a=fade(l,.021,5.513,.427,.544)
    if a<.003:return
    c.corner(1760,1116,'left','upper',174,0,0,a)
    c.word(202,196,'圜丘现状   ·   直径',60,'Medium',GILT,a,3,'left')
    az=atan2(cam.eye[1]-ROUND,cam.eye[0])+pi/2
    r,z=TOPS[0]
    p=cam([vertex(r,az+pi,z+.018,ROUND),vertex(r,az,z+.018,ROUND)])
    measure(c,*p,l,.387,a,BRIGHT,5,True,1.145,36)
    for j,(r,z) in enumerate(TOPS):
        q=a*ramp(l,[.558,2.459,2.913][j],[1.247,3.029,3.482][j])
        yy=353+136*j
        c.word(211,yy,['上层','中层','下层'][j],52,'Medium',BONE,q,5,'left')
        c.word(820,yy,('%.2f 米'%(2*r)),94 if j==0 else 74,'Medium',BRIGHT if not j else PAPER,q,2,'right')
def band(k):
    i=k//9
    ri,ro,z=[(.475,11.441,YH),(11.616,19.321,3.30),(19.509,27.108,1.67)][i]
    step=(ro-ri)/9.
    return ri+(k%9)*step,ri+(k%9+1)*step,z,(k+1)*9
def reveal(c,cam,k,frac,a,rays=True,col=BRIGHT,loud=False):
    if a<.003 or frac<.001:return
    r1,r2,z,n=band(k);b=-pi*.5
    for r in (r1,r2):
        g=cam(ringpath(r,z,ROUND,b,b+frac*tau,max(3,round(277*frac))))
        c.line(g,col,5 if loud else 4,a)
        if frac<.994:pin(c,*g[-1],a,col,8)
    if rays:
        rr=np.array([r1,r2])
        u=np.arange(min(n,1+int(n*frac)))[:,None]*tau/n+b
        pts=cam(np.stack([rr*np.cos(u),rr*np.sin(u)+ROUND,np.full((len(u),2),z)],axis=-1))
        for r in pts:c.line(r,col,3 if n<90 else 2,a*(.913 if n<90 else .71),n<90)
def plaque(c,l,a,number,count,*,shade=True):
    if shade:c.corner(1508,1282,'left','upper',158,0,0,a)
    legend(c,l,a,'第 %d 圈'%number,'%d 块'%count,pos=(205,285),sz=129)
def rings(c,s,t,cam):
    l=t-s.begin;v=cam.rc[0]
    a=fade(l,.022,s.sec-.029,.347,.297)
    if a<.003:return
    k=s.n-26
    c.darken((.231 if k<2 else .314)*a,DARKCY)
    if k==0:
        b=sm((v-46.309)/.993)
        reach=clip((v-46.289)/1.102)
        # 限制亮线在已落定的板石上，抬头后每块各有一枚无底数字。
        reveal(c,cam,0,reach,a*.864,True,GILT,True)
        for j in range(9):
            z=sm((v-46.339-.12*j)/.102)*a
            if z<=0:continue
            x,y=cam(vertex(1.085,(j+.5)*tau/9-pi*.5,YH+.012,ROUND))
            c.word(x,y,str(j+1),78,'Medium',PAPER,z)
        plaque(c,l,a*ramp(l,1.741,2.379),1,9)
    if k==1:
        e=sm((l-2.324)/.469)
        held=1.-sm((l-4.79)/.545)
        p=clip((v-48.039)/.148)
        q=clip((v-48.266)/.156)
        reveal(c,cam,0,1,a*.39,False,LT)
        reveal(c,cam,1,p,a*(1.-.571*e),True,BRIGHT,True)
        reveal(c,cam,2,q,a,True,BRIGHT,True)
        # 三组数字共用衬底，换字时保持石面亮度。
        c.corner(1508,1282,'left','upper',158,0,0,a*ramp(l,.183,.549))
        plaque(c,l,a*fade(l,.183,2.407,.366,.26),2,18,shade=False)
        plaque(c,l,a*fade(l,2.51,4.687,.375,.296),3,27,shade=False)
        if held<1:
            m=a*(1-held)
            legend(c,l-4.79,m,'相邻两圈','相差 9 块',pos=(203,285),sz=102)
    if k==2:
        f=ramp(l,3.213,4.363)
        for j in range(3,8):
            p=clip((v-48.645-.041*(j-3))/.071)
            reveal(c,cam,j,p,a*(.344+.411*f),False,LT)
        for j in range(3):reveal(c,cam,j,1,f*.753*a,False,LT)
        reveal(c,cam,8,clip((v-48.85)/.071),a,True,BRIGHT,True)
        plaque(c,l,a*fade(l,.054,3.627,.554,.389),9,81)
        q=ramp(l,3.76,4.646)*a
        c.corner(1496,1219,'left','upper',153,0,0,q)
        legend(c,l-3.7,q,'上层  ·  九圈','405 块',pos=(203,285),sz=125)
    if k==3:
        f=sm((l-3.7)/1.131)
        r=(1-f)*a
        reach=clip((v-49.973)/.122)
        reveal(c,cam,26,reach,r,True,BRIGHT,True)
        c.corner(1443,1660,'left','upper',182,0,0,a*ramp(l,.416,.991))
        plaque(c,l,a*fade(l,.416,3.594,.575,.372),27,243,shade=False)
        if f>0:
            for i in range(3):
                g=ramp(l,3.61+.184*i,4.566+.184*i)
                r1,r2,z,n=band(9*i+8)
                illuminate(c,cam(ringpath(r2,z,ROUND)),g,[LT,GILT,BRIGHT][i],5 if i==2 else 4,a)
            q=f*a
            c.word(213,237,'扇面石   ·   二十七圈',53,'Medium',GILT,q,4,'left')
            for j,(name,num) in enumerate([('上层','405'),('中层','1,134'),('下层','1,863')]):
                p=ramp(l,3.714+j*.225,4.387+j*.225)*a;y=418+124*j
                c.word(215,y,name,51,'Medium',BONE,p,6,'left')
                c.word(686,y,num,75,'Normal',PAPER,p,4,'right')
            g=ramp(l,4.743,5.378)*a
            c.line([(215,795),(687,795)],GILT,3,g)
            c.word(210,927,'3,402 块',108,'Medium',BRIGHT,g,2,'left')
def draw_stone(c,s,t,cam):
    if s.n==22:rulers(c,s,t,cam)
    elif s.n==23:plan(c,s,t,cam)
    elif s.n==24:real(c,s,t,cam)
    elif s.n in range(26,30):rings(c,s,t,cam)

    elif s.n==30:stairs(c,s,t,cam)
    elif s.n==32:baluster(c,s,t,cam)
    elif s.n==33:hexagram(c,s,t,cam)
    elif s.n==34:boundaries(c,s,t,cam)
    elif s.n==35:gatecount(c,s,t,cam)
    elif s.n==36:gatewalk(c,s,t,cam)
def stairs(c,s,t,cam):
    # 正南陛。提取画面里的一级一级踏面前沿，数满九级，余下的阶梯留给实景。
    l=t-s.begin
    a=fade(l,.82,4.975,.461,.277)
    if not a:return
    for idx,(r,low,h) in enumerate([(19.655,1.67,1.63),(11.825,3.3,1.87)]):
        for j in range(9):
            start=.923+j*.225+idx*1.189
            x=a*ramp(l,start,start+.198)
            if x<=0:continue
            y=ROUND-r+.082-(9-j)*3.65/9-.036
            z=low+(j+1)*h/9+.004
            A,B=cam([(-1.84,y,z),(-1.131 if idx==0 else -.728,y,z)])
            if not 0<A[1]<1831:continue
            u=max(.0,min(1,(1874-A[1])/159))
            rate=x*u
            c.line([A,mix(A,B,sm((l-start)/.367))],BRIGHT,6,rate)
            if idx==0:
                c.word(A[0]+55,A[1]-max(24,.046*(A[1]-769)),str(j+1),47,'Medium',PAPER,rate)
    p=fade(l,2.773,4.973,.49,.36)
    if p:
        c.corner(1184,820,'left','upper',146,0,0,p)
        legend(c,l-2.773,p,'每层出陛','九级',pos=(202,232),sz=124)
def baluster(c,s,t,cam):
    l=t-s.begin
    show=fade(l,.29,s.sec-.023,.469,.335)
    c.darken(.26*show,DARKCY)
    c.corner(1221,1213,'left','upper',168,0,0,show)
    c.word(205,222,'水平栏板',78,'Medium',PAPER,show,7,'left')
    for idx,(r,z) in enumerate(TOPS):
        count=9*(idx+1);rr=r-.253
        delta=asin((4.186*.5+.119)/rr);st=(pi*.5-2*delta)/count
        col=[BRIGHT,LT,(255,182,109)][idx]
        q=l-[1.007,2.455,3.976][idx]
        g=sm(q/1.313);a=show*sm(q/.455)
        if a<=0:continue
        for i in range(4):
            d=i*pi*.5-pi*.5+delta
            path=cam(ringpath(rr,z+.91,ROUND,d,d+st*count*g,67))
            c.line(path,col,5,a*.916)
            for j in range(count):
                if j+.242>g*count:break
                A=d+(j+.5)*st
                x,y=cam(vertex(rr*cos(st*.5),A,z+.919,ROUND))
                c.ring(x,y,7,col,4,a,True)
        y=406+idx*151
        c.line([(211,y),(290,y)],col,7,a)
        c.word(351,y,['上层','中层','下层'][idx],56,'Medium',col,a,4,'left')
        c.word(836,y,'%d 块'%(count*4),79,'Medium',PAPER,a,3,'right')
def hexagram(c,s,t,cam):
    # 《系辞上传》所指为六爻皆阳的乾卦。
    l=t-s.begin;a=fade(l,.256,s.sec-.016,.435,.449)
    c.corner(1753,1716,'left','upper',186,0,0,a)
    c.word(205,226,'三层栏板合计',60,'Medium',GILT,a,6,'left')
    c.word(202,396,'216',146,'Normal',PAPER,a,6,'left')
    q=ramp(l,1.631,2.566)*a
    c.word(533,396,'＝ 9 × 24',103,'Normal',PAPER,q,7,'left')
    for j in range(6):
        g=ramp(l,3.916+j*.222,4.545+j*.222)*a
        y=974-j*63
        c.line([(220,y),(220+268*g,y)],GILT,21,g,True)
    p=a*ramp(l,4.935,5.859)
    c.word(575,719,'乾之策',82,'Medium',BRIGHT,p,7,'left')
    c.word(577,886,'《周易》系辞上传',50,'Medium',PAPER,p,2,'left')
def boundaries(c,s,t,cam):
    l=t-s.begin
    show=fade(l,.953,7.324,.625,.302)
    c.darken(.247*show,DARKCY)
    r,d,h,z,_,_=WEI_Q
    g=ramp(l,1.427,4.039);u=ramp(l,4.112,6.486)
    illuminate(c,cam(ringpath(r,h,ROUND,pi,3*pi,301)),g,BRIGHT,6,show)
    pts=cam([(-d,ROUND,z),(-d,ROUND+d,z),(d,ROUND+d,z),(d,ROUND-d,z),(-d,ROUND-d,z),(-d,ROUND,z)])
    illuminate(c,pts,u,LT,6,show)
    c.corner(1032,1175,'left','upper',137,0,0,show)
    for j,(name,shape,col) in enumerate([('内壝','圆',BRIGHT),('外壝','方',LT)]):
        a=show*sm((l-[2.361,4.938][j])/.614)
        y=292+183*j
        c.line([(209,y),(303,y)],col,5,a)
        c.word(363,y,name,67,'Medium',col,a,6,'left')
        c.word(616,y-4,shape,110,'Normal',PAPER,a,4,'left')
def gatecount(c,s,t,cam):
    l=t-s.begin
    show=fade(l,-1.,s.sec-.066,.318,.458)
    c.darken((.237-.123*ramp(l,3.95,5.641))*show,DARKCY)
    a=1.-ramp(l,1.22,2.88)
    r,d,h,z,_,_=WEI_Q
    c.line(cam(ringpath(r,h,ROUND)),BRIGHT,6,a)
    c.line(cam([(-d,ROUND+d,z),(d,ROUND+d,z),(d,ROUND-d,z),(-d,ROUND-d,z)]),LT,6,a,closed=True)
    for i in range(4):
        az=i*pi/2
        for j,r0 in enumerate((r,d)):
            for f in (-1,0,1):
                v=fade(l,.309+i*.311+(f+1)*.171+j*.04,3.592 if i else 6.066,.379,.51)*show
                if v<.004:continue
                px=f*5.253
                x,y=cam((r0*sin(az)+px*cos(az),ROUND-r0*cos(az)+px*sin(az),5.043+(.78 if not f else 0.)))
                if not -40<x<W+40 or not -40<y<1876:continue
                p=sm((l-3.352)/2.19) if not i else 0.
                col=LT if j else BRIGHT
                pin(c,x,y,v,col,12+10*p)
                c.ring(x,y,22+19*p,col,3,v)
    g=ramp(l,.082,.717)*show
    if not g:return
    c.corner(1160,1085,'left','upper',160,0,0,g)
    c.word(205,231,'棂星门',87,'Medium',PAPER,g,8,'left')
    for j,label in enumerate(['2','× 4','× 3']):
        c.word([206,313,540][j],413,label,98,'Normal',BRIGHT,show*ramp(l,[.021,.872,2.046][j],[.576,1.507,2.757][j]),4,'left')
    p=ramp(l,3.842,4.49)*show
    c.line([(210,532),(729,532)],GILT,3,p)
    c.word(209,685,'24 座',133,'Normal',PAPER,p,7,'left')
def gatewalk(c,s,t,cam):
    l=t-s.begin
    dy=ROUND-WEI_Q[1]
    for j,(xx,name,dest) in enumerate([(0,'中门','神位'),(5.253,'东侧','皇帝')]):
        e=l-[.37,3.091][j]
        a=fade(l,[.37,3.091][j],s.sec-.02,.581,.414)
        if a<.001:continue
        col=(PAPER,BRIGHT)[j]
        x,y=cam((xx,dy,5.972 if not j else 5.327))
        pin(c,x,y,a,col,8)
        g=ramp(e,.061,.581)
        c.line([(x,y-18),(x,y-18-134*g)],col,4,a)
        c.word(x,y-231,name+'  ·  '+dest,66,'Medium',col,g*a,4)
