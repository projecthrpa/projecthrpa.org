/* Language suggestion for projecthrpa.org.
 *
 * On the English page only: if the visitor's browser lists Arabic, Chinese
 * (Simplified), French, Russian or Spanish before English, show one line in
 * that language offering their version, plus a button to stay in English.
 * It never redirects. Choosing English anywhere (this button, the language
 * menu, or the "read it in English" link on a translated page) is remembered
 * on the visitor's own device, so they aren't asked again.
 * Nothing leaves the device. With JavaScript off, nothing appears.
 */
(function () {
  "use strict";

  var KEY = "hrpa-lang";

  var OFFERS = {
    ar: { path: "ar/", dir: "rtl", text: "هذه الصفحة متاحة أيضًا بالعربية.", go: "القراءة بالعربية", stay: "البقاء على الإنجليزية" },
    zh: { path: "zh/", dir: "ltr", text: "本页也有中文版。", go: "阅读中文版", stay: "继续看英文版" },
    fr: { path: "fr/", dir: "ltr", text: "Cette page existe aussi en français.", go: "Lire en français", stay: "Rester en anglais" },
    ru: { path: "ru/", dir: "ltr", text: "Эта страница есть и на русском.", go: "Читать на русском", stay: "Остаться на английском" },
    es: { path: "es/", dir: "ltr", text: "Esta página también está en español.", go: "Leer en español", stay: "Seguir en inglés" }
  };

  function load() {
    try { return window.localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function save(value) {
    try { window.localStorage.setItem(KEY, value); } catch (e) { /* private window: just ask again next time */ }
  }

  // Remember an explicit choice of English from any link to the English page.
  document.addEventListener("click", function (event) {
    var link = event.target.closest ? event.target.closest('a[hreflang="en"]') : null;
    if (link) save("en");
  });

  if (document.documentElement.lang !== "en" || load() === "en") return;

  // The first of our five languages that the visitor ranks above English, if any.
  function pick(preferred) {
    for (var i = 0; i < preferred.length; i++) {
      var tag = String(preferred[i]).toLowerCase();
      var base = tag.split("-")[0];
      if (base === "en") return null;
      if (base === "zh") {
        // The Chinese page is Simplified; Traditional settings (zh-TW, zh-HK, zh-Hant) are skipped.
        if (tag === "zh" || /^zh-(cn|sg|hans)\b/.test(tag)) return "zh";
        continue;
      }
      if (OFFERS.hasOwnProperty(base)) return base;
    }
    return null;
  }

  var preferred = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
  var code = pick(preferred);
  if (!code) return;
  var offer = OFFERS[code];

  var box = document.createElement("aside");
  box.className = "suggest";
  box.lang = code === "zh" ? "zh-Hans" : code;
  box.dir = offer.dir;
  box.setAttribute("aria-label", offer.text);

  var p = document.createElement("p");
  p.textContent = offer.text;

  var go = document.createElement("a");
  go.className = "suggest__go";
  go.href = offer.path;
  go.hreflang = box.lang;
  go.textContent = offer.go;

  var stay = document.createElement("button");
  stay.type = "button";
  stay.className = "suggest__stay";
  stay.textContent = offer.stay;
  stay.addEventListener("click", function () {
    save("en");
    box.remove();
  });

  box.append(p, go, stay);
  var bar = document.querySelector(".topbar");
  if (bar) bar.after(box);
})();
