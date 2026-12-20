"""木作近景。双臂为肩、肘和腕三关节，左手执凿，右手击槌或两手推刨。"""
from geom import *
from palette import *

def sleeves(color):
    q=Mesh('上臂')
    q.lathe((0,0,0),[(0,-.15),(.08,-.105),(.092,.025),(.087,.22),(.083,.56),(.075,.82),(.081,.94),(.071,1.04),(.048,1.09),(0,1.14)],color,12, smoothp=True)
    w=Mesh('挽袖')
    w.lathe((0,0,0),[(0,-.134),(.064,-.088),(.083,-.01),(.078,.167),(.071,.33),(.079,.371),(.071,.472),(.063,.596),(.043,.632),(.0,.632)],color,12,smoothp=True)
    w.cyl((0,0,.524),.072,.091,CLOTH[3],12,.07)
    w.cyl((0,0,.51),.053,.44,SKIN,10,.036)
    w.ball((0,0,.977),(.052,.051,.203),SKIN,10,6)
    return q,w

@lru_cache(None)
def toolset(mode):
    q=Mesh('木马与方料');t=Mesh('推刨' if mode else '木槌')
    rnd=random.Random(231+int(mode))
    for side in [-1,1]:
        for s in [-1,1]:
            q.beam((side*.682,.709+s*.207,.02),(side*.667,.709+s*.092,.477),.071,.084,TIMBER,.004)
        q.box((side*.667,.709,.481),(.111,.465,.093),WOOD,.008)
        q.box((side*.667,.709,.238),(.047,.324,.044),WOOD,.005)
        q.box((side*.667,.709,.548),(.129,.14,.061),DARK,.004)
    q.box((0,.709,.663),(2.108,.21,.179),PALE,.008,uv=(.676,1.63))
    q.box((0,.701,.272),(1.392,.073,.062),TIMBER,.003)
    for i in range(36):
        x=rnd.uniform(-.93,1.014);y=rnd.uniform(.063,.979)
        q.box((x,y,.011),(rnd.uniform(.014,.106),.021,.008),PALE if i%4 else WOOD,rot=rnd.random()*tau)
    for i in range(9):
        q.box((rnd.uniform(-.625,.84),rnd.uniform(.62,.799),.757),(.031,.013,.007),WOOD,rot=rnd.random()*tau)
    if mode:
        t.box((0,0,.049),(.282,.134,.093),TIMBER,.01)
        t.rod((0,-.205,.066),(0,.189,.066),.021,WOOD,10)
        t.add(Mesh().box((0,0,.075),(.015,.087,.142),BRONZE,.004),Ry(.37))
    else:
        q.rod((.002,.709,.738),(.002,.709,.886),.015,BRONZE,8)
        q.rod((.002,.709,.846),(.002,.709,.999),.029,UMBER,12,.024)
        q.cyl((.002,.709,.982),.025,.017,BRONZE,12)
        t.rod((.167,-.379,0),(0,0,0),.022,WOOD,10,.028)
        t.cyl((0,0,-.084),.063,.168,WOOD,12,.069)
        t.cyl((0,0,-.084),.063,.015,UMBER,12)
        t.cyl((0,0,.054),.07,.022,BRONZE,12)
    return q,t

def bench(body,limbs,c,phase,period,start,end,mode):
    bodykeys=[];arms=[[],[],[],[]];toolkeys=[]
    fixed,tool=toolset(mode)
    obj(fixed)
    for s in [-1,1]:obj(limbs[int(s>0)],T(0,0,.863))
    for t in np.linspace(start,end,ceil((end-start)*9.2)+1):
        step=(t-start)/period+phase/tau
        u=step-floor(step)
        lift=.5-.5*cos(tau*u) if mode else invsmooth(.03,.57,u)*(1-invsmooth(.616,.887,u))
        angle=(.546+.027*cos(step*tau)) if mode else .65-.281*lift
        torso=T(lin(-.131,.13,lift) if mode else .0,.01,.869)@Rx(-angle)@Rz(.061*sin(phase+step*tau))
        bodykeys.append((t,torso))
        moving=T(lin(-.273,.265,lift),.709,.754) if mode else T(.002,.709,1.083+.307*lift)@Ry(-.21*lift)@Rx(.594*lift)
        toolkeys.append((t,moving))
        for j,side in enumerate([-1,1]):
            shoulder=(torso@np.array([.18*side,0,.488,1]))[:3]
            if mode:target=(moving@np.array([side*.099,-.051,.109,1]))[:3]
            elif side<0:target=V(-.028,.704,.919)
            else:target=(moving@np.array([.114,-.242,0.,1]))[:3]
            d=target-shoulder
            u0=norm(d);pole=V(.809*side,-.62,-1.33)
            elbow=shoulder+d*.5+norm(pole-u0*float(u0@pole))*sqrt(max(.00004,.328**2-.25*float(d@d)))
            for k,(p,e) in enumerate(((shoulder,elbow),(elbow,target))):
                m,h=along(p,e,Y)
                arms[2*j+k].append((t,m@S(1,1,h)))
    obj(body,motion=Track(bodykeys,False));obj(tool,motion=Track(toolkeys,False))
    pieces=sleeves(CLOTH[c%8])
    for j,a in enumerate(arms):obj(pieces[j%2],motion=Track(a,False))
