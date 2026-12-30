/*!
《天坛营造记》项目许可协议 1.0
© 2026 kelaocai 与《天坛营造记》贡献者

一、适用范围
本协议适用于随本协议发布的项目原创代码、文档、模型、纹样、分镜、镜头编排、
图像、视频及其他原创作品，在权利人有权许可的范围内生效。

二、免费使用
仅为非商业研究、学术活动（含教学、论文和学术交流）或个人非商业自用，
你可以免费复制、运行、研究、修改和渲染本项目。为上述研究或学术交流，
也可以展示和分享相关成果及必要的原作或修改片段。分享时请保留版权声明，
注明作者、项目来源及本协议或其链接，并说明所做修改。不得暗示作者背书。

三、商业使用须事先取得书面版权授权
无论个人或机构，凡以直接或间接获取商业利益为目的使用本项目的全部或部分，
均须在使用前联系项目作者 kelaocai，协商版权许可的用途、范围、期限及费用等
条件，并取得相关权利人的书面授权。仅联系、署名或未收到回复均不构成授权。
本条同样适用于修改、改编、二次开发、集成后商用，以及利用本项目为客户制作
或交付商业成果。典型情形包括收费产品或服务、商业委托、广告宣传、付费课程、
变现视频及模型销售。由免费用途转为商用的，应在转用前取得授权。
版权授权请联系权序科技吴坷麟（kelaocai@rightos.cn），简述拟用内容和用途。

四、权利保留
其他未授予的权利由相应权利人保留。本协议不影响法定例外、公共领域内容、
独立创作的权利或此前版本已有效授出的许可。第三方作品、依赖、字体和商标
按各自权利状态处理，详见 NOTICE.md。本项目按现状提供，在法律允许的范围内，
权利人不提供担保，也不对使用本项目造成的损失承担责任。

Tiantan Project License 1.0
© 2026 kelaocai and the Tiantan contributors

1. Scope
This license covers original code, documentation, models, motifs, storyboards,
shot arrangements, images, videos and other original works distributed with
it, to the extent the rights holders can license them.

2. Free use
You may copy, run, study, modify and render the project free of charge solely
for noncommercial research, noncommercial academic activities (including
teaching, papers and scholarly exchange) or personal noncommercial use.
For such research or academic communication you may also present and share
results and necessary excerpts of original or modified material. When sharing,
retain copyright notices, credit the authors and project source, include this
license or a link to it, and identify changes. Do not imply endorsement.

3. Prior written copyright permission for commercial use
Before using any part of the project for direct or indirect commercial gain,
individuals and organizations must contact the author kelaocai, negotiate
copyright license terms including purpose, scope, duration and any fees, and
obtain written permission from the relevant rights holders. An inquiry,
attribution or silence does not grant permission.
This includes commercial use after modification, adaptation, further
development or integration, and commercial production or delivery for clients.
Examples include paid products or services, commissions, advertising, paid
courses, monetized videos and model sales. Obtain permission before switching
from a free use to a commercial one.
For licensing, email Wu Kelin at RightOS Technology (kelaocai@rightos.cn)
and describe the material and intended use.

4. Reserved rights
All other rights are reserved. Statutory exceptions, public domain material,
rights in independent work and valid grants for earlier versions are unaffected.
Third-party works, dependencies, fonts and trademarks retain their own terms.
See NOTICE.en.md. The project is provided as is, without warranties or liability
for losses arising from its use to the extent permitted by law.
*/
/* Gujian assembly viewer. All geometry is local, even when opened over file://. */
'use strict';
(() => {
  const { THREE: T, OrbitControls, GLTFLoader } = Gujian3D;
  const $ = id => document.getElementById(id);
  const embedded = $('embedded');
  // The reader is a sibling only in the repository and on the staged site.
  const sourceTree = document.querySelector('meta[name="source-revision"]').content === 'main';
  const research = embedded || (!sourceTree && location.protocol==='file:') ? []
    : JSON.parse($('research-links')?.textContent || '[]');
  const params = new URLSearchParams(location.search);
  const narrow = matchMedia('(max-width:860px)');
  const mobile = matchMedia('(max-width:640px)');
  const corpus = {
    watch:['Watch 15 s','看 15 秒短片'],filmTitle:['Under the blue tiles','蓝瓦之下'],
    closeFilm:['Close film','关闭影片'],toFrame:['Explore this frame in 3D','从这一帧进入三维'],
    filmMode:['Film frame','影片帧'],filmError:['The film file is unavailable.','未能读取影片文件。'],
    loadingFilm:['Loading the film…','正在载入短片…'],
    frameInfo:['Film camera and layer heights on the lighter model. Drag the slider to resume free assembly.','沿用影片机位与层高，显示网页版简模。拖动滑杆可回到自由拆装。'],
    studio:['Assembly studio','古建装配台'], hall:['Temple of Heaven','天坛祈年殿'],
    bracket:['Dougong','斗栱'], pavilion:['Pavilion','六角亭'], download:['Get GLB','下载模型'],
    layers:['Layers','构件分层'], all:['Show all','全部显示'], loading:['Preparing the model…','正在装配模型…'],
    closed:['Assembled','合拢'], open:['Separated','拆开'], amount:['Separation','拆解进度'],
    tip:['Drag to orbit · Scroll to zoom · Click a part to inspect','拖动旋转 · 滚轮缩放 · 点击构件查看详情'],
    touch:['Drag to orbit · Pinch to zoom · Tap a part','拖动旋转 · 双指缩放 · 点选构件'],
    explain:['Select a row to isolate it. Use the eye to hide a layer.','点名称单独查看一层，点眼睛切换显隐。'],
    source:['Source & guide ↗','源码与指南 ↗'], repository:['Project repository ↗','项目仓库 ↗'],
    reset:['Reset all','全部重置'],
    closer:['Zoom in','放大'], farther:['Zoom out','缩小'], full:['Full screen','全屏'],
    play:['Play assembly loop','播放拆装动画'], pause:['Pause','暂停'],
    clear:['Clear selection','取消选择'], panel:['Close panel','关闭面板'],
    view:['Viewpoint','观察角度'], orbit:['Overview','全景'], front:['Front','正面'],
    top:['Overhead','俯视'], joint:['Under the eaves','檐下'], bottom:['Look up','仰视'],
    inside:['Ceiling from inside','入殿仰看'],inspect:['Open one bracket set →','拆开一攒斗栱 →'],
    locate:['Find this piece in the hall →','在祈年殿中定位 →'],
    bracketTitle:['A bracket in seven pieces','一攒斗栱，七件拆装'],
    bracketInfo:['The close-up from the film. Select a piece below to see how it fits into the next one.','取自原片的斗栱特写。点选下面任一件，看看它怎样与上一件接合。'],
    compare:['Light study ↗','材质对照 ↗'], evidence:['Photo reference ↗','实拍参照 ↗'],
    anchor:['Assembly order','装配次序'],seat:['Bearing block','坐斗'],arm:['Projecting arm','翘昂'],cross:['Cross arm','横栱与散斗'],
    fullTitle:['Hall of Prayer for Good Harvests','祈年殿'], pavilionTitle:['Hexagonal pavilion','六角攒尖亭'],
    hallInfo:['Three tiers of blue tiles sit above 28 columns. Lift the roof to trace the timber beneath.','28 根柱子撑起三重檐。移开屋面，看看檩、椽和斗栱怎样搭在一起。'],
    pavilionInfo:['Six beams close a ring. Each end meets the bracket set on its supporting post.','六根梁首尾相接，每根梁的两个端点都与柱上的斗栱对齐。'],
    strip:['Lift off roof','移开屋面'], recover:['Restore roof','放回屋面'],
    era:['Three colours','三色瓦'], blue:['Blue tiles','全蓝瓦'],
    study:['Colour study on the current model. The earlier hall differed in form.','借当前模型演示早期三色瓦配色，不代表明代大享殿原貌。'],
    solo:['Isolate','单独查看'], hide:['Hide','隐藏'], show:['Show','显示'],
    focus:['Frame part','聚焦构件'], back:['Return to overview','返回全景'],
    support:['Supported by','连接到'], hallNote:['Display mesh · Source ID','简化显示 · 原工程编号'],
    localNote:['Generated locally · Dimensions in metres','本地生成 · 尺寸单位为米'],
    mesh:['3D assembly','三维装配模型'], count:['parts','件'], sample:['Example','示例'],
    part:['Part','构件'], error:['Unable to load the model. Check WebGL 2 and reload this page.','模型加载失败。请检查浏览器是否支持 WebGL 2，再刷新页面。'],
    upper:['Upper tier','上檐'], middle:['Middle tier','中檐'], lower:['Lower tier','下檐'],
    diameter:['Diameter','直径'],length:['Span','跨度'],height:['Height','高度'],
    scale:['Scale','比例'],step:['courses','层'],sides:['sides','边']
  };
  const layers = {
    finial:['Finial','宝顶','#bb852f'],tiles:['Glazed tiles','琉璃瓦','#285580'],
    mortar:['Roof bedding','灰背','#a09680'],boards:['Sheathing','望板','#c88a55'],
    rafters:['Rafters','椽与飞檐','#835035'],purlins:['Ring purlins','环檩与连檐','#b27138'],
    brackets:['Bracket sets','斗栱','#217876'],enclosure:['Painted bands','围板与匾额','#295364'],
    beams:['Beams','梁枋','#327578'],ceiling:['Caisson','藻井','#ba7d38'],
    doors:['Lattice doors','隔扇与槛墙','#8b251e'],frame:['Timber frame','柱网与梁架','#ac3826'],
    crosses:['Cross arms','横栱与散斗','#186f71'],arms:['Projecting arms','翘昂','#204477'],
    block:['Bearing block','坐斗','#96723a'],joinery:['Rails and friezes','栏杆与挂落','#955431'],
    stone:['Stone base','柱础与台基','#b3a893']
  };
  const labels = {
    '柱础':'Column base','龙井柱':'Central column','楠木柱':'Timber column','筒瓦与板瓦':'Cover tile',
    '板瓦':'Pan tile','望板与拼缝':'Roof board','椽木':'Rafter','飞椽 · 檐口':'Flying rafter',
    '鎏金宝顶':'Gilded crown','宝顶莲座':'Lotus pedestal','挑檐檩':'Eaves purlin',
    '环檩':'Ring purlin','华带匾 · 祈年殿':'Plaque frame','五抹隔扇门':'Lattice door',
    '三抹槛窗':'Lattice window','瓦垄底板':'Tile substrate','彩枋 · 围板':'Painted fascia',
    '殿前踏跺':'Stone steps','灰背 · 灰面与背层':'Mortar bed','上架 · 由戗':'Diagonal roof beam',
    '坐斗 · 斗耳与正面斗口':'Bearing block','出跳 · 翘昂':'Projecting arm','横栱 · 散斗':'Cross arm',
    '殿心 · 黑色金砖':'Paving','神台 · 座与屏':'Altar and screen','内层井格':'Inner coffers',
    '外檐井格':'Outer coffers','中层格井 · 两进':'Middle coffers','井口环壁':'Caisson ring',
    '额枋':'Architrave','穿插枋':'Tie beam','龙凤明镜 · 贴金木雕':'Gilt ceiling carving'
  };
  const kinds = {Platform:'台基',Footing:'柱础',Column:'立柱',Railing:'栏杆',Frieze:'挂落',Beam:'横梁',Dougong:'斗栱',
                 Rafters:'椽架',Boards:'望板',Roof:'琉璃瓦面',Finial:'宝顶'};
  const models = ['hall','bracket','pavilion'];
  let isBracket=false, filmFrame=0;
  let zh = params.get('lang') === 'zh';
  let key, root, center, size, maxLift, current = 0, selected, playing, era = false;
  let renderer, controls, keyLight, generation = 0, pending = false, frameRequest = 0;
  const groups = new Map(), cache = new Map(), hidden = new Set();
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(26,1,.02,800);
  const ray = new T.Raycaster(), mouse = new T.Vector2(), matrix = new T.Matrix4();
  const pickLayer = new T.Group();
  const accent = new T.MeshStandardMaterial({color:0xffa923,emissive:0x6e3900,
    transparent:true,opacity:.72,side:T.DoubleSide,roughness:.5,
    polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3});
  const t = id => (corpus[id] || layers[id])?.[zh ? 1 : 0] ?? id;
  const icon = name => '<svg aria-hidden="true"><use href="#'+name+'"/></svg>';
  function label(el, value) {
    el.title = value;
    el.setAttribute('aria-label',value);
  }
  function syncURL() {
    if (embedded || !root || location.protocol==='file:') return;
    const url=new URL(location.href);
    const args=url.searchParams;
    args.set('lang',zh?'zh':'en');
    args.set('model',key);
    const mode=$('view').value;
    if (filmFrame) args.set('frame',filmFrame);
    else args.delete('frame');
    if (mode==='orbit'||filmFrame) args.delete('view');
    else args.set('view',mode);
    if (!filmFrame && +$('amount').value>0) args.set('open',$('amount').value);
    else args.delete('open');
    if (selected) {
      const meta=selected.item.userData;
      args.set('part',meta.ids?.[selected.index]||meta.id);
    } else args.delete('part');
    if (selected?.focused) args.set('focus','1');
    else args.delete('focus');
    if (url.href!==location.href) history.replaceState(null,'',url);
  }
  function fail(err) {
    console.error(err);
    $('status').hidden = false;
    $('status').classList.add('error');
    $('status').textContent = t('error');
  }

  function start() {
    renderer = new T.WebGLRenderer({canvas:$('canvas'),alpha:true,antialias:true});
    renderer.setClearColor(0,0);
    renderer.toneMapping = T.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = T.PCFSoftShadowMap;
    renderer.shadowMap.autoUpdate = false;
    controls = new OrbitControls(camera,$('canvas'));
    controls.enablePan = true;
    controls.enableDamping = false;
    controls.zoomToCursor = true;
    controls.addEventListener('change',draw);
    controls.addEventListener('start',() => {stop(); closeInspector()});
    controls.listenToKeyEvents($('canvas'));
    keyLight = new T.DirectionalLight(0xffe6bf,3.3);
    keyLight.castShadow=true;
    keyLight.shadow.mapSize.setScalar(mobile.matches ? 1024 : 2048);
    keyLight.shadow.bias=-.0002;
    scene.add(keyLight.target);
    const edge = new T.DirectionalLight(0xd7f3ff,1.65);
    edge.position.set(3,5,-6);
    const soft = new T.DirectionalLight(0xf7fcff,.52);
    soft.position.set(3,1,6);
    scene.add(keyLight,soft,edge,new T.HemisphereLight(0xfff9f0,0xc5c4bc,1.38),pickLayer);
    new ResizeObserver(resize).observe($('stage'));
    resize();
  }

  function draw() {
    if (pending || !renderer) return;
    pending = true;
    requestAnimationFrame(() => {pending=false;renderer.render(scene,camera)});
  }
  function resize() {
    const w = $('stage').clientWidth, h = $('stage').clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1,1.8));
    renderer.setSize(w,h,false);
    camera.aspect = w/h;
    camera.setViewOffset(w,h,0,h < 440 ? 14 : mobile.matches ? 48 : 30,w,h);
    camera.updateProjectionMatrix();
    if (root && !selected) view($('view').value);
    draw();
    $('tip').textContent = t(mobile.matches?'touch':'tip');
    if (!narrow.matches) closeInspector();
  }

  const shadowCanvas = document.createElement('canvas');
  shadowCanvas.width = shadowCanvas.height = 256;
  const ctx = shadowCanvas.getContext('2d');
  const fade = ctx.createRadialGradient(128,128,8,128,128,128);
  fade.addColorStop(0,'#1b2526ab');fade.addColorStop(.60,'#243a3770');fade.addColorStop(1,'#29353600');
  ctx.fillStyle = fade;ctx.fillRect(0,0,256,256);
  const shadow = new T.Mesh(new T.PlaneGeometry(1,1),
    new T.MeshBasicMaterial({map:new T.CanvasTexture(shadowCanvas),transparent:true,depthWrite:false}));
  shadow.rotation.x = -Math.PI/2;
  scene.add(shadow);
  let fit;
  function view(mode='orbit', follow=false) {
    if (!root) return;
    if (mode==='film' && filmFrame) { filmCamera();return; }
    if (filmFrame) leaveFilmFrame();
    $('view').value = mode;
    const hall = key==='hall', span = size.y + maxLift*current;
    const width = Math.max(size.x,size.z);
    const a = camera.aspect;
    const h=$('stage').clientHeight;
    const margin=h<440?86:mobile.matches?205:148;
    const safeH = Math.max(.50, Math.min(.90,1-margin/h));
    const height = isBracket ? (span+size.z*.31)*1.13 : span*(1.28-.14*current);
    const dist = Math.max(height/safeH,width*(isBracket?1.03:1.19)/a)/(2*Math.tan(T.MathUtils.degToRad(camera.fov/2)));
    const aim = center.clone();
    aim.y += maxLift*current/2;
    let dir = new T.Vector3(.34,.23,1), d=dist;
    if (mode==='orbit') {
      if (isBracket) dir.set(.93,.49,1);
      else aim.y-=size.y*.055;
    }
    if (mode==='front') dir.set(0,0,1);
    if (mode==='top' || mode==='bottom') {
      dir.set(0,mode==='top'?1:-1,.0001);
      d = Math.max(width/safeH,width/a)*1.10/(2*Math.tan(T.MathUtils.degToRad(camera.fov/2)))+span*.32;
    }
    if (mode==='inside') {
      // Stand above the floor and look along the axis of the ceiling.
      const floor=center.y-size.y/2, eye=floor+(hall?3.8:size.y*.22);
      aim.set(0, floor+size.y*(hall ? .68 : .8)+current*maxLift*.67,0);
      d=aim.y-eye;
      dir.set(0,-1,.0001);
    }
    if (mode==='joint') {
      aim.set(0,center.y+size.y*(hall?-.265:.045)+current*(hall?1:1.4),size.z*.36);
      d = width*(hall ? .52 : 1.04);
      dir.set(.25,-.15,1);
    }
    if (follow && fit && fit.mode===mode) {
      // Retain any orbit, zoom or pan while following the vertical expansion.
      const offset=camera.position.clone().sub(controls.target).multiplyScalar(d/fit.d);
      controls.target.add(aim.clone().sub(fit.aim));
      camera.position.copy(controls.target).add(offset);
    } else {
      camera.position.copy(aim).addScaledVector(dir.normalize(),d);
      controls.target.copy(aim);
    }
    fit={mode,aim,d};
    controls.update();
    draw();
  }

  function shadows() {
    if (!root) return;
    const radius = Math.max(size.x,size.z,size.y+current*maxLift)*.76;
    const aim = center.clone();
    aim.y += current*maxLift/2;
    keyLight.target.position.copy(aim);
    keyLight.position.copy(aim).addScaledVector(new T.Vector3(-.92,1.4,.84),radius);
    const cam=keyLight.shadow.camera;
    Object.assign(cam,{left:-radius,right:radius,top:radius,bottom:-radius,near:.1,far:4*radius});
    cam.updateProjectionMatrix();
    keyLight.shadow.normalBias=radius*.0018;
    renderer.shadowMap.needsUpdate=true;
  }
  function ruler(value) {
    current = value;
    $('amount').value = value*100;
    $('amount').style.setProperty('--progress',value*100+'%');
    $('percent').textContent = $('amount').value+'%';
  }
  function applyLift(value,follow=true) {
    if (!root) return;
    if (filmFrame) {leaveFilmFrame();follow=false}
    ruler(value);
    for (const item of root.children) item.position.y = item.userData.baseY+value*item.userData.lift;
    shadows();
    if (selected) highlight();
    view($('view').value,follow);
    draw();
  }
  function stop() {
    if (playing) syncURL();
    playing = false;
    cancelAnimationFrame(frameRequest);
    $('playback').innerHTML = icon('play');
    label($('playback'), t('play'));
  }
  function play() {
    if (playing) {stop();return}
    if (!root) return;
    clear();
    playing=true;
    $('playback').innerHTML=icon('pause');
    label($('playback'), t('pause'));
    const started = performance.now(), step = Math.acos(1-2*current)/Math.PI;
    function tick(now) {
      const u = Math.min(2,step + (now-started)/4350);
      applyLift((1-Math.cos(u*Math.PI))/2);
      if (u===2) {stop();return}
      frameRequest=requestAnimationFrame(tick);
    }
    frameRequest=requestAnimationFrame(tick);
  }

  function clear() {
    if (selected?.focused) view($('view').value);
    selected=null;
    for(const b of $('members').children) b.setAttribute('aria-pressed','false');
    pickLayer.clear();
    $('selection').hidden=true;
    draw();
  }
  function highlight() {
    pickLayer.clear();
    const {item,index} = selected;
    item.updateWorldMatrix(true,true);
    item.traverse(mesh => {
      if (!mesh.isMesh) return;
      const marker = new T.Mesh(mesh.geometry,accent);
      marker.matrixAutoUpdate=false;
      marker.matrix.copy(mesh.matrixWorld);
      if (mesh.isInstancedMesh) {
        mesh.getMatrixAt(index,matrix);
        marker.matrix.multiply(matrix);
      }
      pickLayer.add(marker);
    });
    draw();
  }
  function memberName(meta) {
    const id=meta.parameters?.member||meta.id;
    return id==='block'?t('seat'):t(id.split('-')[0])+' '+id.split('-')[1];
  }
  function select(item,index=0) {
    stop();
    if (selected?.focused) view($('view').value);
    if (!item.visible) showAll();
    selected={item,index,focused:false};
    highlight();
    describe();
    closeInspector();
    syncURL();
  }
  function dimensions(meta) {
    const p=meta.parameters;
    if (!p) return '';
    const metre=v=>Number(v.toFixed(3))+' m';
    if (p.scale) return t('scale')+' × '+p.scale;
    if (p.length) return t('length')+' '+metre(p.length);
    if (p.doukou) return metre(p.doukou)+' · '+p.steps+' '+t('step');
    if (p.sides) return p.sides+' '+t('sides')+' · R '+metre(p.radius);
    if (p.profile) return 'R '+metre(p.profile.radius)+' · +'+metre(p.profile.overhang);
    if (p.radius && p.height) return t('diameter')+' '+metre(p.radius*2)+' · '+t('height')+' '+metre(p.height);
    if (p.radius) return 'R '+metre(p.radius);
    return '';
  }
  function describe() {
    if (!selected) return;
    const {item,index,focused} = selected, meta=item.userData;
    const tier = meta.layer?.split('-')[0];
    $('sel-kind').textContent = (corpus[tier]? t(tier)+' / ':'')+t(meta.group);
    $('sel-title').textContent = isBracket ? memberName(meta) : key==='hall' ?
      (zh?meta.kind:labels[meta.kind]||t(meta.group)) : (zh?kinds[meta.kind]||meta.kind:meta.kind);
    $('dimensions').textContent=dimensions(meta);
    $('dimensions').hidden=!$('dimensions').textContent;
    const info=$('sel-meta');
    info.textContent=key==='hall'?t('hallNote'):t('localNote');
    if (meta.supports?.length) {
      info.textContent=t('support')+' · ';
      for (const id of meta.supports) {
        const parent=root.children.find(o=>o.userData.id===id);
        if (!parent) continue;
        const link=document.createElement('button');
        link.textContent=isBracket?memberName(parent.userData):id;
        const joint=meta.joints?.find(j=>j.parent===id);
        if (joint) label(link,joint.plug+' → '+id+'.'+joint.socket);
        link.onclick=()=>select(parent);
        info.append(link);
      }
    }
    $('sel-id').textContent = meta.ids?.[index] || meta.source || meta.id;
    $('detail').hidden=!(key==='hall' && meta.group==='brackets' || key==='bracket' && meta.source);
    $('detail').textContent=t(key==='bracket'?'locate':'inspect');
    const ref=$('reference');
    ref.hidden=key!=='hall'||meta.group==='brackets';
    const lang=zh?'zh':'en', atlas='https://kelaocai.github.io/tiantan/';
    const photo=meta.group==='doors';
    ref.textContent=t(photo?'evidence':'compare');
    ref.href=atlas+(photo?'?lang='+lang+'#E125+C03':'daylight/?lang='+lang+
      (['tiles','boards','rafters','purlins','mortar'].includes(meta.group)?'&mode=M#rafter':'#marble'));
    const topic = (key==='hall' || key==='bracket') &&
      research.find(q=>q.groups.includes(isBracket?'brackets':meta.group) || q.kinds.includes(meta.kind));
    const question = $('research-link');
    if (question) question.hidden = !topic;
    if (question && topic) {
      const base = sourceTree ? '../atlas/research/index.html' : '../research/index.html';
      question.href=base+'?lang='+lang+'&part='+encodeURIComponent($('sel-id').textContent)+'#'+topic.id;
      const i=zh?0:1;
      question.textContent=topic.id+' · '+topic.label[i]+' · '+topic.status[i]+' ↗';
    }
    for(const b of $('members').children) b.setAttribute('aria-pressed',String(b.dataset.id===meta.id));
    $('focus').textContent = t(focused?'back':'focus');
    $('selection').hidden = false;
  }
  function focus() {
    if (!selected) return;
    if (selected.focused) {selected.focused=false;view($('view').value);describe();return}
    const b = new T.Box3().setFromObject(pickLayer);
    const extent = b.getSize(new T.Vector3()).length();
    const dir = camera.position.clone().sub(controls.target).normalize();
    b.getCenter(controls.target);
    camera.position.copy(controls.target).addScaledVector(dir,2.45*extent/Math.min(camera.aspect,1));
    selected.focused = true;
    controls.update();
    describe();
  }

  let down;
  // A second finger means pinch or pan. Lifting it must not select a tile.
  $('canvas').addEventListener('pointerdown',e => {
    down=e.isPrimary?[e.clientX,e.clientY,e.pointerId]:null;
  });
  $('canvas').addEventListener('pointercancel',()=>{down=null});
  $('canvas').addEventListener('pointerup',e => {
    if (!root || !down || e.pointerId!==down[2] || e.button!==0 ||
        Math.hypot(e.clientX-down[0],e.clientY-down[1])>4) return;
    const r = $('canvas').getBoundingClientRect();
    mouse.set((e.clientX-r.left)*2/r.width-1,1-(e.clientY-r.top)*2/r.height);
    ray.setFromCamera(mouse,camera);
    const hit = ray.intersectObjects(root.children.filter(o=>o.visible),true)[0];
    if (!hit) {clear();syncURL();return}
    let item = hit.object;
    while (item.parent!==root) item=item.parent;
    select(item,hit.instanceId??0);
  });

  function refresh() {
    const solo = hidden.size===groups.size-1 && groups.size>1;
    for (const [name,info] of groups) {
      const on = !hidden.has(name);
      info.items.forEach(o=>o.visible=on);
      info.row.classList.toggle('off',!on);
      info.row.classList.toggle('active',solo && on);
      info.button.setAttribute('aria-pressed',String(solo && on));
      info.eye.setAttribute('aria-pressed',String(on));
      info.eye.innerHTML=icon(on?'eye':'hidden');
      label(info.eye,t(on?'hide':'show')+' · '+t(name));
    }
    const stripped = roof.every(n=>hidden.has(n)||!groups.has(n));
    $('strip').textContent = t(stripped?'recover':'strip');
    $('strip').setAttribute('aria-pressed',String(stripped));
    if (selected && !selected.item.visible) {clear();syncURL()}
    shadows();
    draw();
  }
  const roof = ['tiles','mortar','boards','finial'];
  function showAll() {hidden.clear();refresh()}
  function makeRows() {
    $('rows').replaceChildren();
    for (const name of new Set([...Object.keys(layers),...groups.keys()])) {
      const info = groups.get(name);
      if (!info) continue;
      const row = document.createElement('div');
      row.className = 'row';
      row.dataset.group = name;
      row.style.setProperty('--swatch',name==='tiles' && key==='pavilion'?'#176250':(layers[name]?.[2]||'#847966'));
      const button = document.createElement('button');
      button.className='name';
      const count=document.createElement('small');
      count.textContent=info.count.toLocaleString('en-US');
      button.append(document.createElement('i'),document.createTextNode(t(name)),count);
      label(button,t('solo')+' · '+t(name));
      const eye = document.createElement('button');
      eye.className = 'eye';
      row.append(button,eye);
      Object.assign(info,{row,button,eye});
      eye.onclick = () => {
        if (hidden.has(name)) hidden.delete(name);
        else if (hidden.size===groups.size-1) hidden.clear();
        else hidden.add(name);
        refresh();
      };
      button.onclick = () => {
        if (!hidden.has(name) && hidden.size===groups.size-1) hidden.clear();
        else {
          for (const n of groups.keys()) hidden.add(n);
          hidden.delete(name);
        }
        refresh();
        closeInspector();
      };
      $('rows').append(row);
    }
    refresh();
  }

  function palette(active) {
    era=active;
    $('era').textContent=t(era?'blue':'era');
    $('era').setAttribute('aria-pressed',String(era));
    $('era-note').hidden=!era;
    for (const node of groups.get('tiles')?.items||[]) {
      const tier=node.userData.layer?.split('-')[0];
      if (tier!=='lower' && tier!=='middle') continue;
      node.traverse(o=>{
        if (!o.isMesh) return;
        o.material=active?studies[tier]:o.userData.original;
      });
    }
    draw();
  }
  const studies={
    lower:new T.MeshStandardMaterial({color:0x18664a,roughness:.37,side:T.DoubleSide}),
    middle:new T.MeshStandardMaterial({color:0xdf8a17,roughness:.37,side:T.DoubleSide})
  };

  function translate() {
    document.documentElement.lang = zh?'zh-CN':'en';
    for (const el of document.querySelectorAll('[data-text]')) el.textContent=t(el.dataset.text);
    $('language').textContent=zh?'EN':'中文';
    label($('language'),zh?'English':'简体中文');
    $('tip').textContent=t(mobile.matches?'touch':'tip');
    for (const [id,name] of Object.entries({save:'download',reset:'reset',closer:'closer',
      farther:'farther',full:'full',view:'view',canvas:'mesh',amount:'amount',clear:'clear',
      playback:playing?'pause':'play','hide-panel':'panel'})) label($(id),t(name));
    const old=$('view').value;
    label($('close-film'),t('closeFilm'));
    const views=['orbit','front','top'];
    if (groups.has('tiles')) views.push('joint','inside');
    else views.push('bottom');
    $('view').replaceChildren(...views.map(k=>new Option(t(k),k)));
    if (filmFrame) $('view').add(new Option(t('filmMode')+' '+filmFrame,'film'));
    $('view').value=filmFrame?'film':views.includes(old)?old:'orbit';
    if (!root) return;
    const count=[...groups.values()].reduce((n,g)=>n+g.count,0);
    $('catalog').textContent=(embedded?'GLB':'0'+(models.indexOf(key)+1)+' / 03')+'   ·   '+count.toLocaleString('en-US')+' '+t('count');
    $('title').textContent=embedded?root.name:t(key==='hall'?'fullTitle':key+'Title');
    $('summary').textContent=t(filmFrame?'frameInfo':embedded?'localNote':key+'Info');
    const revision=document.querySelector('meta[name="source-revision"]').content;
    const guide='TOOLKIT'+(zh?'':'.en')+'.md';
    const repo='https://github.com/kelaocai/tiantan';
    if (embedded) {
      $('docs').textContent=t('repository');
      $('docs').href=repo;
    } else {
      $('docs').href=revision==='main'?'../'+guide:repo+'/blob/'+revision+'/docs/'+guide;
    }
    $('stories').hidden=key!=='hall';
    const game=$('play-assembly');
    if (game) {
      game.hidden=embedded || key!=='hall' || sourceTree || location.protocol==='file:';
      if (!game.hidden) {
        game.href='../assemble/?lang='+(zh?'zh':'en');
        game.textContent=zh?'动手拼装祈年殿 ↗':'Build the hall ↗';
      }
    }
    $('inspect-bracket').textContent=t('inspect');
    $('members').hidden=!isBracket;
    $('members').replaceChildren();
    if (isBracket) {
      $('members').setAttribute('aria-label',t('anchor'));
      root.children.forEach((item,i)=>{
        const button=document.createElement('button');
        button.dataset.id=item.userData.id;
        button.textContent=(i+1)+' · '+memberName(item.userData);
        button.setAttribute('aria-pressed','false');
        button.onclick=()=>select(item);
        $('members').append(button);
      });
    }
    $('era').hidden=key!=='hall';
    $('study').hidden=!groups.has('tiles');
    makeRows();
    palette(era);
    describe();
  }

  // The camera and vertical offsets come from the same samples as the Cycles shot.
  // A tile batch spans many radial sectors. Preserve instancing at a paused frame
  // and restore the original transforms before the next free assembly or download.
  const instanceEdits=new Map();
  function leaveFilmFrame() {
    for (const [mesh,original] of instanceEdits) {
      mesh.instanceMatrix.array.set(original);
      mesh.instanceMatrix.needsUpdate=true;
      mesh.computeBoundingSphere();
    }
    instanceEdits.clear();
    filmFrame=0;
    camera.fov=26;
    camera.updateProjectionMatrix();
    $('view').querySelector('option[value="film"]')?.remove();
    $('view').value='orbit';
    if (root) {
      for (const item of root.children) item.position.y=item.userData.baseY+current*item.userData.lift;
      if (key==='hall') $('summary').textContent=t('hallInfo');
    }
  }
  function filmCamera() {
    const reel=root.userData.reel;
    const frame=reel.eyes[filmFrame-1];
    camera.position.fromArray(frame);
    controls.target.fromArray(frame,3);
    const aspect=Math.min(16/9,camera.aspect);
    camera.fov=T.MathUtils.radToDeg(2*Math.atan(reel.sensor/(2*frame[6]*aspect)));
    camera.updateProjectionMatrix();
    controls.update();
    fit=null;
    draw();
  }
  function enterFilmFrame(frame) {
    stop();clear();showAll();palette(false);closeInspector();
    if (filmFrame) leaveFilmFrame();
    filmFrame=frame;
    const reel=root.userData.reel, i=frame-1;
    for (const item of root.children) {
      const {layer,baseY,sectors}=item.userData;
      item.position.y=baseY+reel.layers[layer][i];
      const offsets=reel.tiles[layer]?.[i];
      if (!sectors || !offsets) continue;
      if (sectors.length===1) item.position.y+=offsets[sectors[0]];
      else item.traverse(mesh=>{
        if (!mesh.isInstancedMesh) return;
        const array=mesh.instanceMatrix.array;
        instanceEdits.set(mesh,array.slice());
        for(let j=0;j<mesh.count;j++) array[16*j+13]+=offsets[sectors[j]];
        mesh.instanceMatrix.needsUpdate=true;
        mesh.computeBoundingSphere();
      });
    }
    ruler(reel.layers.finial[i]/maxLift);
    $('view').add(new Option(t('filmMode')+' '+frame,'film'));
    $('view').value='film';
    $('summary').textContent=t('frameInfo');
    shadows();filmCamera();syncURL();
  }
  const film=$('film'), dialog=$('film-dialog');
  let filmURL;
  async function playableSource() {
    const src=film.dataset.src;
    if (location.protocol==='file:') return src;
    // A plain HTTP file server may ignore Range. Chromium then reports a
    // seekable range of zero, even after loading all 15 seconds. In that case
    // keep the one full response as a seekable blob. Otherwise stream normally.
    const response=await fetch(src,{headers:{Range:'bytes=0-0'}});
    if (response.status===200) return URL.createObjectURL(await response.blob());
    await response.body?.cancel();
    return src;
  }
  function movieIndex() {
    const reel=root.userData.reel;
    // A seek to 104/24 can be reported as 4.333333 s. Allow just one
    // microsecond of timestamp truncation, without rounding to the nearest frame.
    return Math.min(reel.eyes.length,1+Math.floor((film.currentTime+1e-6)*reel.fps));
  }
  function movieTime() {
    if (dialog.open && !film.error)
      $('film-status').textContent=t('filmMode')+' '+movieIndex()+' / '+root.userData.reel.eyes.length;
  }
  $('watch').onclick=async()=>{
    stop();closeInspector();
    dialog.showModal();
    if (!film.getAttribute('src')) {
      $('film-status').textContent=t('loadingFilm');
      filmURL ??= playableSource().catch(()=>film.dataset.src);
      const src=await filmURL;
      if (!dialog.open) return;
      film.src=src;
    }
    if (filmFrame) film.currentTime=(filmFrame-1)/root.userData.reel.fps;
    movieTime();
    film.play().catch(()=>{}); // Browser policy may require the native play button.
  };
  film.addEventListener('loadeddata',()=>{$('to-frame').disabled=false;movieTime()});
  film.addEventListener('timeupdate',movieTime);
  film.addEventListener('error',()=>{
    $('film-status').textContent=t('filmError');
    $('to-frame').disabled=true;
  });
  $('to-frame').onclick=()=>{film.pause();dialog.close();enterFilmFrame(movieIndex())};
  $('close-film').onclick=()=>dialog.close();
  dialog.addEventListener('close',()=>film.pause());

  function closeInspector() {
    document.querySelector('main').classList.remove('inspect');
    $('panel-toggle').setAttribute('aria-expanded','false');
  }
  function reset() {
    stop();clear();showAll();palette(false);$('view').value='orbit';applyLift(0,false);closeInspector();
  }
  function install(model, url) {
    if (filmFrame) leaveFilmFrame();
    if (root) scene.remove(root);
    root=model;
    scene.add(root);
    groups.clear();
    hidden.clear();
    maxLift=0;
    const batches=new Map();
    for (const item of root.children) {
      const data=item.userData;
      data.baseY ??= item.position.y;
      item.position.y=data.baseY;
      item.visible=true;
      maxLift=Math.max(maxLift,data.lift);
      item.traverse(o=>{
        if (!o.isMesh) return;
        o.userData.original ??= o.material;
        const material=o.userData.original;
        if (!batches.has(material)) batches.set(material,[]);
        batches.get(material).push(o);
        o.castShadow=o.receiveShadow=true;
        if (o.material.map) o.material.map.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
      });
      const group=data.group;
      if (!groups.has(group)) groups.set(group,{items:[],count:0});
      const info=groups.get(group);
      info.items.push(item);
      info.count+=data.ids?.length||1;
    }
    // Async texture decoding can change Three.js material IDs between loads.
    // Keep material batches adjacent and break depth ties in model order.
    let order=0;
    for (const batch of batches.values()) for (const mesh of batch) mesh.renderOrder=order++;
    isBracket=root.children.every(item=>item.userData.kind==='BracketPiece');
    const box=new T.Box3().setFromObject(root);
    center=box.getCenter(new T.Vector3());
    size=box.getSize(new T.Vector3());
    if (!Number.isFinite(size.length()) || !size.length()) throw new Error('Empty model bounds');
    const width=Math.max(size.x,size.z);
    shadow.scale.setScalar(width*1.32);
    shadow.position.set(center.x,box.min.y-.02,center.z);
    controls.maxDistance=width*30;
    controls.minDistance=.12;
    $('save').href=url;
    $('save').download=(embedded?'assembly':key)+'.glb';
    era=false;
    translate();reset();
    $('status').hidden=true;
    $('stage').dataset.model=key;
    $('inspector').scrollTop=0;
  }
  async function unpack(encoded) {
    const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const buffer=await new Response(stream).arrayBuffer();
    const gltf=await new GLTFLoader().parseAsync(buffer,'');
    gltf.scene.name=gltf.parser.json.scenes[0].name;
    gltf.scene.userData.reel=gltf.parser.json.scenes[0].extras?.reel;
    const url=URL.createObjectURL(new Blob([buffer],{type:'model/gltf-binary'}));
    return [gltf.scene,url];
  }
  const waiting=new Map();
  window.GujianModels=(id,content)=>waiting.get(id)?.(content);
  function fetchModel(id) {
    if (embedded) return unpack(JSON.parse(embedded.textContent));
    return new Promise((resolve,reject)=>{
      const script=document.createElement('script');
      waiting.set(id,content=>{waiting.delete(id);script.remove();resolve(content)});
      script.src='models/'+id+'.js';
      script.onerror=()=>reject(new Error('Could not read '+script.src));
      document.head.appendChild(script);
    }).then(unpack);
  }
  function selectById(uid) {
    if (!uid) return;
    for (const item of root.children) {
      const meta=item.userData;
      const index=meta.ids?meta.ids.indexOf(uid):(meta.id===uid || meta.source===uid?0:-1);
      if (index>=0) {select(item,index);return}
    }
  }
  function restoreLink() {
    const lift=Number(params.get('open'));
    if (Number.isFinite(lift)) applyLift(Math.min(100,Math.max(0,lift))/100,false);
    const mode=params.get('view');
    if ([...$('view').options].some(o=>o.value===mode)) view(mode);
    const frame=Number(params.get('frame'));
    if (key==='hall' && Number.isInteger(frame) && frame>=1 &&
        frame<=root.userData.reel?.eyes.length) enterFilmFrame(frame);
    selectById(params.get('part'));
    if (selected && params.get('focus')==='1') focus();
  }
  async function load(id, initial=false) {
    const seq=++generation;
    stop();clear();closeInspector();
    $('status').classList.remove('error');
    $('status').hidden=false;
    $('status').textContent=t('loading');
    for (const n of models) $(n).setAttribute('aria-pressed',String(n===id));
    try {
      if (!cache.has(id)) cache.set(id,fetchModel(id));
      const [model,url]=await cache.get(id);
      if (seq!==generation) return;
      key=id;
      install(model,url);
      if (initial) restoreLink();
      syncURL();
      return true;
    } catch (err) {
      cache.delete(id);
      if (seq===generation) fail(err);
    }
  }
  $('switcher').hidden=!!embedded;
  document.body.classList.toggle('local',!!embedded);
  for(const name of models) $(name).onclick=()=>load(name);
  $('inspect-bracket').onclick=()=>load('bracket');
  $('detail').onclick=async()=>{
    if (!selected) return;
    const fromBracket=key==='bracket', meta=selected.item.userData;
    const uid=fromBracket?meta.source:meta.ids[selected.index];
    if (!await load(fromBracket?'hall':'bracket')) return;
    applyLift(fromBracket ? .75 : .8,false);
    if (fromBracket) view('joint');
    // Only the seven original close-up IDs correspond to this exact set.
    // Other brackets open the example without suggesting an exact match.
    selectById(uid);
    if (fromBracket && selected) focus();
    syncURL();
  };
  $('language').onclick=()=>{zh=!zh;translate();syncURL()};
  $('panel-toggle').onclick=()=>{
    const on=document.querySelector('main').classList.toggle('inspect');
    $('panel-toggle').setAttribute('aria-expanded',String(on));
  };
  $('hide-panel').onclick=closeInspector;
  $('amount').oninput=e=>{stop();clear();applyLift(+e.target.value/100)};
  $('amount').onchange=syncURL;
  $('playback').onclick=play;
  $('reset').onclick=()=>{reset();syncURL()};
  $('view').onchange=e=>{stop();const mode=e.target.value;clear();view(mode);syncURL()};
  $('all').onclick=showAll;
  $('strip').onclick=()=>{
    const restore=roof.every(n=>hidden.has(n)||!groups.has(n));
    hidden.clear();
    if (!restore) for(const n of roof) if (groups.has(n)) hidden.add(n);
    refresh();closeInspector();
  };
  $('era').onclick=()=>{showAll();palette(!era);closeInspector()};
  $('clear').onclick=()=>{clear();syncURL()};
  $('focus').onclick=()=>{focus();syncURL()};
  function zoom(factor) {
    stop();
    camera.position.sub(controls.target).multiplyScalar(factor).add(controls.target);
    controls.update();draw();
  }
  $('closer').onclick=()=>zoom(.78);
  $('farther').onclick=()=>zoom(1/.78);
  $('full').hidden=!document.fullscreenEnabled;
  $('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
  document.addEventListener('keydown',e=>{
    if (e.key==='Escape' && !$('film-dialog').open) {closeInspector();$('clear').click()}
  });
  translate();
  try {
    start();
    load(embedded?'local':models.includes(params.get('model'))?params.get('model'):'hall',true);
  } catch (err) { fail(err) }
})();
