"""圆柏扁枝和鳞叶。以母枝、侧枝、二年生短梢分别控制角度、节长、鳞片密度。"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, random
from math import *
def make(path):
    rng=random.Random(2231)
    U=rng.uniform
    p=Image.new('L',(1024,1024),0)
    g=ImageDraw.Draw(p)
    def twig(x,y,a,L,W,level,c,n):
        # 输出为带孔的枝叶覆盖，不铺满四边
        q1=U(-.043,.043)
        for i in range(n):
            t=i/n; amp=1.-t
            a+=q1+U(-.106,.106)
            dx=L*cos(a)/n;dy=L*sin(a)/n
            w=W*(.19+.88*sqrt(amp))
            x1=x+dx;y1=y+dy
            g.line([x,y,x1,y1],round(c*(.97+.03*t)),max(1,round(w)))
            x,y=x1,y1
            if level==0:
                for side in (-1,1):
                    b=a+side*U(.221,.91)
                    extent=U(.121,.42)*L*(.75+.425*amp)
                    x2=x+extent*cos(b);y2=y+extent*sin(b)
                    v=U(1.8,4.11)
                    g.polygon([(x-.7*dx,y-.7*dy),(x2+.38*dy,y2-.38*dx),(x2+dx,y2+dy),(x2-.435*dy,y2+.435*dx),(x+.32*dx,y+.32*dy)],rng.randint(165,252))
                    g.line([x,y,x2,y2],rng.randint(133,255),round(v))
            elif i>=(1 if level<=2 else 2) and i<n-1:
                for side in [-1,1]:
                    if rng.random()<.137:continue
                    j=side*U(.473,1.176)*(.82+amp*.314)
                    extent=L*U(.232,.492)*(.515+.672*amp)
                    ta=a+j
                    if level>=3:ta=ta*.68-pi*.16
                    twig(x+dx*U(-.52,.51),y+dy*U(-.53,.56),ta,extent,max(3.3,w*.64),level-1,rng.randint(134,234),8 if level==3 else 5 if level==2 else 4)
    for a,L in [(-.982,462),(-2.195,497),(-1.535,733)]:
        twig(502,953,a,L,12.9,3,103,12)
    a=np.array(p.filter(ImageFilter.GaussianBlur(.77)))
    y,x=np.indices(a.shape,dtype='f')/1024
    radius=np.hypot((x-.5)*2.05,(y-.513)*2.)
    mask=np.clip((.984-radius)*6.15,0,1)
    a=np.uint8(a*(mask**.7))
    print('枝叶平均覆盖',a.mean()/255.,'镂空',np.mean(a<48))
    Image.fromarray(a).convert('RGB').save(path)
if __name__=='__main__':
    from add_sprays import D,combine
    make(D/'spray.png')
    combine()
