// Theme picker: a two-tone dot at the end of the nav opens a menu of themes.
// The head script in each page applies the saved theme before first paint; this adds the picker.
(function () {
  var THEMES = [
    { id: "tech", name: "Circuit", main: "#2e6aff", accent: "#ffb020", display: "'Lexend', system-ui, sans-serif" },
    { id: "midnight", name: "Midnight", main: "#5b8cff", accent: "#ffb020", flip: true, display: "'Space Grotesk', system-ui, sans-serif" },
    { id: "snowfall", name: "Snowfall", main: "#c8102e", accent: "#1f7a4d", display: "'Fredoka', system-ui, sans-serif" },
    { id: "webslinger", name: "Webslinger", main: "#d62828", accent: "#1d4ed8", display: "'Bangers', cursive" },
    { id: "victory-lap", name: "Victory Lap", main: "#e10600", accent: "#ffcc00", display: "'Racing Sans One', cursive" },
    { id: "tide-pool", name: "Tide Pool", main: "#1f7a8c", accent: "#f4a261", display: "'Pacifico', cursive" }
  ];
  var FONTS_HREF = "https://fonts.googleapis.com/css2?family=Lexend:wght@400;600;800&family=Space+Grotesk:wght@400;600;700" +
    "&family=Fredoka:wght@400;600;700&family=Bangers&family=Racing+Sans+One&family=Pacifico&display=swap";

  var nav = document.querySelector(".nav");
  if (!nav) return;
  var root = document.documentElement;

  var dot = document.createElement("button");
  dot.type = "button";
  dot.className = "theme-dot";
  dot.setAttribute("aria-label", "Themes");
  dot.setAttribute("aria-haspopup", "true");
  dot.setAttribute("aria-expanded", "false");

  var menu = document.createElement("div");
  menu.className = "theme-menu";
  menu.setAttribute("role", "menu");
  menu.setAttribute("aria-label", "Themes");
  menu.hidden = true;
  var title = document.createElement("div");
  title.className = "theme-menu-title";
  title.textContent = "Themes";
  title.setAttribute("aria-hidden", "true");
  menu.appendChild(title);

  var rows = THEMES.map(function (t) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "theme-opt";
    b.setAttribute("role", "menuitemradio");
    b.setAttribute("aria-checked", "false");
    b.tabIndex = -1;
    b.dataset.id = t.id;
    var bub = document.createElement("i");
    bub.className = "theme-bubble";
    bub.setAttribute("aria-hidden", "true");
    var left = t.flip ? t.accent : t.main, right = t.flip ? t.main : t.accent;
    bub.style.background = "conic-gradient(" + left + " 0 50%, " + right + " 50% 100%)";
    var label = document.createElement("span");
    label.textContent = t.name;
    label.style.fontFamily = t.display;
    b.appendChild(bub);
    b.appendChild(label);
    b.addEventListener("click", function () { pick(t.id); });
    menu.appendChild(b);
    return b;
  });

  nav.appendChild(dot);
  nav.appendChild(menu);

  function current() {
    var a = root.getAttribute("data-theme");
    return THEMES.some(function (t) { return t.id === a; }) ? a : "tech";
  }

  function sync() {
    var c = current();
    rows.forEach(function (r) { r.setAttribute("aria-checked", String(r.dataset.id === c)); });
  }

  var fontsAdded = false;
  function addFonts() {
    if (fontsAdded) return;
    fontsAdded = true;
    var l = document.createElement("link");
    l.rel = "stylesheet";
    l.href = FONTS_HREF;
    document.head.appendChild(l);
  }

  function isOpen() { return !menu.hidden; }

  function open() {
    addFonts();
    sync();
    menu.hidden = false;
    dot.setAttribute("aria-expanded", "true");
    focusRow(rows.filter(function (r) { return r.getAttribute("aria-checked") === "true"; })[0] || rows[0]);
  }

  function close(refocus) {
    menu.hidden = true;
    dot.setAttribute("aria-expanded", "false");
    if (refocus) dot.focus();
  }

  function focusRow(r) {
    rows.forEach(function (x) { x.tabIndex = x === r ? 0 : -1; });
    r.focus();
  }

  function pick(id) {
    root.setAttribute("data-theme", id);
    var link = document.getElementById("theme-css");
    if (id === "tech") {
      if (link) link.remove();
    } else {
      if (!link) {
        link = document.createElement("link");
        link.rel = "stylesheet";
        link.id = "theme-css";
        document.head.appendChild(link);
      }
      link.href = "/themes/" + id + ".css";
    }
    try { localStorage.setItem("theme", id); } catch (e) { /* storage blocked: the pick still applies to this page */ }
    sync();
    close(true);
  }

  dot.addEventListener("click", function () { if (isOpen()) close(false); else open(); });
  dot.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown" && !isOpen()) { e.preventDefault(); open(); }
  });

  menu.addEventListener("keydown", function (e) {
    var i = rows.indexOf(document.activeElement);
    if (e.key === "ArrowDown") { e.preventDefault(); focusRow(rows[(i + 1) % rows.length]); }
    else if (e.key === "ArrowUp") { e.preventDefault(); focusRow(rows[(i - 1 + rows.length) % rows.length]); }
    else if (e.key === "Home") { e.preventDefault(); focusRow(rows[0]); }
    else if (e.key === "End") { e.preventDefault(); focusRow(rows[rows.length - 1]); }
    else if (e.key === "Tab") { close(false); }
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && isOpen()) { e.preventDefault(); close(true); }
  });
  document.addEventListener("click", function (e) {
    if (isOpen() && !menu.contains(e.target) && !dot.contains(e.target)) close(false);
  });

  sync();
})();
