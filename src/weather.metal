// 天气与火场以相机射线和场景深度相交。只在光绪雷火与残垣两镜运行。
float n3(float3 x){
    float3 a=floor(x),b=fract(x);
    b=b*b*(3.-2.*b);
    float n=dot(a,float3(1.,149.,387.));
    float4 k=n+float4(0,149,387,536);
    float4 v=fract(k*.1031);v*=v+33.33;v*=v+v;v=fract(v);
    float4 q=fract((k+1)*.1031);q*=q+33.33;q*=q+q;q=fract(q);
    q=mix(v,q,b.x);return mix(mix(q.x,q.y,b.y),mix(q.z,q.w,b.y),b.z);
}
float fb3(float3 p){
    float n=.537*n3(p);
    p=p.yzx*2.041+float3(13.14,17.11,19.21);
    n+=.264*n3(p);p=p.zxy*2.018+4.128;
    n+=.136*n3(p);p=p.zxy*2.076+22.765;
    return n+.061*n3(p);
}
float f2(float2 uv){
    return .52*noise2(uv)+.27*noise2(uv*2.087+2.86)+.14*noise2(uv*4.283-12.89)+.07*noise2(uv*8.921+3.77);
}
float2 projectPos(float3 p,constant Params &f){
    float3 d=p-f.eye.xyz;
    return float2(.5)+float2(dot(d,f.right.xyz)/f.right.w,-dot(d,f.up.xyz)/f.up.w)*(.5/dot(d,f.forward.xyz));
}
float bolt(float2 q,float bend,float seed,float scale){
    float v=q.y;
    float x0=q.x-v*bend;
    float dx=(noise2(float2(v*11,seed))-.5)*.093+(noise2(float2(v*44,seed+3))-.5)*.046+(noise2(float2(v*117,seed+11))-.5)*.019+(noise2(float2(v*340,seed+19))-.5)*.008;
    float d=abs(x0+dx*scale*smoothstep(.0,.047,v));
    return (12.*exp(-d*1043.)+1.213*exp(-d*207.)+.433*exp(-d*56.))*smoothstep(-.008,.002,v);
}
float streak(float2 uv,float time,float scale,float v){
    float2 p=float2(uv.x+.183*uv.y,uv.y)*float2(scale,scale*.087);
    p.y-=time*v;
    float x=floor(p.x);p.y+=hash21(float2(x,1.213))*18.;
    float2 a=fract(p);float h=hash21(floor(p));
    return smoothstep(.749,.996,h)*powr(saturate(1.-abs(a.x-.5)*2.),3.f)*smoothstep(.33,.91,a.y)*smoothstep(1.,.89,a.y);
}
float3 weatherFx(float3 c,float2 uv,constant Params &f,texture2d<half> film){
    float now=f.eye.w;bool before=now<66.;
    float3 ro=f.eye.xyz,rd=rays(uv,f);
    float dist=1./max(.00021,float(film.sample(smoothS,uv).a));
    float t=max(0.f,now-63.12);
    if(before){
        float2 hit=projectPos(float3(0,-9.6,24.05),f);float2 q=(hit-uv)*float2(1.778,1.);
        if(dist>450){
            float n=f2(float2(uv.x*4.8-t*.18,uv.y*6.8+1.71));
            float clouds=f2(float2(uv.x*7.4+n,uv.y*6.+.076*t));
            float3 c0=mix(float3(.009,.018,.028),float3(.077,.125,.181),smoothstep(.21,.75,clouds*.748+n*.35));
            c=mix(c,c0,.89)+f.weather.y*float3(.79,.896,1.15)*(.526+.78*n);
        }
        c*=.913;
        if(f.weather.y>.021&&now>63.013){
            float b=bolt(q,.573,33.,1.);
            float forkV=.126;
            b+=bolt(q-float2(.045,forkV),-.362,18.,.71)*.241;
            b+=bolt(q-float2(.154,.22),1.12,8.9,.62)*.189;
            c+=float3(.842,.931,1.16)*f.weather.y*(b+1.612*exp(-length(q)*11.));
        }
        // 屋瓦前的近雨被风吹斜。三组距离，高处雨点更密。
        float swell=.64+.36*smoothstep(62.21,62.85,now);
        float k=swell*(streak(uv,now,187.,21.)*.044+streak(uv,now,391.,36.)*.086+streak(uv,now,764.,68.)*.076);
        c+=k*float3(.743,.871,1.093);
    }
    if(t<=.063)return c;
    float fire=before?smoothstep(.041,2.66,t):0.;
    float spread=.32+fire*10.43;
    float3 target=before?float3(0,-9.581+fire*1.819,22.927-.875*fire):float3(0,0,9.6);
    float projZ=dot(target-ro,f.forward.xyz);
    float maxD=before?17.5:18.5;
    float start=projZ-maxD;
    float end=min(dist+.283,projZ+maxD);
    float r=hash21(floor(uv*f.dims.xy));float3 radiance=0;
    float remain=1.;
    float dt=before?.397:.491;
    float scale=(before?1.:smoothstep(70.4,65.8,now));
    float speed=before?5.63:1.061;
    float swirl=before?0.:2.77;
    for(float i=start+r*dt;i<end;i+=dt){
        float3 p=ro+rd*i-target;
        float height=p.z;
        if(before){
            if(height< -2.-11.*fire||height>31.||length(p.xy)>20.+height*.21)continue;
        }else if(height< -4.||length(p.xy)>21.)continue;
        float3 q=p;
        float2 flow=float2(.209,.029)*(height+swirl);
        q.xy-=flow;
        float3 z=q*float3(.338,.312,.203);
        z.z-=t*speed*.236;
        float w=fb3(z*.586+float3(0,t*.186,.0))-.523;
        float n=fb3(z+float3(w*1.45,w*2.98,w*1.128))-.478;
        float wave=.62*n+.38*w;
        float smoke,density,lit=0.,color=0.;
        if(before){
            float3 flame=q*float3(1.,1.379,.683);
            flame.z-=1.66*fire;
            float rad=1.-length(flame)/(.389+spread);
            float flicker=fb3(z*float3(2.32,2.99,2.01)+float3(1.6*n,t*.482,-t*2.94))-.524;
            float shape=rad+wave*1.38+n*.37+flicker*.726;
            lit=smoothstep(.045,.429,shape)*smoothstep(.018,.38,t);
            color=saturate(shape*.951+.031);
            float rSmoke=(1.16+spread*.881+max(height,0.f)*.235);
            float df=length(q.xy)/rSmoke;
            float factor=smoothstep(.157,.861,t)*smoothstep(-2.-4.36*fire,2.51,height)*smoothstep(3.+t*13.71,.01+t*11.31,height);
            smoke=smoothstep(.037,.623,1.-df+wave*1.72)*factor;
            density=.837*smoke+lit*1.3;
        }else{
            float dist0=length((q.xy+float2(5.62,1.12))*float2(.347,.266));
            float dist1=length((q.xy-float2(5.711,-.83))*float2(.26,.25));
            float dist2=length((q.xy-float2(-1.713,-4.58))*float2(.297,.364));
            float h=min(dist0,min(dist1,dist2))-.047*height;
            smoke=smoothstep(.047,.728,1-h+wave*1.943)*smoothstep(-4.,-1.38,height)*scale;
            smoke+=smoothstep(.54,.712,wave+.418)*exp(-max(-.2f,height+.4f)*.32)*.36*scale;
            density=smoke*.224;
        }
        if(density<.003)continue;
        float3 fireCol=mix(float3(.97,.055,.001),float3(3.523,.411,.012),smoothstep(.029,.393,color));
        fireCol=mix(fireCol,float3(5.99,2.131,.224),smoothstep(.29,.723,color));
        fireCol=mix(fireCol,float3(9.17,6.8,2.46),smoothstep(.68,1.04,color));
        float3 smokeCol=(before?float3(.028,.029,.036):float3(.251,.264,.278))*(.781+1.074*wave);
        if(before)smokeCol+=float3(.237,.044,.0033)*exp(-max(0.f,height-.86)*.205)*fire;
        float tr=exp(-density*dt);
        radiance+=remain*(1-tr)*mix(smokeCol,fireCol,lit);
        remain*=tr;
        if(remain<.009)break;
    }
    c=c*remain+radiance;
    if(before){
        float2 hit=projectPos(target,f);
        float2 q=(uv-hit)*float2(1.78,1.);
        c+=float3(1.86,.271,.0161)*exp(-length(q)*6.174)*fire*.289;
        float2 px=float2(q.x+.127*t,q.y+t*.362);
        float2 id=floor(px*66.);
        float k=hash21(id);float2 a=fract(px*66.);
        c+=float3(1.94,.529,.064)*smoothstep(.948,.999,k)*exp(-length((a-.5)*float2(1.84,.666))*13.)*smoothstep(.81,.084,length(q))*fire;
    }
    return c;
}

