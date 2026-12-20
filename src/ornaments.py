"""藻井与龙井柱彩画。按观察到的花心、叶、折线、江崖组织自绘二方连续纹。"""
from geom import *
from PIL import Image,ImageDraw
from chisel import curve
import cv2
D=OUT/'textures';D.mkdir(exist_ok=True)
G='#e9b75e';M='#d89646';A='#f8d78b';K='#662a16';B='#172e55';J='#268171';P='#79ae88';R='#9e3029';O='#351c20';W='#efe3c3';VY='#324581'
class Gongbi:
    def __init__(self,col,s=2):
        self.s=s; self.im=Image.new('RGB',(1024*s,1024*s),col);self.d=ImageDraw.Draw(self.im)
    def xy(self,p):return [(self.s*x,self.s*y) for x,y in p]
    def line(self,p,c,w=3,sm=True):
        p=curve(p,False,2.85) if sm else p
        self.d.line(self.xy(p),c,max(1,round(w*self.s)),joint='curve')
    def fills(self,p,c,l=None,w=2,sm=True):
        path=curve(p,True,2.8) if sm else p
        self.d.polygon(self.xy(path),c)
        if l:self.line(np.vstack([path,path[:1]]),l,w,False)
    def circle(self,x,y,r,c,inner=None,w=2):
        self.d.ellipse([self.s*u for u in (x-r,y-r,x+r,y+r)],fill=c,outline=inner,width=max(1,int(w*self.s)))
    def rect(self,x,y,w,h,c,e=0,border=None,th=2):
        self.d.rounded_rectangle([u*self.s for u in (x,y,x+w,y+h)],radius=e*self.s,fill=c,outline=border,width=th*self.s)
    def sprig(self,x,y,a,l,s=1):
        def pt(u,v):return (x+l*(u*cos(a)-s*v*sin(a)),y+l*(u*sin(a)+s*v*cos(a)))
        def sp(q,c,w):self.line([pt(*p) for p in q],c,w*l)
        v=[(0,0),(.29,-.039),(.37,-.184),(.53,-.182),(.659,-.311),(.82,-.245),(.956,-.293),(1.088,-.337),(.931,-.157),(.777,-.044),(.668,.121),(.569,.105),(.494,.18),(.32,.079)]
        self.fills([pt(*p) for p in v],G,K,max(1,l*.014))
        sp([(.022,.007),(.33,.017),(.75,-.079),(.96,-.226)],K,.018)
        for i in range(6):
            t=.34+.083*i;u=-.193*t+.044
            for sg in (-1,1):
                sp([(t,u+.04),(t+.097,u+.064*sg+.024),(t+.124,u+.115*sg+.022)],K if sg<0 else M,.009)
    def curl(self,x,y,r,a,s,w=10,clr=G):
        def spiral(t):return (x+r*cos(a+s*(t*8.62))*(1-.89*t),y+r*sin(a+s*t*8.62)*(1-.89*t))
        pp=[spiral(t) for t in np.linspace(0,1,47)]
        self.line(pp,K,w*1.46,False);self.line(pp,clr,w,False)
        self.circle(*pp[-1],w*.857,clr)
    def blossom(self,cx,cy,r,n=8,bg=R):
        for ring,w in enumerate([.98,.697,.426]):
            for i,a in seq(n,ring*.5):
                def p(u,v):return (cx+r*w*(u*cos(a)-v*sin(a)),cy+r*w*(u*sin(a)+v*cos(a)))
                self.fills([p(u,v) for u,v in [(.074,-.014),(.52,-.184),(.656,-.236),(.703,-.134),(.834,-.116),(.991,0),(.834,.116),(.703,.134),(.656,.236),(.52,.184)]],[M,G,A][ring],K,r*.017)
                self.fills([p(u,v) for u,v in [(.361,0),(.67,-.098),(.832,0),(.67,.098)]],[K,bg,M][ring])
                self.line([p(.37,0),p(.65,.009),p(.812,0)],A,r*.013)
        self.circle(cx,cy,r*.181,M,K,r*.012)
        self.circle(cx,cy,r*.129,A,K,r*.016)
        for i,a in seq(6):self.circle(cx+r*.083*cos(a),cy+r*.083*sin(a),r*.025,K)
    def cloud(self,x,y,r,a,s):
        def tr(u,v):return (x+r*(s*u*cos(a)-v*sin(a)),y+r*(s*u*sin(a)+v*cos(a)))
        pts=[(-1.17,.21),(-.646,.208),(-.34,-.123),(-.216,-.144),(-.032,-.44),(.161,-.51),(.42,-.32),(.638,-.285),(.711,-.076),(.987,-.05),(1.241,.103),(.791,.096),(.371,.23),(.026,.134),(-.433,.335),(-.804,.351)]
        self.fills([tr(*i) for i in pts],M,O,r*.044)
        for k,c,w in ((.856,W,.11),(.687,G,.086),(.453,R,.068)):
            self.line([tr(k*u,k*v)for u,v in pts],c,r*w)
        self.curl(*tr(.12,-.147),r*.195,1.2,s,r*.054,W)
    def save(self,name,k=.055):
        im=cv2.resize(np.array(self.im),(1024,1024),interpolation=cv2.INTER_AREA).astype('f')
        r=np.random.default_rng(sum(map(ord,name)))
        n=sum((cv2.resize(r.normal(size=(i,i)).astype('f'),(1024,1024),interpolation=cv2.INTER_CUBIC)*v for i,v in [(7,.39),(42,.18),(157,.22),(641,.25),(1024,.57)]))
        im*=np.clip(1+n[:,:,None]*k,.67,1.08)
        Image.fromarray(np.uint8(np.clip(im,0,255))).save(D/(name+'.png'))
