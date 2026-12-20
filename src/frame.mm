// 离线 Metal 渲染。用系统运行时编译 MSL，不依赖单独的 Metal 开发包。
#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <simd/simd.h>
#include <cstdio>
#include <iostream>
#include <fstream>
#include <algorithm>
#include <string>
#include <vector>
#include <chrono>
#include <map>
using namespace std;
using namespace simd;
using F=float4;using V=float3;using U=uint32_t;
struct Params {
    F eye,forward,right,up,sun,sunColor,ambient,env,dims,weather,jitter,shX,shY,center[3],timing,occ,bX[12],bY[12],bZ[12];
};
struct Mat {F col,data,fx;};
struct Inst{F r0,r1,r2,scale;};
struct Key{float t;Inst a;};
struct Item{Inst base;vector<pair<float,float>> on;vector<Key> anim;bool smooth;float light,lod;};
struct Mesh{U vb,ib,count;V center;float radius;vector<Item> items;};
struct Batch{U n,ib,vb,instances,first;};
struct VP{vector<Batch> groups;vector<Inst> instances;};
id<MTLDevice> dev;id<MTLCommandQueue> cmdq;
id<MTLLibrary> lib;
id<MTLRenderPipelineState> mainPipe,shPipe;
id<MTLComputePipelineState> sumPipe,postPipe,blurPipe;
id<MTLBuffer> vbuf,ibuf,matbuf;
id<MTLTexture> depth,shade[3],probes,color,acc,atlas,skyMap,bloom,dest;
id<MTLDepthStencilState> shadowDepth,sceneDepth;
vector<Mesh> meshes;
using Clock=chrono::steady_clock;
int W=1280,H=720,nums=1,preview=1,shN[3]={3072,3072,2048};
string basePath="build/",shaderPath="src/temple.metal";
NSString *ns(string s){return [NSString stringWithUTF8String:s.c_str()];}
auto readJSON(string name){
    NSError *err=nil;
    NSData* data=[NSData dataWithContentsOfFile:ns(basePath+name)];
    if(!data){cerr<<name<<" missing"<<endl;exit(1);}
    id obj=[NSJSONSerialization JSONObjectWithData:data options:0 error:&err];
    if(!obj){NSLog(@"%@",err);exit(2);}
    return obj;
}
float fval(NSArray* x,U i){return [x[i] floatValue];}
V vec(NSArray* x, U i=0){return V{fval(x,i),fval(x,i+1),fval(x,i+2)};}
F vec4(NSArray*x,U i=0){return F{fval(x,i),fval(x,i+1),fval(x,i+2),fval(x,i+3)};}
F plusW(V a,float w){return F{a.x,a.y,a.z,w};}
Inst trs(NSArray*x,U i=0){return Inst{vec4(x,i),vec4(x,i+4),vec4(x,i+8),F{1,1,1,1}};}
id<MTLTexture> makeTex(MTLPixelFormat fmt,int w,int h,MTLTextureUsage use,int n=1,bool mip=false,bool host=false){
    MTLTextureDescriptor* d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:mip];
    d.usage=use;
    if(n>1){d.arrayLength=n;d.textureType=MTLTextureType2DArray;}
    d.storageMode=host?MTLStorageModeShared:MTLStorageModePrivate;
    return [dev newTextureWithDescriptor:d];
}
void mipmap(id<MTLTexture> t){
    id<MTLCommandBuffer> cb=[cmdq commandBuffer];
    id<MTLBlitCommandEncoder> bl=[cb blitCommandEncoder];[bl generateMipmapsForTexture:t];[bl endEncoding];[cb commit];[cb waitUntilCompleted];
}
void readFile(string name,void* ptr,size_t size){
    ifstream fi(name,ios::binary);fi.read((char*)ptr,size);
    if(!fi){cerr<<"Bad resource "<<name<<" ("<<size<<")"<<endl;exit(3);}
}
void load(){
    NSDictionary *g=readJSON("scene.json");NSArray *tex=readJSON("tex.json");
    U n=(U)[tex count];
    atlas=makeTex(MTLPixelFormatRGBA8Unorm_sRGB,1024,1024,MTLTextureUsageShaderRead,n,true,true);
    vector<char> tmp(1024*1024*4);
    ifstream tx(basePath+"tex.bin",ios::binary);
    for(U i=0;i<n;i++){
        tx.read(tmp.data(),tmp.size());if(!tx)abort();
        [atlas replaceRegion:MTLRegionMake2D(0,0,1024,1024) mipmapLevel:0 slice:i withBytes:tmp.data() bytesPerRow:1024*4 bytesPerImage:tmp.size()];
    }mipmap(atlas);
    skyMap=makeTex(MTLPixelFormatRGBA16Float,4096,1024,MTLTextureUsageShaderRead,4,true,true);
    tmp.resize(4096*1024*8);
    for(U i=0;i<4;i++){
        readFile(basePath+"sky"+to_string(i)+".bin",tmp.data(),tmp.size());
        [skyMap replaceRegion:MTLRegionMake2D(0,0,4096,1024) mipmapLevel:0 slice:i withBytes:tmp.data() bytesPerRow:4096*8 bytesPerImage:tmp.size()];
    }mipmap(skyMap);tmp.clear();
    vector<Mat> mats;
    for(NSArray *m in g[@"materials"]){
        V rgb=vec(m[1]);
        for(int j=0;j<3;j++)rgb[j]=powf((rgb[j]+.055f)/1.055f,2.4f);
        mats.push_back(Mat{plusW(rgb,fval(m,2)),F{(float)[tex indexOfObject:m[4]],fval(m,3),fval(m,5),fval(m,6)},F{fval(m,7),0,0,0}});
    }
    matbuf=[dev newBufferWithBytes:mats.data() length:mats.size()*sizeof(Mat) options:MTLResourceStorageModeShared];
    U nv=0,ni=0;
    for(NSArray* item in g[@"meshes"]){
        U v=[item[1] unsignedIntValue],index=[item[2] unsignedIntValue];
        meshes.push_back(Mesh{nv,ni,index,vec(item[3]),fval(item,4),{}});
        nv+=v;ni+=index;
    }
    vbuf=[dev newBufferWithLength:(size_t)nv*40 options:MTLResourceStorageModeShared];
    ibuf=[dev newBufferWithLength:(size_t)ni*4 options:MTLResourceStorageModeShared];
    ifstream data(basePath+"scene.bin",ios::binary);
    nv=ni=0;
    for(NSArray* item in g[@"meshes"]){
        U v=[item[1] unsignedIntValue],index=[item[2] unsignedIntValue];
        data.read((char*)[vbuf contents]+nv*40,v*40);
        data.read((char*)[ibuf contents]+ni*4,index*4);
        nv+=v;ni+=index;
    }
    for(NSArray* item in g[@"items"]){
        Item k;
        k.base=trs(item[3]);k.light=fval(item,7);k.lod=fval(item,8);k.smooth=[item[6] boolValue];
        for(NSArray* life in item[4])k.on.emplace_back(fval(life,0),fval(life,1));
        for(NSArray* key in item[5])k.anim.push_back(Key{fval(key,0),trs(key,1)});
        meshes[[item[0] intValue]].items.emplace_back(move(k));
    }
    cerr<<"Geometry "<<nv<<" vertices, "<<ni/3<<" faces, "<<[g[@"items"] count]<<" items"<<endl;
}
void shader(){
    NSError* err=nil;
    dev=MTLCreateSystemDefaultDevice();
    if(!dev){cerr<<"No Metal GPU"<<endl;exit(4);}
    cmdq=[dev newCommandQueue];
    cerr<<"Metal device: "<<[[dev name] UTF8String]<<endl;
    NSString *src=[NSString stringWithContentsOfFile:ns(shaderPath) encoding:NSUTF8StringEncoding error:&err];
    if(!src){NSLog(@"%@",err);exit(5);}
    NSString *fog=[NSString stringWithContentsOfFile:@"src/weather.metal" encoding:NSUTF8StringEncoding error:&err];
    src=[src stringByReplacingOccurrencesOfString:@"// WEATHER_SOURCE" withString:fog];
    for(NSString* filename in @[@"illumination",@"daylight"]){
        NSString *path=[NSString stringWithFormat:@"src/%@.metal",filename];
        NSString *inc=[NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&err];
        if(inc)src=[src stringByReplacingOccurrencesOfString:[NSString stringWithFormat:@"// INCLUDE_%@",filename] withString:inc];
    }
    MTLCompileOptions* options=[MTLCompileOptions new];options.languageVersion=MTLLanguageVersion3_1;
    lib=[dev newLibraryWithSource:src options:options error:&err];
    if(!lib){NSLog(@"%@",err);exit(6);}
    for(int i=0;i<2;i++){
        MTLRenderPipelineDescriptor *pip=[MTLRenderPipelineDescriptor new];
        pip.vertexFunction=[lib newFunctionWithName:i?@"vsShade":@"vs"];
        if(!i){pip.fragmentFunction=[lib newFunctionWithName:@"fs"];pip.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;}
        pip.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
        id<MTLRenderPipelineState> p=[dev newRenderPipelineStateWithDescriptor:pip error:&err];
        if(!p){NSLog(@"%@",err);exit(7);}
        if(i)shPipe=p;else mainPipe=p;
        MTLDepthStencilDescriptor *dd=[MTLDepthStencilDescriptor new];
        dd.depthWriteEnabled=YES;dd.depthCompareFunction=i?MTLCompareFunctionLess:MTLCompareFunctionGreater;
        if(i)shadowDepth=[dev newDepthStencilStateWithDescriptor:dd];else sceneDepth=[dev newDepthStencilStateWithDescriptor:dd];
    }
    for(NSString *fn in @[@"accumulate",@"blur",@"finish"]){
        id<MTLComputePipelineState> p=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:fn] error:&err];
        if(!p){NSLog(@"%@",err);exit(8);}
        if([fn isEqualToString:@"accumulate"])sumPipe=p;
        else if([fn isEqualToString:@"blur"])blurPipe=p;
        else postPipe=p;
    }
}
void targets(){
    if(preview>0){shN[0]=2048;shN[1]=2048;shN[2]=1024;}
    if(preview>1){shN[0]=1024;shN[1]=1024;shN[2]=768;}
    if(preview<0){shN[0]=4096;shN[1]=4096;shN[2]=3072;}
    auto rt=(MTLTextureUsage)(MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget);
    auto rw=(MTLTextureUsage)(MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite);
    int pSize=preview>0?912:2048;probes=makeTex(MTLPixelFormatDepth32Float,pSize,pSize,rt,12);
    color=makeTex(MTLPixelFormatRGBA16Float,W,H,rt);
    depth=makeTex(MTLPixelFormatDepth32Float,W,H,rt);
    for(int i=0;i<3;i++)shade[i]=makeTex(MTLPixelFormatDepth32Float,shN[i],shN[i],rt);
    acc=makeTex(MTLPixelFormatRGBA16Float,W,H,rw);
    dest=makeTex(MTLPixelFormatBGRA8Unorm,W,H,MTLTextureUsageShaderWrite,1,false,true);
    bloom=makeTex(MTLPixelFormatRGBA16Float,W/4,H/4,rw,1,true);
}
float fractv(float a){return a-floorf(a);}
float mixv(float x,float y,float k){return x+(y-x)*k;}
Inst transform(Item& it,float t){
    auto &v=it.anim;
    if(v.empty())return it.base;
    if(t<=v.front().t)return v.front().a;
    if(t>=v.back().t)return v.back().a;
    auto next=upper_bound(v.begin(),v.end(),t,[](float x,const Key& k){return x<k.t;});
    auto a=next-1;
    float k=(t-a->t)/(next->t-a->t);
    if(it.smooth)k=k*k*(3-2*k);
    Inst x=a->a,y=next->a;
    return Inst{x.r0+(y.r0-x.r0)*k,x.r1+(y.r1-x.r1)*k,x.r2+(y.r2-x.r2)*k,x.scale};
}
Params camera(NSArray *row,int sample){
    Params f={};
    float t=fval(row,0);
    V eye=vec(row,1),aim=vec(row,4);
    V fw=simd_normalize(aim-eye),z={0,0,1};
    auto up=vec(row,10);
    V ex=simd_normalize(simd_cross(fw,up)),ey=simd_normalize(simd_cross(ex,fw));
    float lens=fval(row,7),focus=fval(row,8),aperture=fval(row,9);
    if(focus<.001)focus=simd_length(aim-eye);
    float tanX=18.f/lens,tanY=tanX*(float)H/W;
    f.eye=plusW(eye,t);f.forward=plusW(fw,fval(row,13));f.right=plusW(ex,tanX);f.up=plusW(ey,tanY);
    f.dims=F{(float)W,(float)H,focus,aperture*W/1920.f};
    V sun=simd_normalize(vec(row,14));
    f.sun=plusW(sun,0);f.sunColor=plusW(vec(row,17),1);f.ambient=plusW(vec(row,20),1);
    f.timing=([row count]>=36?vec4(row,32):F{fval(row,29),fval(row,30),0.f,0.f});
    f.env=vec4(row,23);f.weather=vec4(row,27); // [weather,lightning,mode,local time]
    float jx=0,jy=0;
    if(nums>1){jx=fractv(.5f+(sample-(nums-1)*.5f)*.75487766f)-.5f;jy=fractv(.5f+(sample-(nums-1)*.5f)*.569840291f)-.5f;}
    if(nums==4){jx=(float[4]){-.375,.125,.375,-.125}[sample];jy=(float[4]){.125,.375,-.125,-.375}[sample];}
    f.jitter=F{2.f*jx/W,2.f*jy/H,(float)sample,(float)nums};
    V e1=simd_normalize(simd_cross(z,sun)),e2=simd_cross(sun,e1);
    f.shX=plusW(e1,preview>1?8.f:(preview?12.f:18.f));
    f.shY=plusW(e2,0);
    float sw=fval(row,31);
    float radii[3]={sw,std::max(48.f,sw*2.56f),std::max(495.f,sw*6.2f)};
    for(int i=0;i<3;i++){
        float unit=radii[i]*2.f/(float)shN[i];V c=aim;
        V b=V{simd_dot(c,e1),simd_dot(c,e2),simd_dot(c,sun)};
        for(int j=0;j<3;j++) b[j]=roundf(b[j]/unit)*unit;
        V cs=e1*b.x+e2*b.y+sun*b.z;
        f.center[i]=plusW(cs,radii[i]);
    }
    float width=std::clamp(sw*1.67f,3.3f,88.f);
    if(f.weather.z==20.f)width=std::clamp(sw*1.42f,3.f,21.f);
    if(f.weather.z==23.f||preview>1)width=-1.f;
    f.occ=plusW(aim,width);
    for(int i=0;i<12;i++){
        float az=2.399963f*i+.4319f,u=(i+.52f)/12.,r=sqrtf(1.f-u*u);
        V dir={r*cosf(az),r*sinf(az),u};
        V a=simd_normalize(simd_cross(z,dir)),b=simd_cross(dir,a);
        f.bX[i]=plusW(a,0);f.bY[i]=plusW(b,0);f.bZ[i]=plusW(dir,0);
    }
    return f;
}
void filterScene(VP& vp,Params &f,int sh){
    float t=f.eye.w;V eye=f.eye.xyz;
    float hX=sqrtf(1+f.right.w*f.right.w),hY=sqrtf(1+f.up.w*f.up.w);
    vp.groups.clear();vp.instances.clear();
    for(auto &me:meshes){
        U first=vp.instances.size();
        for(Item& it:me.items){
            bool on=false;
            for(auto&[a,b]:it.on)if(t>=a && t<b){on=true;break;}
            if(!on)continue;
            Inst inst=transform(it,t);
            inst.scale.x=it.light;
            V ce={simd_dot(inst.r0,plusW(me.center,1)),simd_dot(inst.r1,plusW(me.center,1)),simd_dot(inst.r2,plusW(me.center,1))};
            float R=me.radius*sqrtf(std::max({simd_length_squared(inst.r0.xyz),simd_length_squared(inst.r1.xyz),simd_length_squared(inst.r2.xyz)}));
            V d=ce-eye;
            if(it.lod>0 && simd_length(d)-R>it.lod)continue;
            if(sh>=0){
                if(me.count>5000000)continue; // 井心在密闭屋盖下，使用雕版遮蔽

                V g=ce-f.center[sh].xyz;float h=f.center[sh].w+R;
                if(fabs(simd_dot(g,f.shX.xyz))>h||fabs(simd_dot(g,f.shY.xyz))>h)continue;
                if(R*shN[sh]/f.center[sh].w < .72f)continue;
                if(sh==2 && R<1.25f)continue;
            }else{
                float z=simd_dot(d,f.forward.xyz);
                if(z+R<.05f)continue;
                if(fabs(simd_dot(d,f.right.xyz))>z*f.right.w+R*hX+.1f || fabs(simd_dot(d,f.up.xyz))>z*f.up.w+R*hY+.1f)continue;
                if(z>40&&R*W/(z*f.right.w)<.72f)continue;
            }
            vp.instances.emplace_back(inst);
        }
        U n=(U)vp.instances.size()-first;
        if(n)vp.groups.emplace_back(Batch{me.count,me.ib,me.vb,n,first});
    }
}
void pass(id<MTLCommandBuffer> cb,Params &f,int sh,VP& vp,int probe=-1){
    bool isShade=sh>=0;
    filterScene(vp,f,sh);
    auto p=[MTLRenderPassDescriptor renderPassDescriptor];
    p.depthAttachment.texture=probe>=0?probes:(isShade?shade[sh]:depth);
    if(probe>=0)p.depthAttachment.slice=probe;
    p.depthAttachment.loadAction=MTLLoadActionClear;p.depthAttachment.storeAction=MTLStoreActionStore;
    p.depthAttachment.clearDepth=isShade?1.:0.;
    if(!isShade){
        p.colorAttachments[0].texture=color;p.colorAttachments[0].loadAction=MTLLoadActionClear;
        p.colorAttachments[0].clearColor=MTLClearColorMake(0,0,0,0);p.colorAttachments[0].storeAction=MTLStoreActionStore;
    }
    auto e=[cb renderCommandEncoderWithDescriptor:p];
    [e setDepthStencilState:isShade?shadowDepth:sceneDepth];
    [e setRenderPipelineState:isShade?shPipe:mainPipe];
    [e setCullMode:MTLCullModeNone];
    [e setVertexBuffer:vbuf offset:0 atIndex:0];
    if(!vp.instances.empty()){
        id<MTLBuffer> b=[dev newBufferWithBytes:vp.instances.data() length:vp.instances.size()*sizeof(Inst) options:MTLResourceStorageModeShared];
        [e setVertexBuffer:b offset:0 atIndex:1];
    }
    [e setVertexBytes:&f length:sizeof(Params) atIndex:2];
    if(isShade){[e setVertexBytes:&sh length:sizeof(int) atIndex:3]; [e setVertexBuffer:matbuf offset:0 atIndex:4];}
    else{
        [e setFragmentBytes:&f length:sizeof(Params) atIndex:0];
        [e setFragmentBuffer:matbuf offset:0 atIndex:1];
        [e setFragmentTexture:atlas atIndex:0];
        for(int j=0;j<3;j++) [e setFragmentTexture:shade[j] atIndex:j+1];
        [e setFragmentTexture:skyMap atIndex:4];[e setFragmentTexture:probes atIndex:5];
    }
    for(auto &b:vp.groups){
        [e drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:b.n indexType:MTLIndexTypeUInt32 indexBuffer:ibuf indexBufferOffset:b.ib*4 instanceCount:b.instances baseVertex:b.vb baseInstance:b.first];
    }
    [e endEncoding];
}
void compute(id<MTLCommandBuffer> cb,Params& f,id<MTLComputePipelineState> pipe,NSArray<id<MTLTexture>> *textures,int q=1){
    auto e=[cb computeCommandEncoder];
    [e setComputePipelineState:pipe];[e setBytes:&f length:sizeof(Params) atIndex:0];
    int i=0;for(id<MTLTexture> t in textures)[e setTexture:t atIndex:i++];
    [e dispatchThreads:MTLSizeMake(W/q,H/q,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[e endEncoding];
}
void render(NSArray* row,uint8_t* buf,NSArray* nxt){
    auto cb=[cmdq commandBuffer];VP vp;Params f=camera(row,0);
    if(preview!=3){
        for(int sh=0;sh<3;sh++)pass(cb,f,sh,vp);
        if(f.occ.w>0){
            Params a=f;a.center[0]=a.occ;
            for(int ip=0;ip<12;ip++){
                a.sun=f.bZ[ip];a.shX=f.bX[ip];a.shY=f.bY[ip];
                pass(cb,a,0,vp,ip);
            }
        }
    }
    for(int s=0;s<nums;s++){
        f=camera(row,s);
        float dt=(float(s)+.5f)/nums-.5f;
        if(nxt&&nums>1){
            Params b=camera(nxt,s);
            float k=(dt+.5f)*(f.weather.z==7.f?.298f:(f.weather.z==15.f?.384f:.46f));
            f.eye+=(b.eye-f.eye)*k; f.timing+=(b.timing-f.timing)*k; f.weather+=(b.weather-f.weather)*k;
            f.dims+=(b.dims-f.dims)*k;
            f.forward+=(b.forward-f.forward)*k;f.right+=(b.right-f.right)*k;f.up+=(b.up-f.up)*k;
        }
        pass(cb,f,-1,vp);
        compute(cb,f,sumPipe,@[color,depth,acc,skyMap]);
    }
    if(preview==3){
        id<MTLBuffer> zcopy=[dev newBufferWithLength:(W*H*4) options:MTLResourceStorageModeShared];
        auto bl=[cb blitCommandEncoder];
        [bl copyFromTexture:depth sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
                 sourceSize:MTLSizeMake(W,H,1) toBuffer:zcopy destinationOffset:0
            destinationBytesPerRow:W*4 destinationBytesPerImage:W*H*4];
        [bl endEncoding];[cb commit];[cb waitUntilCompleted];
        if(cb.error){NSLog(@"depth read %@",cb.error);exit(9);}
        memcpy(buf,[zcopy contents],W*H*4);return;
    }
    compute(cb,f,blurPipe,@[acc,bloom],4);
    auto bl=[cb blitCommandEncoder];[bl generateMipmapsForTexture:bloom];[bl endEncoding];
    compute(cb,f,postPipe,@[acc,dest,bloom]);
    [cb commit];[cb waitUntilCompleted];
    if(cb.error){NSLog(@"GPU failure %@",cb.error);exit(9);}
    [dest getBytes:buf bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
}
int main(int argc,char**argv){
    @autoreleasepool{
        shader();
        if(argc<7){cerr<<"render WIDTH HEIGHT SPP PREVIEW cameras.json length [first] [stride]"<<endl;return argc>1?1:0;}
        W=atoi(argv[1]);H=atoi(argv[2]);nums=atoi(argv[3]);preview=atoi(argv[4]);
        int n=atoi(argv[6]),first=argc>7?atoi(argv[7]):0,step=argc>8?atoi(argv[8]):1;
        @autoreleasepool{load();}
        targets();
        NSArray *rows=readJSON(argv[5]);if(n<=0)n=[rows count];
        vector<uint8_t> buf(size_t(W)*H*4);
        auto start=Clock::now();
        int idx=0;
        for(int i=first;i<[rows count]&&idx<n;i+=step){
            @autoreleasepool{
                auto a=Clock::now();
                NSArray* row=rows[i],*nxt=nil;
                if(i+1<[rows count]&&[row count]>=36&&fval(rows[i+1],32)==fval(row,32)&&fval(rows[i+1],34)==fval(row,34)&&fabs(fval(rows[i+1],33)-fval(row,33)-1.f/24)<.001)nxt=rows[i+1];
                render(row,buf.data(),nxt);idx++;
                if(fwrite(buf.data(),1,buf.size(),stdout)!=buf.size())return 12;
                if(idx<4||idx%8==0||idx==n)fprintf(stderr,"%d/%d f%04d  %.4fs  total %.2fs  mean %.4fs\n",idx,n,i+1,chrono::duration<double>(Clock::now()-a).count(),chrono::duration<double>(Clock::now()-start).count(),chrono::duration<double>(Clock::now()-start).count()/idx);
            }
        }
    }
    return 0;
}
