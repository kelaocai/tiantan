"""祈年殿外檐彩枋的图版。参 Daniel Case 拍摄的祈年殿，2014 年。
以照片可辨的颜色交替、箍头、云龙和双凤分布为准。鳞片、卷草和背面补配为推演。
手工线稿直接生成可另行修改的 SVG。图像按实际贴图的圆柱展开方式采样。
"""
from math import *
from pathlib import Path
from contextlib import contextmanager
from chisel import curve
from textures import D,Image,save,ROOT
import numpy as np,cv2
from resvg_py import svg_to_bytes
O=ROOT/'drawing'/'彩枋'
B='#174e92';BB='#0d2b62';M='#308c83';M2='#14706d';M3='#479e8e'
W='#b8d6c0';DARK='#18293d';G='#e9b751';G2='#ffd78a';G3='#c28637';R='#8b422b'
out=[]
def path(d,c=G,w=1,fill='none'):
    out.append(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}"/>')
def shape(d,c=G,w=1,outline=G3):path(d,outline,w,c)
def dot(x,y,r,c=G,t='none',w=1):
    out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{t}" stroke-width="{w}"/>')
def box(x,y,w,h,c,t='none',z=1):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{t}" stroke-width="{z}"/>')
@contextmanager
def at(x=0,y=0,s=1,v=None,a=0):
    if v==None:v=s
    out.append(f'<g transform="translate({x},{y}) rotate({a}) scale({s},{v})">')
    yield
    out.append('</g>')
def flower(x,y,r,c=G):
    with at(x,y,r/24):
        for j in range(8):
            with at(a=j*45):shape('M0 2 C-3 4 -10 15 0 24 C10 15 3 4 0 2',c,1.21,G3)
        dot(0,0,8,G2,G3,1.4);dot(0,0,4,c)
def cloud(x,y,r,turn=1):
    with at(x,y,r*turn,r):
        for col,w in [(DARK,3.35),(W,2.21)]:
            path('M-22 11 Q-12 12 -9 5 C-22 -1 -9 -13 -4 -7 C1 -19 15 -14 11 -7 C25 -6 17 8 9 4 C8 15 -1 7 5 3 C11 0 6 -4 3 -1 C-5 -4 -4 12 -22 11 Z',col,w)
        path('M-11 4 Q-8 -2 -4 0 Q0 -11 9 -4',G,1.97)
def lotus(x,y,g,sz=1.):
    with at(x,y,sz):
        dot(0,0,20,BB,W,2)
        for j in range(6):
            with at(a=j*60):shape('M-2 17 C-19 25 -14 7 0 4 C14 7 19 25 2 17 Q0 34 -2 17Z',g,1.22,W)
        dot(0,0,6,W,BB,1.4);dot(0,0,3,G)
def serpent(coords,d=1.,steep=True):
    pos=curve(coords,False,.98)
    vec=np.gradient(pos,axis=0);vec/=np.maximum(np.linalg.norm(vec,axis=1,keepdims=True),1.e-4)
    ort=vec[:,[1,0]]*np.array([-1,1])
    u=np.linspace(0.,1.,len(pos))
    w=d*(4.9+4.*np.sin(pi*u)**.68+1.23*np.cos(9*u))*(1-u**5)
    def points(pts):return ' '.join('%.2f %.2f'%tuple(a) for a in pts)
    for side in (-1,1):
        P=pos+side*ort*w[:,None]
        if side==1:
            for j in range(4,len(pos)-9,6):
                t=vec[j];n=ort[j]
                a,b,c,e=P[j],P[j+5],P[j]+5.*t+6.*n,P[j]+2.*t+2.*n
                shape('M'+points([a,e,c,b]),G,1.12,G3)
            path('M'+points(P),G3,3.42)
    edge1=pos+ort*w[:,None];edge2=pos-ort*w[:,None]
    shape('M'+points(edge1)+' L'+points(edge2[::-1])+'Z',G,1.52,G3)
    path('M'+points(pos+ort*w[:,None]*.72),G2,1.32)
    path('M'+points(pos-ort*w[:,None]*.51),G3,1.27)
    for j in range(2,len(pos)-4,max(4,round(d*4))):
        a=pos[j];n=ort[j]*w[j];t=vec[j]*w[j]
        for b in [0.,.57]:
            path('M'+points([a+n*(b-.313)])+' Q'+points([a+n*b+t*.299,a+n*(b+.307)]),G3,.79)
        path('M'+points([a-n*.94,a-n*.544+t*.252]),G2,1.03)
