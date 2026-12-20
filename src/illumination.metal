// 殿内。按门窗方位取柔光，在柱身、金叶和磨砖的反射方向作视差校正。
float3 rectGlow(float3 ray,float3 c,float3 u,float3 w,float2 spread){
    float3 axes=normalize(c);
    float co=max(.0001f,dot(ray,axes));
    float2 coord=float2(dot(ray,u),dot(ray,w))/co;
    return float3((1.f-smoothstep(.76f,1.35f,max(abs(coord.x/spread.x),abs(coord.y/spread.y))))*smoothstep(.1f,.3f,co));
}
float3 lampSpec(float3 n,float3 v,float3 l,float3 f0,float rough,float softness,float level){
    float3 h=normalize(l+v);
    float nh=saturate(dot(n,h)),nv=saturate(dot(n,v)),nl=saturate(dot(n,l));
    float ar=powr(rough,4.f)+softness*softness;
    float b=nh*nh*(ar-1.)+1.f;
    float k=(rough+1.f)*(rough+1.f)*.125;
    float3 fres=fresnel(f0,saturate(dot(h,l)));
    return level*(fres*ar*nl)/(4.*(nl*(1-k)+k)*(nv*(1-k)+k)*max(1.e-6f,b*b)+.00002f);
}
float3 edgelight(float3 p, float3 n,float3 v,float3 f0,float3 alb,float m,float rough,float3 sun,float tim){
    // 南门是大面积暖色主光，背阴面接收月白色的漫射天光。
    float3 A=float3(.69,-11.75,7.75)-p;
    float3 B=float3(-10.84,4.72,8.68)-p;
    float3 C=float3(10.63,-5.1,9.21)-p;
    float3 key=normalize(A),fill=normalize(B),edge=normalize(C);
    float glint=.687+.313*powr(saturate(sin(tim*.6852+p.z*.14)*.5+.53),2.2f);
    float down=smoothstep(16.f,26.f,p.z);
    float3 L=float3(1.11,.729,.395)*(.32+down*.091)*(172./(dot(A,A)+67.))*glint;
    float3 F=float3(.514,.74,.94)*.216*(179./(dot(B,B)+66.));
    float3 M=float3(.959,.826,.571)*.331*(162./(dot(C,C)+68.));
    return L*(alb*saturate(dot(key,n))+lampSpec(n,v,key,f0,rough,.138,.538))+
           F*(alb*saturate(dot(fill,n))+lampSpec(n,v,fill,f0,rough,.183,.364))+
           M*(alb*saturate(dot(edge,n))+lampSpec(n,v,edge,f0,rough,.15,.557));
}
float3 windowReflection(float3 p,float3 r,float rough){
    float r2=dot(r.xy,r.xy);
    float l=dot(p.xy,r.xy);
    float d=max(0.f,(-l+sqrt(max(0.f,l*l+(136.5-dot(p.xy,p.xy))*r2)))/(r2+.00001));
    float3 pt=p+d*r;
    float a=atan2(pt.x,-pt.y)*12./TAU;
    float b=abs(fract(a+.5)-.5);
    float edge=1.-smoothstep(.345-rough*.23,.469+rough*.25,b);
    float z=pt.z;
    float e=.017+rough*rough*(.13+min(15.f,d)*.681);
    float southDoor=(1.-smoothstep(.181,.26,abs(a)))*(1.-smoothstep(1.56,1.67+e,abs(z-7.49)));
    float window=1.-smoothstep(max(.33f,.961f-e),.976+e,abs(z-8.344));
    float top=1.-smoothstep(max(.138f,.192f-e*.61f),.29+e*.66,abs(z-9.598));
    float rhythm=(.626+.374*powr(saturate(cos(a*25.13)*.5+.5),.37f));
    float3 c=float3(.098,.032,.019)*(.32+.42*abs(sin(a*PI)));
    float lit=saturate(edge*(.86*window+.3*top)*rhythm);
    c+=lit*mix(float3(.598,.693,.866),float3(.981,.76,.526),.7+.28*cos(PI*a*.284));
    c+=float3(3.91,2.749,1.59)*southDoor;
    return mix(float3(.012,.015,.019),c,smoothstep(.017,.075,r2));
}
float3 restoredLight(float3 p,float3 n,float3 v,float3 f0,float3 surf,float3 radiance,float3 col,float rough,float id,float tim,float range,float3 sun){
    float3 rv=reflect(-v,n);
    float R=length(p.xy),hh=p.z;
    float high=smoothstep(18.31,26.87,hh);
    float3 envLight=windowReflection(p,rv,rough);
    float3 gloss=fresnel(f0,saturate(dot(n,v)))*(1.-.697*rough);
    // 红玉与暗金油层的暖色回光。几何收进处进一步遮蔽天空。
    float crown=smoothstep(24.8,26.87,hh)*(1.-smoothstep(3.84,5.24,R));
    float upperOcc=1.-.58*smoothstep(2.58,3.28,R)*crown;
    float j=powr(saturate(.48+.19*n.z-.37*n.y+.24*n.x),1.14f);
    float3 ambient=surf*(float3(.05,.042,.044)+float3(.071,.086,.112)*j)*mix(1.,.56,high);
    float3 lamps=edgelight(p,n,v,f0,surf,1.,rough,sun,tim);
    float3 extra=ambient+lamps+envLight*gloss*(1.18-.46*high);
    if(id>5.5&&id<6.5){
        float s=max(0.f,dot(sun.xy,normalize(p.xy)));
        float3 glass=mix(float3(.647,.72,.759),float3(2.31,1.69,.977),powr(s,3.72f));
        return glass*(.91+.24*noise2(p.xy*4.11+p.z))*col;
    }
    if(id>7.5&&id<8.5){
        // 黑色金砖反射窗洞，砖面受扰动，映像在掠射角最清楚。
        float scuff=noise2(p.xy*4.73)+.52*noise2(p.xy*126.12);
        rv.xy+=float2(.024,-.009)*(scuff-.81);
        rv.z+=.026*(noise2(p.xy*73)-.47);
        float r=fresnel(float3(.037),saturate(dot(n,v))).x;
        extra=ambient*1.57+.813*r*windowReflection(p,rv,.152);
        extra+=float3(.176,.088,.033)*r*powr(saturate(cos(atan2(rv.x,rv.y)*12)),7.f);
    }
    if(id>2.5&&id<3.5){
        // 明镜的几处反射亮带分属窗光、反光木壁、暗槽，均随视线和金面的真实法线变化。
        float tt=.33*tim;
        float3 key=normalize(float3(-.54+.135*cos(tt),.528+.135*sin(tt),-.836));
        float3 fill=normalize(float3(.794,-.344,-.417));
        float3 rim=normalize(float3(.052,.972,-.151));
        float front=saturate(dot(n,key));
        float valley=saturate(-n.z*.761+.211);
        float3 kd=col*(.031+front*front*.353+.043*saturate(dot(n,fill)))*(.554+.417*valley);
        float3 ks=lampSpec(n,v,key,f0,rough,.226,.762)*float3(1.,.93,.78);
        ks+=lampSpec(n,v,fill,f0,rough,.14,.362)*float3(.697,.808,1.04);
        ks+=lampSpec(n,v,rim,f0,rough,.212,.151)*float3(.958,.647,.416);
        float3 silky=col*(.354*powr(saturate(dot(rv,key)),4.f)+.062*powr(saturate(dot(rv,fill)),3.f));
        extra=kd+.591*ks+silky*.686+.212*envLight*gloss;
        extra*=.693+.206*(.5+.5*sin(tt+p.x*4));
    }
    if(crown>.01&&id!=3.f){
        float center=saturate(1.-R/3.69);
        float lit=.32+.68*smoothstep(.0,.956,.6+.247*p.y-.211*p.x);
        float3 key=normalize(float3(-.368,.514,-.776));
        extra+=col*lit*center*(.131+.832*saturate(dot(n,key)))*float3(.59,.516,.46);
        extra+=lampSpec(n,v,key,f0,rough,.246,.157)*lit*center;
    }
    return radiance+extra*upperOcc;
}
float interpShadow(depth2d<float> sm,float3 p,constant Params& f,int i){
    float3 delta=p-f.center[i].xyz;
    float2 xy=float2(dot(delta,f.shX.xyz),-dot(delta,f.shY.xyz))*.5/f.center[i].w+.5;
    if(any(xy<.003)||any(xy>.997))return 0.f;
    return sm.sample_compare(pcf,xy,.5-dot(delta,f.sun.xyz)/2400.);
}
float3 indoorMist(float3 p,constant Params& f,depth2d<float> sm0,depth2d<float> sm1,float2 pixel){
    float3 eye=f.eye.xyz;
    float3 rd=p-eye;
    float lengthRay=min(length(rd),25.f);
    float3 dir=normalize(rd);
    float nu=hash21(pixel+float2(f.jitter.z*17.239,f.jitter.z*.659));
    float z=0.;
    // 在同一幅光源深度图里步进，光束只从檐口、门窗的实际空隙进入。
    const int N=12;
    for(int k=0;k<N;++k){
        float t=(float(k)+nu)/N;
        float3 w=eye+dir*(lengthRay*t);
        if(w.z>11.8||w.z<5.69||dot(w.xy,w.xy)>133.2)continue;
        float3 g=w-f.center[0].xyz;
        float e=max(abs(dot(g,f.shX.xyz)),abs(dot(g,f.shY.xyz)));
        float a=e<f.center[0].w*.994?interpShadow(sm0,w,f,0):interpShadow(sm1,w,f,1);
        float dy=11.63+w.y;
        float fDoor=1.-smoothstep(1.32,1.668,abs(w.x+dy*f.sun.x/max(.08f,-f.sun.y)));
        z+=a*mix(.247,1.,fDoor)*(1.-.04*abs(w.y));
    }
    float phase=.421+1.71*powr(saturate(dot(dir,f.sun.xyz)),4.f);
    return phase*float3(.994,.731,.432)*z*lengthRay*(.022/N);
}
