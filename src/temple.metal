#include <metal_stdlib>
using namespace metal;
struct Params {
    float4 eye, forward, right, up;
    float4 sun, sunColor, ambient, env, dims, weather, jitter, shX, shY;
    float4 center[3],timing,occ,bX[12],bY[12],bZ[12];
};
struct Vertex {packed_float3 p; packed_float3 n;packed_float2 uv;float mid;float brightness;};
struct Mat {float4 col;float4 data; float4 fx;};
struct Inst {float4 r0,r1,r2,scale;};
struct VOut {
    float4 p [[position]];
    float3 position,normal;
    float2 uv;
    float brightness;
    uint mat [[flat]];
};
float3 point(float3 s,device const Inst& a) {
    float4 p=float4(s,1);
    return float3(dot(a.r0,p),dot(a.r1,p),dot(a.r2,p));
}
float3 normal(float3 n,device const Inst& a){
    return normalize(float3(dot(n,cross(a.r1.xyz,a.r2.xyz)),dot(n,cross(a.r2.xyz,a.r0.xyz)),dot(n,cross(a.r0.xyz,a.r1.xyz))));
}
constant float PI=3.14159265359;
constant float TAU=6.28318530718;
constant float NEAR=0.0625;
float3 rays(float2 uv,constant Params& f){
    float2 q=uv*2-1;
    return f.forward.xyz + q.x*f.right.xyz*f.right.w - q.y*f.up.xyz*f.up.w;
}
vertex VOut vs(uint vid [[vertex_id]],uint iid [[instance_id]],device const Vertex* verts[[buffer(0)]],device const Inst* items[[buffer(1)]],constant Params& f[[buffer(2)]]){
    VOut o;
    Vertex v=verts[vid]; o.position=point(v.p,items[iid]);
    // 仅在枝梢表面加入亚分米级的风摆。固定在枝根，空间连续。
    if(v.mid>=71 && v.mid<=76){
        float tt=f.timing.y;float3 pos=o.position;
        float wave=sin(dot(pos,float3(.467,-.372,.439))-tt*2.71)+.46*sin(dot(pos,float3(-.65,.473,.52))+tt*4.27);
        o.position+=float3(.68,.051,.273)*powr(saturate(v.uv.y),1.22f)*wave*(.062+.088*f.weather.x)*(1-smoothstep(127.f,254.f,distance(f.eye.xyz,pos)));
    }
    float3 d=o.position-f.eye.xyz;
    float z=dot(d,f.forward.xyz);
    o.p=float4(dot(d,f.right.xyz)/f.right.w+f.jitter.x*z,dot(d,f.up.xyz)/f.up.w+f.jitter.y*z,NEAR,z);
    o.normal=normal(v.n,items[iid]);
    o.uv=v.uv;o.mat=(uint)v.mid;o.brightness=v.brightness*items[iid].scale.x;return o;
}
// 城市俯视镜位需覆盖更远的日光投影。投影和比较共用深度范围，避免远处出现斜切暗边。
inline float sunDepth(constant Params& f){
    // 85、86 是城市尺度的连续镜段。保留庭院和构件镜头的近场精度。
    bool district=f.weather.z==23.f && f.timing.x>=85.f;
    return (district || f.center[0].w>400.f)?12288.f:2400.f;
}
vertex float4 vsShade(uint vid [[vertex_id]],uint iid [[instance_id]],device const Vertex* verts[[buffer(0)]],device const Inst* items[[buffer(1)]],constant Params& f[[buffer(2)]],constant int& i[[buffer(3)]],device const Mat* mats[[buffer(4)]]){
    float kind=mats[uint(verts[vid].mid)].fx.x;
    if(kind==6.f || kind==2.f)return float4(0,0,2,1);
    float3 d=point(verts[vid].p,items[iid])-f.center[i].xyz;
    return float4(float2(dot(d,f.shX.xyz),dot(d,f.shY.xyz))/f.center[i].w,.5-dot(d,f.sun.xyz)/sunDepth(f),1.);
}
constexpr sampler smoothS(coord::normalized,filter::linear,address::clamp_to_edge);
constexpr sampler repeatS(coord::normalized,filter::linear,address::repeat,mip_filter::linear,max_anisotropy(4));
constexpr sampler pcf(coord::normalized, filter::linear, address::clamp_to_edge,compare_func::less_equal);
float3 sky(float3 d,constant Params& f,texture2d_array<half,access::sample> env,float lod=0){
    float u=fract(atan2(d.x,d.y)/TAU+f.env.y);
    float v=min(.999f,acos(clamp(d.z,0.f,1.f))*2/PI);
    float3 s=float3(env.sample(smoothS,float2(u,v),uint(f.env.x),level(lod)).rgb);
    s=min(s,float3(26))*f.env.z;
    float h=powr(1.-saturate(d.z),5.f);
    float3 haze=float3(1.0,.884,.733);
    s=mix(s,haze*f.env.z,.18*h);
    if(f.weather.x>0){
        float gray=dot(s,float3(.28,.6,.12));
        s=mix(s,float3(.155,.216,.274)*(.07+gray*.46),f.weather.x);
    }
    float cosA=saturate(dot(d,f.sun.xyz));
    return s+f.sunColor.xyz*powr(cosA,20.f)*.115;
}
float sampleSun(depth2d<float> sm,float2 uv,float z,float r){
    float2 d=r/float(sm.get_width());
    float a=sm.sample_compare(pcf,uv,z)*2;
    a+=sm.sample_compare(pcf,uv+d*float2(.91,.11),z);
    a+=sm.sample_compare(pcf,uv+d*float2(-.91,-.11),z);
    a+=sm.sample_compare(pcf,uv+d*float2(-.34,.91),z);
    a+=sm.sample_compare(pcf,uv+d*float2(.34,-.91),z);
    a+=sm.sample_compare(pcf,uv+d*float2(.56,.8),z);
    a+=sm.sample_compare(pcf,uv+d*float2(-.56,-.8),z);
    return a*.125;
}
float hash21(float2 p){
    float3 p3=fract(float3(p.xyx)*float3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float noise2(float2 p){
    float2 f=fract(p); f=f*f*(3.-2.*f); p=floor(p);
    return mix(mix(hash21(p),hash21(p+float2(1,0)),f.x),mix(hash21(p+float2(0,1)),hash21(p+float2(1,1)),f.x),f.y);
}
float3 fresnel(float3 F0,float c){float f=1-c;return F0+(1-F0)*(f*f*f*f*f);}
// INCLUDE_illumination
// INCLUDE_daylight
fragment half4 fs(VOut s [[stage_in]],constant Params& f[[buffer(0)]],device const Mat* mats[[buffer(1)]],
        texture2d_array<half> atlas[[texture(0)]],depth2d<float> sm0[[texture(1)]],depth2d<float> sm1[[texture(2)]],
        depth2d<float> sm2[[texture(3)]],texture2d_array<half> envi[[texture(4)]],depth2d_array<float> probes[[texture(5)]]){
    Mat m=mats[s.mat];
    float3 p=s.position;
    float3 L=f.sun.xyz; float3 v=f.eye.xyz-p;
    float D=length(v);v/=D;
    float3 n=normalize(s.normal);
    if(dot(n,v)<-.008)n=-n;
    float4 maps=float4(atlas.sample(repeatS,s.uv,uint(m.data.x),bias(-.16)));
    if(m.fx.x>1.5&&m.fx.x<2.5){
        float fade=smoothstep(.9f,16.f,length(dfdx(s.uv))*1024.);
        float2 uv=s.uv-float2(.5);
        // 枝面接近侧视时，缩小滤波窗口，避免把镂空的叶片滤成连续横线。
        float coverage=abs(dot(v,normalize(cross(dfdx(p),dfdy(p)))));
        if(coverage<.087 && D<254.f)discard_fragment();
        float lod=max(0.f,log2(min(length(dfdx(s.uv)),length(dfdy(s.uv)))*1024.f));
        if(D<342.f){
          float lodCap=mix(3.89f,5.57f,smoothstep(122.f,312.f,D));
          float a=float(atlas.sample(repeatS,s.uv,uint(m.data.x),level(min(lod,lodCap))).a);
          maps.a=mix(a,maps.a,.223);
        }
        // 在物体上固定稀疏度。只有已缩到两三个像素的枝梢才按平均覆盖率柔化。
        float fleck=.64*noise2(s.uv*47.3)+.36*noise2(s.uv*73.71);
        float imprint=smoothstep(15.f,82.f,length(dfdx(s.uv))*1024.f);
        if(maps.a<mix(.389,.295,fade)+fade*(fleck-.387)*.415f-imprint*.049+.131*(1.-smoothstep(.121,.449,coverage)))discard_fragment();
        maps.rgb=float3(saturate(.577+maps.a*.56));
    }
    float3 color=m.col.rgb*maps.rgb*s.brightness;
    float rough=m.col.w,metal=m.data.y;
    if(m.fx.x==10.f){
        // 绕枋的青、绿地仗比描金层粗糙，破光时才见鳞羽。
        float gold=smoothstep(.066,.442,color.r-max(color.g*.557,color.b*.822));
        metal=.024+gold*.593;
        rough=.561-.197*gold;
        color*=1.04+.127*gold;
    }
    float bump=m.data.z;
    float3 gradx=dfdx(p),grady=dfdy(p);
    float3 vx=cross(grady,n),vy=cross(n,gradx);
    float det=dot(gradx,vx);
    float3 delta=sign(det)*(dfdx(maps.a)*vx+dfdy(maps.a)*vy);
    float fac=min(.014,bump*.025)*smoothstep(.002,.15,maps.a);
    n=normalize(n-clamp(delta/max(1.e-8,abs(det))*fac,-.21,.21));
    float nv=saturate(dot(n,v));float sdot=dot(n,L);
    float nl=max(0.f,sdot), lit=1;
    bool leaf=m.fx.x>.5f&&m.fx.x<2.5f;
    if(nl>.0001||leaf){
        for(int i=0;i<3;i++){
            float3 q=p-f.center[i].xyz;
            float halfw=f.center[i].w;
            float2 xy=float2(dot(q,f.shX.xyz),-dot(q,f.shY.xyz))/halfw;
            float mxy=max(abs(xy.x),abs(xy.y));
            if(mxy>.994)continue;
            float texel=2.f*halfw/(i==0?sm0.get_width():(i==1?sm1.get_width():sm2.get_width()));
            q+=n*texel*(.96+.49*(1-nl))+L*(.22*texel+.00042);
            float2 uv=float2(dot(q,f.shX.xyz),-dot(q,f.shY.xyz))*(.5/halfw)+.5;
            float z=.5-dot(q,L)/sunDepth(f);
            if(!i)lit=sampleSun(sm0,uv,z,1.41);
            else if(i==1)lit=sampleSun(sm1,uv,z,1.06);
            else lit=sampleSun(sm2,uv,z,.87);
            if(i==2)lit=mix(lit,1.f,smoothstep(.84,.996,mxy));
            break;
        }
    }
    if(leaf){
        nl=max(nl,-sdot*.42);lit=mix(.1,1.,lit);
    }
    float dome=leaf?1.f:openSky(probes,p,n,f);
    float cloud=cloudShadow(p,L,f.timing.y,(f.weather.z==23.||f.weather.z==20.)?.045:.218);
    if(f.occ.w>0.f || D<26)color=variegate(p,n,color,D,rough,metal,m.fx.x,dome,float(s.mat));
    if(s.mat==10&&D>69.f){
        float2 g=p.xy;
        float land=noise2(g*.0051)*.59+noise2(g*.0318)*.26+noise2(g*.1284)*.15;
        color=mix(color,float3(.068,.092,.047)*(.357+land)*(.8+.51*noise2(g*.043)),smoothstep(69.,226.,D));
    }
    float3 halfv=normalize(v+L);
    float nh=saturate(dot(n,halfv));float vh=saturate(dot(v,halfv));
    rough=clamp(rough+(.87-maps.a)*.082,.172f,.96f);
    float a=rough*rough;float alpha2=a*a;
    float b=(nh*nh*(alpha2-1.)+1.);
    float specD=alpha2/max(2.e-6f,(b*b*PI));
    float k=powr(rough+1.,2.f)*.125;
    float vis=1.f/(4.f*(nl*(1-k)+k)*(nv*(1-k)+k)+.00004);
    float3 f0=mix(float3(.036),color,metal);float3 F=fresnel(f0,vh);
    float3 surf=(1-metal)*color;
    float3 spec=F*specD*vis;
    float3 diff=surf*(1-F);
    float skyAmount=clamp(n.z*.52+.49,.02,1.);
    float3 bounce=mix(float3(.498,.348,.269),float3(.74,.921,1.18),skyAmount);
    float3 amb=f.ambient.xyz*bounce;
    float3 direct=f.sunColor.xyz*lit*nl*cloud;
    amb*=mix(float3(.219,.185,.159),float3(.964,1.045,1.122),dome);
    amb+=float3(.028,.019,.012)*(1.-max(0.f,n.z))*(.77+.23*dome);
    // 林冠在低角度形成轮廓，近处用世界坐标固定细针叶的明暗。
    if(leaf){
        float3 g=p*float3(1.1,1.07,1.4);
        float2 gx=float2(g.x+g.z*.19,g.y+g.z*.74),gy=float2(g.y+g.x*.3,g.z-g.x*.423);
        float limbs=noise2(gy*1.879)*.53+noise2(gx*1.91)*.47;
        float clump=noise2(gy*5.27)*.59+noise2(gx*7.7)*.41;
        float weave=noise2(gx*28.32)*.41+noise2(gy*36.1)*.59;
        float canopy=.13+limbs*.56+clump*.41+weave*.467;
        if(m.fx.x<1.5){
            float mask=.26*limbs+.43*weave+.31*clump;
            if(mask<.579-smoothstep(103.f,332.f,D)*.286)discard_fragment();
            direct*=.42+.58*weave;
            amb*=.73;
        }else{
            // 同一簇朝光与背光的小叶有自遮蔽和漫透。
            direct=direct*(.364+.397*clump+.257*weave)+f.sunColor.xyz*(.041+.137*lit)*saturate(.415+.447*n.z)*(.354+limbs);
            amb*=.742+.52*weave;
        }
        surf*=canopy*float3(.919,.95,.915);
        diff*=canopy*canopy*float3(.826,.938,.926);
        spec*=.17;
    }
    // 大全景中，云影自然投在两坛以外的柏林。
    if(f.weather.z==23.){
        float2 g=p.xy*float2(.0061,.0056)-float2(2.12-.066*f.weather.w,1.41-.042*f.weather.w);
        float cloud=smoothstep(.35,.71,.64*noise2(g)+.29*noise2(2.4*g)+.16*noise2(g*6.4));
        float core=1.-smoothstep(24.,95.,abs(p.x));
        float open=1.-smoothstep(46.,132.,min(length(p.xy),length(p.xy+float2(0,752.91))));
        direct*=mix(.37+cloud*.63,1.09,max(core*.84,open));
        amb*=.972+.138*cloud;
    }
    float3 reflectdir=reflect(-v,n);
    float3 envCol=mix(float3(.238,.15,.094),float3(.699,.866,1.1),smoothstep(-.13,.26,reflectdir.z))*f.ambient.rgb;
    float3 surfEnv=fresnel(f0,nv)*(1.-.855*rough);
    if(metal>.4||rough<.34){
        float3 refSky=sky(reflectdir,f,envi,rough*6);
        envCol=mix(envCol,mix(float3(.25,.16,.083),refSky,smoothstep(-.15,.07,reflectdir.z)),.79);
    }
    envCol*=.205+.795*dome;
    if(rough<=.353 && metal<.335 && m.fx.x<7.)envCol=enamel(p,n,v,L,rough,dome,envCol);
    // 木构内部的顶棚遮蔽与门窗透光。
    float radius=length(p.xy);
    float built=smoothstep(35.85,39.7,f.eye.w)*(1.-smoothstep(65.95,66.,f.eye.w))+smoothstep(87.,94.2,f.eye.w);
    float inside=built*(1.-smoothstep(10.79,12.23,radius))*(1.-smoothstep(28.44,29.7,p.z))*smoothstep(5.416,5.74,p.z);
    inside*=1.-smoothstep(16.,27.,p.z)*smoothstep(4.81,8.26,radius);
    bool intcam=f.weather.z==20.;
    float enclosed=(intcam&&radius<12.22&&p.z<28.46&&p.z>5.41)?1.f:inside;
    if(intcam&&p.z>28.5&&radius<1.2)enclosed=1.f;
    amb*=mix(1.f,.141f,enclosed);
    envCol*=mix(1.f,.083f,enclosed);
    float3 radiance=amb*surf+(diff+spec*PI)*direct+envCol*surfEnv+m.data.w*color*(1.-.619*enclosed);
    if(enclosed>.22){
        float3 r=restoredLight(p,n,v,f0,surf,radiance,color,rough,m.fx.x,f.timing.y,D,L);
        float dim=.72+smoothstep(-1.f,1.9f,sin(p.x*.2-p.y*.416+p.z*.271))*.38;
        float windowLight=.27+.78*powr(saturate(.47-.19*p.y+.12*p.x),1.129f);
        float attenuation=mix(.544,.62,windowLight)*dim*(.72+.43*windowLight);
        float lightCollar=1.-smoothstep(.46,1.6,radius);
        if(m.fx.x==3.)attenuation=.719;
        if(m.fx.x==6.)attenuation=1.12;
        if(m.fx.x==7.)attenuation=mix(attenuation,.493,lightCollar);
        radiance=mix(radiance,r*attenuation,enclosed*(intcam?1.:.372));
    }
    if(intcam&&f.eye.z<11.7){
        if(p.z<12.56&&radius<12.45)radiance*=mix(1.f,.669,saturate(abs(p.x)*.199)*lit);
        radiance+=indoorMist(p,f,sm0,sm1,s.p.xy);
    }
    if(m.fx.x==4.f){
        // 石青矿物颜料。彩绘底板透出微弱粉粒，直射杂散光弱于金箔。
        float flake=ripple(p,272.f)*.42+.58*ripple(p,131.f);
        radiance=mix(radiance,(.57*amb+.93*direct+float3(.126,.127,.173))*surf,.886)*(.94+.098*flake);
    }
    if(m.fx.x==9.f){
        float t=f.timing.w;
        float3 c=float3(-3.56,3.56,9.01817);
        float u=dot(p-c,float3(.70710678,-.70710678,.32));
        float beam=exp(-powr(abs(u-mix(-.833f,.717f,t))/.193f,2.f));
        float3 grazing=normalize(float3(-.993,.067+sin(t*2.44)*.171,.202));
        float3 glimmer=lampSpec(n,v,grazing,f0,.39,.34,.692)*float3(1.17,.816,.361);
        radiance+=(.19+beam*.67)*(color*float3(.577,.479,.252)+glimmer);
    }
    if(m.fx.x==6.&&!intcam)radiance=.234*color*amb+float3(.013,.021,.023)+.073*color*direct;
    if(m.fx.x==5.&&radius<12.&&p.z>19.&&p.z<25.)radiance+=float3(.137,.077,.024)*color;
    // 东廊。漫射天光经敞口照到北墙，地坪与白灰墙把暖光反射回旋子彩画。
    if(f.timing.x==81.f&&p.x>79.f&&p.x<156.f&&abs(p.y)<3.3){
        float opening=powr(saturate((4.64-p.z)/4.13),.91);
        float filling=.108+.13*opening+.102*saturate(-n.y)+.047*saturate(n.z);
        radiance+=surf*float3(1.11,1.029,.902)*filling;
    }
    if(leaf)radiance+=.1*powr(saturate(dot(-v,L)),3.f)*f.sunColor.xyz*color;
    // 近处由地面与檐下环境回光；高空按视程衰减。
    float haze=1.-exp(-max(0.,D-8.)*f.env.w);
    float3 backlight=mix(float3(.485,.576,.698),float3(1.18,.941,.691),powr(saturate(dot(-v,L)),4.f));
    backlight=mix(backlight,float3(.149,.198,.24),f.weather.x);
    float pulse=f.weather.y;
    if(f.weather.x>0){
        float3 bpos=p-float3(0,-9.8,23.);
        float d=length(bpos*float3(.68,1,.83));
        float heat=smoothstep(63.38,65.77,f.eye.w)*(1.-smoothstep(65.9,66.,f.eye.w));
        radiance+=heat*float3(1.69,.195,.009)*min(1.f,13.f/max(.3f,d*d))*(.4+noise2(p.xz+f.eye.w*7.2));
    }
    radiance=mix(radiance,backlight,haze);
    if(f.timing.z==87.f){
        float rim=smoothstep(11.f,20.f,p.z)*(1.-smoothstep(14.,19.,radius));
        float temple=1.-smoothstep(14.,17.,radius);
        float3 shoulder=float3(.189,.081,.023)*surf*saturate(-n.y*.56+.28)*temple;
        radiance=radiance*float3(.54,.64,.811)+shoulder;
        radiance+=rim*(surf*float3(.209,.137,.029)+float3(.002,.004,.01));
        if(p.z>34.25&&radius<2.1)radiance+=float3(.446,.267,.066)*color;
        radiance*=.816;
    }
    radiance*=f.forward.w;
    return half4(half3(min(radiance,18.f)),half(min(1.f,.32+.52*(1.-lit*nl))*(1-haze)));
}
float depthAt(depth2d<float,access::read> depth,int2 p,int2 wh){
    return NEAR/max(depth.read(uint2(clamp(p,0,wh-1))),.00001);
}
float3 Peye(int2 p,float d,constant Params& f){
    return float3((float2(p)+.5-f.dims.xy*.5)*float2(2*f.right.w,-2*f.up.w)/f.dims.xy*d,-d);
}
float obscurance(int2 p,float d,constant Params& f,depth2d<float,access::read> depth){
    int2 wh=int2(f.dims.xy);
    float3 P=Peye(p,d,f);
    int2 h=int2(1,0),w=int2(0,1);
    float3 nx=Peye(p+h,depthAt(depth,p+h,wh),f)-P,xx=P-Peye(p-h,depthAt(depth,p-h,wh),f);
    float3 ny=Peye(p+w,depthAt(depth,p+w,wh),f)-P,yy=P-Peye(p-w,depthAt(depth,p-w,wh),f);
    float3 n=normalize(cross(abs(yy.z)<abs(ny.z)?yy:ny,abs(xx.z)<abs(nx.z)?xx:nx));
    if(n.z<0)n=-n;
    float rad=clamp(d*.06,.211,4.6);
    if(f.weather.z==20.)rad=clamp(d*.057,.067,1.85);
    float rv=clamp(f.dims.x*.5*rad/(d*f.right.w),7.f,184.f);
    float ao=0,wts=0;
    float angle=fract(52.982f*fract(dot(float2(p),float2(.06711056,.00583715)))+f.jitter.z*.61803)*TAU;
    float2 dir=float2(cos(angle),sin(angle));
    int N=int(f.shX.w);
    for(int i=0;i<N;i++){
        float t=(i+.6)/N;
        float radius=1.2+t*t*rv;
        int2 k=p+int2(round(dir*radius));dir=float2(-.73737*dir.x-.67549*dir.y,.67549*dir.x-.73737*dir.y);
        float dd=depthAt(depth,k,wh);
        float3 V=Peye(k,dd,f)-P;
        float dist=length(V);
        float bias=.049+min(.3f,d*.00001);
        float u=saturate((dot(n,V)/max(.0001,dist)-bias)/(1-bias));
        ao+=saturate(1-dist/rad)*u;
        wts++;
    }
    return max(.099f,exp(-7.36*ao/(wts+.001)));
}

// 北纬约39.9度，天球绕北天极旋转的几何示意。以多层稀疏极坐标带求弧线。
float3 wheel(float3 rd,float pct,float fw) {
    float h=.69604;
    float3 pole=float3(0.,cos(h),sin(h));
    float3 up=float3(0.,-sin(h),cos(h));
    float sr=dot(rd,pole);
    float2 pp=float2(rd.x,dot(rd,up));
    float rho=atan2(length(pp),sr);
    float phi=atan2(pp.y,pp.x)/TAU+.5f;
    float drag=smoothstep(.01,.981,pct);
    float tail=.000046+.119f*drag;
    float3 out=0;
    for(int k=0;k<3;k++){
        float count=152.f+float(k)*116.f;
        float s=rho*count+float(k)*75.28471;
        for(int j=-1;j<=1;j++){
            float cell=floor(s)+j;
            float h0=hash21(float2(cell,float(k)+41.172));
            float h1=hash21(float2(cell+12.9,float(k)+28.5));
            float h2=hash21(float2(cell*.073,76.+float(k)*18.451));
            float h3=hash21(float2(12.+.241*cell,27.381+k*2.));
            float r=(s-cell-.1-.8*h0)/count;
            float diff=fract(phi-h2-.008*pct+.5)-.5;
            float dy=(diff-clamp(diff,0.f,tail))*TAU*max(.011f,sin(rho));
            float width=.000136+.000252*h1*h1+.000061*(2-k);
            float sigma=max(width,fw*.463);
            float radiance=(.015+powr(h3,5.5)*.786+.239*powr(h1,8.))*(.95-.212*k);
            float q=(r*r+dy*dy)/(sigma*sigma);
            float strength=(.268+.733*saturate(diff/tail))*(1.36-.51*drag);
            float star=exp(-q*1.13)*strength+exp(-q*.076)*.026*strength;
            float d0=(diff-tail)*max(.012,sin(rho))*TAU;
            float head=(r*r+d0*d0)/(sigma*sigma);
            star+=exp(-head*.89)*1.12+exp(-head*.104)*.158;
            float3 hue=mix(float3(.545,.78,1.2),float3(1.33,1.,.655),powr(h1,2.57));
            out+=star*hue*radiance*width/sigma;
        }
    }
    // 近天极的亮星保留一小段极短弧，中心无夸张光圈。
    float alpha=-.31+.173*pct;
    float polar=length(pp-float2(cos(alpha),sin(alpha))*.0116);
    out+=float3(.971,1.239,1.83)*(.79*exp(-polar*polar/.00000141)+.027*exp(-polar*polar/.000031));
    float2 nv=rd.xz/max(rd.y,.14);
    float3 base=mix(float3(.036,.071,.129),float3(.0059,.0122,.036),smoothstep(.006,.62,rd.z));
    float3 city=float3(.139,.062,.027)*exp(-abs(rd.z)*7.7);
    float2 xx=nv+float2(.016*pct,.0);
    float mist=noise2(xx*3.762)*.41+noise2(xx*8.719)*.273+noise2(xx*17.917)*.159+noise2(xx*38.)*.08;
    float3 haze=float3(.029,.038,.063)*smoothstep(.317,.682,mist)*exp(-rd.z*3.);
    return (base+city+haze+out*smoothstep(.048,.34,rd.z))*(.926+.125*mist);
}
kernel void accumulate(uint2 px[[thread_position_in_grid]],constant Params& f[[buffer(0)]],
           texture2d<half,access::read> hdr[[texture(0)]],depth2d<float,access::read> depth[[texture(1)]],
           texture2d<half,access::read_write> acc[[texture(2)]],texture2d_array<half,access::sample> env[[texture(3)]]){
    if(any(px>=uint2(f.dims.xy)))return;
    float2 uv=(float2(px)+.5)/f.dims.xy;
    float dep=depth.read(px);
    float dist=NEAR/max(dep,.000005);
    float3 c;
    if(dep>.000001){
        half4 v=hdr.read(px);
        c=float3(v.rgb);
        float ao=obscurance(int2(px),dist,f,depth);
        c*=mix(1.f,ao,float(v.a));
        c+=min(1.f,f.weather.y)*float3(.21,.26,.41);
    }else{
        float3 rd=normalize(rays(uv,f));
        if(f.timing.z==87.f)c=wheel(rd,f.timing.w,2.f*f.right.w/f.dims.x);
        else c=sky(rd,f,env)*f.forward.w+f.weather.y*float3(1.05,1.13,1.42);
    }
    float4 v=float4(c,1.f/max(.05,dist));
    float k=f.jitter.z;
    if(k>.5)v=mix(float4(acc.read(px)),v,1.f/(1+k));
    acc.write(half4(v),px);
}
float3 grade(float3 c){
    c=max(float3(0),c);
    float l=dot(c,float3(.242,.676,.082));
    // 肩部缓慢收亮，偏暖的高光、偏青的暗部。
    float3 x=max((c-.005)*.966,0.);
    float3 y=x*(1.79*x+.307)/(x*(1.76*x+.81)+.188);
    y=mix(float3(dot(y,float3(.233,.687,.08))),y,1.034);
    y+=float3(.0037,.0072,.0121)*exp(-l*6.);
    y*=float3(1.015,.997,.97);
    return saturate(y);
}
float3 dof(float2 uv,constant Params& f,texture2d<half> film){
    float4 ctr=float4(film.sample(smoothS,uv));
    float3 c=ctr.rgb;
    float CoC=clamp(abs(ctr.a-1./f.dims.z)*f.dims.w,0.f,46.f);
    if(CoC>.72){
        float3 avg=c;float sw=1;
        int count=int(clamp(CoC*3,12.,106.));
        float a=hash21(uv*f.dims.xy)*TAU;
        float2 dir=float2(cos(a),sin(a));
        for(int i=0;i<count;i++){
            float r=sqrt((i+.5)/float(count));
            float2 xy=dir*r*CoC/f.dims.xy;
            dir=float2(-.73737*dir.x-.67549*dir.y,.67549*dir.x-.73737*dir.y);
            float4 smp=float4(film.sample(smoothS,xy+uv));
            float w=saturate(1+abs(smp.a-1./f.dims.z)*f.dims.w-r*CoC);
            if(ctr.a>1./f.dims.z)w=1.f;
            avg+=smp.rgb*w;sw+=w;
        }
        c=mix(c,avg/sw,smoothstep(.72,1.54,CoC));
    }
    return c;
}
kernel void blur(uint2 px[[thread_position_in_grid]],constant Params& f[[buffer(0)]],texture2d<half> film[[texture(0)]],texture2d<half,access::write> bloom[[texture(1)]]){
    if(px.x>=bloom.get_width()||px.y>=bloom.get_height())return;
    float2 uv=(float2(px)+.5)*4./f.dims.xy;
    float3 c=0;
    for(int i=-2;i<=2;++i)for(int j=-2;j<=2;++j){
        float3 s=float3(film.sample(smoothS,uv+float2(i,j)*1.8/f.dims.xy).rgb);
        c+=clamp(s-.45,0.f,3.0f);
    }
    bloom.write(half4(half3(c/25.),1),px);
}
// WEATHER_SOURCE
kernel void finish(uint2 px[[thread_position_in_grid]],constant Params& f[[buffer(0)]],
          texture2d<half> film[[texture(0)]],texture2d<float,access::write> display[[texture(1)]],
          texture2d<half> bloom[[texture(2)]]){
    if(any(px>=uint2(f.dims.xy)))return;
    float2 uv=(float2(px)+.5)/f.dims.xy;
    float3 c=dof(uv,f,film);
    float3 glow=0;
    for(int i=0;i<12;i++){
        float r=6.283185*i/12.;
        glow+=float3(bloom.sample(smoothS,uv+float2(cos(r),sin(r))*float2(.006,.01066),level(1.72)).rgb);
    }
    c=c*.982+glow*(.089/12);
    c+=float3(bloom.sample(smoothS,uv,level(4.3)).rgb)*.084;
    float2 d=uv-.5;
    c*=1.035f-.52f*dot(d,d);
    if(f.weather.z==13.||f.weather.z==14.)c=weatherFx(c,uv,f,film);
    if(f.weather.z==1.)c=contactDust(c,uv,f,film);
    c=grade(c);
    c=select(1.055*powr(c,float3(1./2.4))-.055,12.92*c,c<=.0031308);
    float noise=hash21(float2(px)+float2(29,57)*fmod(floor(f.eye.w*24),61.))-.5;
    c+=noise*.012;
    display.write(float4(c,1),px);
}
