// Enhances every .window: tab selection, keyboard movement, full-screen link, reset.
for (const win of document.querySelectorAll(".window")) {
  const frame = win.querySelector("iframe");
  const tabs = [...win.querySelectorAll('[role="tab"]')];
  const root = win.parentElement || document;
  const open = root.querySelector("[data-window-open]");
  const reset = root.querySelector("[data-window-reset]");
  const panel = frame && frame.closest('[role="tabpanel"]');
  if (!frame || !tabs.length) continue;

  function select(tab, focus) {
    for (const t of tabs) {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
    }
    frame.title = "Wedding RSVP demo, " + tab.textContent.trim().toLowerCase();
    frame.src = tab.getAttribute("href");
    if (open) open.href = tab.getAttribute("href");
    if (panel) panel.setAttribute("aria-labelledby", tab.id);
    if (focus) tab.focus();
  }

  // Static markup is plain links; selection and roving tabindex start here.
  tabs.forEach((t) => {
    const on = t === tabs[0];
    t.setAttribute("aria-selected", String(on));
    t.tabIndex = on ? 0 : -1;
  });

  tabs.forEach((tab, i) => {
    tab.addEventListener("click", (e) => {
      e.preventDefault();
      select(tab, false);
    });
    tab.addEventListener("keydown", (e) => {
      let next = null;
      if (e.key === " ") {
        e.preventDefault();
        select(tab, false);
        return;
      }
      if (e.key === "ArrowRight") next = tabs[(i + 1) % tabs.length];
      else if (e.key === "ArrowLeft") next = tabs[(i - 1 + tabs.length) % tabs.length];
      else if (e.key === "Home") next = tabs[0];
      else if (e.key === "End") next = tabs[tabs.length - 1];
      if (next) {
        e.preventDefault();
        select(next, true);
      }
    });
  });

  if (reset) {
    reset.hidden = false;
    reset.addEventListener("click", () => {
      try {
        localStorage.removeItem(win.dataset.storageKey);
      } catch (err) {
        // Storage can be blocked; still reload the frame.
      }
      frame.src = frame.src;
    });
  }
}
