const assert=require("node:assert/strict");
const test=require("node:test");
const {choose,browserLanguage}=require("../docs/atlas/locale.js");
test("explicit shared language wins over stored preference and browser",()=>{
  assert.equal(choose("zh","en",["en-US"]),"zh");
  assert.equal(choose("en","zh",["zh-CN"]),"en");
});
test("manual preference is remembered, otherwise supported browser language is selected",()=>{
  assert.equal(choose(null,"zh",["en-US"]),"zh");
  assert.equal(choose(null,"en",["zh-CN"]),"en");
  for(const l of ["zh-CN","zh-HK","zh-TW","ZH-hant","zh"])assert.equal(browserLanguage([l]),"zh");
  for(const l of ["ja-JP","fr-FR","en-US","de-DE"])assert.equal(browserLanguage([l]),"en");
  assert.equal(choose("nonsense",null,[],"zh-CN"),"zh");
  assert.equal(choose(null,null,[],null),"en");
});