def claw(x,y,s,a):
    with at(x,y,s,None,a):
        for col,w in [(G3,9.82),(G,7.),(G2,1.8)]:
            path('M0 0 Q6 -11 16 -8 Q22 -4 34 -17 Q39 -22 42 -21',col,w)
        for j in range(5):
            with at(42,-21,a=j*42-126):
                shape('M-2 -1 Q4 -7 13 -6 Q19 -5 19 1 L13 -2 Q11 -1 4 1 L-2 2',G,1.1,G3)
        dot(41,-22,4,G,G3)
def head(x,y,s,a=0):
    with at(x,y,s,s,a):
        for j in (-1,1):
            with at(0,0,1,j):
                for c,w in [(G3,5),(G,3.4)]:
                    path('M-8 -8 Q-21 -19 -39 -18 Q-29 -14 -48 -14 M-30 -16 L-37 -27 M-17 -11 L-23 -23',c,w)
                for n in range(4):
                    with at(-8,-3,a=n*18-19):shape('M1 0 Q-13 -14 -19 -6 Q-24 -2 -34 -4 Q-27 3 -16 -1 Q-8 2 -5 7 Z',G,1.,G3)
        shape('M-16 5 Q-22 -7 -9 -14 L4 -12 Q13 -12 15 -4 L26 -2 Q32 4 25 7 L10 7 L1 15 L-10 11 Z',G,2.,G3)
        shape('M5 0 Q10 -13 17 -9 L13 -1 Z',G2,1.1,G3)
        dot(9,-3,4.5,W,G3,1.5);dot(10,-3,2.8,DARK);dot(26,1,1.7,R)
        path('M9 7 C19 13 20 7 24 7 L21 13 L6 14 L-2 12',R,3.)
        path('M-4 6 C3 19 14 16 21 16',G2,3)
        for j in range(3):path(f'M{10+j*4} 7 v3',W,2.)
        for d in ['M23 3 C36 1 30 -12 42 -11 C54 -9 55 -21 52 -24','M22 3 C14 25 0 20 11 32 C19 45 40 32 33 31','M2 12 C6 18 -8 23 -16 28 Q-24 37 -26 27']:
            path(d,G3,3.1);path(d,G2,1.78)
def dragon():
    # 龙头朝向枋心，穿过两处云气，尾巴折回。
    serpent([(72,-35),(50,-38),(17,-26),(0,12),(36,31),(72,12),(66,-1),(22,9),(-22,-1),(-30,-34),(-60,-28),(-45,16),(-86,33),(-55,41)],1.02)
    for v in [(48,-36,.85,-46),(23,-32,.8,197),(30,26,.81,85),(-36,26,.74,162)]:claw(*v)
    head(69,-33,.81,31)
    path('M-28 -32 Q-69 -10 -87 -44 C-90 -33 -68 -17 -76 -8',G,2.2)
    cloud(-34,36,.43);cloud(-67,-40,.47);cloud(73,47,.47,-1)
