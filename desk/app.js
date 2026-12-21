'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const data = JSON.parse($('data').textContent);
  const {fps, frames} = data;
  let shots, chapters, refs;
  let lang = navigator.language.toLowerCase().startsWith('zh') ? 'zh' : 'en';
  try {
    const saved = localStorage.getItem('tiantan.language');
    if (['zh','en'].includes(saved)) lang = saved;
  } catch (_) { /* Storage may be blocked for local files. */ }
  const tr = (zh,en) => lang==='en' ? en : zh;
  const title = () => tr(data.title, data.en.title);
  const editTitle = () => tr('天坛选段','Temple of Heaven clips');
  const frameCount = n => n+tr(' 帧',n===1?' frame':' frames');
  const noteTitle = n => {
    const shot=shots.find(s=>s.id===n.source);
    return pad(shot.slot)+' '+shot.name;
  };
  const labels = [...document.querySelectorAll('[data-en]')].map(el =>
    [el.firstChild,el.firstChild.textContent,el.dataset.en]);
  const attributes = ['placeholder','aria-label','title','alt'].flatMap(key =>
    [...document.querySelectorAll('[data-en-'+key+']')].map(el =>
      [el,key,el.getAttribute(key),el.getAttribute('data-en-'+key)]));
  function localize(){
    document.documentElement.lang=tr('zh-CN','en');
    document.title=title()+tr(' · 分镜台',' · Storyboard');
    $('language').lang=tr('en','zh-CN');
    txt('language',tr('English','简体中文'));
    for(const [node,zh,en] of labels) node.textContent=tr(zh,en);
    for(const [el,key,zh,en] of attributes) el.setAttribute(key,tr(zh,en));
    if(!customTitle) $('editname').value=editTitle();
    const en=data.en;
    chapters=data.chapters.map(c=>({...c,name:tr(c.name,en.chapters[c.id]??c.name)}));
    refs=Object.fromEntries(Object.entries(data.refs).map(([k,v])=>
      [k,{...v,...tr({},en.refs[k])}]));
    shots=data.shots.map(s=>({...s,...tr({},en.shots[s.id])}));
  }
  const film = $('film'), time = $('time'), ribbon = $('ribbon');
  const queue = [], notes = [], cards = [], results = new Map();
  const txt = (id,value) => { $(id).textContent = value; };
  const pad = n => String(n).padStart(2,'0');
  const tc = n => [Math.floor(n/(60*fps)),Math.floor(n/fps)%60,n%fps].map(pad).join(':');
  const node = (tag, cls, text) => {
    const x = document.createElement(tag);
    if (cls) x.className = cls;
    if (text!==undefined) x.textContent = text;
    return x;
  };
  function glyph(id){
    const url = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(url,'svg');
    const use = document.createElementNS(url,'use');
    use.setAttribute('href','#i-'+id);
    svg.append(use);
    return svg;
  }
  function action(title, label, cls, fn){
    const b=node('button',cls,label);
    b.title = title;
    b.setAttribute('aria-label',title);
    b.onclick=fn;
    return b;
  }
  function sourceImg(s) {
    const i=node('img');
    i.alt=''; i.src=s.still; i.decoding='async'; i.loading='lazy';
    return i;
  }
  let trial=[], id=-1, frame=0, pane='sources', bound=false, movieUrl, loop=false, audition=null, tickId=0;
  let customTitle=false, started=false, timeout, pin, changes=false;
  const current=()=>shots[id];
  const local=()=>frame-current().anchor;
  function notice(message){
    const m=$('message');
    m.textContent=message; m.hidden=false;
    clearTimeout(timeout);
    timeout=setTimeout(()=>m.hidden=true,3400);
  }
  function selectPane(next){
    pane=next;
    for(const tag of document.querySelectorAll('#tabs button')){
      const active=tag.dataset.pane===pane;
      tag.classList.toggle('selected',active);
      tag.setAttribute('aria-pressed', String(active));
      $(tag.dataset.pane).hidden=!active;
    }
    if(pane==='catalog' && !$('search').value) revealMatch();
  }
  function revealMatch(){
    const el=results.get(id);
    if(!el) return;
    const rect=el.getBoundingClientRect(), win=$('matches').getBoundingClientRect();
    if(rect.top<win.top || rect.bottom>win.bottom) $('matches').scrollTop+=rect.top-win.top-win.height*.3;
  }
  function populate(){
    const q=$('search').value.trim().toLowerCase().split(/\s+/), ch=Number($('chapter').value);
    const box=$('matches');
    box.replaceChildren(); results.clear();
    let section=-2;
    shots.forEach((s,i)=>{
      if(ch>=0&&s.chapter!==ch) return;
      if(!q.every(part=>s.indexText.includes(part))) return;
      if(s.chapter!==section){
        section=s.chapter;
        box.append(node('div','bucket',s.chapterName));
      }
      const el=action(s.name,undefined,'match',()=>goShot(i));
      const label=node('span','',pad(s.slot)+'　'+s.name);
      label.append(node('small','',tc(s.anchor)+'　'+s.frames/fps+tr(' 秒',' s')));
      el.append(sourceImg(s),label);
      el.classList.toggle('chosen',i===id);
      results.set(i,el);
      box.append(el);
    });
    if(!results.size) box.append(node('p','empty',tr('没有找到匹配的分镜。试试「藻井」「斗口」或「三音石」。',"No matches. Try “caisson”, “doukou” or “echo”.")));
    txt('nShots',results.size);
  }
  function buildView(){
    const chapter=$('chapter').value;
    localize();
    $('chapter').options.length=1;
    $('keys').replaceChildren();
    $('marks').replaceChildren();
    cards.length=0;
    ribbon.replaceChildren();
    time.max=frames-1; txt('total','/ '+tc(frames));
    chapters.forEach((c,i)=>$('chapter').add(new Option(pad(i+1)+'　'+c.name,i)));
    $('chapter').value=chapter;
    let last=-1;
    shots.forEach((s,i)=>{
      s.chapterName=s.chapter<0?tr('独立镜头','Standalone'):
        tr('第 '+pad(s.chapter+1)+' 章　','Ch. '+pad(s.chapter+1)+' · ')+chapters[s.chapter].name;
      if(s.chapter!==last){
        const mark=node('i');
        mark.style.left=100*s.anchor/frames+'%';
        $('marks').append(mark);
        last=s.chapter;
      }
      const zh=data.shots[i], chapter=data.chapters[s.chapter], en=data.en;
      s.indexText=[s.id,pad(s.slot),s.chapterName,chapter?.name,en.chapters[chapter?.id],
        zh.name,zh.era,zh.narration,zh.note,zh.locate,...zh.text.citation,
        ...Object.values(en.shots[s.id]||{}),
        ...s.sources.flatMap(k=>[k,data.refs[k].short,data.refs[k].title,data.refs[k].section,
          ...Object.values(en.refs[k]||{})])
      ].join(' ').toLowerCase();
      const el=action(s.name+'　'+tc(s.anchor),undefined,'card',()=>goShot(i));
      el.append(sourceImg(s),node('div','',pad(s.slot)+'　'+s.name));
      cards.push(el); ribbon.append(el);
    });
    txt('edition',[chapters.length+tr(' 章',' chapters'),shots.length+tr(' 镜',' shots'),
      fps+tr(' 帧 / 秒',' fps'),data.cards?tr('三维校样','3D stills'):tr('4K 审片版','4K review')].join('　·　'));
    txt('help',data.cards?
        tr('分镜卡由公开模型生成，展示取景与构件。第 70 镜保留旧照的对位视角，第 71、72 镜展示未配字的额框。静帧模式可选时码，图片固定。播放需选取原时码的 10 分钟影片。',"These stills show the public model. Shot 70 matches the camera angle of an archival photo. Shots 71 and 72 show unlettered plaques. You can choose a frame number on a still. For playback, open a local 10-minute film with matching timecodes."):
        tr('与同目录成片一起打开，可按镜跳转、循环、逐帧检查和选段。浏览器通常播放首条声轨。需要无配乐版时，可在支持切换音轨的播放器中选择第二条。',"Keep the film beside this file to jump between shots, loop, step through frames or select clips. Most browsers play the first audio track. Use a player with track selection for the second track without music."));
    const shortcuts=[
      [tr('空格',"Space"),tr('播放或暂停',"Play or pause")],
      ['← →',tr('逐帧查看',"Step one frame")],
      ['↑ ↓',tr('换镜',"Change shot")],
      ['L',tr('循环本镜',"Loop shot")],
      ['I O',tr('圈选首尾帧',"Mark first and last frames")],
      ['N',tr('记一笔',"Add a note")],
      ['F',tr('切换全屏',"Toggle full screen")],
      ['M',tr('开关声音',"Mute or unmute")]
    ];
    for(const [key,info] of shortcuts){
      const a=node('div');a.append(node('kbd','',key),node('span','',info));$('keys').append(a);
    }
  }
  $('language').onclick=()=>{
    // Rebuild labels and search results without seeking the film or resetting the edit.
    const start=$('tin').value,end=$('tout').value;
    lang=tr('en','zh');
    try { localStorage.setItem('tiantan.language',lang); } catch (_) {}
    $('message').hidden=true;
    buildView();
    populate();
    id=-1;
    sync(frame);
    $('tin').value=start; $('tout').value=end;
    showTrim(); drawQueue(); renderNotes(); ui();
  };
  function init(){
    buildView();
    for(const el of document.querySelectorAll('#tabs button')) el.onclick=()=>selectPane(el.dataset.pane);
    $('search').oninput=populate;
    $('chapter').onchange=populate;
    populate(); sync(0); selectPane('sources'); drawQueue(); renderNotes();
    if(data.movie) mount(data.movie);
    else ui();
  }
  function fill(s){
    txt('part',s.chapterName); txt('age',chapters[s.chapter]?.name===s.era?'':s.era); txt('shotnum',pad(s.slot)); txt('heading',s.name); txt('key',s.id);
    txt('shotrange',tc(s.anchor)+' — '+tc(s.anchor+s.frames));
    txt('speech',s.narration||tr('本镜留白',"No narration"));
    txt('where',s.locate);
    let method=s.note;
    if(data.cards && s.slot===70) method+=tr('。此处为三维对位校样，档案原图见下方馆藏链接。'," This 3D still matches the original viewpoint. See the archive link below for the photograph.");
    if(data.cards && [71,72].includes(s.slot)) method+=tr('。公开分镜卡仅展示额框和位置，字样需另配。'," The public still shows the frame and position only. Supply lettering separately.");
    txt('method',method);
    txt('refnum',pad(s.sources.length)); $('refs').replaceChildren();
    for (const key of s.sources){
      const ref=refs[key];
      const link=node('a','ref');
      if(/^https?:\/\//.test(ref.url)){
        link.href=ref.url;link.target='_blank';link.rel='noopener noreferrer';
      }
      const line=node('div','rt');
      line.append(node('code','',key),node('span','',ref.title),glyph('open'));
      link.append(line,node('p','',ref.section));$('refs').append(link);
    }
    $('sources').scrollTop=0;
    txt('trimhead',pad(s.slot)+'　'+s.name);
    $('tin').max=s.frames-1; $('tout').max=s.frames;
    $('tin').value=0; $('tout').value=s.frames;
    showTrim();
  }
  function focusCard(){
    if(!cards[id]) return;
    const r=cards[id].getBoundingClientRect(), w=ribbon.getBoundingClientRect();
    if(r.right>w.right-2 || r.left<w.left+2)
      ribbon.scrollLeft+=r.left-w.left-(w.width-r.width)/2;
  }
  if(window.ResizeObserver) new ResizeObserver(focusCard).observe(ribbon);
  function sync(f){
    frame=Math.max(0,Math.min(frames-1,Math.floor(f)));
    let i=0;
    while(i+1<shots.length && shots[i+1].anchor<=frame) i++;
    if(i!==id){
      if(id>=0){
        cards[id].classList.remove('activecard');
        results.get(id)?.classList.remove('chosen');
      }
      id=i;
      const s=current(), card=cards[i];
      card.classList.add('activecard');results.get(id)?.classList.add('chosen');
      if(pane==='catalog') revealMatch();
      focusCard();
      $('still').src=s.still;
      $('still').alt=tr('第 '+s.slot+' 镜　','Shot '+s.slot+' · ')+s.name;
      txt('slate',tr('静帧校样　',"Still · ")+pad(s.slot)+' / '+shots.length);
      $('prev').disabled=i===0; $('next').disabled=i===shots.length-1;
      fill(s);
    }
    txt('now',tc(frame)); time.value=frame;
    time.setAttribute('aria-valuetext',tc(frame));
    $('marks').style.setProperty('--progress',100*frame/(frames-1)+'%');
    txt('localframe',local()+' / '+frameCount(current().frames));
  }
  function ui(){
    const p=$('play');
    p.replaceChildren(glyph(!bound?'movie':film.paused?'play':'pause'));
    p.title=bound?tr('播放或暂停（空格）',"Play or pause (Space)"):tr('选择一部原时码影片',"Open a film with matching timecodes");
    p.setAttribute('aria-label',p.title);
    volumeLabel();
    $('volume').disabled=!bound;
    $('loop').disabled=!bound;
    $('playtrim').disabled=!bound||!trim();
    $('audition').disabled=!bound||!queue.length;
    txt('audition',audition!==null?tr('停止',"Stop"):tr('试播',"Play list"));
    $('still').hidden=bound;
    $('slate').hidden=bound;
    $('posterPlay').hidden=!bound||started;
    film.hidden=!bound;
    $('loop').setAttribute('aria-pressed',String(loop));
  }
  function mount(url){
    film.pause(); started=false;bound=false;loop=false;audition=null;
    film.poster=data.cover||current().still;
    film.onloadedmetadata=()=>{
      if(!Number.isFinite(film.duration)||Math.abs(film.duration-frames/fps)>.05){
        notice(tr('片长与 10 分钟的原始剪辑不同，已保留静帧模式。',"This film does not match the 10-minute cut. Stills remain available."));
        film.removeAttribute('src');film.load();ui();return;
      }
      bound=true;ui();
      if(frame>0) seek(frame);
    };
    film.onerror=()=>{bound=false;ui();notice(tr('找不到影片或浏览器不支持此编码。可重新选片，分镜和资料仍可用。',"Film missing or unsupported. Choose another file or keep browsing the stills and sources."));};
    film.src=url;ui();
  }
  function seek(f,stop=true){
    audition=null;trial=[];
    if(stop) film.pause();
    sync(f);
    if(bound){
      started=true;
      film.currentTime=(frame+.12)/fps;
      ui();
    }
  }
  function goShot(i){
    if(i>=0 && i<shots.length) seek(shots[i].anchor);
  }
  function step(n){
    seek(frame+n);
    if(!bound) notice(tr('静帧模式只移动时码。选取影片后可查看每帧画面。',"Only the timecode changes in still mode. Open a matching film to see individual frames."));
  }
  function readFilm(){
    if(!bound||film.seeking) return;
    let n=Math.floor(film.currentTime*fps+.0001);
    if(!film.paused||film.ended){
      if(audition!==null && n>=audition){
        if(trial.length) nextTrial();
        else seek(audition-1);
        return;
      }
      if(loop && n>=current().anchor+current().frames){
        seek(current().anchor,false);
        if(film.paused) start();
        return;
      }
    }
    if(n!==frame) sync(n);
  }
  function tick(){readFilm();if(!film.paused)tickId=requestAnimationFrame(tick);}
  function start(){
    if(!bound){$('local').click();return;}
    started=true; if(frame>=frames-1&&audition===null) seek(0);
    film.play().catch(e=>{if(e.name!=='AbortError') notice(tr('播放受限，请再次点播放或重新选择影片。',"Playback blocked. Press Play again or reopen the film."));});
    ui();
  }
  function toggle(){if(film.paused) start();else film.pause();}
  function mute(){film.muted=!film.muted;}
  async function full(){
    try{
      if(document.fullscreenElement) await document.exitFullscreen();
      else if($('stage').requestFullscreen) await $('stage').requestFullscreen();
      else if(bound&&film.webkitEnterFullscreen) film.webkitEnterFullscreen();
      else notice(tr('浏览器暂不支持全屏。',"Full screen is unavailable in this browser."));
    }catch(_){notice(tr('浏览器暂不支持全屏。',"Full screen is unavailable in this browser."));}
  }
  film.onplay=()=>{cancelAnimationFrame(tickId);ui();tickId=requestAnimationFrame(tick);};
  film.onpause=()=>{cancelAnimationFrame(tickId);ui();};
  film.onseeked=readFilm;film.onended=readFilm;
  function volumeLabel(){
    $('volume').replaceChildren(glyph(film.muted?'mute':'volume'));
    const label=film.muted?tr('取消静音','Unmute'):tr('静音','Mute');
    $('volume').title=label+' (M)';
    $('volume').setAttribute('aria-label',label);
  }
  film.onvolumechange=volumeLabel;
  $('file').onclick=()=>$('local').click();
  $('local').onchange=e=>{
    const f=e.target.files[0];if(!f)return;
    if(movieUrl) URL.revokeObjectURL(movieUrl);
    movieUrl=URL.createObjectURL(f);mount(movieUrl);e.target.value='';
  };
  time.oninput=()=>seek(+time.value);
  $('prev').onclick=()=>goShot(id-1); $('next').onclick=()=>goShot(id+1);
  $('back').onclick=()=>step(-1);$('fwd').onclick=()=>step(1);
  $('play').onclick=film.onclick=$('posterPlay').onclick=toggle;
  $('loop').onclick=()=>{loop=!loop;audition=null;ui();};
  $('full').onclick=full;$('volume').onclick=mute;
  $('info').onclick=()=>{film.pause();$('manual').showModal();};
  function trim(){
    const start=$('tin').valueAsNumber, end=$('tout').valueAsNumber;
    if(Number.isInteger(start)&&Number.isInteger(end)&&0<=start&&start<end&&end<=current().frames)
      return {shot:current().id,start,end};
    return null;
  }
  function showTrim(){
    const cut=trim();
    $('add').disabled=!cut;
    $('playtrim').disabled=!cut||!bound;
    txt('trimsize',cut?frameCount(cut.end-cut.start):tr('起止帧有误',"Invalid range"));
  }
  function mark(side){
    film.pause();selectPane('cuts');
    if(side==='in'){
      $('tin').value=local();
      if(+$('tout').value<=local()) $('tout').value=current().frames;
    }else{
      $('tout').value=local()+1;
      if(+$('tin').value>local()) $('tin').value=0;
    }
    showTrim();
  }
  $('tin').oninput=$('tout').oninput=showTrim;
  $('setin').onclick=()=>mark('in');$('setout').onclick=()=>mark('out');
  $('playtrim').onclick=()=>{
    const cut=trim();if(!cut || !bound) return;
    loop=false;seek(current().anchor+cut.start);
    audition=current().anchor+cut.end;start();
  };
  function nextTrial(){
    const c=trial.shift(), rest=trial;
    const s=shots.find(a=>a.id===c.shot);
    loop=false;
    seek(s.anchor+c.start);
    audition=s.anchor+c.end;
    trial=rest;start();
  }
  $('audition').onclick=()=>{
    if(audition!==null){seek(frame);return;}
    trial=queue.slice();
    if(trial.length)nextTrial();
  };
  $('restore').onclick=()=>$('spec').click();
  $('spec').onchange=async e=>{
    const f=e.target.files[0]; if(!f)return;
    e.target.value='';
    try{
      if(f.size>512000)throw Error(tr('剪辑单超过 500 KB。',"Edit list exceeds 500 KB."));
      const spec=JSON.parse(await f.text());
      if(!spec||!Array.isArray(spec.sequence)||spec.sequence.length===0||typeof spec.title!=='string')
        throw Error(tr('请选用带有标题和选段的 JSON 剪辑单。',"Choose a JSON edit list with a title and clips."));
      const items=[];
      for(const row of spec.sequence){
        if(!row||typeof row!=='object') throw Error(tr('无法辨认选段。',"Unrecognized clip."));
        if(row.chapter){
          const n=chapters.findIndex(c=>c.id===row.chapter);
          if(n<0||Object.keys(row).length!==1) throw Error(tr('章节编号或格式不正确。',"Invalid chapter ID or format."));
          for(const s of shots.filter(s=>s.chapter===n))items.push({shot:s.id,start:0,end:s.frames});
        }else{
          const s=shots.find(s=>s.id===row.shot);
          if(!s||Object.keys(row).some(k=>!['shot','start','end'].includes(k)))throw Error(tr('分镜台只能还原目录中的原始镜头。',"Use original shots from this storyboard."));
          const {start=0,end=s.frames}=row;
          if(!(Number.isInteger(start)&&Number.isInteger(end)&&start>=0&&start<end&&end<=s.frames))
            throw Error(tr('镜头 '+s.id+' 的入点或出点不正确。','Invalid In or Out for '+s.id+'.'));
          items.push({shot:s.id,start,end});
        }
        if(items.length+queue.length>2000)throw Error(tr('分镜台一次至多浏览 2000 个选段。',"The storyboard supports up to 2,000 clips."));
      }
      if(!queue.length){$('editname').value=spec.title.slice(0,80);customTitle=true;}
      queue.push(...items);changes=true;drawQueue();notice(tr('已追加 '+items.length+' 个选段。','Clips added: '+items.length));
    }catch(err){notice(err.name==='SyntaxError'?tr('剪辑单不是有效的 JSON 文件。',"Invalid JSON edit list."):err.message);}
  };
  function drawQueue(){
    const box=$('queue');box.replaceChildren();$('audition').disabled=!queue.length||!bound;
    let n=0;
    const reorder=(j,d)=>{
      if(!queue[j+d])return;
      [queue[j],queue[j+d]]=[queue[j+d],queue[j]];drawQueue();changes=true;
    };
    queue.forEach((c,j)=>{
      const s=shots.find(s=>s.id===c.shot);
      const el=node('div','queueitem');
      const jump=action(tr('定位选段 ',"Go to clip ")+(j+1),pad(j+1)+'　'+s.name,'jump',()=>{
        seek(s.anchor+c.start);
        $('tin').value=c.start;$('tout').value=c.end;showTrim();
      });
      jump.append(node('small','',tc(n)+'　['+c.start+', '+c.end+')'));
      const up=action(tr('上移选段 ',"Move up clip ")+(j+1),'↑','icon',()=>reorder(j,-1));
      const down=action(tr('下移选段 ',"Move down clip ")+(j+1),'↓','icon',()=>reorder(j,1));
      const del=action(tr('移除选段 ',"Remove clip ")+(j+1),'×','icon',()=>{queue.splice(j,1);drawQueue();changes=true;});
      up.disabled=j===0;down.disabled=j===queue.length-1;
      el.append(jump,up,down,del);box.append(el);
      n+=c.end-c.start;
    });
    if(!queue.length) box.append(node('p','empty',tr('可加入整镜，也可以先在上方设置入点和出点。点击选段跳回原片。',"Add a whole shot or set In and Out above. Click a clip to go to its source.")));
    txt('nCuts',queue.length);txt('qtotal',tr('合计 ',"Total ")+tc(n));$('download').disabled=!queue.length;
  }
  function enqueue(c){
    if(!c)return;
    queue.push(c);changes=true;selectPane('cuts');drawQueue();$('queue').scrollTop=$('queue').scrollHeight;
    notice(tr('已选入第 '+pad(current().slot)+' 镜，共 '+frameCount(c.end-c.start)+'。','Added shot '+pad(current().slot)+' · '+frameCount(c.end-c.start)));
  }
  $('join').onclick=()=>enqueue({shot:current().id,start:0,end:current().frames});
  $('add').onclick=()=>enqueue(trim());
  function save(name,contents,kind='application/json'){
    const uri=URL.createObjectURL(new Blob([contents],{type:kind+';charset=utf-8'}));
    const a=node('a'); a.href=uri; a.download=name;
    document.body.append(a); a.click(); a.remove();
    setTimeout(()=>URL.revokeObjectURL(uri),1200);
  }
  $('download').onclick=()=>{
    if(!queue.length)return;
    const title=$('editname').value.trim()||editTitle();
    save('review.json',JSON.stringify({title,sequence:queue},null,2)+'\n');
    changes=false;
    notice(tr('将 review.json 保存到工程 edits 目录。',"Save review.json in the project’s edits folder."));
  };
  $('editname').oninput=()=>{customTitle=true;if(queue.length)changes=true;};
  $('copytext').onclick=()=>{
    const s=current();save(s.id+'.text.json',JSON.stringify(s.text,null,2)+'\n');
    notice(tr('下载的是本镜原始字幕、纪年、图解设置和三行角注。',"Downloaded the original Chinese subtitles, date, graphics settings and citations."));
  };
  let unsaved=false;
  function renderNotes(){
    const h=$('history');h.replaceChildren();
    notes.forEach((n,i)=>{
      const entry=node('div','entry'), top=node('div','chipline');
      const jump=action(tr('定位审片意见 ',"Go to note ")+(i+1),tc(n.at)+'　'+noteTitle(n),'',()=>{$('notes').close();seek(n.at);});
      const del=action(tr('移除审片意见 ',"Delete note ")+(i+1),'×','icon',()=>{notes.splice(i,1);renderNotes();unsaved=notes.length>0;});
      top.append(jump,del);entry.append(top,node('p','',n.memo));h.prepend(entry);
    });
    $('savenotes').disabled=!notes.length;
    txt('nNotes',notes.length?String(notes.length):'');
  }
  $('comment').onclick=()=>{
    film.pause();
    pin={at:frame,source:current().id,offset:local()};
    txt('pin',noteTitle(pin)+'　'+tc(pin.at)+tr('　镜内第 '+pin.offset+' 帧',' · Frame '+pin.offset));
    $('notes').showModal();$('memo').focus();
  };
  $('save').onclick=()=>{
    const memo=$('memo').value.trim();
    if(!memo){$('memo').focus();return;}
    notes.push({...pin,memo});unsaved=true;
    $('memo').value='';renderNotes();$('notes').close();notice(tr('已记下 '+tc(pin.at)+'，请在关闭网页前导出。','Saved at '+tc(pin.at)+'. Export before closing.'));
  };
  $('savenotes').onclick=()=>{
    const text=['# '+title()+tr(' · 审片意见',' · Review notes'),'',tr('按 24 帧每秒记录，镜内帧从 0 起计。',"24 fps. Frames within each shot start at 0."),''];
    for(const n of [...notes].sort((a,b)=>a.at-b.at)){
      text.push('## '+tc(n.at)+'　'+noteTitle(n)+'','',tr('镜头 ','Shot ')+n.source+tr('　镜内帧 ',' · Frame ')+n.offset,'',
        n.memo.split('\n').map(v=>'> '+v.replaceAll('<','&lt;').replaceAll('>','&gt;')).join('\n'),'');
    }
    save(tr('审片笔记.md',"review-notes.md"),text.join('\n'),'text/markdown');
    unsaved=false;
  };
  window.addEventListener('beforeunload',event=>{
    if(unsaved||(changes&&queue.length)||$('memo').value.trim()){
      event.preventDefault();event.returnValue='';
    }
  });
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||document.querySelector('dialog[open]')||e.target.matches('input,textarea,select,[contenteditable]'))return;
    if(e.target.matches('button,a') && (e.key==='Enter'||e.key===' '))return;
    const fn={
      ' ':toggle,ArrowLeft:()=>step(-1),ArrowRight:()=>step(1),
      ArrowUp:()=>goShot(id-1),ArrowDown:()=>goShot(id+1),
      i:()=>mark('in'),o:()=>mark('out'),n:()=>$('comment').click(),
      l:()=>$('loop').click(),f:full,m:mute
    }[e.key.length===1?e.key.toLowerCase():e.key];
    if(fn){e.preventDefault();fn();}
  });
  init();
})();
