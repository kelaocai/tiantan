/* Public, curated project credit roster. Update only for verified contributions;
   keep the daylight copy in sync. No follower/commit-count ranking or compensation claims. */
(() => {
  "use strict";
  const roster = [
    {login:"kelaocai", name:"吴坷麟 · Wu Kelin", id:3643401, role:["项目发起人","Project founder"],
     detail:["发起天坛复原，持续维护模型、影片与考据图册。","Initiated the reconstruction and maintains the models, film and research atlas."], prs:[]},
    {login:"elevenwd", name:"elevenwd", id:27636308, role:["构件共建","Component contributor"],
     detail:["祈年门石阶、柱础、格扇、瓦件、栏杆、朱门及御路试样。","Gate component studies: steps, column bases, lattice, tiles, balustrades, doors and approaches."], prs:[32,33,34,35,36,37,38]},
    {login:"Raymond8196", name:"Qin Lingguang", id:74589615, role:["复拍与光影共建","Render and lighting contributor"],
     detail:["复拍修正天空斜边，增加固定光照与固定材质的对照。","Matched retakes: corrected the sky horizon and added controlled lighting/material comparisons."], prs:[46,47]}
  ];
  const canonical = "https://kelaocai.github.io/tiantan/";
  function shareData(person, en) {
    const url = new URL(canonical);
    url.searchParams.set("lang", en ? "en" : "zh");
    url.hash = "credit-" + person.login;
    const title = en ? "Temple of Heaven · Contributors" : "天坛营造记 · 共建贡献者";
    const text = en
      ? "Meet " + person.name + " (GitHub: " + person.login + "), a contributor to the Temple of Heaven reconstruction. " + person.detail[1]
      : "天坛营造记 · 共建贡献者 " + person.name + "（GitHub：" + person.login + "）。" + person.detail[0];
    const intent = new URL("https://twitter.com/intent/tweet");
    intent.searchParams.set("text", text);
    intent.searchParams.set("url", url.href);
    return {title, text, url:url.href, intent:intent.href};
  }
  if (typeof module !== "undefined" && module.exports) {
    module.exports = {roster,shareData};
    return;
  }
  const section = document.getElementById("contributors");
  if (!section) return;
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  };
  const isEnglish = () => document.documentElement.lang.toLowerCase().startsWith("en");
  const tr = (zh,en) => isEnglish() ? en : zh;
  const meta = el("p","credit-kicker"), heading = el("h2","credit-title"), intro = el("p","credit-intro");
  heading.id = "contributors-heading";
  const count = el("span","credit-count",String(roster.length));
  const header = el("div","credit-header"); header.append(heading,count);
  const grid = el("div","credit-grid"), footer = el("a","credit-source"); grid.id="credit-roster";
  const more = el("button","credit-more"); more.type="button"; more.setAttribute("aria-controls",grid.id);
  const previewLimit=5; let showAll=false;
  footer.href = "https://github.com/kelaocai/tiantan/graphs/contributors";
  footer.target="_blank"; footer.rel="noopener noreferrer";
  // Rights notices are handled privately by the project maintainer, not through public comments.
  const rights=el("section","credit-rights"); rights.id="copyright-notice";
  rights.setAttribute("aria-labelledby","copyright-notice-heading");
  const rightsHeading=el("h3","credit-rights-heading"), rightsText=el("p"), rightsEvidence=el("p"), rightsHandling=el("p");
  rightsHeading.id="copyright-notice-heading";
  const contact=el("a","credit-rights-contact","kelaocai@163.com");
  contact.href="mailto:kelaocai@163.com?subject="+encodeURIComponent("天坛图册版权反馈 / Temple of Heaven copyright notice");
  const contactLine=el("p"), contactLabel=el("span");
  contactLine.append(contactLabel,contact);
  rights.append(rightsHeading,rightsText,rightsEvidence,rightsHandling,contactLine);
  section.append(meta,header,intro,grid,more,footer);
  const pageFooter=document.querySelector("main > footer, body > footer");
  const rightsLink=el("a","credit-rights-link"); rightsLink.href="#copyright-notice";
  const sidebarRights=el("a","credit-rights-link"); sidebarRights.href="#copyright-notice";
  section.append(sidebarRights);
  if(pageFooter) {
    if(pageFooter.classList.contains("page")) rights.classList.add("page");
    pageFooter.before(rights); pageFooter.append(rightsLink);
  } else section.after(rights);
  const cards = roster.map(person => {
    const card = el("article","credit-card");
    card.id = "credit-" + person.login;
    const identity = el("a","credit-identity");
    identity.href = "https://github.com/" + person.login;
    identity.target="_blank"; identity.rel="noopener noreferrer";
    const avatar = el("span","credit-avatar",person.login.slice(0,2).toUpperCase());
    avatar.setAttribute("aria-hidden","true");
    const img = el("img");
    img.alt=""; img.width=36; img.height=36; img.loading="lazy"; img.decoding="async";
    img.referrerPolicy="no-referrer";
    img.addEventListener("error", () => { img.hidden=true; });
    img.src="https://avatars.githubusercontent.com/u/" + person.id + "?s=112";
    avatar.append(img);
    const names = el("span","credit-names");
    const name = el("strong","",person.name);
    const handle = el("span","credit-handle","@" + person.login + " ↗");
    const role = el("span","credit-role"), detail = el("p","credit-detail"), refs = el("div","credit-refs");
    names.append(name,handle,role);
    identity.append(avatar,names);
    for (const n of person.prs) {
      const a=el("a", "", "#" + n);
      a.href="https://github.com/kelaocai/tiantan/pull/" + n;
      a.target="_blank";a.rel="noopener noreferrer";
      refs.append(a);
    }
    const actions = el("div","credit-actions"), x = el("a","credit-action");
    x.target="_blank";x.rel="noopener noreferrer";
    x.classList.add("credit-action-x");
    const svgNS="http://www.w3.org/2000/svg";
    const xIcon=document.createElementNS(svgNS,"svg");
    xIcon.setAttribute("viewBox","0 0 24 24");
    xIcon.setAttribute("aria-hidden","true");
    xIcon.setAttribute("focusable","false");
    xIcon.setAttribute("class","credit-x-icon");
    const xPath=document.createElementNS(svgNS,"path");
    xPath.setAttribute("fill","currentColor");
    xPath.setAttribute("d","M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.64 7.584H.47l8.6-9.835L0 1.154h7.594l5.243 6.932zm-1.29 19.492h2.039L6.488 3.24H4.3z");
    xIcon.append(xPath);
    const xLabel=el("span","credit-x-label");
    x.append(xIcon,xLabel);
    const share = el("button","credit-action"), copy = el("button","credit-action");
    share.type=copy.type="button";
    share.hidden=typeof navigator.share!=="function";
    const notice = el("p","credit-status"); notice.setAttribute("role","status");
    const manual=el("input","credit-link"); manual.type="text"; manual.readOnly=true;manual.hidden=true;
    async function copyLink() {
      const data=shareData(person,isEnglish());
      try {
        if (!navigator.clipboard?.writeText) throw new Error("Clipboard unavailable");
        await navigator.clipboard.writeText(data.url);
        notice.textContent=tr("已复制专属链接","Credit link copied");
        manual.hidden=true;
      } catch {
        manual.value=data.url;manual.hidden=false;manual.focus();manual.select();
        notice.textContent=tr("请复制下方链接","Copy the selected link below");
      }
    }
    copy.addEventListener("click",copyLink);
    share.addEventListener("click",async()=>{
      const {title,text,url}=shareData(person,isEnglish());
      try {
        if (navigator.canShare && !navigator.canShare({title,text,url})) throw new Error("Unsupported");
        await navigator.share({title,text,url});
      } catch(e) {
        if (e.name!=="AbortError") await copyLink();
      }
    });
    const summaryActions=el("div","credit-summary-actions");
    const disclose=el("button","credit-disclosure"); disclose.type="button";
    const expanded=el("div","credit-expanded"); expanded.id="details-"+person.login; expanded.hidden=true;
    disclose.setAttribute("aria-controls",expanded.id); disclose.setAttribute("aria-expanded","false");
    const setExpanded=open=>{
      expanded.hidden=!open;
      disclose.setAttribute("aria-expanded",String(open));
      disclose.textContent=open?tr("收起详情","Hide details"):tr("贡献详情","Details");
    };
    disclose.addEventListener("click",()=>setExpanded(expanded.hidden));
    summaryActions.append(x,disclose);
    actions.append(share,copy);
    expanded.append(detail,refs,actions,notice,manual);
    card.append(identity,summaryActions,expanded);
    grid.append(card);
    return {person,card,role,detail,refs,x,xLabel,share,copy,manual,expanded,setExpanded};
  });
  function syncVisibility() {
    cards.forEach((c,i)=>{c.card.hidden=!showAll && i>=previewLimit;});
    more.hidden=cards.length<=previewLimit;
    more.setAttribute("aria-expanded",String(showAll));
    more.textContent=showAll?tr("收起列表","Show fewer"):tr("查看全部 "+cards.length+" 位","View all "+cards.length);
  }
  more.addEventListener("click",()=>{showAll=!showAll;syncVisibility();});
  function localize() {
    meta.textContent=tr("众筑计划 · 共同营造","PROJECT COBUILD");
    heading.textContent=tr("共建贡献者","Contributors");
    intro.textContent=tr("每一份贡献，都值得被看见。","Every contribution deserves recognition.");
    footer.textContent=tr("GitHub 完整贡献记录 ↗","Full GitHub contribution history ↗");
    rightsHeading.textContent=tr("版权声明与权利反馈","Copyright notice and rights requests");
    rightsText.textContent=tr("本项目为免费开源的古建筑研究与复原项目，尊重原作者和权利人的合法权益。第三方史料、照片及图纸以各自的权利状态和许可为准，项目开源许可不覆盖第三方材料。","This free, open-source architectural research and reconstruction project respects authors’ and rights holders’ lawful interests. Third-party historical materials, photographs and drawings retain their own rights status and licences; the project’s open-source licence does not cover them.");
    rightsEvidence.textContent=tr("若您认为图册中的图片使用不妥或侵犯您的版权，请提供图片编号或链接、真实身份及联系方式，以及权属和相关争议的初步证明，如原始文件、首次发表记录、授权文件或版权登记证书等。请通过邮件提交，不必公开个人证明材料。","If an image is displayed inappropriately or may infringe your copyright, please email its record ID or URL, your identity and contact details, and preliminary evidence of ownership and the concern (such as original files, first-publication records, authorization documents or a copyright registration). Please do not post personal evidence publicly.");
    rightsHandling.textContent=tr("收到反馈后我们将及时核实，必要时先行停止展示；经核实确认权属及相关问题后，将及时更正、停止公开或删除相应材料。","We will promptly review your request and suspend display where necessary. Once the rights and concern are verified, we will promptly correct, withdraw or remove the relevant material as appropriate.");
    contactLabel.textContent=tr("联系项目维护者：","Contact the project maintainer: ");
    rightsLink.textContent=sidebarRights.textContent=tr("版权声明与权利反馈","Copyright and rights requests");
    count.setAttribute("aria-label",tr(roster.length+" 位贡献者",roster.length+" contributors"));
    for (const c of cards) {
      c.role.textContent=c.person.role[+isEnglish()];
      c.detail.textContent=c.person.detail[+isEnglish()];
      c.refs.hidden=!c.person.prs.length;
      c.refs.setAttribute("aria-label",tr("已合并的贡献","Merged contributions"));
      c.x.href=shareData(c.person,isEnglish()).intent;
      c.xLabel.textContent=tr("分享到 X","Share on X");
      c.share.textContent=tr("更多分享","Share");
      c.copy.textContent=tr("复制链接","Copy link");
      c.manual.setAttribute("aria-label",tr("贡献者专属链接","Contributor credit link"));
      c.setExpanded(!c.expanded.hidden);
    }
    syncVisibility();
  }
  localize();
  new MutationObserver(localize).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});
  function revealAnchor() {
    const creditAnchor=location.hash.slice(1);
    if(creditAnchor===rights.id) {requestAnimationFrame(()=>rights.scrollIntoView({block:"start"}));return;}
    const index=cards.findIndex(c=>c.card.id===creditAnchor);
    if(index<0) return;
    if (index>=previewLimit) {showAll=true;syncVisibility();}
    cards[index].setExpanded(true);
    requestAnimationFrame(()=>cards[index].card.scrollIntoView({block:"center"}));
  }
  window.addEventListener("hashchange",revealAnchor);
  revealAnchor();
})();
