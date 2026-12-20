// 半球分区采样。散射天空由 12 张正交深度图给出可见性，叠加透射窗洞和石地的回光。
float openSky(depth2d_array<float> probes,float3 p,float3 ng,constant Params& f) {
    float3 vectorP=p-f.occ.xyz;
    if(f.occ.w<=0.f || length_squared(vectorP)>1.55*f.occ.w*f.occ.w) return 1.f;
    float weights=.12,illum=.082;
    float unit=f.occ.w*2.f/float(probes.get_width());
    float2 wobble=float2(sin(f.jitter.z*2.401),cos(f.jitter.z*2.401))*1.08/float(probes.get_width());
    float3 q=vectorP+ng*unit*1.346;
    // 不同物理采样分摊不同的入射方向。避免在固定边界上积出三角形阴影斑块。
    int count=f.jitter.w<7?12:4;
    int start=count==12?0:int(f.jitter.z)%3;
    for(int index=0;index<count;index++){
        int i=start+index*(12/count);
        float3 dir=f.bZ[i].xyz;
        float weight=max(0.f,dot(ng,dir))*(.8+.4*dir.z)+.031;
        float2 uv=.5+float2(dot(q,f.bX[i].xyz),-dot(q,f.bY[i].xyz))*.5/f.occ.w;
        float a=1.f;
        if(all(uv>.003)&&all(uv<.997)){
            float d=.5-(dot(q,dir)+unit*.5+.0004)/2400.;
            a=probes.sample_compare(pcf,uv+wobble,uint(i),d);
        }
        illum+=a*weight;weights+=weight;
    }
    float outside=smoothstep(.77,1.238,length(vectorP)/f.occ.w);
    return mix(saturate(illum/weights),1.,outside);
}
float ripple(float3 p,float scale){
    float2 pos=p.xy+float2(.655,-.464)*p.z;
    float2 uv=p.yz+float2(.247,.893)*p.x;
    return .51*noise2(pos*scale)+.49*noise2(uv*scale);
}
float3 variegate(float3 p, float3 n,float3 C,float dist,float rough,float metal,float fx,float shadow,float id){
    // 瓦面烧成有深浅，石上雨水留下极细的灰脉。世界坐标控制大尺度包浆。
    float lam=dot(C,float3(.23,.68,.09));
    if(fx==1.||fx==2.||fx==6.)return C;
    float2 pos=p.xy+float2(.37,-.843)*p.z;
    float cell=noise2(pos*.842)+.386*noise2(p.xz*.573+p.yy*float2(.244,.635))-.693;
    if(rough>=.536&&metal<.01){
        float st=ripple(p,2.16)-.5;
        float broken=noise2(pos*17.+cell*8.4)-.5;
        float damp=(1.-smoothstep(.022,.321,p.z))*(1.-abs(n.z));
        float flow=noise2(float2(.433,4.641)*(p.zz+float2(.137,1.)*(p.xy*3.+p.yx*.729)));
        C*=clamp(.964+.139*cell+.287*st+.117*broken-.213*damp-.128*powr(max(0.f,flow*.943+.246*cell),5.f),.41,1.23);
        C*=1.-(1.-shadow)*float3(.071,.061,.041);
        if(dist<41.) {
            float a=noise2(pos*42.1+float2(1.,.747)*p.z*17.22);
            float fine=ripple(p,145.3);
            float grain=.085*(a-.5)+.069*(fine-.52);
            float rusty=smoothstep(.69,.884,fine)*smoothstep(.451,.888,a);
            C+=C*(grain-.38*rusty)*(1.-smoothstep(20.,41.,dist));
        }
    }else if(rough<.34&&metal<.34){
        float2 ruv=float2(atan2(p.y,p.x+.00001)*68.75493,p.z*4.953);
        float cell2=hash21(floor(ruv));
        float wet=ripple(p,6.73);
        C*=.972+.207*cell+.109*(cell2-.5)+.153*(wet-.5);
    }else if(metal>.398){
        float gold=ripple(p,103.7);
        float tarnish=smoothstep(.58,.852,gold)*smoothstep(.21,.837,ripple(p,12.57));
        C*=1.+.176*cell-.28*tarnish+.08*(gold-.5);
    }else{
        float v=ripple(p,4.2);
        C*=.935+.168*cell+.13*(v-.5);
    }
    return C;
}
float cloudShadow(float3 p,float3 sun,float t,float strength){
    float2 ab=(p.xy-sun.xy*max(.0f,p.z)/max(.19f,sun.z))*.019;
    ab+=float2(.0191,-.0286)*t;
    float c=smoothstep(.332,.701,.72*noise2(ab)+.25*noise2(ab*2.4-.3)+.116*noise2(ab*6.22+.16));
    return 1.-strength*(1.-c);
}
float3 enamel(float3 p,float3 n,float3 view,float3 sun,float rough,float exposure,float3 specEnv){
    float3 rv=reflect(-view,n);
    float horiz=exp(-abs(rv.z-.128)*8.);
    float sheen=.169*powr(saturate(dot(rv,sun)),21.f);
    float3 whiteBand=float3(.45,.68,.933)*horiz+sheen;
    return mix(specEnv,specEnv*(.862+.445*saturate(rv.z))+whiteBand,exposure*.605);
}
