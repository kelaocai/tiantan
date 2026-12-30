/* Blender XYZ is converted to Three.js X,Z,-Y. The two views share one pose. */
'use strict';
(() => {
  const {THREE: T, GLTFLoader} = Gujian3D;
  const $ = id => document.getElementById(id);
  const presets = {
    front: {eye:[0,-79,5.5], aim:[0,0,15.5], lens:32},
    side: {eye:[85,0,11], aim:[0,0,16], lens:48},
    rear: {eye:[53,48,10], aim:[0,0,16], lens:39},
    steps: {eye:[3.172,-38.834,4.921], aim:[0,0,18.08], lens:44}
  };
  const scene=new T.Scene();
  scene.background=new T.Color(0xdbe3df);
  const stage=$('stage'), preview=$('preview');
  const overview=new T.WebGLRenderer({canvas:stage,antialias:true});
  const view=new T.WebGLRenderer({canvas:preview,antialias:true});
  for (const renderer of [overview,view]) {
    renderer.outputColorSpace=T.SRGBColorSpace;
    renderer.toneMapping=T.ACESFilmicToneMapping;
    renderer.toneMappingExposure=1.05;
  }
  scene.add(new T.HemisphereLight(0xffffff,0xa4b2a9,2.4));
  const sun=new T.DirectionalLight(0xffeed5,3);
  sun.position.set(55,100,45);
  const fill=new T.DirectionalLight(0xc6e6f6,1.2);
  fill.position.set(-40,35,-20);
  scene.add(sun,fill);
  const navigate=new T.PerspectiveCamera(45,1,.05,1200);
  const camera=new T.PerspectiveCamera(45,1,.05,1200);
  const toWeb=([x,y,z])=>new T.Vector3(x,z,-y);
  let eye,aim,yaw,pitch,focusDistance;
  let pending=false,loaded=false,lastFrame=0;
  const keys=new Set();
  const allowed=new Set(['w','a','s','d','q','e','arrowup','arrowdown','arrowleft','arrowright','shift']);
  function render() {
    if (pending) return;
    pending=true;
    requestAnimationFrame(()=>{
      pending=false;
      overview.render(scene,navigate);
      view.render(scene,camera);
    });
  }
  function measurePose() {
    const dx=aim[0]-eye[0],dy=aim[1]-eye[1],dz=aim[2]-eye[2];
    focusDistance=Math.hypot(dx,dy,dz);
    yaw=Math.atan2(dx,dy);
    pitch=Math.atan2(dz,Math.hypot(dx,dy));
  }
  function aimFromAngles() {
    const horizontal=Math.cos(pitch)*focusDistance;
    aim=[eye[0]+Math.sin(yaw)*horizontal,eye[1]+Math.cos(yaw)*horizontal,
      eye[2]+Math.sin(pitch)*focusDistance];
  }
  function sync() {
    const position=toWeb(eye),target=toWeb(aim);
    for (const cam of [navigate,camera]) {
      cam.position.copy(position);
      cam.lookAt(target);
      cam.fov=T.MathUtils.radToDeg(2*Math.atan(36/(2*Number($('lens').value)*cam.aspect)));
      cam.updateProjectionMatrix();
    }
    $('lens-value').value=$('lens').value+' mm';
    $('height').value=eye[2].toFixed(1);
    $('aim-height').value=aim[2].toFixed(1);
    const active=document.querySelector('[data-preset].active');
    document.querySelector('.frame-label').textContent=active
      ? 'CAM '+active.textContent.slice(0,2)+' · LIVE PREVIEW' : 'LIVE PREVIEW';
    $('coordinates').textContent=`相机 X ${eye[0].toFixed(1)} · Y ${eye[1].toFixed(1)} · Z ${eye[2].toFixed(1)} m\n注视 X ${aim[0].toFixed(1)} · Y ${aim[1].toFixed(1)} · Z ${aim[2].toFixed(1)} m`;
    $('shoot').disabled=!loaded || focusDistance<.1;
    $('status').textContent=!loaded?'等待模型':focusDistance<.1?'相机与注视点不能重合':'预览就绪';
    render();
  }
  function resize() {
    const frame=$('frame'), box=frame.parentElement;
    const [w,h]=$('aspect').value.split(':').map(Number);
    const style=getComputedStyle(box);
    const scale=Math.min((box.clientWidth-2*parseFloat(style.paddingLeft))/w,
      (box.clientHeight-2*parseFloat(style.paddingTop))/h);
    if (scale<=0) return;
    frame.style.width=w*scale+'px';
    frame.style.height=h*scale+'px';
    const a=stage.getBoundingClientRect(),b=preview.getBoundingClientRect();
    if (!a.width || !b.width) return;
    for (const [renderer,box] of [[overview,a],[view,b]]) {
      renderer.setPixelRatio(Math.min(devicePixelRatio || 1,1.6));
      renderer.setSize(Math.round(box.width),Math.round(box.height),false);
    }
    navigate.aspect=a.width/a.height;
    camera.aspect=w/h;
    sync();
  }
  function preset(key) {
    const value=presets[key];
    eye=[...value.eye];aim=[...value.aim];
    $('lens').value=value.lens;
    measurePose();
    document.querySelectorAll('[data-preset]').forEach(b=>b.classList.toggle('active',b.dataset.preset===key));
    sync();
  }
  document.querySelectorAll('[data-preset]').forEach(b=>b.onclick=()=>preset(b.dataset.preset));
  $('reset-view').onclick=()=>preset('front');
  function customView() {
    document.querySelector('[data-preset].active')?.classList.remove('active');
    sync();
  }
  $('lens').oninput=customView;
  $('aspect').onchange=resize;
  for (const [id,target] of [['height','eye'],['aim-height','aim']]) {
    $(id).addEventListener('change',()=>{
      const value=Number($(id).value);
      if (Number.isFinite(value)) (target==='eye'?eye:aim)[2]=Math.min(100,Math.max(target==='eye' ? .2 : 0,value));
      measurePose();customView();
    });
  }
  stage.addEventListener('click',()=>stage.focus());
  stage.addEventListener('contextmenu',event=>event.preventDefault());
  stage.addEventListener('auxclick',event=>event.preventDefault());
  let drag=null;
  stage.addEventListener('pointerdown',event=>{
    if (event.pointerType!=='mouse' || event.button>2) return;
    event.preventDefault();
    stage.focus();
    drag={id:event.pointerId,x:event.clientX,y:event.clientY};
    stage.setPointerCapture(event.pointerId);
  });
  stage.addEventListener('pointermove',event=>{
    if (!drag || drag.id!==event.pointerId || !event.buttons) return;
    const dx=event.clientX-drag.x,dy=event.clientY-drag.y;
    drag.x=event.clientX;drag.y=event.clientY;
    if (!dx && !dy) return;
    if (event.buttons&1) {
      yaw+=dx*.004;
      pitch=Math.max(-1.4,Math.min(1.4,pitch-dy*.004));
    } else if (event.buttons&4) {
      const scale=focusDistance*.004;
      eye[0]-=scale*(dx*Math.cos(yaw)+dy*Math.sin(yaw)*Math.sin(pitch));
      eye[1]+=scale*(dx*Math.sin(yaw)-dy*Math.cos(yaw)*Math.sin(pitch));
      eye[2]+=scale*dy*Math.cos(pitch);
    } else if (event.buttons&2) {
      const scale=-dy*focusDistance*.008;
      eye[0]+=scale*Math.sin(yaw)*Math.cos(pitch);
      eye[1]+=scale*Math.cos(yaw)*Math.cos(pitch);
      eye[2]+=scale*Math.sin(pitch);
    }
    eye[0]=Math.max(-150,Math.min(150,eye[0]));
    eye[1]=Math.max(-150,Math.min(150,eye[1]));
    eye[2]=Math.max(.2,Math.min(100,eye[2]));
    aimFromAngles();
    customView();
  });
  function endDrag(event) {
    if (drag?.id===event.pointerId && !event.buttons) drag=null;
  }
  stage.addEventListener('pointerup',endDrag);
  stage.addEventListener('pointercancel',event=>{
    if (drag?.id===event.pointerId) drag=null;
  });
  window.addEventListener('keydown',event=>{
    if (event.ctrlKey || event.altKey || event.metaKey ||
        /^(INPUT|SELECT|TEXTAREA|BUTTON)$/.test(document.activeElement?.tagName)) return;
    const key=event.key.toLowerCase();
    if (allowed.has(key)) {event.preventDefault();keys.add(key)}
  });
  window.addEventListener('keyup',event=>keys.delete(event.key.toLowerCase()));
  window.addEventListener('blur',()=>keys.clear());
  function tick(now) {
    const dt=Math.min((now-lastFrame)/1000,.05);
    lastFrame=now;
    if (dt>0 && keys.size) {
      const direction=(keys.has('arrowright')?1:0)-(keys.has('arrowleft')?1:0);
      const elevation=(keys.has('arrowup')?1:0)-(keys.has('arrowdown')?1:0);
      const forward=(keys.has('w')?1:0)-(keys.has('s')?1:0);
      const strafe=(keys.has('d')?1:0)-(keys.has('a')?1:0);
      const vertical=(keys.has('e')?1:0)-(keys.has('q')?1:0);
      if (direction || elevation || forward || strafe || vertical) {
        yaw+=direction*dt*1.2;
        pitch=Math.max(-1.4,Math.min(1.4,pitch+elevation*dt*1.2));
        const speed=(keys.has('shift')?34:12)*dt/Math.max(1,Math.hypot(forward,strafe));
        eye[0]+=speed*(forward*Math.sin(yaw)+strafe*Math.cos(yaw));
        eye[1]+=speed*(forward*Math.cos(yaw)-strafe*Math.sin(yaw));
        eye[2]=Math.max(.2,Math.min(100,eye[2]+vertical*speed));
        eye[0]=Math.max(-150,Math.min(150,eye[0]));
        eye[1]=Math.max(-150,Math.min(150,eye[1]));
        aimFromAngles();
        customView();
      }
    }
    requestAnimationFrame(tick);
  }
  function shot() {
    const [w,h]=$('aspect').value.split(':').map(Number);
    const side=Number($('side').value);
    const size=w>=h?[side,Math.round(side*h/w)]:[Math.round(side*w/h),side];
    return {version:1,eye:eye.map(v=>+v.toFixed(4)),aim:aim.map(v=>+v.toFixed(4)),
      lens_mm:Number($('lens').value),size,samples:side===960?16:side===1920?48:96};
  }
  $('shoot').onclick=()=>{
    const config=shot();
    const source=`#!/usr/bin/env python3\n"""祈年殿导演台单帧：从项目根目录运行 python3 本文件。"""\nimport json\nimport os\nfrom pathlib import Path\nimport subprocess\nimport sys\nimport tempfile\n\nSHOT = ${JSON.stringify(config)}\nROOT = Path.cwd()\nTOOL = ROOT / "tools/daylight/director_render.py"\nif not TOOL.is_file():\n    sys.exit("请先进入 tiantan 仓库根目录再运行本脚本")\nstage = ROOT / "renders/director-hall"\nif not (stage / "stage.json").exists():\n    subprocess.run([sys.executable, str(ROOT / "tools/daylight/build.py"), str(stage), "--part", "hall"], check=True)\nelif len(json.loads((stage / "stage.json").read_text())["done"]) < 24:\n    subprocess.run([sys.executable, str(ROOT / "tools/daylight/build.py"), str(stage), "--part", "hall", "--resume"], check=True)\nwith tempfile.TemporaryDirectory() as folder:\n    config_file = Path(folder) / "shot.json"\n    config_file.write_text(json.dumps(SHOT), encoding="utf-8")\n    subprocess.run([os.environ.get("BLENDER", "blender"), "-b", "--factory-startup", "--offline-mode", "--disable-autoexec", "--python-exit-code", "1", "-P", str(TOOL), "--", str(stage), str(config_file)], check=True)\n`;
    const url=URL.createObjectURL(new Blob([source],{type:'text/x-python;charset=utf-8'}));
    const link=document.createElement('a');link.href=url;link.download='tiantan-shot.py';link.click();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
    $('status').textContent='脚本已导出';
  };
  const callbacks=new Map();
  window.GujianModels=(id,encoded)=>callbacks.get(id)?.(encoded);
  async function load() {
    try {
      const encoded=await new Promise((resolve,reject)=>{
        callbacks.set('hall',resolve);
        const script=document.createElement('script');
        script.src='../explore/models/hall.js';
        script.onerror=()=>reject(new Error('模型文件不可用'));
        document.head.appendChild(script);
      });
      const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
      const buffer=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
      const gltf=await new GLTFLoader().parseAsync(buffer,'');
      scene.add(gltf.scene);
      $('loading').hidden=true;
      loaded=true;
      resize();
    } catch(error) {
      console.error(error);
      $('loading').textContent='模型加载失败：'+error.message;
      $('status').textContent='加载失败';
    }
  }
  new ResizeObserver(resize).observe(stage);
  new ResizeObserver(resize).observe($('frame').parentElement);
  preset('front');resize();load();requestAnimationFrame(tick);
})();
