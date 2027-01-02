const en=new URLSearchParams(location.search).get('lang')==='en';
const el=id=>document.getElementById(id), say=(zh,english)=>en?english:zh;
if(en){
 document.documentElement.lang='en';el('join').href+='?lang=en';document.title='Community photographs · Temple of Heaven';
 el('back').textContent='← Temple of Heaven';el('back').href='../?lang=en';
 el('join').textContent='Contribute a photo ↗';el('heading').textContent='Community photographs';
 el('intro').textContent='Architecture, ornament and light at the Temple of Heaven. Select a photograph to view the watermarked edition.';
 el('rights').textContent='Copyright stays with each rights holder. RightOS identifies this edition. Please seek permission before reuse.';
}
const add=(p,tag,s)=>{const e=document.createElement(tag);e.textContent=s;p.append(e);return e};
if(!en) el('join').href+='?lang=zh';
async function render(){
 const res=await fetch('credits.json',{cache:'no-cache'});if(!res.ok)throw Error();
 const items=await res.json(), names=new Map();
 for(const item of items){
  if(!/^[0-9a-f]{20}$/.test(item.id))continue;
  const card=add(el('gallery'),'article','');card.id=item.id;
  const link=add(card,'a','');link.href='photos/'+item.id+'.webp';
  const img=add(link,'img','');img.alt=item.title;img.loading='lazy';img.src=link.href;
  add(card,'h2',item.title);add(card,'b',say('摄影 · ','Photo · ')+item.author);
  const accounts=add(card,'div','');
  for(const [value,pattern,base,prefix] of [[item.x_handle,/^[a-z0-9_]{1,15}$/i,'https://x.com/','X · @'],[item.github,/^[a-z0-9-]{1,39}$/i,'https://github.com/','GitHub · ']]){
   if(!value||!pattern.test(value))continue;
   const a=add(accounts,'a',prefix+value);a.href=base+value;a.rel='noopener noreferrer nofollow ugc';a.target='_blank';accounts.append('　');
  }
  if(item.description)add(card,'p',item.description);
  add(card,'small','RightOS · '+item.watermark);
  names.set(item.author,(names.get(item.author)||0)+1);
 }
 if(!names.size)add(el('gallery'),'article',say('首批照片征集中。欢迎提交你拍摄的天坛细节。','Be the first to contribute a photograph.'));
 el('authors').textContent=say('摄影贡献者','Photo contributors')+' · '+Array.from(names,([name,n])=>name+' × '+n).join('　');
 if(location.hash)el(location.hash.slice(1))?.scrollIntoView();
}
render().catch(()=>el('gallery').textContent=say('暂时无法读取图集，请刷新重试。','Unable to load the gallery. Please reload.'));
