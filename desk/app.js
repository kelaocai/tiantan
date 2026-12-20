'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const data = JSON.parse($('data').textContent);
  const {shots, chapters, refs, fps, frames} = data;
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
  let started=false, timeout, pin, changes=false;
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
      label.append(node('small','',tc(s.anchor)+'　'+s.frames/fps+' 秒'));
      el.append(sourceImg(s),label);
      el.classList.toggle('chosen',i===id);
      results.set(i,el);
      box.append(el);
    });
    if(!results.size) box.append(node('p','empty','没有找到匹配的分镜。试试「藻井」「斗口」或「三音石」。'));
    txt('nShots',results.size);
  }
  function init(){
    document.title=data.title+' · 分镜台';
    time.max=frames-1; txt('total','/ '+tc(frames));
    chapters.forEach((c,i)=>$('chapter').add(new Option(pad(i+1)+'　'+c.name,i)));
    let last=-1;
    shots.forEach((s,i)=>{
      s.chapterName=s.chapter<0?'独立镜头':'第 '+pad(s.chapter+1)+' 章　'+chapters[s.chapter].name;
      if(s.chapter!==last){
        const mark=node('i');
        mark.style.left=100*s.anchor/frames+'%';
        $('marks').append(mark);
        last=s.chapter;
      }
      s.indexText=[s.id,pad(s.slot),s.chapterName,s.name,s.era,s.narration,s.note,s.locate,...s.text.citation,
        ...s.sources.flatMap(k=>[k,refs[k].title,refs[k].section,refs[k].short])].join(' ').toLowerCase();
      const el=action(s.name+'　'+tc(s.anchor),undefined,'card',()=>goShot(i));
      el.append(sourceImg(s),node('div','',pad(s.slot)+'　'+s.name));
      cards.push(el); ribbon.append(el);
    });
    txt('edition',[chapters.length+' 章',shots.length+' 镜',fps+' 帧 / 秒',data.cards?'三维校样':'4K 审片版'].join('　·　'));
    txt('help',data.cards?
        '分镜卡由公开模型生成，展示取景与构件。第 70 镜保留旧照的对位视角，第 71、72 镜展示未配字的额框。静帧模式可选时码，图片固定。播放需选取原时码的 10 分钟影片。':
        '与同目录成片一起打开，可按镜跳转、循环、逐帧检查和选段。浏览器通常播放首条声轨。需要无配乐版时，可在支持切换音轨的播放器中选择第二条。');
    for(const [key,info] of [['空格','播放或暂停'],['← →','逐帧查看'],['↑ ↓','换镜'],['L','循环本镜'],['I O','圈选首尾帧'],['N','记一笔'],['F','切换全屏'],['M','开关声音']]){
      const a=node('div');a.append(node('kbd','',key),node('span','',info));$('keys').append(a);
    }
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
    txt('speech',s.narration||'本镜留白');
    txt('where',s.locate);
    let method=s.note;
    if(data.cards && s.slot===70) method+='。此处为三维对位校样，档案原图见下方馆藏链接。';
    if(data.cards && [71,72].includes(s.slot)) method+='。公开分镜卡仅展示额框和位置，字样需另配。';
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
      $('still').alt='第 '+s.slot+' 镜　'+s.name;
      txt('slate','静帧校样　'+pad(s.slot)+' / '+shots.length);
      $('prev').disabled=i===0; $('next').disabled=i===shots.length-1;
      fill(s);
    }
    txt('now',tc(frame)); time.value=frame;
    time.setAttribute('aria-valuetext',tc(frame));
    $('marks').style.setProperty('--progress',100*frame/(frames-1)+'%');
    txt('localframe',local()+' / '+current().frames+' 帧');
  }
  function ui(){
    const p=$('play');
    p.replaceChildren(glyph(!bound?'movie':film.paused?'play':'pause'));
    p.title=bound?'播放或暂停（空格）':'选择一部原时码影片';
    p.setAttribute('aria-label',p.title);
    $('volume').disabled=!bound;
    $('loop').disabled=!bound;
    $('playtrim').disabled=!bound||!trim();
    $('audition').disabled=!bound||!queue.length;
    txt('audition',audition!==null?'停止':'试播');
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
        notice('片长与 10 分钟的原始剪辑不同，已保留静帧模式。');
        film.removeAttribute('src');film.load();ui();return;
      }
      bound=true;ui();
      if(frame>0) seek(frame);
    };
    film.onerror=()=>{bound=false;ui();notice('找不到影片或浏览器不支持此编码。可重新选片，分镜和资料仍可用。');};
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
    if(!bound) notice('静帧模式只移动时码。选取影片后可查看每帧画面。');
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
    film.play().catch(e=>{if(e.name!=='AbortError') notice('播放受限，请再次点播放或重新选择影片。');});
    ui();
  }
  function toggle(){if(film.paused) start();else film.pause();}
  function mute(){film.muted=!film.muted;}
  async function full(){
    try{
      if(document.fullscreenElement) await document.exitFullscreen();
      else if($('stage').requestFullscreen) await $('stage').requestFullscreen();
      else if(bound&&film.webkitEnterFullscreen) film.webkitEnterFullscreen();
      else notice('浏览器暂不支持全屏。');
    }catch(_){notice('浏览器暂不支持全屏。');}
  }
  film.onplay=()=>{cancelAnimationFrame(tickId);ui();tickId=requestAnimationFrame(tick);};
  film.onpause=()=>{cancelAnimationFrame(tickId);ui();};
  film.onseeked=readFilm;film.onended=readFilm;
  film.onvolumechange=()=>$('volume').replaceChildren(glyph(film.muted?'mute':'volume'));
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
    txt('trimsize',cut?(cut.end-cut.start)+' 帧':'起止帧有误');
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
      if(f.size>512000)throw Error('剪辑单超过 500 KB。');
      const spec=JSON.parse(await f.text());
      if(!Array.isArray(spec.sequence)||spec.sequence.length===0||typeof spec.title!=='string')
        throw Error('请选用带有标题和选段的 JSON 剪辑单。');
      const items=[];
      for(const row of spec.sequence){
        if(!row||typeof row!=='object') throw Error('无法辨认选段。');
        if(row.chapter){
          const n=chapters.findIndex(c=>c.id===row.chapter);
          if(n<0||Object.keys(row).length!==1) throw Error('章节编号或格式不正确。');
          for(const s of shots.filter(s=>s.chapter===n))items.push({shot:s.id,start:0,end:s.frames});
        }else{
          const s=shots.find(s=>s.id===row.shot);
          if(!s||Object.keys(row).some(k=>!['shot','start','end'].includes(k)))throw Error('分镜台只能还原目录中的原始镜头。');
          const {start=0,end=s.frames}=row;
          if(!(Number.isInteger(start)&&Number.isInteger(end)&&start>=0&&start<end&&end<=s.frames))
            throw Error('镜头 '+s.id+' 的入点或出点不正确。');
          items.push({shot:s.id,start,end});
        }
        if(items.length+queue.length>2000)throw Error('分镜台一次至多浏览 2000 个选段。');
      }
      if(!queue.length)$('editname').value=spec.title.slice(0,80);
      queue.push(...items);changes=true;drawQueue();notice('已追加 '+items.length+' 个选段。');
    }catch(err){notice(err.name==='SyntaxError'?'剪辑单不是有效的 JSON 文件。':err.message);}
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
      const jump=action('定位选段 '+(j+1),pad(j+1)+'　'+s.name,'jump',()=>{
        seek(s.anchor+c.start);
        $('tin').value=c.start;$('tout').value=c.end;showTrim();
      });
      jump.append(node('small','',tc(n)+'　['+c.start+', '+c.end+')'));
      const up=action('上移选段 '+(j+1),'↑','icon',()=>reorder(j,-1));
      const down=action('下移选段 '+(j+1),'↓','icon',()=>reorder(j,1));
      const del=action('移除选段 '+(j+1),'×','icon',()=>{queue.splice(j,1);drawQueue();changes=true;});
      up.disabled=j===0;down.disabled=j===queue.length-1;
      el.append(jump,up,down,del);box.append(el);
      n+=c.end-c.start;
    });
    if(!queue.length) box.append(node('p','empty','可加入整镜，也可以先在上方设置入点和出点。点击选段跳回原片。'));
    txt('nCuts',queue.length);txt('qtotal','合计 '+tc(n));$('download').disabled=!queue.length;
  }
  function enqueue(c){
    if(!c)return;
    queue.push(c);changes=true;selectPane('cuts');drawQueue();$('queue').scrollTop=$('queue').scrollHeight;
    notice('已选入第 '+pad(current().slot)+' 镜，共 '+(c.end-c.start)+' 帧。');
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
    const title=$('editname').value.trim()||'天坛选段';
    save('review.json',JSON.stringify({title,sequence:queue},null,2)+'\n');
    changes=false;
    notice('将 review.json 保存到工程 edits 目录。');
  };
  $('editname').oninput=()=>{if(queue.length)changes=true;};
  $('copytext').onclick=()=>{
    const s=current();save(s.id+'.text.json',JSON.stringify(s.text,null,2)+'\n');
    notice('下载的是本镜原始字幕、纪年、图解设置和三行角注。');
  };
  let unsaved=false;
  function renderNotes(){
    const h=$('history');h.replaceChildren();
    notes.forEach((n,i)=>{
      const entry=node('div','entry'), top=node('div','chipline');
      const jump=action('定位审片意见 '+(i+1),tc(n.at)+'　'+n.title,'',()=>{$('notes').close();seek(n.at);});
      const del=action('移除审片意见 '+(i+1),'×','icon',()=>{notes.splice(i,1);renderNotes();unsaved=notes.length>0;});
      top.append(jump,del);entry.append(top,node('p','',n.memo));h.prepend(entry);
    });
    $('savenotes').disabled=!notes.length;
    txt('nNotes',notes.length?String(notes.length):'');
  }
  $('comment').onclick=()=>{
    film.pause();
    pin={at:frame,source:current().id,offset:local(),title:pad(current().slot)+' '+current().name};
    txt('pin',pin.title+'　'+tc(pin.at)+'　镜内第 '+pin.offset+' 帧');
    $('notes').showModal();$('memo').focus();
  };
  $('save').onclick=()=>{
    const memo=$('memo').value.trim();
    if(!memo){$('memo').focus();return;}
    notes.push({...pin,memo});unsaved=true;
    $('memo').value='';renderNotes();$('notes').close();notice('已记下 '+tc(pin.at)+'，请在关闭网页前导出。');
  };
  $('savenotes').onclick=()=>{
    const text=['# '+data.title+' · 审片意见','','按 24 帧每秒记录，镜内帧从 0 起计。',''];
    for(const n of [...notes].sort((a,b)=>a.at-b.at)){
      text.push('## '+tc(n.at)+'　'+n.title+'','','镜头 '+n.source+'　镜内帧 '+n.offset,'',
        n.memo.split('\n').map(v=>'> '+v.replaceAll('<','&lt;').replaceAll('>','&gt;')).join('\n'),'');
    }
    save('审片笔记.md',text.join('\n'),'text/markdown');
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
