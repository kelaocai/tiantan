"""离线生成石、砖、木、彩画、格心、瓦作和匾额纹样。天空默认由 sky.py 按四种时段生成。"""
from geom import *
from palette import *
import cv2
from PIL import Image,ImageDraw,ImageFilter
import hashlib,sys
D=OUT/'textures';D.mkdir(exist_ok=True)
np.random.seed(1420)
tex=sorted(set(m[4] for m in MATS))
size=1024; N=size
y,x=np.mgrid[:N,:N].astype('f')/N
def noise(h,w=None):
    if w==None:w=h
    a=np.random.normal(0,1,(h,w)).astype('f')
    return cv2.remap(a,x*w,y*h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def fb(k0=2,falloff=.65,n=8):
    return sum(noise(k0*2**i)*falloff**i for i in range(n))
def save(name,pix,rough=0.0):
    ar=np.array(pix) if not isinstance(pix,np.ndarray) else pix
    if ar.ndim==2:ar=np.stack([ar]*3,-1)
    if rough:ar=ar.astype('f')*(1+fb(8,.72,7)[:,:,None]*rough)
    Image.fromarray(np.clip(ar,0,255).astype('uint8')).convert('RGB').save(D/(name+'.png'),compress_level=3)
def surf():
    n=fb();b=fb(4,.75);g=fb(16,.8,6);dust=noise(1024);pit=np.maximum(0,dust-1.43)
    save('grain',241+g*3+dust*4)
    save('lacquer',244+g*.8+n*2+noise(4,110)*2+dust*2)
    save('glaze',244+b*2+g*1.2+dust*1.7+noise(3,63)*2)
    save('gilt',247+b*1.85+g*2+dust*2.4)
    save('needle',204+n*10+g*21+dust*19+noise(36,290)*13)
    save('stone',229+g*4+b*3+3*n+dust*7-21*pit-14*np.exp(-abs(1.5*n+.5*b)*12))
    save('plaster',229+noise(3,38)*3+b*5+g*3+dust*9-20*pit-(np.maximum(.35-y,0))*45)
    soil=(207+9*n+g*9+b*8+dust*16-24*pit)
    save('dirt',np.stack([soil+n*4,soil,soil-n*11],-1))
    save('rope',218+24*np.cos((x*4+y*11+b*.02)*tau)+noise(98,20)*8+12*dust)
    warp=x+.008*noise(3,6)+.002*noise(6,22)+.0007*b
    grain=np.cos(46*tau*warp+noise(3,32)*1.2)+np.sin(90*tau*warp)
    l=230+noise(3,45)*7+noise(12,145)*6+grain*6+noise(25,512)*5+3*dust-11*pit
    save('wood',np.stack([l+4,l,l-5],-1))
    for name,length,height in [('pave',6,6),('wall',5,12)]:
        up=x*length+.0015*g
        if name=='wall':up+=np.floor(y*height)*.5
        a=up%1.;h=(y*height+.0018*g)%1
        m=np.minimum(np.minimum(1-a,a),np.minimum(1-h,h)*length/height)
        tab=np.random.randn(height,length).astype('f')
        rand=tab[np.floor(y*height).astype('i')%height,np.floor(up).astype('i')%length]
        brick=221+rand*10+b*4+g*5+6*dust-17*pit
        brick-=np.clip((.014-m)*120,0,1)*92+np.clip((.024-m)*35,0,1)*21
        brick+=np.clip(1-abs(.018-m)*210,0,1)*14
        save(name,np.stack([brick+rand*3,brick,brick-rand*3],-1))
# 二方连续画、卷草、夔龙。画布均为原创的程序化图案。
gold='#f9c665'; ochre='#ad6523';pale='#ffe6a3';red='#a62b1f';black='#191c22';ink='#0a284b';aqua='#4fbdb2';blue='#124a87';teal='#147971';green='#48975c';cream='#d9e6c4'
def begin(bg):
    global pic,d
    pic=Image.new('RGB',(N,N),bg);d=ImageDraw.Draw(pic)
def path(points,c,w=3):d.line(points,fill=c,width=max(1,int(w)),joint='curve')
def dot(x,y,r,c,co=None,w=2):
    d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=co,width=w)
