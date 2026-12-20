"""后期出字和档案镜。空间图线另见 tracing.py。"""
import bisect
from math import pi,sin,cos
from lettering import *
TITLE='天坛营造记'
SUBTITLE='木石与天光'
DATELINE={}
SOURCE=()
CURRENT=[]
def activate(s,text):
    global SOURCE,CURRENT
    strip.cache_clear()
    if text['date']:DATELINE[s.n]=text['date']
    else:DATELINE.pop(s.n,None)
    SOURCE=tuple(text['citation'])
    CURRENT=text['subtitles']
SPECS={
  70:(.03,3.13), 71:(2.50,6.86),6:(.18,4.73),38:(.13,5.88),
  42:(.16,4.68),1:(.31,2.987),4:(.12,4.935),13:(.37,4.86),63:(.27,4.27),
  49:(.168,3.36),83:(.31,4.833),74:(.31,4.365),76:(.11,3.64)
}
@lru_cache(8)
def strip(n):
    info=SOURCE if n else ('美国国家档案馆 · 李忠义','馆藏编号 111-SC-75017','《天坛各处匾额里的时代变迁》')
    scale=[(42,'Medium',GILT,1.45),(49,'Medium',PAPER,0),(44,'Regular',BONE,.38)]
    w,h=1194,314;left=1097
    p=Image.new('RGBA',(w,h));d=ImageDraw.Draw(p)
    top,middle,bottom=77,155,230
    for j,(txt,(size,wgt,c,k)) in enumerate(zip(info,scale)):
        y=[top,middle,bottom][j]
        if j==0:txt='资料  %02d     %s'%(n or 71,txt)
        assert length(txt,size,wgt,k)<left-38,(n,txt)
        paint(p,left,y,txt,size,wgt,c,k,'right')
    d.line((1135,60,1135,252),fill=GILT+(241,),width=4)
    return shadow(p,3,5,(0,3),.85)
# 字幕时刻全部落在 24 帧整数刻上
def subt(t,s):
    x=round((t-s.begin)*24)
    for cue in CURRENT:
        if cue['start']<=x<cue['end']:return cue['text']
    return None