// 大木贴上石础时，在接触边缘扬起的一圈极薄石粉。与深度和柱脚遮挡相交。
float3 contactDust(float3 c,float2 uv,constant Params &f,texture2d<half> film){
    float time=f.eye.w-3.145;
    if(time<0.0||time>.837)return c;
    float3 base=float3(2.1,-11.5,3.699),rd=rays(uv,f);
    float3 ro=f.eye.xyz-base;
    float dist=1./max(.00021,float(film.sample(smoothS,uv).a));
    float nearp=dot(-ro,rd)/dot(rd,rd);
    float t0=nearp-1.076;
    float t1=min(nearp+1.031,dist-.001);
    if(t1<=t0)return c;
    float alpha=0;
    for(int i=0;i<21;i++){
        float3 p=ro+rd*mix(t0,t1,(i+.5)/21.);
        float r=length(p.xy);
        float3 d=float3((p.xy+float2(.125,.041)*time)*6.8,(p.z-.17*time)*13.1);
        float turb=fb3(d+1.81);
        float vr=.456+(.289+turb*.47)*time;
        float dr=(r-vr)/(.024+time*.237);
        float dz=(p.z-.011-.135*time-.129*turb*time)/(.018+.167*time);
        float density=exp(-1.18*dr*dr-dz*dz)*smoothstep(.432,.48,r)*smoothstep(.0,.019,p.z);
        alpha+=density*saturate(turb*1.69-.291);
    }
    alpha*=.239*(t1-t0)*smoothstep(0.,.047,time)*exp(-time*3.68)*smoothstep(.84,.61,time);
    float3 powder=mix(float3(1.15,.793,.468),float3(.51,.417,.316),smoothstep(.16,.73,uv.x));
    return mix(c,powder,1.-exp(-min(.38,alpha)));
}