def phoenix():
    # 一翅举起，眼朝向花心。七根尾羽分别回转，不以单线代替。
    for j in range(7):
        with at(-22,5,1-j*.029,1.,a=-8+j*.53):
            d=f'M4 -1 Q-8 {35+j*1.32} -36 {25+j*2.3} C-78 {12+j*5} -96 {14+j*14} -57 {45+j*7} C-38 {54+j*7} 15 {25+j*8} {34+j*7} {58+j*2} C{7+j*8} {49+j*6} -37 {84+j*.5} -75 {48+j*4} Q-109 {8+j*6} -55 {19+j*5} Q-16 {39+j*3} 2 1'
            path(d,G3,3.27);path(d,G if j%2==0 else G2,1.97)
            with at(33+j*7,58+j*2,.47,None,120):shape('M0 1 Q-7 -2 -4 -13 Q-2 -24 6 -19 C19 -15 9 -2 0 1Z',M2,1.87,G2);dot(3,-12,3,G)
    path('M-18 7 Q-38 39 -57 37 Q-88 33 -65 53 Q-54 62 -31 55',G,7)
    path('M-17 9 Q-41 47 -60 42',G2,3)
    shape('M-25 7 C-12 -15 26 -5 42 11 Q20 25 0 17L-24 15Z',G,1.2,G3)
    for j in range(4):
        for k in range(4):
            with at(-10+j*8,5+k*4,.66):path('M-4 0 Q-1 -6 4 0',G3,1.3)
    d='M27 9 C65 -10 11 -16 25 -44 Q33 -55 55 -51'
    for c,w in [(G3,13),(G,10),(G2,3.1)]:path(d,c,w)
    for i in range(4):
        with at(33,-49,1.17,1.16,-9+i*14):path('M-1 0 Q-12 -6 -17 1 Q-25 5 -33 3',G,2.6);dot(-33,3,2.3,G2)
    shape('M32 -48 Q46 -68 51 -57 L70 -43 L52 -49 Q44 -47 32 -48',G,1.3,G3)
    dot(48,-53,3,DARK,W,1)
    for j in range(11):
        with at(-5,4,.761+.056*sin(j),1.13,22.-j*4.04):
            shape('M0 0 Q-15 -47 -73 -55 Q-39 -49 -43 -41 Q-28 -22 -14 -8 Z',G,1.3,G3)
            path('M-4 -6 L-44 -43',G2,1)
    for j in range(4):
        with at(26,16,.54,.79,-35-j*9):shape('M0 0 Q-2 22 9 47 Q14 24 0 0',G,1,G3)
    cloud(-58,-58,.52);cloud(67,33,.57,-1)

def ground(w,h,c):
    out.clear()
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" stroke-linejoin="round" stroke-linecap="round">')
    box(0,0,w,h,c)