def lower(c,s,t):
    if s.n>=90:return
    a=fade(t,s.begin,s.end-(1.905 if s.n==89 else .003),.293 if s.n!=1 else .493,.204 if s.n!=89 else .67)
    if a>.001:
        c.corner(1780,870,'right','corner',166,W-1780,H-870,a)
        if s.n==71 and t<ARCH_POINT:c.im(strip(0),W-1194-107,1592,a)
        else:c.im(strip(s.n),W-1194-107,1592,a)
    v=subt(t,s)
    if not v:return
    c.corner(2252,355,'left','speech',106,(W-2252)//2,H-355,1.)
    c.word(W*.5,1986,v,83,'Demibold',(255,254,248),space=2.6,kind='subtitle')
def date(c,s,t):
    n=s.n
    if n==13 or n not in DATELINE:return
    head,tail=DATELINE[n]
    if n==70 and not (ROOT/'local'/'archive.jpg').is_file():head,tail='旧影对位','场景示意   ·   档案照片待配'
    if n in (71,72) and not (ROOT/'local'/'letters'/('祈年殿.png' if n==71 else '皇穹宇.png')).is_file():
        tail='形制推演   ·   字样待配'
    a,b=SPECS.get(n,(.168,min(4.96,s.sec-.12)))
    x=t-s.begin
    op=fade(x,a,b,.421,.447)
    if op<.004:return
    u=sm((x-a)/.774);Y=237+(1-u)*23
    if n==70 and (ROOT/'local'/'archive.jpg').exists():
        c.word(2710,632,'1900',169,'Normal',PAPER,op,7,'left','date')
        c.line([(2715,769),(2715+172*u,769)],GILT,4,op,False)
        c.word(2715,879,'清末的祈年殿',64,'Regular',BRIGHT,op,7,'left','date')
        return
    digits=head.isdigit()
    width=1680 if digits else 1424
    c.corner(width,968,'left','upper',103,0,0,op)
    c.line([(205,Y+107),(205+mix(1,129,u),Y+107)],GILT,4,.96*op,False)
    c.word(197,Y,head,152 if digits else 112,'Normal' if digits else 'Medium',PAPER,op,6 if digits else 13,'left','date')
    c.word(201,Y+179,tail,47,'Medium',BRIGHT,op,3,'left','date')
@lru_cache(1)
def titlelines():
    w=1276;r=451
    im=Image.new('RGBA',(w,w));d=ImageDraw.Draw(im);m=w/2
    for dia,q in [(r,156),(r+10,110),(r-18,101),(330,78)]:
        d.ellipse((m-dia,m-dia,m+dia,m+dia),outline=GILT+(q,),width=2)
    def point(r,a):return (m+r*cos(a),m+r*sin(a))
    for j in range(108):
        a=pi*2*j/108.
        k=j%9==0
        d.line((point(r-(24 if k else 10),a),point(r+(13 if k else 1),a)),GILT+(164 if k else 90,),3 if k else 2)
        if j%27==0:
            x,y=point(r+10,a)
            d.ellipse((x-6,y-6,x+6,y+6),fill=GILT)
    for n in range(4):
        a=-pi*.75+.5*pi*n
        d.line((point(330,a),point(330,a+pi/2)),GILT+(81,),2)
    return im
def title(c,s,t):
    l=t-s.begin
    q=fade(l,.008,s.sec-.11,1.036,.637)
    if q<=0:return
    c.darken(q*.414,(4,13,20))
    # 点、方、圆位置取意于方井和层叠的圆檐。
    x=W*.5;y=977
    c.im(titlelines(),x-638,y-638,q*.844)
    v=sm((l-.202)/3.971);tracker=298.+v*32.
    for j,letter in enumerate(TITLE):
        a=fade(l,.155+.095*j,s.sec-.103,.765,.711)
        c.word(x+(j-2)*tracker,y-44+(1.-sm((l-.083*j)/1.43))*32,letter,249,'Regular',PAPER,a,0,'center','title')
    a=fade(l,1.18,s.sec-.229,.813,.618)
    c.line([(x-678,y+198),(x-359,y+198)],GILT,3,a*.882,False)
    c.line([(x+359,y+198),(x+678,y+198)],GILT,3,a*.882,False)
    c.word(x,y+198,SUBTITLE,72,'Medium',BRIGHT,a,34,'center','title')
# 1900 年公有领域照片。变更取景，不重建照片中缺失的文字。
ARCH_POINT=455.5
@lru_cache(1)
def oldphoto():
    a=cv2.cvtColor(cv2.imread(str(ROOT/'local'/'archive.jpg')),cv2.COLOR_BGR2RGB)
    if a.shape[:2]!=(2290,3020):raise ValueError('档案图片的画幅需为 3020 × 2290')
    return a
def archive(c,t):
    im=oldphoto();h,w=im.shape[:2];k=c.k
    end=ARCH_POINT
    # 第一段展示完整照片，包括底片下沿手写编号。随后切入檐下。
    cut=449.375
    if t<cut:
        p=clip((t-446)/(cut-446))
        scale=mix(.676,.734,p**.91)
        cx=1510;cy=1145
        c.darken(.986,(12,24,32))
        x=round(1380-1510*scale);y=round(1000-1145*scale)
        rect=np.int32(np.rint(np.array([x,y,scale*w,scale*h])*k))
        x,y,w,h=rect
        c.frame[y:y+h,x:x+w]=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    else:
        p=clip((t-cut)/(end-cut));a=1.-(1.-p)**1.532
        cx=mix(1646,1642,a);cy=mix(663,612,a)
        window=math.exp(mix(math.log(2188.),math.log(705.),a))
        scale=3840*k/window
        transform=np.array([[scale,0,c.w*.5-cx*scale],[0,scale,c.h*.5-cy*scale]],float)
        cv2.warpAffine(im,transform,(c.w,c.h),dst=c.frame,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def credits(c,s,t):
    n=s.n;x=212
    v=t-s.begin
    u=fade(v,.01,s.sec-.1,.67,.63)
    c.corner(3328,H,'left','edge',212,0,0,1.)
    c.darken(.169,(3,10,19))
    y=545
    settings=ROOT/'local'/'credits.json'
    block=json.loads(settings.read_text(encoding='utf-8')).get(str(n),{}) if settings.is_file() else {}
    c.word(x,y,block.get('title','营造与考据' if n==90 else '影像与工程'),101,'Medium',PAPER,u,14,'left','title')
    c.line([(x+4,y+128),(x+4+u*253,y+128)],GILT,4,u,False)
    lines=[
     ('测绘','曹鹏《中国古建筑测绘大系·天坛》'),
     ('尺度','李忠义《北京天坛圜丘坛建筑尺度研究》'),
     ('工艺','李诫《营造法式》   清工部《工程做法》'),
     ('复原','施工次序、佚失形制与雕刻深度含推定'),
     ('校注','各镜编号对应分镜档案及文献索引')
    ] if n==90 else [
     ('模型','三维构件、安装顺序与复原镜头'),
     ('光影','独立机位与环境光'),
     ('档案','史料出处见各镜的参考目录'),
     ('文本','分镜、字幕和出处按镜头管理'),
     ('字体','小米 MiSans    牌匾图样单独接入'),
    ]
    lines=block.get('lines',lines)
    if not (1<=len(lines)<=5):raise ValueError('片尾每页可写一至五项')
    for i,(head,detail) in enumerate(lines):
        alpha=fade(v,.081+i*.085,s.sec-.1,.728,.725);yy=y+277+i*148
        c.word(x+2,yy,head,46,'Medium',GILT,alpha,8,'left','date')
        c.word(x+217,yy,detail,53,'Regular',PAPER,alpha,1,'left','date')
    if n==91:
        c.word(x,1723,block.get('footer','天坛营造记    ·    开放创作工程'),45,'Medium',GILT,u,2,'left','date')
    else:
        c.word(x,1723,block.get('footer','分构件建造方法参考   Krish Nerkar    /    sagrada-familia'),43,'Regular',BONE,u,1.8,'left','date')
def overlay(c,s,t,rc=None,graphics=True):
    if s.n>=90:
        credits(c,s,t)
        if s.n==91:c.darken(ramp(t,DURATION-1.02,DURATION-.04),(0,0,0))
        return c.done()
    if s.n==3:title(c,s,t)
    elif (s.n==70 or s.n==71 and t<ARCH_POINT) and (ROOT/'local'/'archive.jpg').exists():archive(c,t)
    if graphics:
        from tracing import draw
        draw(c,s,t,rc)
    date(c,s,t)
    lower(c,s,t)
    if s.n==1:c.darken(1.-ramp(t,-.04,.507),(0,0,0))
    if s.n==89:c.darken(.35*ramp(t,s.end-.803,s.end),(8,16,22))
    return c.done()
