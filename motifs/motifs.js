/* Two languages, no remote dependency. Only the atlas allowlist can supply a photograph. */
"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const {items, groups, papers, drawings, studies} = window.TIANTAN_MOTIFS;
  const images = Object.fromEntries(window.QINIAN_ATLAS.items.map(p => [p.id, p]));
  const site = "https://kelaocai.github.io/tiantan/motifs/";
  const hash = () => location.hash.slice(1);
  const get = id => items.find(x => x.id === id);
  const local = location.protocol === "file:";
  const escape = text => String(text).replace(/[&<>"']/g, k =>
    ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"}[k]));
  const link = (url, label) => '<a href="' + escape(url) +
    '" target="_blank" rel="noreferrer">' + escape(label) + ' ↗</a>';
  const button = (action, key, label, on) => '<button data-' + action + '="' +
    escape(key) + '" aria-pressed="' + on + '">' + escape(label) + '</button>';
  let en, item, group = "", subset = items, photo, mode, right;
  const say = (zh, eng) => en ? eng : zh;
  const txt = p => p[Number(en)];
  const label = k => txt({
    A:["题材有据","Documented"], B:["形制据照","From photos"],
    C:["局部待考","Provisional"], X:["排除","Excluded"]
  }[k]);
  const role = k => txt({
    primary:["主图局部","Source detail"], alternate:["同部位另照","Alternate view"],
    context:["位置或对照","Context only"]
  }[k]);
  const badge = k => '<span class="tag g' + k + '">' + label(k) + '</span>';
  const locale = () => say("zh", "en");
  const photoPath = k => "../images/" + k + ".webp";
  const artPath = k => "drawings/" + k + ".svg";
  const studyPath = k => "studies/" + k + ".webp";
  const atlas = k => "../index.html?lang=" + locale() + (k ? "#" + k : "");
  const path = () => "?lang=" + locale() + "#" + item.id;
  const count = key => items.filter(r => r.status === key).length;

  function plate(k, box, locate = false, small = false) {
    const t = images[k], [W, H] = t.size;
    let [x, y, w, h] = box || [0, 0, W, H], mark = "";
    if (!t.image) throw new Error("Unlisted image " + k);
    if (locate && box) {
      const edges = [y/H, (W-x-w)/W, (H-y-h)/H, x/W].map(n => n*100 + "%");
      mark = '<i style="inset:' + edges.join(" ") + '"></i>';
      x = y = 0;
      w = W;
      h = H;
    }
    const src = small ? "../thumbs/" + k + ".webp" : photoPath(k);
    return '<span class="crop" style="--r:' + (w/h) + '"><img alt="' +
      escape(txt(t.title)) + '" ' + (small ? 'loading="lazy" ' : "") + 'src="' +
      src + '" style="width:' + 100*W/w + '%;left:' + (-100*x/w) + '%;top:' +
      (-100*y/h) + '%">' + mark + '</span>';
  }

  function credit(k, cropped) {
    const t = images[k], im = t.image;
    const changes = im.origin !== k ? say("裁自 ", "Crop of ") + im.origin :
      cropped ? say("局部显示", "Detail shown") : say("缩放", "Resized");
    return '<div class="row meta"><strong>' + escape(txt(t.title)) +
      '</strong>' + link(t.source, say("原出处", "Source")) +
      link(atlas(k), say("图版", "Plate")) + '</div><div class="license">' +
      escape(im.author) + ' · ' + link(im.licenseUrl, im.license) + ' · ' + changes + '</div>';
  }

  function paper(k) {
    const p = papers[k];
    return '<article class="paper"><small class="num">' + k + '　' + escape(txt(p.kind)) +
      '</small><h3>' + escape(txt(p.title)) + '</h3><small>' + escape(txt(p.book)) +
      '</small><p class="use">' + escape(txt(p.applies)) + '</p><p class="limit">' +
      escape(txt(p.limit)) + '</p><div class="row">' +
      link(p.url, say("查阅原文", "Open source")) + '</div></article>';
  }

  function drawArt(target, ids) {
    $(target).dataset.file = ids.length === 1 ? artPath(ids[0]) : "";
    $(target).innerHTML = '<span class="stack' + (ids.length > 1 ? " many" : "") + '">' +
      ids.map(k => '<img src="' + artPath(k) + '" alt="' +
        escape(txt(drawings[k].title)) + '">').join("") + '</span>';
  }

  function drawingLinks(ids) {
    let links = ids.map(k => link(artPath(k), txt(drawings[k].title))).join("　");
    const notice = item.id === "R.12" ? say("备查变体，本镜未采用", "Alternative reading, not used in this view") :
      say("项目推绘 · SVG", "Reconstruction · SVG");
    return '<div class="meta">' + links + '</div><div class="license">' + notice +
      ' · © kelaocai · ' + link("https://github.com/kelaocai/tiantan/blob/main/LICENSE", "Tiantan Project License 1.0") + '</div>';
  }

  function imageLinks() {
    $("thumbs").innerHTML = item.sources.map(k => {
      const t = images[k], short = txt(t.title).split(" · ")[0];
      if (!t.image) return '<a href="' + escape(t.document || t.source) +
        '" target="_blank" rel="noreferrer"><strong>' + k + ' · ' +
        say("仅出处", "Link only") + ' ↗</strong>' + escape(short) + '</a>';
      return '<button data-photo="' + k + '" aria-pressed="' +
        (k === photo && mode !== "drawing") + '"><img alt="" src="../thumbs/' + k +
        '.webp"><span><strong>' + k + '</strong>' + escape(short) + '</span></button>';
    }).join("");
    const notices = [];
    if (item.sources.includes("A01") && item.sources.includes("E125"))
      notices.push(say("A01 裁自 E125，两图同源。", "A01 is a crop of E125."));
    if (item.sources.includes("E169") && item.sources.includes("E170"))
      notices.push(say("E169 和 E170 是同一作者的相邻照片。", "E169 and E170 are neighbouring views by the same photographer."));
    if (item.role !== "primary") {
      const main = item.sources[0];
      notices.push(say("原判读图 ", "Original reference ") + main +
        say(" 请点出处查看。本页标注框指向 ", " is linked above. The locator marks ") + item.plate +
        say("。", "."));
    }
    $("callout").textContent = notices.join(" ");
  }

  function source() {
    const main = item.plate === photo;
    const controls = main ? button("mode", "detail", say("局部", "Detail"), mode === "detail") +
      button("mode", "whole", say("定位", "Locate"), mode === "whole") :
      button("photo", item.plate, say("返回局部", "Back to detail"), false);
    $("srcControls").innerHTML = controls + (item.drawings.length ?
      button("mode", "drawing", say("展开画稿", "Drawings"), mode === "drawing") : "");
    if (mode === "drawing") {
      $("srcName").textContent = say("纹样展开稿", "Working drawings");
      drawArt("source", item.drawings);
      $("srcLegend").innerHTML = drawingLinks(item.drawings);
    } else {
      $("srcName").textContent = photo + " · " + (main ? (mode === "whole" ?
        say("原图位置", "Location") : role(item.role)) : say("关联图", "Related"));
      $("source").innerHTML = plate(photo, main ? item.crop : null, mode === "whole");
      $("source").dataset.file = photoPath(photo);
      $("srcLegend").innerHTML = credit(photo, main && mode === "detail");
    }
    imageLinks();
  }

  function model() {
    const options = [
      ...item.studies.map(k => [k, txt(studies[k].title)]),
      ...item.drawings.map(k => [k, "SVG · " + txt(drawings[k].title)]),
      ...(item.compare ? [[item.compare, item.compare + " · " + txt(images[item.compare].title)]] : [])
    ];
    $("modelControls").innerHTML = options.length > 1 ?
      '<select id="alt" aria-label="' + say("切换图示", "Choose a study") + '">' +
      options.map(([k, v]) => '<option value="' + k + '" ' + (k === right ? "selected" : "") +
        '>' + escape(v) + '</option>').join("") + '</select>' : "";
    if (drawings[right]) {
      $("modelName").textContent = say("矢量画稿", "Vector drawing");
      drawArt("model", [right]);
      $("modelLegend").innerHTML = drawingLinks([right]);
    } else if (studies[right]) {
      const p = studies[right], study = p.stage === "study";
      $("modelName").textContent = study ? say("三维试渲", "3D study") : say("三维渲染", "3D render");
      $("model").dataset.file = studyPath(right);
      $("model").innerHTML = '<img alt="' + escape(txt(p.title)) + '" src="' + studyPath(right) + '">';
      $("modelLegend").innerHTML = '<div class="row meta"><strong>' + escape(txt(p.title)) +
        '</strong>' + link(studyPath(right), say("查看示例", "View image")) +
        '</div><div class="license">' + p.size.join(" × ") +
        ' · © kelaocai · ' + link("https://github.com/kelaocai/tiantan/blob/main/LICENSE", "Tiantan Project License 1.0") + '</div>';
    } else {
      $("modelName").textContent = right + " · " + say("实拍对照", "Photo comparison");
      $("model").dataset.file = photoPath(right);
      $("model").innerHTML = plate(right);
      $("modelLegend").innerHTML = credit(right, false);
    }
  }

  function phoenixEvidence(row) {
    const gallery = $("phoenixEvidence");
    gallery.hidden = row.id !== "S.09";
    if (gallery.hidden) return;
    const frames = [
      ["00:02",50,"光面件 · 片中注明图片源自社交平台","Plain substitute · image credited to social media"],
      ["00:20",500,"正面凹口内的小孔","Small opening inside the recess"],
      ["00:24",600,"圆眼珠和腹缘斜纹","Round pupil and diagonal strokes below"],
      ["00:40",1000,"冠峰斜槽与根部叠卷","Grooved crest and stacked scrolls"],
      ["01:40",2500,"眼尾、喙侧短纹和叠卷","Tapered eye, beak marks and scrolls"],
      ["01:42",2550,"斜看喙缘与内孔","Oblique view of the rim and inner hole"]
    ];
    const plate = (file, caption, width, height) =>
      '<a target="_blank" rel="noreferrer" href="phoenix-spout/' + file +
      '"><img loading="lazy" width="' + width + '" height="' + height +
      '" src="phoenix-spout/' + file + '" alt="' + escape(caption) + '">' + escape(caption) + ' ↗</a>';
    gallery.innerHTML = '<h3>' + say("排水凤首 · 原照与六帧对读","Phoenix spout · photograph and six frames") + '</h3><p>' +
      link(papers.BJ26.url, say("新京报 · 2026 年 7 月 19 日","The Beijing News · 19 July 2026")) + '　' +
      link("https://github.com/kelaocai/tiantan/blob/main/research/phoenix-spout.md",say("像素选区与抽帧方法","Crop coordinates and frame extraction")) +
      '</p><div class="spoutGrid">' + plate("5742885598432144235.jpeg",say("赖艺萌 摄 · 新京报实习生","Photo by Lai Yimeng, intern at The Beijing News") + " · 4032 × 2520",4032,2520) +
      '<div>' + frames.map(([time,n,z,e],i) => plate("phoenix-0"+(i+1)+".png",time+" · "+say("第 "+n+" 帧","Frame "+n)+" · "+say(z,e),540,960)).join("") +
      '</div></div><p class="small">' + say("视频取自新京报「知道视频」，帧号从 0 起。镜头未确认拍摄同一件。仅作在线考据，图片权利归原权利人，不随离线包分发。","Frames from The Beijing News (知道视频), numbered from zero. Shots may show different carvings. For online study only. Rights remain with the owners. Images are excluded from the offline archive.") + '</p>';
  }

  function show(row) {
    phoenixEvidence(row);
    item = row;
    photo = row.plate;
    mode = "detail";
    right = row.studies[0] || row.drawings[0] || row.compare;
    $("title").textContent = txt(item.title);
    $("no").textContent = row.id + " · " + txt(groups[row.id[0]]);
    $("label").innerHTML = badge(row.status);
    $("why").textContent = txt(row.observation);
    $("how").textContent = txt(row.decision);
    $("summary").textContent = say("本条依据与适用范围", "Evidence and limitations") +
      " (" + row.refs.length + ")";
    $("refs").innerHTML = row.refs.map(paper).join("");
    document.title = txt(row.title) + " · " + $("brand").textContent.trim() + " · " + document.querySelector("h1").textContent;
    source();
    model();
    document.querySelectorAll(".entry").forEach(b => b.setAttribute("aria-current", String(b.dataset.entry === row.id)));
  }

  function select(row) {
    show(row);
    if (hash() !== row.id) setLocation(row.id);
    $("study").scrollIntoView({block:"start"});
  }

  function step(n) {
    const pool = subset.includes(item) ? subset : items;
    select(pool[(pool.indexOf(item) + pool.length + n) % pool.length]);
  }

  function search() {
    const q = $("search").value.toLowerCase().trim(), status = $("grade").value;
    const pool = items.filter(r => (!status || r.status === status) && (!q ||
      [r.id, r.id.replace(".", ""), ...r.title, ...r.observation, ...r.decision,
       ...r.sources, ...r.refs, ...r.refs.flatMap(k => papers[k].title),
       ...r.studies, ...r.drawings, ...groups[r.id[0]]].join(" ").toLowerCase().includes(q)));
    subset = pool.filter(r => !group || r.id[0] === group);
    $("hits").textContent = say("显示 ", "Showing ") + subset.length + " / " + items.length;
    $("sections").innerHTML = [["", ["全部", "All"]], ...Object.entries(groups)].map(([k, name]) =>
      button("group", k, txt(name) + " " + pool.filter(r => !k || r.id[0] === k).length, group === k)).join("");
    $("list").innerHTML = subset.map(r =>
      '<button class="entry" data-entry="' + r.id + '" aria-current="' + (item.id === r.id) +
      '"><span class="mini">' + plate(r.plate, r.crop, false, true) + '</span>' +
      '<span class="desc"><span class="row space"><span class="num">' +
      r.id + ' · ' + r.plate + '</span>' + badge(r.status) + '</span><b>' +
      escape(txt(r.title)) + '</b></span></button>').join("");
    $("empty").hidden = subset.length !== 0;
  }

  function language() {
    document.documentElement.lang = say("zh-CN", "en");
    document.querySelectorAll("[data-z]").forEach(el => {
      el.textContent = say(el.dataset.z, el.dataset.e);
    });
    $("brand").href = $("atlas").href = atlas("");
    $("lang").textContent = say("English", "简体中文");
    $("read").href = local ? say("README.md", "README.en.md") :
      "https://github.com/kelaocai/tiantan/blob/main/docs/atlas/motifs/" + say("README.md", "README.en.md");
    $("zip").hidden = local;
    $("stats").innerHTML = [
      [items.length, say("条判读", "entries")], [Object.keys(drawings).length, say("份画稿", "drawings")],
      [Object.keys(studies).length, say("张建模示例", "3D studies")], [Object.keys(papers).length, say("项资料", "sources")]
    ].map(([n,name]) => "<b>" + n + "</b>" + name).join(" ");
    const explanations = {
      A:["文字与图像能互证条目所述的题材、位置或工艺。", "Text and images support the stated subject, location or technique."],
      B:["形制、次序和构图主要来自本殿照片。背面和雕深可能含推绘。", "The form follows photographs. Hidden faces and relief depths may be inferred."],
      C:["原件、位置或笔路仍有疑问。", "The object, location or linework is still uncertain."],
      X:["原图所属建筑、部位或题材不符，保留排除理由。", "Excluded references remain visible with the reasons for their exclusion."]
    };
    const filter = $("grade").value;
    $("grade").innerHTML = '<option value="">' + say("全部依据", "All evidence") + '</option>' +
      Object.keys(explanations).map(k => '<option value="' + k + '">' +
        label(k) + ' ' + count(k) + '</option>').join("");
    $("grade").value = filter;
    $("rules").innerHTML = Object.entries(explanations).map(([k, v]) =>
      '<div class="row">' + badge(k) + '<b>' + count(k) + '</b><p>' + txt(v) + '</p></div>').join("");
    $("search").placeholder = say("搜西番莲、明镜、图号或文献作者", "Search by pattern, plate, author or ID");
    $("grade").setAttribute("aria-label", say("依据类型", "Evidence type"));
    $("search").setAttribute("aria-label", say("搜索条目", "Find an entry"));
    $("source").setAttribute("aria-label", say("放大左图", "Enlarge first image"));
    $("model").setAttribute("aria-label", say("放大右图", "Enlarge second image"));
    $("source").dataset.action = $("model").dataset.action = say("放大", "Zoom");
    $("paperHead").textContent = say("全部文献与记录", "All sources") + " (" + Object.keys(papers).length + ")";
    $("allrefs").innerHTML = Object.keys(papers).map(paper).join("");
  }

  function readLocation() {
    en = (window.TIANTAN_LOCALE?.initial() ?? (new URLSearchParams(location.search).get("lang") === "zh" || (!new URLSearchParams(location.search).get("lang") && /^zh/i.test(navigator.language)) ? "zh" : "en")) === "en";
    language();
    show(get(hash()) || item || get("B.05"));
    search();
    if (hash() === "papers") {
      $("papers").open = true;
      $("papers").scrollIntoView({block:"start"});
    }
  }

  function setLocation(id, replace = false) {
    const url = "?lang=" + locale() + "#" + id;
    try {
      history[replace ? "replaceState" : "pushState"](null, "", url);
    } catch {
      if (local) {
        if (hash() !== id) location.hash = id;
      } else location.assign(url);
    }
  }

  function zoom(side) {
    const v = $(side), file = v.dataset.file;
    $("caption").textContent = item.id + " · " + txt(item.title);
    $("full").hidden = !file;
    if (file) $("full").href = file;
    $("expand").className = "";
    $("zoomIn").textContent = say("放大两倍", "2×");
    $("expand").innerHTML = '<article><div class="stage">' + v.innerHTML + '</div></article>';
    $("zoom").showModal();
  }

  $("zoomIn").onclick = () => {
    const view = $("expand"), wide = view.classList.toggle("wide");
    $("zoomIn").textContent = wide ? say("适合屏幕", "Fit") : say("放大两倍", "2×");
    view.scrollLeft = (view.scrollWidth - view.clientWidth) / 2;
    view.scrollTop = (view.scrollHeight - view.clientHeight) / 2;
  };
  $("close").onclick = () => $("zoom").close();
  $("zoom").onclose = () => { $("expand").textContent = ""; };
  $("source").onclick = () => zoom("source");
  $("model").onclick = () => zoom("model");
  $("back").onclick = () => step(-1);
  $("next").onclick = () => step(1);
  $("grade").onchange = $("search").oninput = search;
  $("reset").onclick = () => {
    $("search").value = "";
    $("grade").value = "";
    group = "";
    search();
  };
  $("lang").onclick = () => {
    en = !en;
    window.TIANTAN_LOCALE?.remember(en ? "en" : "zh");
    const prior = {photo, mode, right};
    language();
    show(item);
    ({photo, mode, right} = prior);
    source();
    model();
    search();
    setLocation(item.id, true);
  };
  $("share").onclick = async () => {
    const url = site + path();
    $("shareUrl").value = url;
    $("copied").textContent = say("已选中，可以复制", "Selected for copying");
    $("shareDialog").showModal();
    $("shareUrl").select();
    try {
      await navigator.clipboard.writeText(url);
      $("copied").textContent = say("链接已复制", "Link copied");
    } catch { /* The selected public URL also works in the offline guide. */ }
  };
  $("shareClose").onclick = () => $("shareDialog").close();
  $("modelControls").onchange = e => {
    right = e.target.value;
    model();
    $("alt")?.focus({preventScroll:true});
  };
  document.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    const d = b.dataset;
    if (d.entry) select(get(d.entry));
    if (d.group !== undefined) { group = d.group; search(); }
    if (d.photo) { photo = d.photo; mode = "detail"; source(); }
    if (d.mode) {
      mode = d.mode;
      if (mode === "drawing" && drawings[right]) {
        right = item.studies[0] || item.compare || right;
        model();
      }
      source();
    }
  });
  document.addEventListener("keydown", e => {
    if (document.querySelector("dialog[open]") || /INPUT|SELECT|TEXTAREA/.test(e.target.nodeName)) return;
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      e.preventDefault();
      step(e.key === "ArrowRight" ? 1 : -1);
    }
  });
  window.addEventListener("hashchange", readLocation);
  readLocation();
})();