def column_pattern():
    # 金线边缘略深，中心见赤金与黄光。展开一周两簇，对应实物柱面缠枝。
    g=Gongbi('#932322',3)
    for y0 in (-1024,0,1024):
        for x0 in range(-256,1536,512):
            y=y0+512;x=x0
            for a in [-1,1]:
                for s in [-1,1]:
                    def p(t,u):return (x+s*t,y+a*u)
                    def branch(q,w):
                        for z,c in [(1.24,K),(1,G),(.19,A)]:g.line([p(*i)for i in q],c,w*z)
                    branch([(0,51),(0,164),(13,241),(73,297),(162,305),(207,273),(217,219),(202,183),(156,177)],9)
                    branch([(14,237),(57,196),(101,163),(141,134),(171,95),(179,34),(203,12),(241,17),(256,48)],6)
                    branch([(0,505),(21,419),(86,376),(155,378),(199,418),(234,474),(256,485)],9.4)
                    for u,v,ang,L,h in [(62,91,-.58,83,-1),(29,223,-.48,66,1),(103,297,-.28,72,-1),(14,389,-.39,108,1),(83,384,.36,102,1),(11,151,-1.05,75,1),(185,83,.055,83,1),(150,145,2.267,63,-1),(186,304,-.572,94,1),(6,284,.37,66,1)]:
                        g.sprig(*p(u,v),atan2(sin(ang)*a,cos(ang)*s),L,a*s*h)
                    for u,v,r,b in [(162,231,42,.22),(98,227,28,-.77),(208,63,29,1.72),(79,458,39,1.04),(213,364,31,2.12),(23,104,23,1.55)]:
                        g.curl(*p(u,v),r,b*a*s+(pi if s<0 else 0),s*a,7.6)
            g.blossom(x,y,134,8)
            g.blossom(x+256,y+512,73,6)
    g.save('dragonpost',.068)
    g=Gongbi('#9b2b20')
    for x0 in range(-256,1408,512):
        for j in [-1,1]:
            for i in range(8):
                x=x0+j*(15+i*29);L=386+(8-i)*57
                g.sprig(x,1010,-pi/2+j*.084,L*.587,j)
                q=[(x,990),(x+j*20,678),(x+j*31,1000-L),(x+j*19,971-L)]
                for c,w in [(K,19),(M,14),(G,6)]:g.line(q,c,w)
                g.curl(x+j*13,1017-L,31,.972,j,9)
        for i in range(4):
            g.cloud(x0+198*(-1)**i,668-119*i,84,-.48,.87)
        for w in range(6):
            g.line([(x0+u,958+6*w+15*sin(u*pi/64)) for u in range(-272,280,9)],A if w%2 else K,7,False)
    g.save('cliff',.084)
def caisson_panels():
    g=Gongbi(B)
    for i,(s,c) in enumerate([(8,M),(17,O),(29,G),(39,P),(61,'#498268'),(82,B),(96,P),(103,'#72a280')]):g.rect(s,s,1024-2*s,1024-2*s,c,7)
    for x in [141,883]:
        for y in [141,883]:g.blossom(x,y,72,6,P)
    for k,a in seq(8):
        x=512+321*cos(a);y=512+321*sin(a)
        g.curl(x,y,71,a,1,10,'#c3cb93')
    for r,c in [(313,B),(295,M),(282,VY),(264,B),(250,'#9f4434')]:g.circle(512,512,r,c)
    for k,a in seq(12):
        g.sprig(512+186*cos(a),512+186*sin(a),a+1.12,113,-1)
    g.blossom(512,512,216,8,B)
    g.save('deepflower')
    g=Gongbi('#a42922')
    for j in range(9):
        for k in range(-1,5):
            g.cloud(256*k+j%2*128,j*128,72,-.32 if j%2 else .24,1 if j%2 else -1)
    g.save('cloudpost')
    g=Gongbi('#1c2e61')
    for y in [46,978]:
        for dy,l,c in [(0,43,G),(0,17,K),(0,8,A)]:g.line([(0,y+dy),(1024,y+dy)],c,l,False)
    for x in range(-512,2048,512):
        g.line([(x+t,523+142*sin(t*pi/255.99))for t in range(0,518,8)],M,82,False)
        g.line([(x+t,499+142*sin(t*pi/255.99))for t in range(0,518,8)],G,42,False)
        for s in [-1,1]:
            g.curl(x+128*s,512-142*s,147,.628*s,s,39,A)
            g.sprig(x+127*s,512+187*s,.833*s,163,-s)
        g.blossom(x,493,113,7,B)
    g.save('cscroll')
    g=Gongbi(B)
    for j,(w,col) in enumerate(zip([416,363,330,271,245,199,153,115,81,44],[W,B,M,B,P,B,W,B,J,B])):
        for u in [0,512,1024]:
            pts=[(u+v,512+t)for v,t in [(-216,-572),(-209,-341),(-131,-217),(-212,-36),(-162,98),(-215,337),(-212,557)]]
            g.line(pts,col,w,False)
            g.line([(2*u-x,y) for x,y in pts],col,w,False)
    for y in [18,1005]:g.line([(0,y),(1025,y)],M,34)
    g.save('rimwood')
def ornaments():column_pattern();caisson_panels()
if __name__=='__main__':ornaments()
