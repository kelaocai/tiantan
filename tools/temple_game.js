// The same HTML runs on Pages and directly from disk. Only the film is online.
(async () => {
  'use strict';
  const $ = id => document.getElementById(id);
  const params = new URLSearchParams(location.search);
  const online = /^https?:$/.test(location.protocol);
  const revision = document.querySelector('meta[name="source-revision"]').content;
  const site = 'https://kelaocai.github.io/tiantan/';
  const film = $('film');
  const hasFilm = online && Boolean(film.dataset.src);
  const strings = [...document.querySelectorAll('[data-zh]')].map(el => [el, el.dataset.zh, el.textContent]);
  let lang = params.get('lang') === 'zh' ? 0 : 1;
  const text = (zh, en) => lang ? en : zh;
  const language = () => text('zh', 'en');
  const pageURL = (section, hash = '') => site + section + '/?lang=' + language() + hash;
  const saveKey = 'temple-game-v1';
  const pad = n => String(n).padStart(2, '0');
  let retryOrder = null;
  let refresh = () => {};
  let error = null;
  // Cue times refer to the 24 s film. Stages are related lessons, not a claim
  // that the teaching sequence matches construction or the order of the film.
  const cues = [
    [0, 0, '旧址', 'Site'], [2, 6, '立柱', 'Columns'], [10, 12, '斗栱', 'Brackets'],
    [14, 15, '椽望', 'Roof frame'], [17, 17, '蓝瓦', 'Tiles'], [21, 20, '落成', 'Hall']
  ];
  let relatedStage = 0;
  let localFilm, seekNumber = 0;
  async function seek(time) {
    const request = ++seekNumber;
    // Some local HTTP servers send the entire MP4 with no byte ranges. Even a
    // fully buffered movie then has a zero-length seekable range in Chrome.
    if (time && film.readyState && film.seekable.length && !film.seekable.end(0)) {
      const playing = !film.paused;
      try {
        localFilm ??= fetch(film.dataset.src).then(response => {
          if (!response.ok) throw new Error(String(response.status));
          return response.blob();
        }).then(URL.createObjectURL.bind(URL));
        const src = await localFilm;
        if (request !== seekNumber || !$('movie').open) return;
        if (film.src !== src) film.src = src;
        if (playing) film.play().catch(() => {});
      } catch {
        localFilm = null;
        $('filmError').hidden = false;
        return;
      }
    }
    film.currentTime = time;
    markCue();
  }
  function markCue() {
    const active = cues.filter(([time]) => time <= film.currentTime).length - 1;
    [...$('cues').children].forEach((node, i) => {
      if (i === active) node.setAttribute('aria-current', 'true');
      else node.removeAttribute('aria-current');
    });
    relatedStage = cues[Math.max(0, active)][1];
    $('relatedBtn').textContent = text('查看相关拼装工序 · ', 'Explore related stage · ') + pad(relatedStage + 1) + ' →';
  }

  function localize() {
    document.documentElement.lang = text('zh-CN', 'en');
    document.title = text('拼装祈年殿 · Gujian', 'Build the Hall of Prayer · Gujian');
    for (const [el, zh, en] of strings) el.textContent = text(zh, en);
    $('language').textContent = text('English', '中文');
    $('language').lang = text('en', 'zh-CN');
    $('studio').href = pageURL('explore');
    $('compareHall').href = pageURL('explore', '&model=hall&open=0');
    $('source').href = 'https://github.com/kelaocai/tiantan/blob/' + revision + '/docs/' +
      text('SCENE.md#离线祈年殿拼装游戏', 'SCENE.en.md#offline-hall-of-prayer-assembly-game');
    const names = {
      chapters: ['营造工序', 'Assembly stages'], mobilePhase: ['切换工序', 'Assembly stage'],
      canvas: ['祈年殿三维模型，方向键旋转，回车安装', 'Hall model. Arrow keys rotate, Enter places a part.'],
      zoomIn: ['放大', 'Zoom in'], zoomOut: ['缩小', 'Zoom out'], tray: ['构件托盘', 'Parts']
    };
    for (const [id, name] of Object.entries(names)) $(id).setAttribute('aria-label', name[lang]);
    $('loading').textContent = error ? error[lang] : text('正在展开模型…', 'Preparing the hall…');
    if (hasFilm) {
      $('cues').replaceChildren(...cues.map(([time, , zh, en]) =>
        button('00:' + pad(time) + '　' + text(zh, en), () => seek(time))));
      markCue();
    }
    refresh();
  }
  $('language').onclick = () => {
    lang = 1 - lang;
    if (online) {
      const url = new URL(location.href);
      url.searchParams.set('lang', language());
      window.history.replaceState(null, '', url);
    }
    localize();
  };
  $('retryBtn').onclick = () => {
    if (retryOrder) history.replaceState({...history.state, templeRetry: retryOrder.slice()}, '');
    location.reload();
  };
  $('helpBtn').onclick = () => $('help').showModal();
  $('licenseBtn').onclick = () => $('licenses').showModal();
  $('download').hidden = !online;
  $('watchBtn').hidden = !hasFilm;
  if (hasFilm) {
    film.ontimeupdate = markCue;
    film.onerror = () => { $('filmError').hidden = false; };
    film.onloadeddata = () => { $('filmError').hidden = true; };
    $('saveFilm').href = film.dataset.src;
    const showFilm = () => {
      if (!film.hasAttribute('src')) {
        film.preload = 'metadata';
        film.src = film.dataset.src;
      }
      $('movie').showModal();
    };
    $('watchBtn').onclick = () => {
      showFilm();
      film.play().catch(() => {}); // Native controls remain available if playback needs a gesture.
    };
    $('movie').onclose = () => {
      seekNumber++;
      film.pause();
      const url = new URL(location.href);
      url.searchParams.delete('watch');
      window.history.replaceState(null, '', url);
    };
    if (params.get('watch') === '1') showFilm();
  }
  localize();

  const controls = document.querySelectorAll('.viewport button, .actions button, #mobilePhase');
  const unavailable = (zh, en) => {
    error = [zh, en];
    $('loading').textContent = error[lang];
    $('loading').hidden = false;
    $('loading').classList.add('failed');
    for (const el of controls) if (el.id !== 'retryBtn') el.disabled = true;
    $('retryBtn').hidden = false;
  };
  let payload;
  try {
    const bytes = Uint8Array.from(atob($('scene-data').textContent.trim()), c => c.charCodeAt(0));
    const decoded = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    payload = await new Response(decoded).json();
    $('scene-data').remove();
  } catch {
    unavailable('模型未能解压。请用支持 DecompressionStream 的浏览器打开完整的 HTML。',
      'Unable to unpack the model. Open the complete HTML in a browser with DecompressionStream.');
    return;
  }

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
  } catch {
    unavailable('无法启动三维视图。请用支持 WebGL 的浏览器，启用硬件加速后重试。',
      'The 3D view needs WebGL. Enable hardware acceleration or try another browser.');
    return;
  }

  THREE.ColorManagement.enabled = true;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, .2, 540);
  const canvas = renderer.domElement;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.8));
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = .78;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  $('canvas').append(canvas);
  const model = new THREE.Group();
  model.rotation.x = -Math.PI / 2;
  scene.add(model, new THREE.HemisphereLight(0xe4efff, 0xffd9b1, .83));
  const sun = new THREE.DirectionalLight(0xffecd0, 1.32);
  sun.position.set(-38, 71, 35);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, {left: -46, right: 46, top: 52, bottom: -46, near: 1, far: 148});
  sun.shadow.normalBias = .045;
  sun.shadow.bias = -.00035;
  const rim = new THREE.DirectionalLight(0xa2d1ff, .8);
  rim.position.set(22, 34, -30);
  scene.add(sun, rim);
  const grid = new THREE.GridHelper(155, 31, 0x9ac0bf, 0x9ac0bf);
  grid.position.y = -.38;
  grid.material.transparent = true;
  grid.material.opacity = .15;
  scene.add(grid);

  const palette = {
    台基: ['Terraces', 0xaaa99b], 柱础: ['Stone bases', 0x817d72], 柱网: ['Columns', 0xa83323],
    梁架: ['Timber frame', 0x208379], 斗栱: ['Dougong', 0xde9543], 屋面: ['Roof', 0x1f5081],
    围护: ['Enclosure', 0xaf4531], 内檐: ['Interior', 0xaa692a], 收顶: ['Crown', 0xf2af33]
  };
  const materials = {};
  for (const [key, [,color]] of Object.entries(palette)) {
    materials[key] = new THREE.MeshStandardMaterial({
      color, metalness: key === '收顶' ? .65 : .08,
      roughness: key === '屋面' ? .31 : .64, side: THREE.DoubleSide
    });
  }
  function ghost(color, opacity) {
    return new THREE.MeshBasicMaterial({color, opacity, transparent: true,
      side: THREE.DoubleSide, depthWrite: false, toneMapped: false});
  }
  const target = ghost(0xffae31, .84);
  const remaining = ghost(0x257882, .48);
  const guide = ghost(0xa6ced1, .16);
  const terrace = ghost(0xfab457, .15);
  const halo = new THREE.Mesh(new THREE.RingGeometry(.985, 1, 144), ghost(0xffc46c, .96));
  halo.renderOrder = 3;
  model.add(halo);
  const shapes = {};
  for (const [id, [coords, faces]] of Object.entries(payload.meshes)) {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(coords, v => v / 100), 3));
    geometry.setIndex(faces);
    geometry.computeVertexNormals();
    shapes[id] = geometry;
  }
  delete payload.meshes;
  const phases = payload.phases;
  const units = [];
  phases.forEach((phase, index) => {
    phase.units = phase.units.map(([label, parts, center]) => {
      const group = new THREE.Group();
      const part = {index: units.length, phase: index, label, center, installed: false, group};
      for (const [id, m] of parts) {
        const mesh = new THREE.Mesh(shapes[id], materials[phase.tag]);
        mesh.matrixAutoUpdate = false;
        mesh.matrix.set(...m.slice(0, 12), 0, 0, 0, 1);
        mesh.userData.unit = part;
        group.add(mesh);
      }
      model.add(group);
      if (index < 3) {
        group.updateMatrixWorld(true);
        const box = new THREE.Box3().setFromObject(group);
        part.radius = box.max.x;
        part.top = box.max.z;
      }
      units.push(part);
      return part;
    });
  });

  let current, selected, exploded = false;
  const order = [];
  retryOrder = order;
  const answered = new Map();
  const complete = phase => phase.units.every(u => u.installed);
  function nextPhase() {
    const i = phases.findIndex(p => !complete(p));
    return i === -1 ? phases.length - 1 : i;
  }
  function install(unit) {
    unit.installed = true;
    order.push(unit.index);
  }
  // Keep the longest valid prefix of a v1 save, including free order within a ring.
  try {
    const retry = history.state?.templeRetry;
    if (retry) history.replaceState({...history.state, templeRetry: undefined}, '');
    const data = retry ? {history: retry} : JSON.parse(localStorage.getItem(saveKey));
    if (Array.isArray(data?.history)) {
      for (const id of data.history) {
        const u = units[id];
        if (!Number.isInteger(id) || !u || u.installed || u.phase !== nextPhase()) break;
        install(u);
      }
    }
  } catch { /* Private browsing and file URLs may disable storage. */ }
  function save() {
    try {
      localStorage.setItem(saveKey, JSON.stringify({history: order}));
    } catch { /* Keep playing in memory. */ }
  }
  current = nextPhase();
  if (hasFilm) {
    $('relatedBtn').hidden = false;
    $('relatedBtn').onclick = () => {
      $('movie').close();
      go(relatedStage);
      $('canvas').focus({preventScroll: true});
    };
  }

  let theta, phi, distance, height, scheduled = false;
  function draw() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => {
      scheduled = false;
      camera.position.set(distance * Math.sin(phi) * Math.sin(theta),
        height + distance * Math.cos(phi), distance * Math.sin(phi) * Math.cos(theta));
      camera.lookAt(0, height, 0);
      renderer.render(scene, camera);
    });
  }
  function fit() {
    const bases = current >= 3 && current < 6 && !exploded;
    theta = .47;
    phi = bases ? .53 : 1.26;
    height = bases ? 5.8 : exploded ? 21 : 15.8;
    distance = bases ? 54 : exploded ? 112 : 88;
    distance *= Math.max(1, .85 / camera.aspect);
    if (current < 3) {
      height = 11;
      distance = Math.min(238, Math.max(109, 143 / camera.aspect));
    }
    draw();
  }
  function zoom(factor) {
    distance = Math.min(240, Math.max(26, distance * factor));
    draw();
  }
  function resize() {
    const {width, height} = $('canvas').getBoundingClientRect();
    if (width <= 0 || height <= 0) return;
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    fit();
  }
  new ResizeObserver(resize).observe($('canvas'));
  resize();
  $('zoomIn').onclick = () => zoom(.84);
  $('zoomOut').onclick = () => zoom(1 / .84);
  $('resetViewBtn').onclick = fit;
  function showModel() {
    halo.visible = false;
    const preview = current !== nextPhase();
    for (const unit of units) {
      const {group, center, phase, installed} = unit;
      // A faint preview of the final silhouette helps orient the first three terraces.
      const outline = current < 3 && phase > 2 && [6, 7, 8, 15, 16, 17, 20].includes(phase);
      group.visible = phase <= current || outline;
      if (!group.visible) continue;
      const solid = (installed && phase <= current) || (preview && phase < current);
      const paint = solid ? materials[phases[phase].tag] : phase !== current ? guide
        : phase < 3 ? terrace : unit === selected ? target : remaining;
      for (const m of group.children) {
        m.material = paint;
        m.castShadow = solid && phase > 2;
        m.receiveShadow = solid;
        m.renderOrder = paint === target ? 2 : paint === remaining ? 1 : paint === terrace ? -1 : 0;
      }
      if (exploded) group.position.set(center[0] * .18, center[1] * .18, 1.3 + phase * .43);
      else group.position.set(0, 0, 0);
      if (unit === selected && phase < 3) {
        halo.position.z = unit.top + group.position.z + .03;
        halo.scale.setScalar(unit.radius);
        halo.visible = true;
      }
    }
    draw();
  }

  const quizzes = {
    '十二檐柱': [
      ['模型有几根金柱？', 'How many inner (jin) columns are there?'],
      [['四根', 'Four'], ['十二根', 'Twelve'], ['二十八根', 'Twenty-eight']], 1,
      ['四根龙井柱、十二根金柱和十二根檐柱，合计二十八根。', 'Four central, twelve inner and twelve outer columns make 28.']
    ],
    '下檐斗栱': [
      ['斗栱在这里起什么作用？', 'What do the brackets support?'],
      [['从柱头向外承托屋檐', 'The projecting eaves'], ['代替柱础', 'The stone bases'], ['悬挂瓦片', 'Individual hanging tiles']], 0,
      ['斗栱在柱头与檐部之间逐层承托。', 'The arms step out from the tops of the columns to support the eaves.']
    ],
    '下檐蓝瓦': [
      ['祈年殿有几重檐？', 'How many tiers of eaves does the hall have?'],
      [['一重', 'One'], ['两重', 'Two'], ['三重', 'Three']], 2,
      ['三重檐依次向上收拢。', 'The three tiers narrow towards the top.']
    ]
  };
  function button(label, handler, cls = '') {
    const el = document.createElement('button');
    el.textContent = label;
    el.className = cls;
    el.onclick = handler;
    return el;
  }
  function quiz(name) {
    const box = $('quiz');
    const question = quizzes[name];
    box.hidden = !question;
    box.replaceChildren();
    if (!question) return;
    const [prompt, choices, correct, reason] = question;
    const answer = answered.get(name);
    const title = document.createElement('strong');
    title.textContent = prompt[lang];
    box.append(title);
    choices.forEach((choice, i) => {
      const className = answer === undefined ? '' : i === correct ? 'correct' : i === answer ? 'wrong' : '';
      box.append(button(choice[lang], () => {
        answered.set(name, i);
        quiz(name);
        box.querySelectorAll('button')[i].focus({preventScroll: true});
      }, className));
    });
    if (answer === undefined) return;
    const info = document.createElement('p');
    info.setAttribute('role', 'status');
    info.textContent = (answer === correct ? text('答对了。', 'Correct. ') : text('再想一想。', 'Try again. ')) + reason[lang];
    box.append(info);
  }

  function scrollInside(parent, node) {
    if (!node) return;
    const box = parent.getBoundingClientRect(), item = node.getBoundingClientRect();
    if (item.top < box.top) parent.scrollTop -= box.top - item.top;
    if (item.bottom > box.bottom) parent.scrollTop += item.bottom - box.bottom;
  }
  function chapters() {
    const list = $('chapters');
    const select = $('mobilePhase');
    list.replaceChildren();
    select.replaceChildren();
    phases.forEach((p, i) => {
      const count = p.units.filter(u => u.installed).length;
      const el = button('', () => {
        go(i);
        list.children[i].focus({preventScroll: true});
      }, 'chapter');
      const num = document.createElement('span'), title = document.createElement('span');
      num.className = 'num';
      num.textContent = pad(i + 1);
      title.textContent = p.title[lang];
      const tally = document.createElement('small');
      tally.textContent = complete(p) ? '✓' : i > nextPhase() ? text('预览', 'Preview') : `${count}/${p.units.length}`;
      el.append(num, title, tally);
      el.classList.toggle('active', current === i);
      el.classList.toggle('done', complete(p));
      if (i === current) el.setAttribute('aria-current', 'step');
      list.append(el);
      select.add(new Option(`${num.textContent} · ${p.title[lang]}${complete(p) ? ' ✓' : i > nextPhase() ? text(' · 预览', ' · Preview') : ''}`, String(i)));
    });
    select.value = String(current);
    scrollInside(list, list.children[current]);
  }
  let dragging = null;
  function clearDrag() {
    dragging = null;
    $('canvas').classList.remove('drop-ready');
  }
  function tray(phase) {
    const box = $('tray');
    box.replaceChildren();
    for (const unit of phase.units) {
      const el = button(unit.label[lang], () => {
        selected = unit;
        refresh();
        box.querySelector('.selected')?.focus({preventScroll: true});
      }, 'part');
      el.disabled = unit.installed;
      el.classList.toggle('done', unit.installed);
      el.classList.toggle('selected', unit === selected);
      el.setAttribute('aria-pressed', String(unit === selected));
      el.draggable = !unit.installed && current === nextPhase();
      el.ondragstart = e => {
        box.querySelector('.selected')?.classList.remove('selected');
        box.querySelector('[aria-pressed=true]')?.setAttribute('aria-pressed', 'false');
        el.classList.add('selected');
        el.setAttribute('aria-pressed', 'true');
        dragging = selected = unit;
        e.dataTransfer.setData('text/plain', String(unit.index));
        e.dataTransfer.effectAllowed = 'copy';
        const badge = document.createElement('div');
        badge.className = 'drag-label';
        badge.textContent = unit.label[lang];
        document.body.append(badge);
        e.dataTransfer.setDragImage(badge, 18, 18);
        setTimeout(() => badge.remove(), 0);
        showModel();
      };
      el.ondragend = () => {
        if (!dragging) return;
        clearDrag();
        if (selected) $('hint').textContent = placeHint();
      };
      box.append(el);
    }
    scrollInside(box, box.querySelector('.selected'));
  }

  let toastTimer;
  function notify(msg = '') {
    clearTimeout(toastTimer);
    $('hint').hidden = Boolean(msg);
    $('toast').textContent = msg;
    if (msg) toastTimer = setTimeout(() => notify(), 2600);
  }
  const placeHint = () => text('点金色安装位，或按「直接安装」· ' + selected.label[lang],
    'Tap the gold target or press Place selected part · ' + selected.label[lang]);
  refresh = () => {
    clearDrag();
    if (error) return;
    notify();
    const stage = phases[current], active = nextPhase();
    const count = stage.units.filter(u => u.installed).length;
    const finished = order.length === units.length;
    if (!selected || selected.installed || selected.phase !== current) {
      selected = stage.units.find(u => !u.installed);
    }
    $('guideBtn').hidden = order.length !== 0 || current !== active;
    $('topProgress').textContent = `${order.length} / ${units.length}`;
    $('bar').style.width = 100 * order.length / units.length + '%';
    $('stageLabel').textContent = `${pad(current + 1)} / ${phases.length}　·　${text(stage.tag, palette[stage.tag][0])}`;
    $('stageTitle').textContent = stage.title[lang];
    $('unitCount').textContent = `${count} / ${stage.units.length}`;
    $('fact').textContent = stage.fact[lang];
    const link = $('question');
    link.hidden = !stage.question;
    if (stage.question) {
      link.href = pageURL('research', '#' + stage.question);
      link.textContent = payload.questions[stage.question][lang] + ' ↗';
    } else link.removeAttribute('href');
    $('placeBtn').disabled = $('finishBtn').disabled = finished || current !== active;
    document.querySelector('.actions').hidden = finished || active !== current;
    $('compareHall').hidden = !finished || active !== current;
    $('completed').hidden = !finished || active !== current;
    $('completedBtn').textContent = exploded ? text('合拢殿体', 'Rejoin the hall')
      : text('分层观察内部结构', 'Separate the layers to look inside');
    $('currentBtn').hidden = current === active;
    $('currentBtn').textContent = finished ? text('查看完整祈年殿', 'Show the complete hall')
      : text('回到第 ' + (active+1) + ' 道工序', 'Resume stage ' + (active+1));
    $('backBtn').disabled = !order.length;
    $('fullBtn').disabled = finished;
    $('explodeBtn').disabled = !order.length;
    $('explodeBtn').setAttribute('aria-pressed', String(exploded));
    $('explodeBtn').textContent = exploded ? text('合拢', 'Rejoin') : text('分层观察', 'Separate');
    $('hint').textContent = current !== active ? text('工序预览 · 拼装进度保留', 'Stage preview · Your build is unchanged')
      : finished ? text('21 道工序已完成！', 'All 21 stages complete!')
      : placeHint();
    chapters();
    tray(stage);
    quiz(stage.title[0]);
    showModel();
  };

  function go(index) {
    if (index !== current) {
      current = index;
      selected = null;
      fit();
    }
    refresh();
  }
  function advance() {
    const previous = current;
    save();
    go(nextPhase());
    if (current !== previous) notify(text('已完成', 'Completed · ') + phases[previous].title[lang]);
  }
  function place(unit) {
    if (!unit || unit.installed) return;
    if (unit.phase !== current || current !== nextPhase()) {
      notify(text('请先完成前面的工序', 'Complete the earlier stages first.'));
      return;
    }
    install(unit);
    advance();
  }
  function undo() {
    if (!order.length) return;
    const u = units[order.pop()];
    u.installed = false;
    if (!order.length) exploded = false;
    save();
    const changed = u.phase !== current;
    current = u.phase;
    selected = u;
    if (changed || !order.length) fit();
    refresh();
    notify(text('已拆下', 'Removed · ') + u.label[lang]);
  }
  $('mobilePhase').onchange = e => go(Number(e.target.value));
  $('currentBtn').onclick = () => go(nextPhase());
  $('placeBtn').onclick = () => place(selected);
  $('guideBtn').onclick = () => place(selected);
  $('finishBtn').onclick = () => {
    if (current !== nextPhase()) return;
    for (const u of phases[current].units) if (!u.installed) install(u);
    advance();
  };
  $('backBtn').onclick = undo;
  $('completedBtn').onclick = () => $('explodeBtn').click();
  $('explodeBtn').onclick = () => {
    exploded = !exploded;
    fit();
    refresh();
  };
  $('fullBtn').onclick = () => {
    for (const u of units) if (!u.installed) install(u);
    save();
    go(phases.length - 1);
    fit();
  };
  $('resetBtn').onclick = () => {
    if (!confirm(text('清除拼装进度，从第一层坛基重新开始？', 'Clear your progress and start at the lower terrace?'))) return;
    for (const unit of units) unit.installed = false;
    order.length = 0;
    exploded = false;
    selected = null;
    answered.clear();
    save();
    go(0);
    fit();
  };

  const ray = new THREE.Raycaster();
  function hitTest(x, y) {
    const r = canvas.getBoundingClientRect();
    ray.setFromCamera({x: (x - r.left) / r.width * 2 - 1, y: -(y - r.top) / r.height * 2 + 1}, camera);
    const intersect = group => ray.intersectObjects(group.map(u => u.group), true)[0];
    const targetHit = intersect(phases[current].units.filter(u => !u.installed));
    const blocker = intersect(units.filter(u => u.installed));
    return {unit: targetHit?.object.userData.unit, blocked: Boolean(targetHit && blocker && blocker.distance < targetHit.distance - .001), blocker};
  }
  function pick(x, y, dragged) {
    if (current !== nextPhase()) {
      notify(text('正在预览，回到当前工序可继续拼装。', 'Preview only. Resume your build to place parts.'));
      return;
    }
    const {unit, blocked, blocker} = hitTest(x, y);
    if (blocked) {
      notify(text('安装位被遮挡，请旋转模型或按「分层观察」；也可直接安装。', 'Target hidden. Rotate or separate the layers, or place directly.'));
      return;
    }
    if (dragged || unit) {
      if (unit && unit === (dragged || selected)) place(unit);
      else notify(text('位置不对，请找金色安装位，或按「直接安装」。', 'Wrong spot. Find the gold target or press Place selected part.'));
    } else if (blocker) {
      notify(text('已装构件不会被点击拆除；需要拆除请按「撤销上一步」。', 'Installed parts stay in place. Use Undo last step to remove one.'));
    }
  }
  const pointers = new Map();
  let moved = false;
  const separation = () => {
    const [a,b] = pointers.values();
    return Math.hypot(a.x - b.x, a.y - b.y);
  };
  function orbit(dx, dy) {
    theta -= dx * .006;
    phi = Math.min(2.65, Math.max(.22, phi + dy * .006));
    draw();
  }
  canvas.onpointerdown = e => {
    if (e.button !== 0) return;
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, {x:e.clientX, y:e.clientY});
    moved = pointers.size > 1;
  };
  canvas.onpointermove = e => {
    const old = pointers.get(e.pointerId);
    if (!old) return;
    const x = e.clientX, y = e.clientY;
    if (pointers.size === 2) {
      const before = separation();
      pointers.set(e.pointerId, {x,y});
      zoom(Math.max(1, before) / Math.max(1, separation()));
    } else if (pointers.size === 1) {
      const dx = x - old.x, dy = y - old.y;
      if (!moved && Math.hypot(dx, dy) < 4) return;
      moved = true;
      orbit(dx, dy);
      pointers.set(e.pointerId, {x,y});
    }
  };
  canvas.onpointerup = e => {
    if (pointers.delete(e.pointerId) && !moved) pick(e.clientX, e.clientY);
  };
  canvas.onlostpointercapture = canvas.onpointercancel = e => pointers.delete(e.pointerId);
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    zoom(Math.exp(e.deltaY * .001));
  }, {passive:false});
  $('canvas').onkeydown = e => {
    const keys = {ArrowLeft: [-18,0], ArrowRight: [18,0], ArrowUp: [0,-18], ArrowDown: [0,18]};
    if (Object.hasOwn(keys, e.key)) orbit(...keys[e.key]);
    else if (e.key === 'Enter') place(selected);
    else return;
    e.preventDefault();
  };
  // Only an active drag from our own tray may change the assembly.
  const canDrop = () => dragging && dragging === selected && !dragging.installed
    && dragging.phase === current && current === nextPhase() && !error;
  $('canvas').ondragover = e => {
    e.preventDefault();
    if (!canDrop()) {
      e.dataTransfer.dropEffect = 'none';
      return;
    }
    const hit = hitTest(e.clientX, e.clientY);
    const valid = hit.unit === dragging && !hit.blocked;
    $('canvas').classList.toggle('drop-ready', valid);
    e.dataTransfer.dropEffect = 'copy';
    $('hint').textContent = valid ? text('松开，安装 ' + dragging.label[lang], 'Release to place ' + dragging.label[lang]) : placeHint();
  };
  $('canvas').ondragleave = () => {
    $('canvas').classList.remove('drop-ready');
    if (canDrop()) $('hint').textContent = placeHint();
  };
  $('canvas').ondrop = e => {
    e.preventDefault();
    if (!canDrop()) return;
    const unit = dragging;
    clearDrag();
    $('hint').textContent = placeHint();
    if (e.dataTransfer.getData('text/plain') === String(unit.index)) pick(e.clientX, e.clientY, unit);
  };
  canvas.addEventListener('webglcontextlost', e => {
    e.preventDefault();
    unavailable('三维视图暂时中断，拼装进度已保存。请重试。', '3D view paused. Your progress is saved. Please retry.');
  });
  canvas.addEventListener('webglcontextrestored', () => {
    error = null;
    for (const el of controls) el.disabled = false;
    $('loading').hidden = true;
    $('loading').classList.remove('failed');
    $('retryBtn').hidden = true;
    refresh();
  });
  refresh();
  $('loading').hidden = true;
})();