def frame(insets,colors):
    for s,c in zip(insets,colors):d.rectangle((s,s,1023-s,1023-s),fill=c)
def rr(x,y,w,h,co,r=25,outline=None,l=2):
    d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),r,fill=co,outline=outline,width=l)
def flower(cx,cy,r,count=8,c=gold,base=teal,a0=0):
    dot(cx,cy,r*1.01,base,c,int(r*.046+1))
    for j,a in seq(count):
        a+=a0;pts=[]
        for i,b in seq(28):
            u=(.48+.4*cos(b))*r;v=(.25+.06*cos(2*b))*r*8/count*sin(b)
            pts.append((cx+cos(a)*u-sin(a)*v,cy+sin(a)*u+cos(a)*v))
        d.polygon(pts,c,base)
        path([(cx+cos(a)*r*k,cy+sin(a)*r*k) for k in (.27,.65)],ochre,r*.028)
    dot(cx,cy,r*.33,red,c,max(1,int(r*.05)));dot(cx,cy,r*.16,c)
def spiral(cx,cy,r,a,c,w=5,s=1,yr=1):
    pts=[(cx+cos(a+s*q*9)*(1-q)*r,cy+sin(a+s*q*9)*(1-q)*r*yr) for q in np.linspace(0,1,56)]
    path(pts,c,w)
def vine(cx,cy,size,c=gold):
    for i,a in seq(6):
        b=a+pi/2
        spiral(cx+size*cos(a),cy+size*sin(a),size*.6,b,c,size*.085)
        path([(cx+size*(.5+.61*t)*cos(a+.4*sin(t*pi)),cy+size*(.5+.61*t)*sin(a+.4*sin(t*pi))) for t in np.linspace(0,1,21)],c,size*.064)
    flower(cx,cy,size*.63,8,c,ink)
def dragon(cx,cy,scale=1,ang=0):
    def p(x,y):return (cx+scale*(x*cos(ang)-y*sin(ang)),cy+scale*(x*sin(ang)+y*cos(ang)))
    def stroke(coords,c,w):path([p(*xy) for xy in coords],c,w*scale)
    def ball2(x,y,r,c):dot(*p(x,y),r*scale,c)
    # 盘身，鎏金鳞片。
    a=np.linspace(1.1*pi,3.45*pi,210);rr=np.linspace(80,205,len(a))+np.sin(4*a)*16
    rows=np.stack([rr*np.cos(a),rr*np.sin(a)],1)
    for c,w in [(ink,42),(ochre,36),(gold,26)]:stroke(rows,c,w)
    for i,(u,v) in enumerate(rows[:-2:2]):
        r=2*i;dx,dy=rows[r+1]-rows[r];an=atan2(dy,dx)+pi/2
        stroke([(u+v1*cos(an)+sin(an)*cos(.17*v1)*4,v+v1*sin(an)-cos(an)*cos(.17*v1)*4) for v1 in range(-11,13,3)],ochre,1.8)
        if not i%2:stroke([(u+11*cos(an),v+11*sin(an)),(u+26*cos(an+.2),v+26*sin(an+.2)),(u+16*cos(an-.33),v+16*sin(an-.33))],pale,3)
    for j,a in enumerate([.25,1.85,3.4,5]):
        def g(u,v):return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a))
        stroke([g(140,0),g(180,-17),g(192,14),g(215,5)],ochre,13)
        stroke([g(140,0),g(180,-17),g(192,14),g(215,5)],pale,7)
        for k in range(-2,3): stroke([g(212,5),g(221,6+k*10),g(240-4*k*k,5+k*13)],gold,4)
    for s in (-1,1):
        for j in range(7):
            stroke([(s*(17+j*4),-19+j*5),(s*(55+j*3),-38+j*8),(s*(68+j*2),-63+j*10),(s*(84+j*2),-70+j*12)],gold if j%2 else ochre,6)
        stroke([(s*20,-30),(s*49,-65),(s*45,-91),(s*68,-112)],pale,7)
        stroke([(s*45,-78),(s*73,-93)],pale,6)
    ball2(0,-4,51,ochre);ball2(0,-7,45,gold);ball2(0,24,32,red)
    for s in (-1,1):
        ball2(s*23,-10,13,ink);ball2(s*23,-10,9,cream);ball2(s*21,-9,5,black)
        stroke([(s*27,16),(s*56,26),(s*84,15),(s*96,30),(s*88,39),(s*81,32)],pale,5)
        stroke([(s*10,-25),(s*29,-32),(s*44,-26)],ink,5)
    ball2(0,9,16,pale)
    for s in (-1,1):ball2(s*7,7,4,ochre)
    for i in range(-2,3):stroke([(i*8,22),(i*9,30)],cream,4)
    stroke([(-24,38),(0,48),(24,38)],gold,6)
