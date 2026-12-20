"""明镜与匾心的实体起伏。位移读自亲手定形的雕稿。下层保留素底，上层有单独法线、夹角遮蔽和 UV。"""
from geom import *
from palette import *
import cv2
from chisel import curve
from panlong import dragonmask
def relief(name,rect,d,ao,mask,ma,ceiling=False):
    # 单位米。屏幕坐标 u 向右 v 向下。俯仰决定模型中的右向量。
    sy,sx=d.shape
    W,H=rect
    ids=np.arange(sx*sy,dtype='uint32').reshape(sy,sx)
    a=ids[:-1,:-1]
    if mask is not None:a=a[mask[:-1,:-1]|mask[:-1,1:]|mask[1:,:-1]|mask[1:,1:]]
    a=a.ravel()
    selected=np.zeros_like(ids,'bool').ravel()
    for off in (0,1,sx,sx+1):selected[a+off]=True
    backmap=np.cumsum(selected,dtype=np.uint32)-1
    F=np.vstack([backmap[a],backmap[a+sx],backmap[a+1],backmap[a+1],backmap[a+sx],backmap[a+sx+1]]).T.copy()
    dy,dx=np.gradient(d.astype('f'),H/(sy-1),W/(sx-1))
    y,x=np.nonzero(selected.reshape(sy,sx))
    dx=dx[y,x];dy=dy[y,x];sz=1/np.sqrt(1+dx*dx+dy*dy)
    v=np.empty((len(x),10),'f');u=x/(sx-1);t=y/(sy-1)
    if ceiling:
        v[:,0]=(.5-u)*W;v[:,1]=(.5-t)*H;v[:,2]=-d[y,x]
        v[:,3]=dx*sz;v[:,4]=dy*sz;v[:,5]=-sz
    else:
        v[:,0]=(u-.5)*W;v[:,1]=-d[y,x];v[:,2]=(.5-t)*H
        v[:,3]=-dx*sz;v[:,4]=-sz;v[:,5]=dy*sz
    v[:,6]=u;v[:,7]=1-t;v[:,8]=ma;v[:,9]=ao if np.isscalar(ao) else ao[y,x]
    q=Mesh(name);q.v.frombytes(v.tobytes());q.f.frombytes(F.tobytes())
    return q
