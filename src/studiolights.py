"""可编辑 Cycles 辅助灯。每盏灯有独立可见镜号，不改变现场的太阳和天空旋转。"""
import numpy as np
from mathutils import Vector
import bpy
INTERIOR=(60,61,62,63,64,65,66,91)
MIRROR=(62,63,64,65,66)
HALL=(60,61,82,83,84,91)
def lights(rig):
    out=[]
    for key,pos,target,size,rgb,w,ns in [
      ('井心 · 侧上光',(1.65,-.96,26.68),(0,.08,28.367),(1.87,3.22),(.681,.943,1.),31.33,MIRROR),
      ('井心 · 西反光',(-1.118,.89,27.64),(.092,0,28.37),(.45,1.84),(.81,.97,1.),9.73,MIRROR),
      ('井心 · 柔光',(0.,-.8,25.241),(0.,0.,28.38),(3.91,3.44),(.693,.846,1.),3.41,MIRROR),
      ('藻井 · 下反光',(.04,-.82,19.23),(0.,0.,27.8),(6.1,4.97),(.96,.916,1.),137.2,INTERIOR),
      ('殿内 · 东南天光',(3.04,-7.52,11.34),(-2.21,1.,8.13),(4.27,5.512),(.864,.936,1.),2812.,HALL),
      ('殿内 · 软反光',(-6.,-4.,7.05),(-.96,2.,12.25),(3.62,5.4),(1.,.79,.552),1719.,HALL)
    ]:
        li=bpy.data.lights.new(key,'AREA')
        li.shape='RECTANGLE';li.size,li.size_y=size
        li.color=rgb
        o=bpy.data.objects.new(key,li);rig.objects.link(o)
        o.location=pos
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y')
        o['镜头']=' '.join('%02d'%x for x in ns)
        o['用途']='仅供分镜工程预览，主片的散射与反光由三维着色器计算。'
        out.append((li,ns,w))
    return out
def animate(rig,action,cameras):
    times=range(1,len(cameras)+1)
    shot=np.asarray(cameras,dtype=np.float32)[:,32].astype(int)
    for light,mask,w in lights(rig):
        val=np.where(np.isin(shot,mask),w,0.)
        if light.name=='藻井 · 下反光':
            val[np.isin(shot,(60,61,62))]=849.
            val[shot==91]=546.4
        if light.name=='殿内 · 东南天光':val[np.isin(shot,(60,61,82,91))]=653.
        if light.name=='殿内 · 软反光':val[np.isin(shot,(60,61,82,91))]=497.
        select=np.flatnonzero(np.r_[True,val[1:]!=val[:-1]])
        action(light).scalar('energy',(select+1).tolist(),val[select].tolist(),'CONSTANT')
    for key,pos,size,col,mask,samples in [
         ('火光',(0,-10.8,22.),3.21,(1,.182,.018),(39,),[(63.349,0),(63.9,4300),(64.42,14040),(65.038,18430),(65.819,24710),(66.,0)]),
         ('雨夜天光',(0,-28,46),23.,(.437,.591,.982),(38,39,40,41),[(62.,7600),(63.,13400),(63.124,135000),(63.218,74500),(63.307,28000),(63.416,8200),(66.,3100),(70.,0)])]:
        li=bpy.data.lights.new(key,'POINT');li.shadow_soft_size=size;li.color=col
        ob=bpy.data.objects.new(key,li);rig.objects.link(ob);ob.location=pos
        v=np.interp([a[0] for a in cameras],*zip(*samples),left=0.,right=0.)
        v[~np.isin(shot,mask)]=0.
        keyframes=np.flatnonzero(np.r_[True,v[:-1]!=v[1:]] | np.r_[v[:-1]!=v[1:],True])
        action(li).scalar('energy',(keyframes+1).tolist(),v[keyframes].tolist(),'LINEAR')
