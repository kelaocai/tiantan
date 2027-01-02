/* Bilingual, network-free reader. All external navigation is explicit. */
"use strict";
(() => {
  const $ = s => document.querySelector(s);
  const $$ = s => [...document.querySelectorAll(s)];
  const {items, topics} = window.QINIAN_ATLAS;
  // Keep the atlas usable with an older site bundle or a missing optional index.
  const research = window.OPEN_RESEARCH || {questions: []};
  const byId = Object.fromEntries(items.map(r => [r.id, r]));
  const names = Object.fromEntries(topics.map(t => [t.id, t.label]));
  const host = "https://github.com/kelaocai/tiantan";
  const online = "https://kelaocai.github.io/tiantan/";
  function english() {
    const query = new URLSearchParams(location.search).get("lang");
    if (query === "en" || query === "zh") return query === "en";
    if (location.pathname.endsWith("/en.html")) return true;
    return (window.TIANTAN_LOCALE?.initial() ?? (/^zh/i.test(navigator.language) ? "zh" : "en")) === "en";
  }
  let en = english();
  let group = "", filter = "all", chosen = "", matches = [], opened = [];
  let clearShare, restoredFocus;
  const say = (z, e) => en ? e : z;
  const text = texts => texts[Number(en)];
  const escape = value => String(value).replace(/[&<>"']/g, t =>
    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[t]));
  const link = (url, caption) => '<a href="'+escape(url)+'" target="_blank" rel="noreferrer">'+escape(caption)+'</a>';
  const source = r => link(r.source, say("查出处 ↗","Source ↗"));
  const high = r => Math.max(...r.size) >= 3000;
  const px = xy => xy.join(" × ");
  const plural = (n, single, multiple) => n === 1 ? single : multiple;
  const local = location.protocol === "file:";
  function date(r) {
    if (r.date === "19C") return say("19 世纪","19th c.");
    return en ? r.date : r.date.replace("c. ", "约 ");
  }
  function terms(r) {
    return [r.id, ...r.title, ...r.note, ...names[r.group], date(r),
      r.image?.author, r.image?.work, r.image?.license, new URL(r.source).hostname].join(" ").toLowerCase();
  }
  function licence(im) {
    return link(im.licenseUrl, im.license === "PD" ? say("公有领域标注","Marked PD") : im.license);
  }
  function meta(r) {
    return '<div class="meta"><strong>'+r.id+'</strong><span>'+escape(text(names[r.group]))+
      '</span><time>'+escape(date(r))+'</time></div>';
  }
  function chooseText(id) {
    if (!chosen) return say("＋ 对照","+ Compare");
    return id === chosen ? say("已选 · 取消","Selected · Clear") : say("与 "+chosen+" 对照","With "+chosen);
  }
  function questions(r) {
    const lang = en ? "en" : "zh";
    return research.questions.filter(q => q.plates.includes(r.id)).map(q => {
      // When the original may require verification, take readers to the local transcription.
      const entry = research.locators?.[q.id]?.find(e => (e.columns || r.limited) && e.refs.includes(r.id));
      const query = entry ? '&amp;entry='+encodeURIComponent(entry.id) : '';
      return '<a class="question" href="research/index.html?lang='+lang+query+'#'+q.id+'">'+
        escape(q.id+' · '+text(q.short)+' · '+text(research.status[q.status]))+' →</a>';
    }).join("");
  }
  function card(r) {
    const title = escape(text(r.title)), id = r.id, im = r.image;
    const artist = im.author.split(" · ")[0];
    return '<article class="card" id="card-'+id+'"><button class="photo" data-id="'+id+'">'+
      '<img src="thumbs/'+id+'.webp" loading="lazy" alt="'+title+'"></button>'+
      '<div class="info">'+meta(r)+'<button class="topicTitle" data-id="'+id+'">'+title+'</button>'+
      '<p>'+escape(text(r.note))+'</p>'+questions(r)+'<div class="credit">'+link(r.source,artist)+' '+licence(im)+'</div>'+
      '<div class="row">'+source(r)+'<span class="viewsize">'+px(r.size)+'</span>'+
      '<button class="pick" data-pick="'+id+'" aria-pressed="'+(chosen===id)+'">'+chooseText(id)+
      '</button></div></div></article>';
  }
  function access(r) {
    return r.limited ? '<em class="limited">'+say(" · 原站可能限制访问"," · Access may vary")+'</em>' : "";
  }
  function reference(r) {
    return '<article class="ref"><span class="idx">'+r.id+'</span><section><button class="topicTitle" data-id="'+r.id+'">'+
      escape(text(r.title))+'</button><p>'+escape(text(r.note))+'</p>'+questions(r)+'<small>'+escape(text(names[r.group]))+
      ' · '+px(r.size)+' · '+escape(new URL(r.source).hostname.replace(/^www\./,""))+access(r)+source(r)+
      (r.document ? " "+link(r.document, "PDF ↗") : "")+'</small></section></article>';
  }
  function active(el, state) {
    el.classList.toggle("on",state);
    el.setAttribute("aria-pressed", String(state));
  }
  function refresh() {
    const words = $("#search").value.trim().toLowerCase().split(/\s+/);
    matches = items.filter(r => (!group || r.group===group) && (!$("#large").checked || high(r)) &&
      (filter==="all" || (filter==="image")===Boolean(r.image)) && words.every(w=>terms(r).includes(w)));
    const shown = matches.filter(r=>r.image);
    const refs = matches.filter(r=>!r.image);
    $$("[data-f]").forEach(el=>active(el,el.dataset.f===filter));
    $$("[data-group]").forEach(el=>active(el,el.dataset.group===group));
    $("#results").innerHTML = say("<b>"+matches.length+" 条</b>　可放大 "+shown.length+" 张 · 仅出处 "+refs.length+" 条",
      "<b>"+matches.length+" "+plural(matches.length,"record","records")+"</b>　"+shown.length+" illustrated · "+refs.length+" link only");
    $("#images").innerHTML = shown.map(card).join("");
    $("#refhead").innerHTML = say("<b>循出处读图</b>这些条目保留考据与原文链接。图像请在来源网站查看。",
      "<b>At the source</b>The following images can be viewed on their publishers’ websites.");
    $("#refhead").hidden = !refs.length;
    $("#references").innerHTML = refs.map(reference).join("");
    $("#empty").hidden = !!matches.length;
    $("#tray").hidden = !chosen;
    if (chosen) $("#tray span").textContent = say("已选 "+chosen+"。请再选一张图对照。",chosen+" selected. Choose another image.");
  }
  function language() {
    document.documentElement.lang=en?"en":"zh-CN";
    const meta = $("#atlasMeta");
    if (meta) {
      const data = JSON.parse(meta.textContent)[Number(en)];
      const url = online + (en ? "en.html" : "?lang=zh");
      document.title = data.title;
      $('link[rel="canonical"]').href = url;
      $('meta[property="og:url"]').content = url;
      $('meta[property="og:locale"]').content = en ? "en_US" : "zh_CN";
      $$('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]').forEach(m=>m.content=data.description);
      $$('meta[property="og:title"],meta[name="twitter:title"]').forEach(m=>m.content=data.title);
      $$('meta[property="og:image:alt"],meta[name="twitter:image:alt"]').forEach(m=>m.content=data.alt[1]);
      $$("#hero img").forEach((img,i)=>img.alt=data.alt[i]);
      const ld = $('script[type="application/ld+json"]');
      const schema = JSON.parse(ld.textContent);
      Object.assign(schema,{name:data.title,description:data.description,url,inLanguage:document.documentElement.lang});
      schema.about.name = say("北京天坛祈年殿","Hall of Prayer for Good Harvests");
      ld.textContent = JSON.stringify(schema);
    } else document.title=say("祈年殿图像考据 · 天坛营造记","Visual atlas · Hall of Prayer for Good Harvests");
    $$("[data-z]").forEach(n=>n.textContent=en?n.dataset.e:n.dataset.z);
    $("#motifs").href = "motifs/index.html?lang=" + (en ? "en" : "zh");
    $("#submitPhoto").href="https://rightos.cn/cobuild/?lang="+(en?"en":"zh");
    $("#photoCTA").href=$("#submitPhoto").href;
    $("#communityLink").href = "community/?lang=" + (en ? "en" : "zh");
    const entry = $("#research"), count = research.questions.length;
    if (entry && count) {
      entry.href = "research/index.html?lang=" + (en ? "en" : "zh");
      entry.textContent = say("开放考据 · 一起查证 "+count+" 个问题 →",
        "Open research · Investigate "+count+" questions →");
      entry.hidden = false;
    }
    $("#lang").textContent = en ? "简体中文" : "English";
    $("#search").placeholder=say("搜构件、作者或编号，如斗栱、F127","Search parts, authors or IDs");
    const illustrated = items.filter(r=>r.image).length;
    const pages = new Set(items.map(r=>r.source)).size;
    $("#stats").innerHTML=[[items.length,say("条考据","records")],[illustrated,say("张图版","images")],[pages,say("个出处页","source pages")]]
      .map(pair=>"<div><b>"+pair[0]+"</b>"+pair[1]+"</div>").join("");
    $("#groups").innerHTML=[{id:"",label:["所有部位","All subjects"]},...topics].map(t=>
      '<button data-group="'+t.id+'">'+escape(text(t.label))+'</button>').join("");
    $("#cap").innerHTML=["A02","E119"].map(id=>"<span>"+link(byId[id].source,id+" · "+byId[id].image.author.split(" · ")[0])+
      "<i> · </i>"+licence(byId[id].image)+"</span>").join("");
    $("#links").innerHTML=[
      link(host, say("项目主页","Project")),
      link(host+"/tree/main/docs/atlas",say("源码与共建","Contribute")),
      link(local?(en?"README.en.md":"README.md"):host+"/blob/main/docs/atlas/"+(en?"README.en.md":"README.md"),say("逐图署名","Credits")),
      link("catalog.json",say("数据与校验值","Data and hashes")),
      link(host+"/blob/main/LICENSE",say("项目许可","Project license")),
      link(host+"/blob/main/LICENSE-CONTENT"+(en?".en":"")+".md",say("原创文字使用说明","Use of notes"))
    ].join("");
    if (meta) $("#links").insertAdjacentHTML("beforeend",en ?
      '<a href="./?lang=zh" hreflang="zh-CN">简体中文</a>' : '<a href="en.html" hreflang="en">English</a>');
    $("#cancel").textContent=say("取消","Clear");
    $("#zip").hidden=local;
    $("#prev").ariaLabel=say("上一张","Previous");
    $("#next").ariaLabel=say("下一张","Next");
    $("#close").ariaLabel=say("关闭","Close");
    $("#swap").textContent=say("交换","Swap");
    $("#share").textContent=say("复制链接","Copy link");
    refresh();
  }
  function artwork(r) {
    const im = r.image;
    const change = im.origin!==r.id?say("裁自 "+im.origin+"，转为 WebP。","Cropped from "+im.origin+" and converted to WebP.") :
      say("转为 WebP，长边最多 2160 px。","WebP, up to 2,160 px.");
    return '<div class="by">'+link(r.source, im.author)+' '+licence(im)+'</div><span class="detail">'+
      link(r.source, im.work)+' · '+change+' '+link("images/"+r.id+".webp",say("浏览图","Preview")+" "+px(im.viewSize)+" ↗")+'</span>';
  }
  function stage(r) {
    return '<div class="stage"><div class="scene"><img draggable="false" src="images/'+r.id+'.webp" alt="'+
      escape(text(r.title))+'"></div><div class="ops"><button data-zoom="-" aria-label="'+say("缩小","Zoom out")+'">−</button>'+
      '<button data-zoom="0" aria-label="'+say("复位","Reset zoom")+'">1×</button>'+
      '<button data-zoom="+" aria-label="'+say("放大","Zoom in")+'">＋</button></div></div>';
  }
  function pane(r) {
    const im=r.image;
    const lookup=r.related.filter(k=>!opened.includes(k));
    return '<section class="pane">'+(im?stage(r):"")+'<div class="desc">'+meta(r)+'<h2>'+escape(text(r.title))+
      '</h2><p>'+escape(text(r.note))+'</p>'+questions(r)+'<small>'+say("所查文件 ","Consulted file ")+px(r.size)+' px</small>'+
      (im?artwork(r):'<p>'+say("此条收录考据，图片在原站查看。","See the publisher’s page for this image.")+access(r)+'</p>')+
      '<p>'+source(r)+(r.document?"　"+link(r.document,"PDF ↗"):"")+'</p>'+
      (lookup.length?'<div class="rel"><small>'+say("关联条目","Related")+'</small>'+lookup.map(k=>
        '<button data-id="'+k+'" title="'+escape(text(byId[k].title))+'">'+k+'</button>').join("")+'</div>':"")+
      (im && opened.length===1?'<p><button class="pick" data-pick="'+r.id+'">'+chooseText(r.id)+'</button></p>':"")+'</div></section>';
  }
  function magnifier(node) {
    const frame=node.querySelector(".scene"), img=frame.querySelector("img");
    const label=node.querySelector('[data-zoom="0"]');
    let scale=1, x=0, y=0, drag=null;
    const clamp=(v,limit)=>Math.max(-limit,Math.min(limit,v));
    function draw() {
      if (img.naturalWidth) {
        const w=frame.clientWidth, h=frame.clientHeight, fit=Math.min(w/img.naturalWidth,h/img.naturalHeight);
        x=clamp(x,Math.max(0,(img.naturalWidth*fit*scale-w)/2));
        y=clamp(y,Math.max(0,(img.naturalHeight*fit*scale-h)/2));
      }
      frame.classList.toggle("magnify",scale>1);
      img.style.transform="translate("+x+"px,"+y+"px) scale("+scale+")";
      label.textContent=Number(scale.toFixed(1))+"×";
    }
    function zoom(to, evt) {
      const next=Math.max(1,Math.min(8,to));
      const box=frame.getBoundingClientRect();
      const cx=evt?evt.clientX-box.left-box.width/2:0, cy=evt?evt.clientY-box.top-box.height/2:0;
      x=cx+(x-cx)*next/scale;
      y=cy+(y-cy)*next/scale;
      if(next===1){x=0;y=0;}
      scale=next;draw();
    }
    node.querySelectorAll("[data-zoom]").forEach(b=>b.onclick=()=>{
      const op=b.dataset.zoom;
      zoom(op==="+"?scale*1.6:op==="-"?scale/1.6:1);
    });
    frame.onpointerdown=e=>{
      if (!e.isPrimary||e.button!==0)return;
      drag={x:e.clientX,y:e.clientY,a:x,b:y,moved:false};
      frame.setPointerCapture(e.pointerId);
    };
    frame.onpointermove=e=>{
      if(!drag||!e.isPrimary)return;
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
      if(Math.hypot(dx,dy)>5)drag.moved=true;
      if(scale>1){x=drag.a+dx;y=drag.b+dy;draw();}
    };
    frame.onpointerup=e=>{
      if(e.isPrimary&&drag&&!drag.moved)zoom(scale>1?1:2.5,e);
      drag=null;
    };
    frame.onpointercancel=()=>{drag=null;};
    frame.addEventListener("wheel",evt=>{
      if(scale===1 && evt.deltaY>0)return;
      evt.preventDefault();zoom(scale*(evt.deltaY<0?1.18:1/1.18),evt);
    },{passive:false});
    img.onload=draw;
  }
  const viewer=$("#viewer");
  function address(ids) {
    const query=local || !$("#atlasMeta") ? "?lang="+(en?"en":"zh") : (en ? "en.html" : "./?lang=zh");
    return query+(ids.length?"#"+ids.join("+"):"");
  }
  function setUrl(ids, push) {
    try {history[push?"pushState":"replaceState"]({atlas:ids.length>0},"",address(ids));}
    catch { /* A local file may disallow history changes. */ }
  }
  function select(ids, write=true) {
    const valid=[...new Set(ids.filter(id=>Object.hasOwn(byId,id)))].slice(0,2);
    if(valid.length>1&&!valid.every(id=>byId[id].image))valid.length=1;
    if(!valid.length){dismiss(write);return;}
    if(write)setUrl(valid,!viewer.open);
    opened=valid;
    const pair=opened.length===2;
    $("#reading").textContent=pair?say("图像对读","Compare"):opened[0];
    $("#prev").hidden=$("#next").hidden=pair || !matches.some(e=>e.id===opened[0]) || matches.length<2;
    $("#swap").hidden=!pair;
    $("#panes").className=pair?"duo":byId[opened[0]].image?"":"singleRef";
    $("#panes").innerHTML=opened.map(id=>pane(byId[id])).join("");
    $$(".stage").forEach(magnifier);
    if(!viewer.open){restoredFocus=document.activeElement;viewer.showModal();}
    viewer.scrollTop=0;
    $("#close").focus({preventScroll:true});
  }
  function dismiss(write=true) {
    if(viewer.open)viewer.close();
    opened=[];
    $("#panes").replaceChildren();
    if(write)setUrl([],false);
    if(restoredFocus?.isConnected)restoredFocus.focus({preventScroll:true});
  }
  function move(delta) {
    if(!viewer.open||$("#next").hidden)return;
    const i=matches.findIndex(r=>r.id===opened[0]);
    select([matches[(i+matches.length+delta)%matches.length].id]);
  }
  function route() {
    const selected=english();
    if(selected!==en){en=selected;language();}
    select(location.hash.slice(1).split("+"),false);
  }
  function pick(id) {
    if(viewer.open)dismiss();
    if(chosen&&chosen!==id){
      const pair=[chosen,id];chosen="";refresh();select(pair);return;
    }
    chosen=chosen?"":id;refresh();
    if(chosen&&matches.filter(r=>r.image).length<2){
      reset();
      $("#tools").scrollIntoView();
    }
  }
  function reset() {
    $("#large").checked=false;$("#search").value="";group="";filter="all";refresh();
    $("#groups").scrollLeft=0;
  }
  document.addEventListener("click",e=>{
    const node=e.target.closest("button");
    if(!node)return;
    const d=node.dataset;
    if(d.id)select([d.id]);
    if(d.duo)select(d.duo.split("+"));
    if(d.pick)pick(d.pick);
    if(d.f){filter=d.f;refresh();}
    if("group" in d){group=d.group;refresh();}
  });
  $("#lang").onclick=()=>{en=!en;window.TIANTAN_LOCALE?.remember(en?"en":"zh");language();setUrl(opened,false);};
  $("#reset").onclick=reset;
  $("#cancel").onclick=()=>{chosen="";refresh();};
  $("#hero").onclick=()=>select(["A02","E119"]);
  $("#search").oninput=refresh;
  $("#large").onchange=refresh;
  $("#prev").onclick=()=>move(-1);
  $("#next").onclick=()=>move(1);
  $("#swap").onclick=()=>select(opened.slice().reverse());
  $("#close").onclick=()=>dismiss();
  viewer.oncancel=e=>{e.preventDefault();dismiss();};
  viewer.onclick=e=>{
    if(e.target!==viewer)return;
    const b=viewer.getBoundingClientRect();
    if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dismiss();
  };
  $("#share").onclick=async()=>{
    const u=new URL(address(opened),online).href;
    try{
      await navigator.clipboard.writeText(u);
      $("#share").textContent=say("已复制","Copied");
      clearTimeout(clearShare);
      clearShare=setTimeout(()=>{$("#share").textContent=say("复制链接","Copy link");},1700);
    }catch{prompt(say("分享这组图片","Share this view"),u);}
  };
  document.onkeydown=e=>{
    if(!viewer.open||e.metaKey||e.altKey||e.ctrlKey)return;
    if(e.key==="ArrowLeft")move(-1);
    if(e.key==="ArrowRight")move(1);
  };
  window.addEventListener("popstate",route);
  window.addEventListener("hashchange",route);
  language();
  if(location.hash)route();
})();