@lru_cache(None)
def mirror(R=.542,n=1537):
    # 16 bit 高度和 8 bit 遮蔽分离。最外两道凸圆线同时作为藏边。
    if not (OUT/'carved.png').exists():
        import longfeng
        longfeng.save()
    f=cv2.imread(str(OUT/'carved.png'),-1).astype('f')/470
    g=cv2.imread(str(OUT/'gild.png'),-1).astype('f')/190
    def read(k):
        yy,xx=np.mgrid[:n,:n].astype('f')*2/(n-1)-1
        return cv2.remap(k,2*(514+520*xx),2*(570+508*yy),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    y,x=np.ogrid[-1:1:n*1j,-1:1:n*1j];r=(x*x+y*y)
    d=R*(.0008+read(f)*.69/520+.017*(1.-r))
    return relief('龙凤明镜 · 贴金木雕',(2*R,2*R),d,read(g),r<1.0004,MIRROR,True)
@lru_cache(None)
def raised(kind,W,H):
    # 不以电脑字库代替牌匾。可放置有权使用、已经透视校正的白字黑底高度图。
    path=ROOT/'local'/'letters'/(kind+'.png')
    if not path.exists():return None
    pic=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
    if pic is None or np.max(pic)<18:raise ValueError(str(path))
    if kind=='档案':
        fm=pic/255.
        q=cv2.GaussianBlur(pic,(0,0),1.2)
        d=(.007+.012*q/255.)*np.clip(fm*3,0,1)-.003
        return relief('清代旧额 · 影像明暗',(W,H),d,.28+fm*.67,d>-.002,OLDGOLD)
    h=1169 if kind=='祈年殿' else 873;w=round(h*W/H)
    field=cv2.resize(pic,(w,h),interpolation=cv2.INTER_AREA).astype('f')/255.
    dist=cv2.distanceTransform((field>.44).astype('uint8'),cv2.DIST_L2,5)
    df=np.clip(dist/4.3,0,1)
    d=(.005+.013*field+.021*np.sqrt(2*df-df*df)+.004*np.minimum(1.,dist/18.))*min(1,H/1.83)
    d=cv2.GaussianBlur(d,(0,0),.749)-.0075
    return relief(kind+' · 据实物勾线阳文',(W,H),d,.68+.32*df,d>-.002,TYPEGOLD)
def ribbon(q,coords,rad,m=BRASS,n=7,step=.012):
    pts=curve(coords,False,step)
    if type(rad)==tuple:
        p,w,t=rad;rs=[p+(w-p)*min(1.,(1-abs(2*i/(len(pts)-1)-1))**t) for i in range(len(pts))]
    else:rs=rad
    q.tube(pts,rs,m,n)
def floret(q,x,z,s,c,side):
    for i,a in seq(5):
        r=.069*s
        q.tube([(x+v*r*cos(a+.43-.29*v),-.166*s-.024*v*s,z+v*r*sin(a+.43-.29*v)) for v in [.16,.51,.81,1.16]],[.01*s,.028*s,.032*s,.003*s],c,6)
    q.ball((x,-.2*s,z),.031*s,TYPEGOLD,10,6)
@lru_cache(None)
def framepanel(length,band,scale,nlobes,twine,wing=False):
    """匾边装饰按实物外轮廓做镂空，缺少定测的龙鳞、鬃须作装饰性推演。上侧水平放置，内缘 z=0。"""
    q=Mesh('龙纹透雕 · 槛')
    L=length;B=band;S0=scale
    def u(x,k,depth=.112):return V(x,-depth*S0,k*B)
    def line(pts,r,ma=BRASS,N=6):ribbon(q,pts,r,ma,N,max(.009,S0*.016))
    q.box((0,-.068*S0,.037*B),(L,.105*S0,.102*B),BRONZE,.012*S0)
    q.box((0,-.108*S0,.04*B),(L,.065*S0,.047*B),TYPEGOLD,.004*S0)
    # 多瓣随形木胎，边线鎏金
    lip=[]
    for j in range(nlobes*8+1):
        b=j/(nlobes*8);x=L*(b-.5)
        h=.865+.096*sin(pi*(j%8)/8)**1.48+.02*sin(pi*2*b)
        if wing:h+=.09*sin(b*pi)-.31*max(0,abs(2*b-1)-.87)/.13
        lip.append(u(x,h,.098))
        if j>0:
            a0=lip[-2];a1=lip[-1]
            p0=u(a0[0],.22 if not wing or abs(a0[0])<L*.35 else .42,-.018)
            p1=u(x,.22 if not wing or abs(x)<L*.35 else .42,-.018)
            q.face([p0,p1,a1+Y*.135*S0,a0+Y*.135*S0],DARKGOLD)
            q.face([a0,a1,a1+Y*.162*S0,a0+Y*.162*S0],UMBER)
    q.tube(lip,.034*S0,BRASS,8)
    for i in range(nlobes):
        x=L*((i+.5)/nlobes-.5);dx=L/nlobes;s=(-1)**i
        for k in [1,-1]:
            l=.265 if k<0 else .694
            pt=[]
            for t in np.linspace(0,1,14):
                a=t*8.1*s+.81*k; r=(1-.85*t)
                pt.append(u(x+dx*(.456*cos(a)*r+.061*s),l+k*.221*sin(a)*r,.123+.026*cos(a)))
            q.tube(pt,np.linspace(.027*S0,.011*S0,len(pt)),GOLD,6)
            line([u(x-.55*dx*s,l,.088),u(x-.15*dx*s,l+.19*k,.12),u(x+.32*dx*s,l+.16*k,.118),u(x+.57*dx*s,l-.096*k,.123)],(.006*S0,.027*S0,.62),OLDGOLD)
    # 穿枝与小涡纹。双层叠起，在不同角度下留下深浅交错的金线。
    for i in range(nlobes*2):
        dx=L/nlobes*.5
        x=L*((i+.5)/(2.*nlobes)-.5)
        for j in [-1,1]:
            for a in (1,-1):
                points=[]
                for k in range(16):
                    t=k/15;theta=a*(t*6.53+.011*i)+1.4*j+.35*sin(i)
                    px=x+(.33*a+.457*(1.-.91*t)*cos(theta))*dx
                    py=.516+.282*j+.104*(1.-.72*t)*sin(theta)
                    points.append(u(px,py,.166+.047*sin(i*2.24+a+.07*k)))
                q.tube(points,[S0*(.0195-.0073*t/15) for t in range(16)],TYPEGOLD if (i+j)%3 else BRASS,5)
        xj=x+dx*.421
        l=.302+.347*(i%2)
        line([u(xj-dx*.82,l-.146,.17),u(xj-dx*.68,l+.089,.14),u(xj+.123*dx,l+.084,.19),u(xj+.938*dx,l-.177,.153)],(.007*S0,.025*S0,.671),BRASS)
    # 每一段盘身的高低起伏相位独立，成对朝珠。侧龙有角、须、爪和流焰。
    for j in range(twine):
        way=1 if j%2==0 else -1
        def f(t,y,dep=.171):return u(L*((j+.5+way*(t-.5))/twine-.5),y,dep)
        def body(t):return f(t,.481+.208*sin(4.19*pi*t+.02),.164+.026*sin(5.39*pi*t-.45))
        p=[body(t) for t in np.linspace(.014,.789,54)]
        q.tube(p,[S0*(.008+.039*(j/53)**.47) for j in range(54)],BRASS,8)
        for i,pt in enumerate(p):
            if i%3==1 and i>5:
                v=norm(p[i+1]-p[i-1]);n=cross(v,Y)*S0*.046
                q.tube([pt-n*.89,pt-v*.016-n*.51-Y*.028*S0,pt+v*.011-Y*.047*S0,pt+v*.013+n*.51-Y*.027*S0,pt+n*.9],.007*S0,TYPEGOLD,5)
        for t,side in [(.288,-1),(.413,1),(.598,-1),(.666,1)]:
            base=body(t);end=f(t+.128,.5+side*.297,.193)
            joint=f(t+.123,.52+side*.1,.21)
            q.tube([base,joint,end],[.019*S0,.016*S0,.011*S0],BRASS,7)
            for k in [-1,0,1]:
                q.tube([end,f(t+.15+k*.044,.49+side*.34,.186),f(t+.14+k*.064,.53+side*.312,.2)],[.01*S0,.009*S0,.004*S0],TYPEGOLD,6)
        z=.487
        q.add(dragonmask(),T(f(.817,z,.203))@Ry(way*-.53)@S(.65*S0))
        for s in (-1,1):
            line([f(.718,z+s*.094,.213),f(.622,z+s*.209,.223),f(.542,z+s*.167,.201),f(.495,z+s*.287,.181)],(.009*S0,.018*S0,.58))
            line([f(.836,z+s*.094,.223),f(.94,z+s*.186,.235),f(.914,z+s*.292,.219),f(.803,z+s*.319,.184)],(.006*S0,.015*S0,.54),TYPEGOLD)
    if twine%2==0:q.ball(u(0,.482,.202),.069*S0,TYPEGOLD,12,7)
    return q
def tablet(m=QNB,width=2.606,height=3.624):
    kind='皇穹宇' if m==HQB else '档案' if m==QCO else '祈年殿'
    q=Mesh('华带匾 · '+kind)
    W=width;H=height;sc=W/2.606
    w=W*(.625 if kind!='皇穹宇' else .655);h=H*(.699 if kind!='皇穹宇' else .681)
    q.box((0,.051*sc,0),(w+.132*sc,.228*sc,h+.117*sc),UMBER,.021*sc)
    q.box((0,-.047*sc,0),(w+.018*sc,.061*sc,h+.018*sc),PLAQUE,.007*sc)
    lettering=raised(kind,w,h)
    if lettering is not None:q.add(lettering,T(0,-.0775*sc,0))
    thick=(W-w)*.5
    for s in [1,-1]:
        ms=framepanel(h+2*thick,thick,sc,11,2)
        q.add(ms,T(w*.5*s,0,0)@Ry(pi*.5*s))
        bar=framepanel(W*(1.36 if s==1 else .903),(H-h)*.5,sc,14 if s==1 else 12,2,True)
        q.add(bar,T(0,0,h*.5*s)@Ry(0 if s==1 else pi))
    # 额顶中心立龙，须及宝珠。
    z=h*.5+(H-h)*.227
    q.add(dragonmask(),T(0,-.255*sc,z+.006*sc)@S(1.016*sc))
    for s in [-1,1]:
        ribbon(q,[(s*sc*a,-b*sc,z+c*sc)for a,b,c in [(0,.208,-.05),(.19,.207,-.034),(.277,.20,.052),(.336,.178,.106)]],(.007*sc,.019*sc,.62),TYPEGOLD)
    return q
