"""七十二连房 · 雅伍墨旋子。参照2023年修缮记录图1所见青绿、枋心和找头，按明间长宽比重绘无金彩画。"""
from textures import D,Image,ImageDraw,np,cos,sin,pi
def panel():
    scale=2
    w=2048;h=272
    p=Image.new('RGB',(w*scale,h*scale),'#154644');d=ImageDraw.Draw(p)
    blue='#24477e';lt='#629bac';sea='#2c8273';ink='#121c31';white='#b5d9c3';az='#6fa5a8';dim='#143352'
    def path(pts,c,t=2):
        d.line([(round(x*scale),round(y*scale)) for x,y in pts],fill=c,width=t*scale,joint='curve')
    def poly(pts,c,stroke=None,width=1):
        d.polygon([(round(x*scale),round(y*scale)) for x,y in pts],c)
        if stroke:path(pts+[pts[0]],stroke,width)
    def dot(x,y,r,c,sc=None,width=1):d.ellipse(((x-r)*scale,(y-r)*scale,(x+r)*scale,(y+r)*scale),c,sc,width*scale)
    def square(x,y,X,Y,c,sc=None,width=1):poly([(x,y),(x,Y),(X,Y),(X,y)],c,sc,width)
    def lotus(x,y,r,n,phase=0):
        dot(x,y,r,sea,ink,3);dot(x,y,r*.88,dim,white,2)
        for i in range(n):
            a=phase+i*pi*2/n
            def q(u,v):return (x+r*(u*cos(a)-v*sin(a)),y+r*(u*sin(a)+v*cos(a)))
            pts=[q(.12,0),q(.45,-.13),q(.69,-.14),q(.89,.015),q(.53,.124),q(.38,.18)]
            poly(pts,blue if i%2 else sea,white,1)
            path([q(.3,.02),q(.57,0),q(.69,.01)],az,2)
        dot(x,y,.27*r,ink,lt,2);dot(x,y,r*.15,white)
    for k,c in enumerate([blue,ink,az,dim,lt,ink,sea,dim]):
        a=[0,6,10,15,21,24,28,31][k];square(0,a,w,h-a,c)
    for sx in (1,-1):
        for x0 in [27,66,485,533]:
            x=x0 if sx==1 else w-x0
            for t,c in [(33,ink),(26,sea),(17,blue),(6,az),(2,ink)]:
                square(x-t*.5,21,x+t*.5,h-21,c)
        x=274 if sx==1 else w-274
        square(x-183,23,x+183,249,sea,ink,5)
        for xx in (-132,132):
            for yy in (-56,56):lotus(x+xx,136+yy,34,8)
        for j in range(10):
            a=j*pi/5+.027;phi=np.linspace(0,1,54)
            pts=[(x+136*(.29+.696*v)*cos(a+.922*v),136+93*(.29+.694*v)*sin(a+.922*v)) for v in phi]
            for width,c in [(11,ink),(8,blue),(3,lt),(1,white)]:path(pts,c,width)
        lotus(x,136,60,10)
    square(548,28,1500,244,sea,ink,2)
    for x in (659,1389):lotus(x,136,81,12)
    for x,y in ((570,56),(1478,56),(570,216),(1478,216),(659,45),(659,227),(1389,45),(1389,227)):lotus(x,y,17,6)
    for j,c in enumerate([ink,az,dim,sea,ink,lt,dim,blue,az,blue]):
        a=[0,4,10,16,23,27,34,39,49,52][j]
        lx,rx=704+a,1344-a;y=23+a;v=112-a
        poly([(lx,136),(lx+v*.5,y),(rx-v*.5,y),(rx,136),(rx-v*.5,h-y),(lx+v*.5,h-y)],c)
    # 礼制彩画不描金。箍头、皮条线、旋花和枋心分别刻画。
    for sx in [-1,1]:
        for k in [0,1,2]:
            x=1024+sx*(287-k*25)
            path([(x-sx*21,52),(x+sx*13,136),(x-sx*21,220)],sea if k%2 else ink,4)
    ar=np.array(p.resize((1024,1024),Image.Resampling.LANCZOS),dtype='f')
    r=np.random.default_rng(1752);amp=np.array(Image.fromarray(np.uint8(r.random((33,270))*255)).resize((1024,1024),Image.Resampling.BICUBIC))
    ar*=1.+.00034*(amp[...,None].astype('f')-120)+.026*r.normal(size=(1024,1024,1))
    Image.fromarray(np.uint8(np.clip(ar,0,255))).save(D/'xuanzi.png')
if __name__=='__main__':panel()
