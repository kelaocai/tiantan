"""沥粉贴金近镜。由自身绘制的西番莲彩样提取踏脚与描金两道笔意，建立柱面微浮雕。
实际沥粉厚度无单体实测值，此处夸张到毫米级以说明工艺。"""
from geom import *
from palette import *
import cv2
RADIUS=.602
HEIGHT=(19.2-.367-1.624)/5.14
FRONT=(-3.56,3.56)
CENTRE_Z=5.72+1.624+HEIGHT*.5
AZ=pi*1.25
def flower_pose(rot=.0,r=1.31,z=CENTRE_Z):
    return V(*FRONT,0)+pol(r,AZ+rot,z)
def relief():
    # 从自绘彩样的金线得到局部法线，角度与柱身 UV 完全一致
    img=cv2.imread(str(OUT/'textures/dragonpost.png'))[:,:,1].astype('f')
    g=img[144:882,:514][::-1]
    d=cv2.GaussianBlur(np.clip((g-68.)/116.,0.,1.),(3,3),.62)
    raised=cv2.resize(d,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).clip(0,1)
    h,w=raised.shape
    delta=cv2.GaussianBlur(raised,(7,7),1.23)
    y=np.arange(h,dtype='f')/2+.25;x=np.arange(w,dtype='f')/2+.25
    v=(y+142)/1024;u=x/1024
    a=(tau*u+.75*pi)
    radius=RADIUS+.0001+delta*(.00372+.00231*raised)
    dz,ds=np.gradient(radius,HEIGHT/2048,tau*RADIUS/2048)
    mask=delta>.064
    fx=np.arange(h*w,dtype='uint32').reshape((h,w))
    t=fx[:-1,:-1][mask[1:,1:]|mask[1:,:-1]|mask[:-1,:-1]|mask[:-1,1:]]
    ix=np.stack([t,t+1,t+w,t+w,t+1,t+w+1],axis=-1).ravel()
    use=np.zeros(h*w,dtype=bool)
    use[ix]=1;newid=np.cumsum(use,dtype='uint32')-1
    idx=newid[ix]
    j,i=np.where(use.reshape(h,w));vertices=np.empty((len(j),10),dtype=np.float32)
    c=np.cos(a[i]);s=np.sin(a[i]);r=radius[j,i]
    vertices[:,:3]=np.c_[r*c+FRONT[0],r*s+FRONT[1],5.72+1.624+HEIGHT*v[j]]
    normal=np.c_[c+s*ds[j,i],s-c*ds[j,i],-dz[j,i]]
    vertices[:,3:6]=normal/(np.linalg.norm(normal,axis=1)[:,None]+1.e-9)
    vertices[:,6]=u[i];vertices[:,7]=v[j];vertices[:,8]=FOIL
    vertices[:,9]=.755+.34*raised[j,i]
    mesh=Mesh('龙井柱 · 西番莲沥粉金线')
    mesh.v.frombytes(vertices.tobytes());mesh.f.frombytes(idx.tobytes())
    return mesh
def work():
    obj(relief(),group='祈年殿 · 贴金近观',life=(117.654,118.258),lod=8.55)
