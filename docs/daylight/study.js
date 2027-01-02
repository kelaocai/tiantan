(() => {
  "use strict";
  const el = id => document.getElementById(id);
  const data = window.TT_STUDY;
  const home = new URL(".", document.currentScript.src);
  const params = new URLSearchParams(location.search);
  let en = (window.TIANTAN_LOCALE?.initial() ?? (new URLSearchParams(location.search).get("lang") === "zh" || (!new URLSearchParams(location.search).get("lang") && /^zh/i.test(navigator.language)) ? "zh" : "en")) === "en";
  const t = (zh, english) => en ? english : zh;
  const local = strings => strings[Number(en)];
  const modes = {A:["原版","Original"],M:["材质","Surface"],L:["光影","Light"],B:["综合","Both"]};
  const heading = {A:["原版","Original"],M:["只调材质","Surface only"],L:["只调光影","Light only"],B:["材质与光影","Surface + light"]};
  const guides = {
    A:["左右拖动白线，左边是原版。","Drag the divider. The original is on the left."],
    M:["拖动白线，固定材质看光影变化。","Drag to compare lighting with the same surfaces."],
    L:["拖动白线，固定光影看材质变化。","Drag to compare surfaces under the same light."]
  };
  const link = (base, id) => base + "?lang=" + t("zh","en") + (id ? "#" + id : "");
  const repo = "https://github.com/kelaocai/tiantan";
  const atlas = "https://kelaocai.github.io/tiantan/";
  const plate = el("plate");
  const divider = el("divider");
  const css = document.documentElement.style;
  const strip = el("strip");
  const entries = data.plates;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const modesUI = [...el("choices").querySelectorAll("button")];
  const basesUI = [...el("reference").querySelectorAll("button")];
  const initialBase = (params.get("base") || "A").toUpperCase();
  let baseMode = basesUI.some(b => b.dataset.base === initialBase) ? initialBase : "A";
  const leftMode = () => mode === "B" ? baseMode : "A";
  const count = entries.length;
  const pad = n => String(n).padStart(2,"0");
  const indexOf = () => Math.max(0, entries.findIndex(e => e.id === location.hash.slice(1)));
  const initialMode = (params.get("mode") || "B").toUpperCase();
  let mode = Object.hasOwn(modes, initialMode) ? initialMode : "B";
  let index = indexOf(), compare = true, split = 50, seq = 0;
  let zoom = 1, dx = 0, dy = 0, expanded = false, drag = null;
  const visiblePair = () => compare && mode !== "A";
  const file = (p, k) => new URL("images/" + p.id + "-" + k + ".webp", home).href;

  function place() {
    const {width:w, height:h} = plate.getBoundingClientRect();
    dx = clamp(dx, -(zoom-1)*w/2, (zoom-1)*w/2);
    dy = clamp(dy, -(zoom-1)*h/2, (zoom-1)*h/2);
    plate.style.setProperty("--dx", dx+"px");
    plate.style.setProperty("--dy", dy+"px");
    plate.style.setProperty("--zoom", zoom);
    plate.classList.toggle("zoomed", zoom !== 1);
    const active = visiblePair();
    const fraction = active ? split : 0;
    plate.style.setProperty("--split",fraction+"%");
    plate.classList.toggle("single",!active);
    el("reference").hidden = !active || mode !== "B";
    divider.hidden = !active;
    divider.setAttribute("aria-valuenow", Math.round(split));
    el("left").style.visibility = !active || fraction*w/100 < el("left").scrollWidth+37 ? "hidden" : "visible";
    el("right").style.visibility = active && (100-fraction)*w/100 < el("right").scrollWidth+37 ? "hidden" : "visible";
    el("reset").textContent = zoom+"×";
    el("minus").disabled = zoom <= 1;
    el("plus").disabled = zoom >= 5;
    el("split").disabled = mode === "A";
    el("split").setAttribute("aria-pressed", String(active));
    el("split").textContent = active ? t("查看单图","Single") : t("左右对照","Compare");
    el("guide").textContent = zoom > 1
      ? t("拖动画面查看细节，双击回到全图。","Drag to pan. Double-click to fit the image.")
      : active
      ? local(guides[leftMode()])
      : t("双击图片放大，或用下方按钮缩放。","Double-click to zoom or use the buttons under the image.");
  }

  function scale(value, x, y) {
    const box = plate.getBoundingClientRect();
    const target = clamp(value,1,5);
    const cx = x == null ? 0 : x - box.left - box.width/2;
    const cy = y == null ? 0 : y - box.top - box.height/2;
    dx = cx - (cx-dx) * target/zoom;
    dy = cy - (cy-dy) * target/zoom;
    zoom = target;
    place();
  }

  function annotate(p) {
    el("count").textContent = pad(index+1)+" / "+pad(count);
    el("title").textContent = local(p.title);
    document.title = local(p.title)+" · "+t("祈年殿材质与光影","Temple of Heaven in daylight");
    el("lead").textContent = local(p.lead);
    const side = local(heading[mode]);
    el("note").textContent = mode==="A"
      ? t("基准画面保留原有贴图和照明。四张图共用同一台相机、曝光、太阳方向和采样数。",
          "The original maps and lights are intact. All four renders use the same camera, exposure, sun direction and sample count.")
      : local(p.notes[mode]);
    const left = local(heading[leftMode()]);
    el("left").textContent = left;
    divider.setAttribute("aria-label", t("左图所占百分比，","Percentage showing the left image, ")+left);
    for(const b of basesUI) {
      b.textContent = local(modes[b.dataset.base]);
      b.setAttribute("aria-pressed",String(leftMode()===b.dataset.base));
      b.title = local(heading[b.dataset.base]);
    }
    el("right").textContent = side;
    plate.setAttribute("aria-label", local(p.title)+" · "+side);
    for(const b of modesUI) {
      b.textContent = local(modes[b.dataset.mode]);
      b.setAttribute("aria-pressed",String(mode===b.dataset.mode));
      b.title = local(heading[b.dataset.mode]);
    }
    const open = el("open");
    if (data.private) {
      open.href = new URL(p.originals+p.id+"-"+mode+".png",home).href;
      open.textContent = t("打开 16 位原图","Open 16-bit PNG")+" ↗";
    } else if (p.large && (mode==="B" || mode===p.feature)) {
      const key = mode==="B" ? p.id : p.id+"-"+mode;
      open.href = new URL("full/"+key+".webp",home).href;
      open.textContent = t("查看高清大图","Open full size")+" · "+p.width+" × "+p.height+" ↗";
    } else {
      open.href = file(p,mode);
      open.textContent = t("单独打开","Open image")+" · "+side+" ↗";
    }
    el("limits").textContent = local(p.limit);
    el("sources").replaceChildren(...p.refs.map(([id,zh,label]) => {
      const a = document.createElement("a");
      a.href = link(atlas,id);
      a.textContent = id + " " + t(zh,label) + " ↗";
      a.target = "_blank"; a.rel = "noopener";
      return a;
    }));
    const rows = [
      [t("机位","Camera"),p.id],
      [t("原始尺寸","Native size"),p.width+" × "+p.height],
      [t("焦距","Focal length"),p.lens+" mm"],
      [t("曝光","Exposure"),(p.ev>0?"+":"")+p.ev+" EV"],
      [t("采样上限","Sample limit"),p.samples+" spp"],
      [t("引擎","Engine"),"Cycles · AgX"]
    ];
    el("values").replaceChildren(...rows.flatMap(([label, val]) => {
      const dt=document.createElement("dt"), dd=document.createElement("dd");
      dt.textContent=label; dd.textContent=val;
      return [dt, dd];
    }));
    [...strip.children].forEach((b,i)=> {
      b.setAttribute("aria-current", String(i===index));
      b.querySelector("span").textContent = local(entries[i].short);
      b.title = local(entries[i].title);
    });
  }

  async function show() {
    const id = ++seq;
    const p = entries[index];
    annotate(p);
    css.setProperty("--aspect",p.width/p.height);
    const base=el("original"), after=el("revised");
    const current=file(p,mode);
    const old=file(p,leftMode());
    place();
    if (base.src===old && after.src===current && base.naturalWidth && after.naturalWidth && !el("status").textContent) {
      base.alt=local(p.title)+" · "+local(heading[leftMode()]);
      after.alt=local(p.title)+" · "+local(heading[mode]);
      return;
    }
    el("pair").style.visibility="hidden";
    el("status").textContent=t("正在加载图像…","Loading images…");
    try {
      const left=new Image(), right=new Image();
      left.src=old; right.src=current;
      await Promise.all([left.decode(), right.decode()]);
      if (seq!==id) return;
      if (left.naturalWidth!==right.naturalWidth || left.naturalHeight!==right.naturalHeight)
        throw Error("Image mismatch");
      base.src=left.src; after.src=right.src;
      base.alt=local(p.title)+" · "+local(heading[leftMode()]);
      after.alt=local(p.title)+" · "+local(heading[mode]);
      await Promise.all([base.decode(),after.decode()]);
      if (seq!==id) return;
      el("status").textContent="";
      el("pair").style.visibility="visible";
      place();
    } catch (e) {
      if (seq===id) el("status").textContent=t("图片无法加载，请检查图册文件或重试。","Could not load matching images. Check the files or try again.");
    }
  }

  function locate() {
    const url = new URL(location.href);
    url.searchParams.set("lang", t("zh","en"));
    if (mode==="B") url.searchParams.delete("mode");
    else url.searchParams.set("mode", mode);
    if (leftMode()==="A") url.searchParams.delete("base");
    else url.searchParams.set("base",leftMode());
    url.hash = entries[index].id;
    try { history.replaceState(null,"",url.href); } catch {}
    url.searchParams.set("lang",t("en","zh"));
    el("language").href = url.href;
  }
  function centreStrip() {
    const b=strip.children[index];
    if (strip.scrollWidth>strip.clientWidth)
      strip.scrollLeft += b.getBoundingClientRect().left-strip.getBoundingClientRect().left+(b.clientWidth-strip.clientWidth)/2;
  }
  function select(n) {
    index = (n+count)%count;
    zoom=1; dx=dy=0; split=50;
    centreStrip();
    locate();
    show();
  }
  function texts() {
    document.documentElement.lang = t("zh-Hans","en");
    const copy={
      series:["天坛营造记","Temple of Heaven"],folio:["祈年殿 · 材质与光影","A study of light and materials"],
      leftLabel:["左图","Left image"],atlas:["考据图册","Atlas"], manual:["复现实验","Reproduce"],
      language:["English","中文"],evidence:["实物依据与推绘范围","Sources and interpretation"],
      settings:["渲染参数","Render settings"], expand:expanded?["退出","Close"]:["放大看","Expand"],
      copyright:data.project
        ? ["三维复原习作 · 吴坷麟 · 原创图文商用须事先授权","3D reconstruction · Wu Kelin · Commercial use requires prior permission"]
        : ["祈年殿 · 材质与光影实验","Hall of Prayer · A study of light and materials"]
    };
    for (const [k,v] of Object.entries(copy)) el(k).textContent=local(v);
    if (data.private) el("copyright").textContent=t("内部对照 · 含题字的正面图仅供研究，公开图另见 GitHub。","Private review · The inscribed view is for internal study. See GitHub for the public plates.");
    el("manual").href=repo+"/blob/main/docs/daylight/README"+t("",".en")+".md";
    el("atlas").href=link(atlas);
    el("language").lang=t("en","zh-Hans");
    for (const [k,v] of Object.entries({
      prev:["上一组","Previous shot"],next:["下一组","Next shot"],minus:["缩小","Zoom out"],
      plus:["放大","Zoom in"],reset:["恢复原始比例","Reset zoom"],
      choices:["渲染状态","Render pass"],strip:["切换机位","Select a shot"]
    })) el(k).setAttribute("aria-label",local(v));
    el("enlarge").setAttribute("aria-pressed",String(expanded));
    locate();
    show();
  }

  function switchMode(k) {
    if (mode==="A" || split===0 || split===100) split=50;
    mode=k;
    locate();
    show();
  }
  function expand() {
    expanded=!expanded;
    document.body.classList.toggle("expanded",expanded);
    for(const n of document.querySelectorAll("header, aside, #strip, .record, #contributors, #copyright-notice, footer")) n.inert=expanded;
    el("expand").textContent=expanded?t("退出","Close"):t("放大看","Expand");
    el("enlarge").setAttribute("aria-pressed",String(expanded));
    place();
    el("enlarge").focus({preventScroll:true});
  }
  function moveLine(clientX) {
    const r=plate.getBoundingClientRect();
    split=clamp(100*(clientX-r.left)/r.width,0,100);
    place();
  }

  el("prev").onclick=() => select(index-1);
  el("next").onclick=() => select(index+1);
  el("language").onclick=e=>{
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    en=!en;
    window.TIANTAN_LOCALE?.remember(en?"en":"zh");
    texts();
  };
  el("enlarge").onclick=expand;
  el("plus").onclick=()=>scale(zoom+1);
  el("minus").onclick=()=>scale(zoom-1);
  el("reset").onclick=()=>scale(1);
  el("split").onclick=()=>{
    compare=!compare;
    if (split===0||split===100) split=50;
    place();
  };
  modesUI.forEach(b=>b.onclick=()=>switchMode(b.dataset.mode));
  basesUI.forEach(b=>b.onclick=()=>{
    baseMode=b.dataset.base;
    switchMode("B");
  });
  entries.forEach((p,i)=>{
    const b=document.createElement("button");
    const im=new Image();
    im.src=new URL("thumbs/"+p.id+".webp",home).href;
    im.alt="";
    b.append(im,document.createElement("span"));
    b.onclick=()=>select(i);
    strip.append(b);
  });
  css.setProperty("--number",count);
  plate.addEventListener("pointerdown",e=>{
    if (e.button!==0 || !e.isPrimary || drag || el("status").textContent) return;
    const line = visiblePair() && (divider.contains(e.target) || zoom===1);
    if (!line && zoom===1) return;
    drag={line,id:e.pointerId,x:e.clientX,y:e.clientY,dx,dy};
    plate.setPointerCapture(e.pointerId);
    if (line) moveLine(e.clientX);
    else plate.classList.add("panning");
  });
  plate.addEventListener("pointermove",e=>{
    if (!drag || drag.id!==e.pointerId) return;
    if (drag.line) moveLine(e.clientX);
    else {
      dx=drag.dx+e.clientX-drag.x; dy=drag.dy+e.clientY-drag.y;
      place();
    }
  });
  function stop(e) {
    if (!drag || drag.id!==e.pointerId) return;
    drag=null;
    plate.classList.remove("panning");
  }
  for(const event of ["pointerup","pointercancel","lostpointercapture"])
    plate.addEventListener(event,stop);
  plate.addEventListener("dblclick",e=>{
    if (!divider.contains(e.target)) scale(zoom===1?3:1,e.clientX,e.clientY);
  });
  divider.addEventListener("keydown",e=>{
    const keys={ArrowLeft:-2,ArrowRight:2,ArrowDown:-2,ArrowUp:2,PageDown:-10,PageUp:10,Home:-100,End:100};
    if (!(e.key in keys)) return;
    e.stopPropagation(); e.preventDefault();
    split=clamp(split+keys[e.key],0,100);
    place();
  });
  document.addEventListener("keydown",e=>{
    if (e.altKey||e.ctrlKey||e.metaKey||e.defaultPrevented) return;
    const key=e.key.toUpperCase();
    if (e.key==="Escape" && expanded) expand();
    else if (e.key==="ArrowLeft") select(index-1);
    else if (e.key==="ArrowRight") select(index+1);
    else if (e.key==="+" || e.key==="=") scale(zoom+1);
    else if (e.key==="-") scale(zoom-1);
    else if (e.key==="0") scale(1);
    else if (Object.hasOwn(modes,key)) switchMode(key);
    else return;
    e.preventDefault();
  });
  window.addEventListener("hashchange",()=>select(indexOf()));
  new ResizeObserver(place).observe(plate);
  texts();
  centreStrip();
})();
