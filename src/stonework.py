"""丹陛纹饰采用曲线和体积截面，按龙、凤、云三种题材推演。"""
from geom import *
from palette import *

def trace(P,u):
    j=min(len(P)-2,floor((len(P)-1)*u))
    a,b=P[j],P[j+1];k=(len(P)-1)*u-j
    t=(b-P[max(0,j-1)])*.5;v=(P[min(len(P)-1,j+2)]-a)*.5
    return a+t*k+(3*(b-a)-2*t-v)*k*k+(2*(a-b)+t+v)*k**3

def ramp_relief(q,we,h,run,style):
    # 在斜面上逐笔起细线和浅浮雕
    along=norm(V(0,run+.058,h-.032));nz=cross(X,along)
    def p(x,y,z=.022):
        return V(x*we,-run-.03+y*(run+.058),.303+(h-.032)*y)+nz*z
    def stroke(points,width=.017,level=.016,ma=ST):
        pts=[V(i) for i in points];n=6*len(pts)
        q.tube([p(*trace(pts,j/n),level) for j in range(n+1)],[width*(.24+.76*sin(pi*j/n)**.46) for j in range(n+1)],ma,6)
    for s in [-1,1]:
        for w in (.428,.394):
            q.rod(p(s*w,.018),p(s*w,.982),.018,ST,6)
        for y in (.02,.981):q.rod(p(-.428,y),p(.428,y),.017,ST,6)
    def cloud(x,y,w,v=1):
        stroke([(x+w*v*i,y+w*j*.447) for i,j in [(-.91,-.2),(-.42,-.13),(-.17,.05),(.04,.19),(.19,.14),(.27,.016),(.14,-.045),(.065,.027)]],.026,.012)
        stroke([(x+w*v*i,y+w*j*.447) for i,j in [(-.53,-.23),(-.08,-.17),(.21,-.18),(.48,.03),(.62,.025),(.79,-.12)]],.021,.01)
    for j in range(7):
        cloud((-.26 if j%2 else .255),.092+.135*j,.136,-1 if j%2 else 1)
    if style==3:
        # 皇穹宇南陛，双龙戏珠与海水江崖。
        q.ball(p(0,.646,.107),.111,ST,14,8)
        for side in (-1,1):
            def u(x,y,z=.08):return p(x*side,y,z)
            C=[V(x,y) for x,y in [(.109,.663),(.212,.798),(.278,.873),(.342,.794),(.264,.612),(.205,.548),(.17,.465),(.251,.374),(.356,.348),(.28,.264),(.113,.207)]]
            n=151;line=[u(*trace(C,j/n),.063) for j in range(n+1)]
            q.tube(line,[.011+.082*(1.-(j/n)**2.4) for j in range(n+1)],ST,11)
            for j in range(4,n-2,3):
                v=norm(cross(norm(line[j+1]-line[j-1]),nz))
                rr=.011+.082*(1-(j/n)**2.4)
                q.tube([line[j]+(v*cos(a)+nz*sin(a))*rr for a in np.linspace(0,pi,6)],.012,ST2,5)
            q.ball(u(.108,.662),(.092,.132,.109),ST,13,9)
            q.ball(u(.084,.643,.104),(.075,.069,.071),ST2,11,6)
            for m in (-1,1):
                q.ball(u(.099,.663+.011*m,.177),.022,ST3,9,6)
                q.tube([u(.109,.672,.096),u(.087+m*.053,.726,.101),u(.154+m*.062,.774,.072)],[.026,.024,.006],ST,7)
                q.tube([u(.075,.654,.136),u(.087+m*.039,.589,.083),u(.152+m*.048,.567,.06)],[.013,.012,.003],ST,6)
            for x in [.051,.089,.131,.167,.209]:
                stroke([(x*side,.041),((x-.02)*side,.092),(x*side,.133),((x-.021)*side,.223-x*.321)],.027,.03)
            for j in range(3):
                stroke([(x*side,.054+.023*j+.013*sin(51*x)) for x in np.linspace(.003,.38,19)],.019,.031)
            cloud(.286*side,.161,.115,side)
        return
    if not style:
        for i in range(5):
            cloud(.029*(-1)**i,.185+i*.163,.353,(-1)**i)
        return
    if style==1:
        stroke([(.18,.759),(.084,.777),(.003,.72),(.067,.618),(.038,.543),(-.062,.499),(-.152,.472)],.069,.052)
        for s in (-1,1):
            for k in range(6):
                stroke([(0,.513),(.079*s,.536+k*.012),(.19*s,.593+k*.008),((.302-.013*k)*s,.733+.041*k)],.026,.042)
            for k in range(3):
                stroke([(0,.495),(-.122+.067*k,.411),(.11,.31+k*.018),(.184*s,.135+.024*k),(.071*s,.06+.06*k)],.027,.047)
        return
    c=[V(u,v) for u,v in [(-.067,.738),(.149,.836),(.222,.743),(.091,.609),(-.186,.555),(-.193,.441),(.121,.348),(.169,.232),(-.136,.152),(-.251,.246)]]
    n=143
    body=[p(*trace(c,j/n),.053) for j in range(n+1)]
    q.tube(body,[.014+.066*(1-(j/n)**3) for j in range(n+1)],ST,10)
    for j in range(8,136,4):
        tangent=norm(body[j+1]-body[j-1]);v=norm(cross(tangent,nz));r=.014+.066*(1-(j/n)**3)
        q.tube([body[j]+(cos(a)*v+sin(a)*nz)*r for a in np.linspace(0,pi,7)],.009,ST2,5)
    for s in [-1,1]:
        stroke([(-.071,.753),(-.068+.116*s,.831),(-.069+.101*s,.897)],.029,.061)
        stroke([(-.064,.723),(-.088+.129*s,.671),(-.084+.203*s,.731)],.013,.079)
        q.ball(p(-.077+s*.047,.762,.139),.034,ST,10,6)
        for h1 in [.292,.589]:
            stroke([(s*.081,h1),(s*.199,h1-.02),(s*.246,h1+.045)],.04,.046)
            for k in [-1,0,1]:
                stroke([(s*.236,h1+.03),(s*(.279+k*.042),h1+.06),(s*(.266+k*.053),h1+.091)],.019,.046)
    q.ball(p(-.076,.742,.082),(.119,.103,.096),ST,13,8)
    q.ball(p(-.085,.711,.118),(.085,.071,.067),ST2,12,6)
    q.ball(p(.012,.644,.075),.068,ST,12,6)

def rail_relief(q,L):
    r=(L-.63)*.5
    for sign in (-1,1):
        for k in (-1,1):
            def u(x,h,b=0):return V(k*r*x,sign*(.119+b),.42+h)
            # 缠枝与卷云，由高到低有浅浅的出挑
            q.tube([u(x,.041*sin(2.46*pi*x-.821),.003) for x in np.linspace(.02,.97,23)],.008,ST,5)
            for off,s in [(.225,-1),(.661,1)]:
                q.tube([u(off+.132*(1-t*.83)*cos(7.5*t),(.012+.056*(1.-t*.841)*sin(7.5*t))*s,.004) for t in np.linspace(0,1,17)],.008,ST,5)
        for i,a in seq(6):
            q.ball((cos(a)*.066,.122*sign,.42+sin(a)*.053),(.022,.009,.017),ST,6,4)
        q.ball((0,.126*sign,.42),(.038,.011,.037),ST,8,5)