def export(key,w,h,label):
    O.mkdir(exist_ok=True,parents=True)
    s=''.join(out)+'</svg>'
    (O/(label+'.svg')).write_text(s,encoding='utf8')
    raw=svg_to_bytes(svg_string=s,width=2610,height=round(2610*h/w))
    im=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
    im=cv2.cvtColor(cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
    save(key,im,.029)
def panel(key,field,narrow,center,label):
    w=1012 if not narrow else 584;h=256
    ground(w,h,field)
    other=M if field==B else B
    for u,t in [(0,DARK),(4,M2),(8,B),(13,W),(16,field)]:
        box(0,u,w,h-2*u,t)
    # 枋心、皮条线、找头、箍头，在两边逐条对折。
    def fringe(x,y,c):
        with at(x,y):
            for j in range(4):
                with at(0,0,a=j*90):path('M4 -8 Q18 -8 12 2 Q7 12 6 6 Q3 0 8 0',c,1.45)
    for flip in (1,-1):
        with at(0 if flip==1 else w,0,flip,1):
            for x,col in [(14,M),(59,B)]:
                box(x,0,45,h,col,W,2.53)
                for y in [18,54,93,129,164,201,235]:
                    if y in (54,129,201):flower(x+23,y,14.1)
                    else:fringe(x+22,y,'#8b956b')
            for g,c in [(0,BB),(7,M3),(13,W),(18,B),(37,W),(42,M3),(54,BB),(62,other)]:
                x=111+g
                shape(f'M{x} 0 H{w/2} V256 H{x} l31 -62 l-31 -66 l31 -66 Z',c,0)
            for y in [26,128,230]:
                with at(119,y,.6,.63):
                    shape('M-19 -28 H19 L35 0 L18 28 H-19Z',field,2.2,M3)
                    flower(4,0,14.28)
            if not narrow:
                with at(226,130,.827,.81,-85):
                    if center=='f':dragon()
                    else:phoenix()
                for i,c in [(0,M3),(9,B),(17,M2),(26,W),(30,BB),(43,W),(47,M3),(55,field)]:
                    x=298+i
                    shape(f'M{x} 10 H{w/2+1} V246 H{x} l-35 -55 l35 -63 l-35 -63 Z',c,0)
        if not narrow:
            with at(w/2-(64 if center=="f" else 84)*flip,126,flip*(.866 if center=="f" else .747),.992):
                if center=='f':phoenix()
                else:dragon()
    if not narrow:
        lotus(w*.5,57,R,.818)
        for x in [-19,19]:cloud(w*.5+x,208,.61,1 if x>0 else -1)
    else:
        with at(w/2,132,.862,1.23,-66):
            if center=='f':phoenix()
            else:dragon()
    if not narrow:
        for s in (-1,1):
            cloud(w*.5+s*137,56,.745,s)
            cloud(w*.5+s*109,203,.494,-s)
            cloud(w*.5+s*77,44,.441,-s)
            for x in [155,352]:
                cloud(w/2+s*x,178,.614,s)
    else:
        for s in (-1,1):
            cloud(w*.5+s*89,62,.68,s);cloud(w*.5+s*59,202,.519,-s)
    export(key,w,h,label)
def rolled():
    ground(460,272,B)
    for x in (45,261):
        with at(x,136):
            for j in range(2):
                cx=56+107*j
                with at(cx,0):
                    for k in range(4):
                        with at(a=90*k):path('M0 -9 C27 -10 14 -44 31 -41 Q46 -32 28 -25 T29 -8',W,2.51)
                    flower(0,0,17)
    box(0,46,460,180,BB,W,4)
    for j in range(2):
        x=115+230*j
        with at(x,136):
            shape('M-90 0 Q-94 -53 -50 -57 Q-42 -87 0 -81 Q46 -87 53 -57 Q91 -46 91 0 Q86 57 46 57 Q38 89 0 81 Q-46 84 -48 57 Q-95 54 -90 0',M,2.8,G3)
            with at(-5,0,.714,.731):dragon()
    export('hxcircle',460,272,'小柱箍头')
def band():
    # 依照实物连续纹带勾线，用反复出现的横画和连笔，未作文字释义。
    ground(400,102,B)
    for i in range(4):
        with at(i*100+50,50):
            for d in ['M-28 -32 l53 -1 L30 -27 L10 -25 L2 -16 L5 17 L12 24 L30 26 L25 31 L-28 31 L-30 26 L-12 23 L-5 15 L-6 -16 L-12 -24 L-29 -27Z']+(['M-26 -4 Q-17 0 -2 -6 L26 -4 L28 3 L6 5 L-16 4 L-28 2 Z'] if i%2 else []):
                shape(d,G,2.1,G3)
            path('M-25 -31 L24 -31 M-25 29L25 29 M0 -20 L0 17',G2,2.28)
    export('hxribbon',400,102,'青箍金纹')
def pad():
    ground(192,122,M2)
    for k,col in [(0,DARK),(4,B),(8,G2),(11,M3),(14,R)]:
        with at(96,4+k,1-k/88,1.05):shape('M-99 132 L-87 110 Q-49 93 -29 21 Q-18 -7 0 -11 Q26 -6 33 25 Q53 93 86 111 L99 132 Z',col,0)
    with at(96,76):
        shape('M-30 13 C-27 -8 -8 -17 0 -50 Q12 -24 20 -17 Q47 -1 25 18 L21 11 Q12 25 0 23 Q-14 22 -19 16 Q-29 26 -30 13Z',G,1.8,G3)
        for x,y in [(-11,6),(11,6),(0,-12)]:
            dot(x,y,11,B,BB,3);dot(x-1,y,6,W)
    export('hxpad',192,122,'斗栱间火焰纹')
def vermilion():
    ground(720,78,'#982f27')
    for y in [4,73]:
        box(0,y,720,2.72,G)
        box(0,y-4,720,2.41,G3)
    for x in [90,270,450,630]:
        for swap in (-1,1):
            with at(x,38,swap,1):
                for w,c in [(6,G3),(4,G),(1.8,G2)]:
                    path('M9 3 C26 8 29 -18 51 -17 C76 -16 54 20 42 0 Q38 -10 50 -10 Q60 -10 55 0 M46 -16 Q66 -29 74 -8 Q84 7 96 5 M23 -1 Q34 24 52 18',c,w)
                cloud(78,4,.53,swap)
        lotus(x,38,M2,1.07)
    export('hxcinnabar',720,78,'皇穹宇朱地卷草')
def build():
    np.random.seed(16008)
    panel('hxwings',M,False,'f','双凤青枋')
    panel('hxdragon',B,False,'d','双龙蓝枋')
    panel('hxwing',M,True,'f','升凤')
    panel('hxcloud',B,True,'d','云龙')
    rolled();band();pad();vermilion()
if __name__=='__main__':
    build()
    from add_sprays import combine
    combine()
