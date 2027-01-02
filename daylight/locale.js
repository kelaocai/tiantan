/* Local language preference only. No IP lookup, prompt, cookie or external request. */
(() => {
  "use strict";
  const key = "tiantan.locale.v1";
  const valid = value => value === "zh" || value === "en";
  function browserLanguage(languages, language) {
    const preferred = (languages && languages[0]) || language || "en";
    return /^zh(?:-|_|$)/i.test(preferred) ? "zh" : "en";
  }
  function choose(query, saved, languages, language) {
    if (valid(query)) return query;
    if (valid(saved)) return saved;
    return browserLanguage(languages, language);
  }
  function initial() {
    let saved;
    try { saved = localStorage.getItem(key); } catch { /* Storage may be disabled. */ }
    return choose(new URLSearchParams(location.search).get("lang"), saved, navigator.languages, navigator.language);
  }
  function remember(locale) {
    if (!valid(locale)) return;
    try { localStorage.setItem(key, locale); } catch { /* The explicit URL still works. */ }
  }
  if (typeof module !== "undefined" && module.exports) module.exports = {choose, browserLanguage};
  else window.TIANTAN_LOCALE = {initial, remember};
})();
