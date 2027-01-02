/* Read local files only. Drafts live in this tab until the reader saves a copy. */
'use strict';
(() => {
  const {questions, refs, motifs, shots, status} = window.OPEN_RESEARCH;
  const photos = new Map(window.QINIAN_ATLAS.items.map(r => [r.id, r]));
  const $ = id => document.getElementById(id);
  const params = new URLSearchParams(location.search);
  const repo = 'https://github.com/kelaocai/tiantan';
  const locale = () => en ? 'en' : 'zh';
  const say = (zh, english) => en ? english : zh;
  const text = pair => pair[Number(en)];
  const drafts = new Map();
  const fields = ['origin', 'scope', 'finding', 'credit'];
  const compact = matchMedia('(max-width: 880px)');
  const fromSource = /\/docs\/atlas\/research\/(?:index\.html)?$/.test(location.pathname);
  const file = location.protocol === 'file:';
  const explain = {
    verified:['已核对原文、实物记录或计算。仅指这条判断。','The source, observation or calculation has been checked for this claim.'],
    supported:['复原有文献或图像依据，细节仍有取舍。','A reconstruction based on documents or images, with some choices left open.'],
    conflict:['记载不同，或统计与测量口径尚未对齐。','Reports differ or may use different measurement boundaries.'],
    inferred:['从相关结构或影像推算，仍需实物印证。','Inferred from related structures or images, pending direct evidence.'],
    open:['现有材料还不能回答，欢迎提供线索。','Available evidence does not settle the question. New sources are welcome.']
  };
  let en = (window.TIANTAN_LOCALE?.initial() ?? (new URLSearchParams(location.search).get("lang") === "zh" || (!new URLSearchParams(location.search).get("lang") && /^zh/i.test(navigator.language)) ? "zh" : "en")) === 'en', current, mode, sharing;
  const comparison = window.comparisonPlate && window.OPEN_RESEARCH.comparisons && window.evidenceComparison;
  let selectedPair, measurement;
  const resolve = () => questions.find(q => q.id === location.hash.slice(1)) || questions[0];
  const atlasURL = id => '../index.html?lang=' + locale() + (id ? '#' + id : '');
  const motifURL = id => '../motifs/index.html?lang=' + locale() + (id ? '#' + id : '');
  const hashURL = id => '?lang=' + locale() + '#' + id;
  const node = (tag, value, cls) => {
    const el = document.createElement(tag);
    if (value != null) el.textContent = value;
    if (cls) el.className = cls;
    return el;
  };
  const regions = window.plateRegions?.({photos, node, say, text});
  let detail, invalidDetail = false;
  function link(href, label, cls) {
    const el = node('a', label, cls);
    el.href = href;
    el.rel = 'noreferrer';
    return el;
  }
  function badge(key) {
    return node('span', text(status[key]), 'badge ' + key);
  }
  function source(k) {
    const ref = refs[k], p = photos.get(k);
    return link(ref ? ref.url : p.source, k + ' · ' + text(ref ? ref.label : p.title) + ' ↗', 'cite');
  }
  const guide = window.sourceGuide?.({photos, refs, node, say, text, source, link, badge, atlasURL});
  const entries = q => guide?.entries(q) || [];
  let entry, invalidEntry = false;
  function language() {
    document.documentElement.lang = en ? 'en' : 'zh-CN';
    document.querySelector('nav').setAttribute('aria-label', say('图册导航','Atlas navigation'));
    document.querySelectorAll('[data-en]').forEach(n => { n.textContent = n.dataset[locale()]; });
    $('lang').textContent = en ? '简体中文' : 'English';
    $('home').href = $('atlas').href = atlasURL('');
    $('patterns').href = motifURL('');
    $('credits').href = file ? '../README'+(en ? '.en' : '')+'.md' :
      repo+'/blob/main/docs/atlas/README'+(en ? '.en' : '')+'.md';
    $('search').placeholder = say('搜课题、构件或图号', 'Search topics, parts or IDs');
    $('search').setAttribute('aria-label', $('search').placeholder);
    $('state').setAttribute('aria-label', say('按证据标记筛选','Filter by evidence label'));
    const prior = $('state').value;
    $('state').replaceChildren(new Option(say('全部证据标记', 'All evidence labels'), ''));
    const dl = $('legend').querySelector('dl');
    dl.replaceChildren();
    for (const [id, label] of Object.entries(status)) {
      $('state').add(new Option(text(label), id));
      const term = node('dt');
      term.append(badge(id));
      dl.append(term, node('dd',text(explain[id])));
    }
    $('state').value = prior;
    $('reset').textContent = say('清除筛选', 'Clear filters');
    $('close').setAttribute('aria-label', say('关闭', 'Close'));
  }
  function directory() {
    const needle = $('search').value.toLowerCase().trim().split(/\s+/);
    const state = $('state').value;
    const list = $('questions');
    list.replaceChildren();
    let n = 0;
    for (const q of questions) {
      const labels = new Set([q.status,...q.claims.map(c => c.status)]);
      if (state && !labels.has(state)) continue;
      const corpus = [q.id,q.title,q.short,q.summary,q.period,q.model,q.needs,q.plates,q.motifs,
        q.studio?.part,q.shots,...q.shots.map(id => String(shots[id]).padStart(2,'0')),
        ...entries(q).flatMap(r => [r.id,r.label,r.finding,r.where,r.ask]),
        ...q.claims.flatMap(c => [c.heading,c.text,...c.refs,...c.refs.map(k=>refs[k]?.label)]),
        ...q.plates.map(k=>photos.get(k).title),...labels.values(),...[...labels].map(k=>status[k])].join(' ').toLowerCase();
      if (!needle.every(term => corpus.includes(term))) continue;
      const item = link(hashURL(q.id), null, 'item');
      item.dataset.question = q.id;
      const head = node('span', null,'item-top');
      head.append(node('b', q.id),badge(q.status));
      item.append(head, node('span',text(q.short)));
      if (q === current) item.setAttribute('aria-current', 'page');
      if (state && state !== q.status) item.append(node('small',say('含判断 · ', 'Includes · ')+text(status[state])));
      list.append(item);
      n++;
    }
    if (!n) list.append(node('p',say('没有匹配课题。试试“台基”或“C33”。','No match. Try “terrace” or “C33”.')));
    $('reset').hidden = !state && !$('search').value;
    $('total').textContent = n+' / '+questions.length;
    $('menu').textContent = say('课题目录','Topics')+' · '+n;
  }
  function setMenu(open) {
    $('menu').setAttribute('aria-expanded',String(open));
    $('filters').hidden = compact.matches && !open;
  }
  function openQuestion(event) {
    const a = event.target.closest('a[data-question]');
    if (!a || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button) return;
    event.preventDefault();
    const id = a.dataset.question;
    if (file) {
      if (location.hash !== '#'+id) { location.hash=id; return; }
    } else if (id !== current.id) {
      history.pushState(null, '', a.href);
    }
    render(true);
  }
  // Preserve the part that launched the topic, but never copy unknown parameters.
  // Actual selection is resolved by the studio against its own model IDs.
  const first = resolve();
  const original = params.get('part');
  function partFor(q) {
    return q === first && q.studio && /^p-[a-f0-9]{14}-\d{2,5}$/.test(original) ? original : q.studio?.part;
  }
  function studio(q) {
    $('part').hidden = !q.studio || (file && !fromSource);
    if ($('part').hidden) { $('part').removeAttribute('href'); return; }
    const base = fromSource ? '../../explore/' : '../explore/';
    $('part').href = base+'index.html?lang='+locale()+'&model=hall&part='+partFor(q)+'&focus=1';
    $('part').textContent = say('定位三维构件 ↗','Locate in 3D ↗');
  }
  function credit(r) {
    const im = r.image;
    const cap = node('figcaption');
    const sourceLink = link(r.source,im.author+' ↗');
    sourceLink.title = im.work;
    cap.append(node('strong',text(r.title)),sourceLink,' · ',
      link(im.licenseUrl,im.license),' · ',say('转为 WebP','Converted to WebP'));
    if (im.origin !== r.id) cap.append(' · '+say('裁自 ','Crop of ')+im.origin);
    return cap;
  }
  function showPair(q) {
    const pair = node('div', null, 'photos');
    for (const k of q.plates.slice(0,2)) {
      const r = photos.get(k);
      const figure = node('figure');
      const a = link(atlasURL(k), null, 'plate');
      const img = node('img');
      img.src = '../images/'+k+'.webp';
      img.alt = text(r.title);
      a.append(img,node('b',k+' ↗'));
      figure.append(a,credit(r));
      const preset = regions?.example(k);
      if (preset) {
        const b = node('button',say('放大 · ','Inspect · ')+text(preset.label),'inspect');
        b.dataset.plate = k;
        b.onclick = () => {
          detail = preset;
          invalidDetail = false;
          illustration(q);
          $('detail-map').focus({preventScroll:true});
          $('illustration').scrollIntoView({block:'nearest'});
        };
        figure.append(b);
      }
      pair.append(figure);
    }
    $('visual').replaceChildren(pair);
  }
  function photoPair(q) {
    const caption = $('caption');
    caption.replaceChildren();
    if (detail) {
      const id = detail.id;
      regions.show($('visual'),detail,{
        credit, url:q.issue ? readerURL : null, contribute:()=>dialog(false),
        change:next=>{ detail = next; saveView(); },
        back:()=>{
          detail = null;
          saveView();
          illustration(q);
          $('visual').querySelector('[data-plate="'+id+'"]').focus();
        }
      });
      caption.append(say('坐标从图册 WebP 左上角起算，单位为像素。实物尺寸须另查测绘资料。',
        'Pixels from the top left of the atlas WebP. Physical dimensions require a survey.'),' ');
    } else showPair(q);
    if (q.id === 'QN-006') {
      caption.append(say('上图为现代参照。','Modern reference photography. '),
        link(photos.get('C33').source, say('到档案馆查看 JS04-069 ↗','See JS04-069 at the archive ↗')), ' · ');
    }
    caption.append(link(atlasURL(q.plates.slice(0,2).join('+')),
      say('在图册中并排放大 →','Compare and zoom in the atlas →')));
  }
  function selectView(q, name, selection, fromMode=false) {
    mode = name;
    entry = selection;
    detail = null;
    invalidDetail = invalidEntry = false;
    saveView();
    illustration(q);
    const bar = selection && !fromMode ? $('visual') : $('modes');
    bar.querySelector('[aria-pressed=true]').focus({preventScroll:true});
  }
  function passageLinks(q, passages) {
    const links = node('div',null,'passages');
    for (const r of passages) {
      const b = node('button',say('查原文 · ','Locate · ')+text(r.label)+' ↑');
      b.onclick = () => {
        selectView(q,'sources',r);
        $('illustration').scrollIntoView({block:'start'});
      };
      links.append(b);
    }
    return links;
  }
  function illustration(q) {
    const statusLine = $('entry-status');
    if (statusLine) statusLine.textContent = entry ? text(entry.finding) : '';
    const warning = $('detail-warning');
    if (warning) {
      warning.hidden = !invalidDetail;
      warning.textContent = invalidDetail ? say('局部链接与本题图版、版本或坐标不符，已回到课题原图。',
        'This detail could not be matched to the plate, version or coordinates. Showing the original view.') : '';
    }
    const notice = $('entry-warning');
    if (notice) {
      notice.hidden = !invalidEntry;
      notice.textContent = invalidEntry ? say('原文定位与课题不符或链接含多个选择，已显示默认视图。',
        'The passage does not match this topic or the link has multiple selections. Showing the default view.') : '';
    }
    $('figure-id').replaceChildren(q.id, node('span','  /  '+say('图解与对照','Visual study')));
    const comparable = comparison && window.OPEN_RESEARCH.comparisons[q.id];
    const labels = {diagram:say('模型示意','Diagram'), photos:say('实拍对照','Photographs'),
      sources:say('查原文','Sources'),
      compare:q.id==='QN-003'?say('檐线对读','Compare roofs'):say('标高对读','Compare levels')};
    $('modes').replaceChildren();
    const modes = [];
    if (q.dimensions) modes.push('diagram');
    if (comparable) modes.push('compare');
    if (q.plates.length >= 2) modes.push('photos');
    if (entries(q).length) modes.push('sources');
    if (modes.length > 1) {
      for (const name of modes) {
        const b = node('button',labels[name]);
        b.dataset.mode = name;
        b.setAttribute('aria-pressed',String(mode === name));
        b.onclick = () => selectView(q, name, name === 'sources' ? entry || entries(q)[0] : null, true);
        $('modes').append(b);
      }
    }
    measurement = '';
    if (entry) guide.show($('visual'),$('caption'),q,entry,{
      change:r=>selectView(q,'sources',r), contribute:()=>dialog(false), share:()=>dialog(true),
      supplement: q.id === 'QN-006' ? null :
        (file?'../':repo+'/blob/main/docs/atlas/')+'QING-REBUILD'+(en?'.en':'')+'.md'+
        (!file && entry.refs.includes('M06') ? '#hall-057' : '')
    });
    else if (mode === 'compare') comparison.show($('visual'),$('caption'),q,en,selectedPair,(key,summary)=>{
      selectedPair=key;
      measurement=summary;
      saveView(key);
    }, slug=>{
      const passage=guide?.read(q,slug);
      return passage && passageLinks(q,[passage]);
    });
    else if (mode === 'photos') photoPair(q);
    else window.drawSection($('visual'), $('caption'), q, en, questions);
  }
  function saveView(key) {
    if (file) return;
    const url=new URL(location.href);
    if (entry) {
      url.hash = current.id;
      url.searchParams.set('entry',entry.id);
    } else url.searchParams.delete('entry');
    if (key) url.searchParams.set('compare',key);
    else url.searchParams.delete('compare');
    if (detail) {
      url.hash = current.id;
      url.searchParams.set('region',regions.serialize(detail));
    } else url.searchParams.delete('region');
    if (url.href!==location.href) history.replaceState(null,'',url);
  }
  function notes(q) {
    $('claims').replaceChildren();
    for (const [i,c] of q.claims.entries()) {
      const box = node('section',null,'claim');
      box.append(badge(c.status),node('h4',text(c.heading)),node('p',text(c.text)),
        ...c.refs.map(source));
      const passages = entries(q).filter(r => r.claim === i);
      if (passages.length) box.append(passageLinks(q,passages));
      $('claims').append(box);
    }
    $('model').textContent = text(q.model);
    $('needs').replaceChildren(...q.needs.map(a=>node('li',text(a))));
    $('history').replaceChildren(...q.history.map(h => {
      const entry = node('div');
      entry.append(node('time',h.date),node('span',text(h.note)));
      if (h.credit) entry.append(node('b',h.credit));
      return entry;
    }));
    $('discussion').hidden = !q.issue;
    if (q.issue) {
      $('discussion').href = repo+'/issues/'+q.issue;
      $('discussion').textContent = say('前往讨论','Join discussion')+' #'+q.issue+' ↗';
    } else $('discussion').removeAttribute('href');
    const links = $('related');
    links.replaceChildren();
    function row(title, items) {
      if (!items.length) return;
      const div = node('div');
      div.append(node('strong',title),...items);
      links.append(div);
    }
    row(say('图册','Atlas'),q.plates.map(k=>link(atlasURL(k),k+' · '+text(photos.get(k).title))));
    row(say('纹样','Motifs'),q.motifs.map(k=>link(motifURL(k),k+' · '+text(motifs[k]))));
    row(say('原片','Shots'),q.shots.map(k=>link(repo+'/tree/main/shots/'+k,
      String(shots[k]).padStart(2,'0')+' · '+k+' ↗')));
    if (q.studio) row(say('构件','Part'),[node('code',partFor(q))]);
  }
  function render(focus=false) {
    const q = resolve();
    if (current !== q) {
      const query = new URLSearchParams(file && current ? '' : location.search);
      const key = query.get('compare'), area = query.getAll('region');
      const locators = query.getAll('entry');
      entry = locators.length === 1 && !area.length && !query.has('compare') && location.hash === '#'+q.id
        ? guide?.read(q,locators[0]) : null;
      invalidEntry = locators.length > 0 && !entry;
      detail = !locators.length && area.length === 1 && !query.has('compare') && location.hash === '#'+q.id
        ? regions?.read(q,area[0]) : null;
      invalidDetail = !invalidEntry && area.length > 0 && !detail;
      selectedPair = !locators.length && !area.length && comparison?.valid(q.id,key) ? key : null;
      mode = entry ? 'sources' : selectedPair ? 'compare' : detail || !q.dimensions ? 'photos' : 'diagram';
      // A deep link already has its selection. Write its URL only once the topic is active.
      if (!selectedPair && !detail && !entry) saveView();
    }
    if ($('draft').open) $('draft').close();
    current = q;
    setMenu(false);
    directory();
    document.title = q.id+' · '+text(q.title)+' · '+say('开放考据','Open research');
    $('identity').replaceChildren(node('b',q.id),node('span',text(q.period)),badge(q.status));
    $('heading').replaceChildren(...text(q.title).split(/(\d+(?:\.\d+)? (?:厘米|米|cm|m|年))/g)
      .map((s,i)=>i%2 ? node('span',s,'unit') : s));
    $('summary').textContent = text(q.summary);
    studio(q);
    illustration(q);
    notes(q);
    const next = questions[(questions.indexOf(q)+1) % questions.length];
    $('next').dataset.question = next.id;
    $('next').href = hashURL(next.id);
    $('next').textContent = say('下一题','Next')+'  /  '+next.id+'  ·  '+text(next.short)+'  →';
    if (focus) {
      $('heading').focus({preventScroll:true});
      window.scrollTo(0,0);
    }
  }

  function readerURL() {
    const query = entry ? '&entry='+entry.id : detail ? '&region='+regions.serialize(detail) :
      measurement ? '&compare='+selectedPair : '';
    return 'https://kelaocai.github.io/tiantan/research/?lang='+locale()+query+'#'+current.id;
  }
  function draftText() {
    const q = current;
    const parts = ['# '+q.id+' · '+text(q.title), text(q.period)+' · '+text(status[q.status])];
    const reader = readerURL();
    if (entry) {
      parts.push(guide.citation(q,entry));
      if (!sharing && q.issue) parts.push(reader);
    }
    if (detail) {
      parts.push(regions.citation(detail));
      if (q.id === 'QN-006') parts.push(say('此处标注的是现代参照图。档案照片 JS04-069 请查阅原著录。',
        'This selection is on a modern reference photograph. For JS04-069, see the archive record.')+' '+photos.get('C33').source);
      if (!sharing && q.issue) parts.push(reader);
    }
    if (measurement) {
      parts.push(say('模型复算，实物待核','Model calculation · survey evidence needed')+'\n\n'+measurement);
      if (!sharing && q.issue) parts.push(reader);
    }
    if (sharing) {
      if (!entry) parts.push(text(q.summary),...q.needs.map(a=>'- '+text(a)));
      // Only reviewed topics use the canonical online reader, even from the offline atlas.
      if (q.issue) parts.push(reader);
      else parts.push(repo);
    } else {
      const details = Object.fromEntries(fields.map(k=>[k,$(k).value.trim()]));
      parts.push(say('原片镜头','Film shots')+' · '+q.shots.map(k=>shots[k]+' '+k).join(', '));
      if (q.plates.length) parts.push(say('图号','Plates')+' · '+q.plates.join(', '));
      if (q.studio) parts.push(say('模型构件','Part')+' · '+partFor(q));
      parts.push(say('现有依据','References')+' · '+[...new Set(q.claims.flatMap(c=>c.refs))].join(', '));
      const headings = [say('出处与定位','Source and locator'),say('年代、部位与测量范围','Date, location and measurement scope'),
        say('新证据与局限','Evidence and limitations'),say('公开署名','Public credit')];
      for (const [i,key] of fields.entries()) {
        parts.push('## '+headings[i]+'\n'+(details[key] || (key==='credit' ? say('不署名','No attribution requested') : '…')));
      }
    }
    if (q.issue) parts.push(repo+'/issues/'+q.issue);
    return parts.join('\n\n');
  }
  function preview() {
    $('preview').value=draftText();
    $('feedback').textContent='';
  }
  function dialog(isShare) {
    sharing=isShare;
    $('fields').hidden=sharing;
    $('draft-title').textContent=current.id+' · '+(sharing ? say('分享课题','Share question') : say('提交考据草稿','Evidence draft'));
    $('notice').textContent=sharing ? say('复制下面的征集内容，邀请其他人一起查证。','Copy this request and invite others to investigate.') :
      (current.issue ? say('复制草稿，在 GitHub 议题中粘贴并自行发布。发帖账号公开。打开议题不会传送草稿。','Copy the draft, then paste it into the GitHub discussion to post. Your GitHub account will be visible. Opening the link sends no draft text.') :
        say('讨论尚未开放。内容只在本页预览，请在关闭标签页前复制或保存。','Discussion is pending review. This preview stays in this tab. Copy or save it before closing.'));
    const thread = $('open-thread');
    thread.hidden = sharing || !current.issue;
    thread.removeAttribute('href');
    thread.textContent = '';
    if (!thread.hidden) {
      thread.href = repo+'/issues/'+current.issue;
      thread.textContent = say('打开议题','Open issue')+' #'+current.issue+' ↗';
    }
    $('preview-label').textContent = say('内容预览','Preview');
    $('copy').textContent=sharing ? say('复制课题','Copy question') : say('复制草稿','Copy draft');
    for (const k of fields) $(k).value=drafts.get(current.id)?.[k] || '';
    preview();
    $('draft').showModal();
    $('draft').querySelector('.dialog-body').scrollTop=0;
    $(sharing?'copy':'origin').focus({preventScroll:true});
  }
  for (const k of fields) $(k).oninput = () => {
    if (!drafts.has(current.id)) drafts.set(current.id,{});
    drafts.get(current.id)[k]=$(k).value;
    preview();
  };
  $('copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText($('preview').value);
      $('feedback').textContent=say('已复制。','Copied.');
    } catch {
      $('preview').focus();
      $('preview').select();
      $('feedback').textContent=say('已选中，请手动复制。','Selected. Copy the text manually.');
    }
  };
  $('save').onclick = () => {
    const url = URL.createObjectURL(new Blob([draftText()+'\n'],{type:'text/markdown;charset=utf-8'}));
    const a=node('a');
    a.href=url;
    a.download=current.id+'-'+(sharing?'question':'evidence')+'-'+locale()+'.md';
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),5000);
  };
  $('close').onclick=()=>$('draft').close();
  $('prepare').onclick=$('contribute').onclick=()=>dialog(false);
  $('share').onclick=()=>dialog(true);
  $('lang').onclick=()=>{
    en=!en;
    window.TIANTAN_LOCALE?.remember(en?'en':'zh');
    if (!file) {
      const url=new URL(location.href);
      url.searchParams.set('lang',locale());
      history.replaceState(null,'',url);
    }
    language();
    render();
  };
  $('menu').onclick=()=>setMenu($('filters').hidden);
  compact.addEventListener('change',()=>setMenu(false));
  $('questions').onclick=$('next').onclick=openQuestion;
  $('state').onchange=$('search').oninput=directory;
  $('reset').onclick=()=>{ $('state').value=$('search').value=''; directory(); $('search').focus(); };
  window.addEventListener('hashchange',()=>render(true));
  window.addEventListener('popstate',()=>{
    if (!file) {
      en=(window.TIANTAN_LOCALE?.initial() ?? (new URLSearchParams(location.search).get("lang") === "zh" || (!new URLSearchParams(location.search).get("lang") && /^zh/i.test(navigator.language)) ? "zh" : "en"))==='en';
      language();
    }
    render(true);
  });
  language();
  render();
})();