def paint():
    for name,field in [('beam',blue),('panel',teal),('gong',ink)]:
        begin(ink)
        for j,c in enumerate([gold,ink,aqua,ink,teal,blue,gold,ink,field]):
            h=[12,23,36,48,71,83,93,107,117][j]
            d.rectangle((h*.18,h,1024-h*.18,1024-h),fill=c)
        for i in (0,1):
            for j in range(17):dot(32+j*60,58+i*907,10,gold)
        for x0 in (0,1024):
            sx=1 if x0==0 else -1
            for j,c in enumerate([ink,gold,cream,ink,aqua,blue,gold,green]):
                k=1-.06*j
                pts=[(x0+sx*k*u,v) for u,v in [(0,95),(84,95),(96,187),(148,181),(167,282),(212,315),(176,411),(228,512),(176,613),(212,709),(167,742),(148,843),(96,837),(84,929),(0,929)]]
                d.polygon(pts,c)
            for h in [279,510,742]:flower(x0+sx*67,h,56,6,gold,ink)
        for k,c in enumerate([ink,cream,ink,aqua,ink,gold,blue if name=='panel' else teal]):
            u=k*7;pts=[(512,104+u),(739-u,138+u),(757-u,222),(860-u,310),(827-u,458),(877-u,512)]
            pts=pts+[(x,1024-y) for x,y in pts[-2::-1]]
            d.polygon(pts+[(1024-x,y) for x,y in pts[-2:0:-1]],c)
        for h in [210,828]:
            for u in [267,758]:spiral(u,h,51,1.5,gold,6,-1 if u>512 else 1)
        if name=='gong':
            for k in range(3):vine(302+210*k,512,81,cream)
        else:
            for j in range(18):
                a=j*tau/18;spiral(512+276*cos(a),512+262*sin(a),32,a,gold,5)
            dragon(512,512,1.07)
        save(name,pic,.024)
    begin(teal);frame([14,24,41,48,83,90],[gold,ink,cream,ink,gold,blue])
    for a in [0,pi/2,pi,3*pi/2]:
        for i in range(-2,3):
            vine(512+cos(a)*340-sin(a)*148*i,512+sin(a)*340+cos(a)*148*i,48)
    for i in range(4):flower(512+(-1)**i*230,512+(-1)**(i//2)*230,77,8,cream,ink)
    flower(512,512,294,12,gold,teal);flower(512,512,147,10,cream,red,.25)
    save('coffer',pic,.028)
    begin(ink)
    for r,c in [(511,red),(490,ochre),(481,gold),(471,teal),(433,blue),(424,gold),(403,ink),(336,red),(318,gold),(311,ink),(292,gold),(282,blue)]:dot(512,512,r,c)
    for n,r,s in [(36,451,26),(18,370,35)]:
        for i,a in seq(n):flower(512+cos(a)*r,512+sin(a)*r,s,8,gold,ink)
    dragon(512,512,1.22,.08)
    save('ceiling',pic,.026)
    begin('#211e21')
    for k in range(-16,17):
        for z in (-1,1):
            path([(k*128,0),(k*128+1024*z,1024)],'#6a241d',20)
            path([(k*128,0),(k*128+1024*z,1024)],'#b53d24',9)
    for i in range(9):
        for j in range(9):
            u=128*i;v=128*j
            for k in (-1,1):
                dot(u+12*k,v,12,'#a23a2a');dot(u,v+12*k,12,'#a23a2a')
            dot(u,v,7,gold)
    save('window',pic,.02)
    # 无文字的色样保留旧索引。入镜题额只走 carvingmesh 实物轮廓。
    for name in ('tablet','dx','hq','ds'):
        begin('#163e99')
        save(name,pic,.005)
    from ornaments import ornaments
    ornaments()
    for name in ('ramp','relief'):
        begin('#777777')
        if name=='ramp':
            for i in range(3):
                for j in range(3):spiral(140+i*340,145+j*340,102,.1,pale,17)
            dragon(512,492,2.04,-1.3)
        else:
            for i in range(2):
                for j in range(2):vine(257+506*i,255+j*508,133,cream)
            frame2=[(x,y) for x,y in [(30,65),(994,65),(994,959),(30,959),(30,65)]]
            path(frame2,cream,15)
        q=cv2.GaussianBlur(np.asarray(pic.convert('L')).astype('f'),(0,0),6)
        save(name,230+(q-128)*.086+np.clip(q-np.roll(q,4,axis=0),-85,65)*.65,.014)
def skies():
    from sky import load
    load(ROOT,OUT)
def roughwood():
    # 镜头前柱身的撕纤、刨痕、细裂与风干节。只影响近景木料。
    np.random.seed(1517)
    rr=np.random.default_rng(1545)
    u=x+.015*noise(2,4)+.005*noise(4,10)+.0025*noise(6,21)+.00042*fb(16,.55,6)
    v=y+.027*noise(8,3)
    c=231.+noise(3,42)*5+noise(6,11)*8+noise(12,126)*5
    for cx,cy,rad in [(.051,.861,.0184),(.962,.791,.018),(.936,.598,.009),(.63,.407,.014),(.12,.519,.011),(.328,.162,.012)]:
        a=(x-cx)/rad;b=(y-cy)*1.23/rad
        d=(a*a+b*b)**.5+.087*noise(37)
        warp=np.exp(-.67*a*a-.052*b*b)
        u+=a*warp*rad*.98
        c-=np.exp(-d**2*.67)*123+np.exp(-abs(d-1.39)*8)*39
        c+=np.exp(-d**2*.165)*np.cos(d*11.)*16
    phase=tau*(u*36+noise(2,22)*.31)
    c+=np.cos(phase)*5+np.sin(phase*2.03)*3-17*(np.cos(phase*.96)*.5+.5)**9
    c+=noise(36,715)*4+noise(182,777)*4+noise(1024)*4
    for i in range(67):
        cx,cy=rr.uniform(.002,.998),rr.uniform(.025,.975)
        q=np.abs((y-cy)/rr.uniform(.039,.23))
        xx=np.abs((u-cx)+.0029*np.sin(y*rr.uniform(51,131)))
        c-=rr.uniform(14,62)*np.clip(1-xx/rr.uniform(.00061,.00141)-q**2,0,1)
    c-=np.exp(-np.abs(u-.01)*2050.)*47.
    save('roughwood',np.stack([c+4,c,c-7],-1))

if __name__=='__main__':
    if 'no-sky' not in sys.argv:skies()
    if 'sky-only' in sys.argv:quit()
    if 'wood-only' not in sys.argv:surf();paint()
    roughwood()
    # 单独进程确保枝叶随机种子独立，可从空目录一次性构建完整图集。
    import subprocess
    subprocess.run([sys.executable,str(ROOT/'src'/'add_sprays.py')],cwd=ROOT,check=True)
    print(len(tex),tex)
