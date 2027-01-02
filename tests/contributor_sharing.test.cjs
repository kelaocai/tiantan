const assert = require("node:assert/strict");
const test = require("node:test");
const {roster, shareData} = require("../docs/atlas/contributors.js");

test("confirmed contribution cards have unique handles, profile IDs and merged PR references", () => {
  assert.equal(new Set(roster.map(p=>p.login)).size, roster.length);
  assert.equal(new Set(roster.map(p=>p.id)).size, roster.length);
  assert.deepEqual(roster.find(p=>p.login==="elevenwd").prs,[32,33,34,35,36,37,38]);
  assert.deepEqual(roster.find(p=>p.login==="Raymond8196").prs,[46,47]);
  for (const p of roster) {
    assert.match(p.login,/^[a-zA-Z0-9-]+$/);
    assert.equal(p.detail.length,2);
    assert.equal(p.role.length,2);
    assert.ok(Number.isInteger(p.id) && p.id>0);
  }
});

test("both languages share the correct canonical person link with X intent, never an inferred X handle", () => {
  for (const p of roster) for (const en of [false,true]) {
    const {title,text,url,intent}=shareData(p,en);
    const target=new URL(url);
    assert.equal(target.origin,"https://kelaocai.github.io");
    assert.equal(target.pathname,"/tiantan/");
    assert.equal(target.searchParams.get("lang"),en?"en":"zh");
    assert.equal(target.hash,"#credit-"+p.login);
    const x=new URL(intent);
    assert.equal(x.origin,"https://twitter.com");
    assert.equal(x.pathname,"/intent/tweet");
    assert.equal(x.searchParams.get("url"),url);
    assert.equal(x.searchParams.get("text"),text);
    assert.ok(text.includes(p.name) && text.includes(p.login));
    assert.ok(!text.includes("@"+p.login));
    assert.ok(title);
  }
});
