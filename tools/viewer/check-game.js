// Start on /assemble/ and run playwright-cli run-code --filename=tools/viewer/check-game.js.
// A separate context keeps the player's browser profile and progress intact.
async page => {
  const base = page.url().split(/[?#]/)[0];
  if (!/^https?:/.test(base)) throw new Error('Open the staged game over HTTP');
  const ctx = await page.context().browser().newContext({viewport: {width: 1366, height: 900}});
  const tab = await ctx.newPage();
  const errors = [];
  const check = (ok, reason) => { if (!ok) throw new Error(reason); };
  const el = id => tab.locator('#' + id);
  const click = id => el(id).click();
  const ready = async () => {
    await tab.locator('#canvas canvas').waitFor();
    await el('loading').waitFor({state: 'hidden'});
    await tab.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  };
  const progress = async n => check(await el('topProgress').innerText() === n + ' / 184', 'Expected ' + n);
  const chapters = tab.locator('#chapters button');
  const step = n => chapters.nth(n - 1).click();
  // External text drags must never act like parts or overwrite stage hints.
  const externalDrag = async () => {
    const hint = await el('hint').innerText();
    await el('canvas').evaluate(node => {
      const dataTransfer = new DataTransfer();
      dataTransfer.setData('text/plain', '0');
      const {left, top, width, height} = node.getBoundingClientRect();
      for (const type of ['dragover', 'dragleave', 'drop']) {
        node.dispatchEvent(new DragEvent(type, {
          dataTransfer, clientX: left + width / 2, clientY: top + height * .65, cancelable: true
        }));
      }
    });
    check(!errors.length, errors.join('\n'));
    check(await el('hint').innerText() === hint, 'Drag changed the stage hint');
  };
  let requestedFilm = false;
  tab.on('pageerror', error => errors.push(error.message));
  tab.on('dialog', dialog => dialog.accept());
  tab.on('request', req => {
    if (req.url().includes('construction.mp4')) requestedFilm = true;
  });
  try {
    await tab.goto(base);
    await ready();
    check(await tab.locator('html').getAttribute('lang') === 'en', 'Default language');
    check(await chapters.count() === 21, 'Stages');
    check(!requestedFilm, 'Unexpected video preload');
    await progress(0);
    check(await el('guideBtn').isVisible(), 'First-step guide');
    await click('guideBtn');
    await progress(1);
    check(!(await el('guideBtn').isVisible()), 'Guide disappears after first placement');
    await click('backBtn');
    await progress(0);
    await externalDrag();
    await progress(0);
    await step(13);
    await externalDrag();
    check(await el('placeBtn').isDisabled(), 'Out-of-order installation');
    check((await el('question').getAttribute('href')).endsWith('lang=en#QN-004'), 'Bracket question');
    await click('currentBtn');

    const canvas = tab.locator('#canvas canvas');
    const box = await canvas.boundingBox();
    const target = {x: box.width * .5, y: box.height * .65};
    await canvas.click({position: target});
    await progress(1);
    await click('backBtn');
    await progress(0);
    await tab.locator('.part').first().dragTo(canvas, {targetPosition: target});
    await progress(1);
    await tab.reload();
    await ready();
    await progress(1);
    await click('language');
    check(await el('stageTitle').innerText() === '第二层坛基', 'Preserve stage on language switch');
    await el('canvas').press('Enter');
    await progress(2);
    check((await el('question').getAttribute('href')).endsWith('lang=zh#QN-001'), 'Terrace question');
    await click('placeBtn');
    await tab.locator('.part').nth(2).click();
    await click('placeBtn');
    await progress(4);
    check((await el('tray').locator('.selected').innerText()).endsWith('01'), 'Next gold target');
    await click('finishBtn');
    await progress(7);
    await click('backBtn');
    await progress(6);
    await click('resetBtn');

    // Exercise every step in order, including the last part in each ring.
    for (let n = 0; n < 184; n += 8) {
      await tab.evaluate(() => {
        for (let i = 0; i < 8; i++) document.querySelector('#placeBtn').click();
      });
      await progress(n+8);
    }
    await click('explodeBtn');
    check(await el('explodeBtn').getAttribute('aria-pressed') === 'true', 'Separate');
    await click('backBtn');
    await progress(183);
    await click('fullBtn');
    await progress(184);
    await externalDrag();
    let hitInstalled = false;
    for (const y of [.55, .65, .75]) {
      for (const x of [.4, .5, .6]) {
        await canvas.click({position: {x: box.width * x, y: box.height * y}});
        if ((await el('toast').innerText()).includes('已装构件')) hitInstalled = true;
      }
    }
    check(hitInstalled, 'Expected a click on installed geometry');
    await progress(184);
    check(await el('completed').isVisible(), 'Completion call to action');
    await click('completedBtn');
    check(await el('explodeBtn').getAttribute('aria-pressed') === 'false', 'Completion action toggles layers');
    await step(13);
    await externalDrag();
    await tab.locator('#quiz button').first().click();
    check(await tab.locator('#quiz .correct').count() === 1, 'Quiz');
    await step(16);
    check((await el('question').getAttribute('href')).endsWith('#QN-003'), 'Roof question');
    await step(20);
    check((await el('question').getAttribute('href')).endsWith('#QN-006'), 'Ceiling question');
    await progress(184);

    await click('watchBtn');
    await tab.waitForFunction(() => document.getElementById('film').currentTime > .1);
    const duration = await el('film').evaluate(v => { v.pause(); return v.duration; });
    check(requestedFilm && Math.abs(duration - 24) < .05, '24 s film');
    await tab.locator('#cues button').nth(2).click();
    await tab.waitForFunction(() => Math.abs(document.getElementById('film').currentTime - 10) < .1);
    await click('relatedBtn');
    check(await el('stageTitle').innerText() === '下檐斗栱', 'Film to stage');
    check(await el('film').evaluate(v => v.paused), 'Film still playing');
    await progress(184);
    await click('resetBtn');
    await progress(0);

    await tab.setViewportSize({width: 390, height: 844});
    await tab.goto(base + '?lang=zh&watch=1');
    await ready();
    check(await el('movie').isVisible(), 'Direct link to film');
    await tab.keyboard.press('Escape');
    await el('movie').waitFor({state:'hidden'});
    await tab.waitForURL(url => !url.searchParams.has('watch'));
    await el('mobilePhase').selectOption('12');
    await click('currentBtn');
    await click('placeBtn');
    await progress(1);
    check(await tab.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Mobile overflow');
    check(!errors.length, errors.join('\n'));
    return {units: 184, stages: 21, duration, questions: 4, mobile: true};
  } finally {
    await ctx.close();
  }
}
