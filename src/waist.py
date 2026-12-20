"""彩枋、上腰箍、檐间短圆构件，和不同瓦色时期的脊座。"""
from geom import *
from palette import *

def panelwaist(q,i,j,r,z0,h,half,n):
    # 上下层可见画芯的长宽比不同，弧段中部的重复节奏也不同。
    q.ring((0,0,z0-.05),r-.27,r,h-z0+.06,INDIGO,18,-half,half)
    q.lathe((0,0,0),[(r-.28,h-.38),(r-.28,z0+.164)],HUAC,18,-half,half,uv=(2,1))
    base=[0,10.474,16.475][j]
    e=h-.256
    gap=(.511 if j==1 else .508)/r
    panels=[(0,2*half-2*gap,(HXW if i%2==0 else HXD))] if j==1 else [(side*.5*half,half-1.41*gap,HXF if (i+int(side>0))%2==0 else HXC) for side in [-1,1]]
    for cen,width,pig in panels:
        left=cen-width/2;right=cen+width/2
        q.lathe((0,0,0),[(r+.058,base),(r+.058,e)],pig,21,left,right,uv=(1,1))
        for shift in [left,right]:
            q.cyl(pol(r+.009,shift,base),.0657,e-base,TEAL if i%2==0 else INDIGO,12)
            q.cyl(pol(r+.021,shift+(1 if shift==left else -1)*.0056,base),.0342,e-base,NAVY,10)
    # 按正面照片分档。画上可见金纹与小圆柱，不据此增加主体落地柱数。
    for t in [0,1] if j==2 else [0]:
        a=(t-1)*half
        rr=.323 if j==1 else .247
        core=pol(r+.029,a,base-.017)
        q.lathe(core,[(rr,0),(rr,e-base+.024)],HXU,44,a-pi/2,a+1.5*pi)
        q.cyl(core-Z*.029,rr+.013,.033,DEEP,24)
        q.cyl(core+Z*(e-base+.004),rr+.007,.033,TEAL,24)
    for z,dz,ex,col in [(base-.077,.095,.108,ST3),(base-.147,.083,.135,BSH),(base-.208,.071,.175,BLITE),(base-.267,.059,.198,BSH),(base-.473,.213,.223,BLUE),(base-.498,.037,.251,BSH),(base-.557,.065,.227,BLITE),(base-.624,.093,.209,BSH)]:
        q.ring((0,0,z),r-.072,r+ex,dz,col,27,-half,half,.012)
    for k in range(6):
        aa=-half+k*half/3
        q.rod(pol(r+.223,aa,base-.486),pol(r+.223,aa,base-.25),.0069,ST3,5)
    q.lathe((0,0,0),[(r+.208,h-.216),(r+.208,h+.026)],HXR,26,-half,half,uv=(4 if j==1 else 3,1))
    q.torus((0,0,h-.244),r+.039,.037,JADE,18,7,-half,half)
    q.lathe((0,0,0),[(r-.118,h+.056),(r-.118,h+.735)],HXP,24,-half,half,uv=(n/12,1))
    b=pol(8.19 if j==1 else 4.58,half,h-.538);e=pol(r,half,h-.538)
    q.beam(b,e,.42,.604,TEAL,.026)
    q.beam(b+Z*.22,e+Z*.22,.45,.062,GOLD)
    q.beam(b-Z*.245,e-Z*.245,.47,.063,INDIGO)
def nails(q,data,u0,u1,a,mat,r,fn):
    ro,ri,h0,h1,p,n,rib=data
    if mat!=BLUE:return
    for v in ([.014,.179,.456] if ro<11 else [.016]):
        if not (u0<=v<u1):continue
        p=fn(data,v,a,.008+r*(1-(1-ri/ro)*v)**.94)
        q.cyl(p-Z*.019,.0194,.047,BRONZE,8)
        q.ball(p+Z*.03,(.023,.023,.019),GOLD,9,5)
def faces(q,pt,a,r,m):
    n=pol(1,a);v=pol(1,a+pi/2)
    base=pt+n*.119
    t=r*.643
    q.add(Mesh().torus((0,0,0),r*.71,.00521,m,14,5),T(base)@Rz(a+pi/2)@Rx(pi/2))
    row=[]
    for x in range(13):
        theta=x*.43
        row.append(base+n*.004+(v*cos(theta)+Z*sin(theta))*t*(1.-x/15))
    q.tube(row,.006,RIB[m],4)
def crest(q):
    # 宝顶基座，金轮下覆莲及蓝琉璃瓦脊
    q.lathe((0,0,0),[(.795,.69),(.79,.78),(.715,.953),(.679,1.28),(.682,1.359),(.749,1.407)],GOLD,96)
    for i,a in seq(30):
        n=pol(1,a);v=pol(1,a+pi/2)
        coords=[]
        for j in range(13):
            theta=2*pi*j/12
            coords.append(n*(.73+.046*cos(theta))+v*.092*sin(theta)+Z*(1.099-.155*cos(theta)))
        q.tube(coords,.012,BRASS,5)
        q.ball(n*.767+Z*1.17,(.036,.036,.048),TYPEGOLD,9,5)
    for i,a in seq(24):
        q.tube([pol(1.385-t*.146,a+.122*t,.391-.23*sin(t*pi)) for t in np.linspace(0,1,21)],.028,BLITE,6)
        for v in [1,-1]:
            q.tube([pol(1.335-t*.113,a+.126+v*.073*t,.301-.124*cos(t*4)) for t in np.linspace(0,1,15)],.021,BSH,6)
