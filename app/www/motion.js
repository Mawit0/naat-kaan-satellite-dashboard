// Page motion: sections reveal on scroll, refreshed outputs ease in instead of blinking,
// numbers count to their new value, mascots "talk" when their line changes, live km counter.
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Reveal each block of a section the first time it scrolls into view.
  const io = new IntersectionObserver(entries => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
  }, { threshold: 0.12 });
  const watch = () => document.querySelectorAll(".panel-section > *:not(.reveal)").forEach(el => {
    el.classList.add("reveal");
    still ? el.classList.add("in") : io.observe(el);
  });
  watch();

  // Count a number from its previous value to the new one ("-29°" → "-31°", "16" → "18").
  const NUM = /-?\d[\d,]*(\.\d+)?/;
  const prev = new WeakMap();
  function countUp(el, from) {
    const m = el.textContent.match(NUM);
    if (!m || from === undefined || still) return;
    const to = parseFloat(m[0].replace(/,/g, "")), dec = (m[1] || "").length - 1;
    if (from === to) return;
    const [head, tail] = [el.textContent.slice(0, m.index), el.textContent.slice(m.index + m[0].length)];
    const t0 = performance.now(), D = 700;
    (function step(t) {
      const k = Math.min(1, (t - t0) / D), e = 1 - Math.pow(1 - k, 3);
      el.textContent = head + (from + (to - from) * e).toFixed(Math.max(0, dec)) + tail;
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }
  const keyOf = el => el.closest("[id]")?.id + "|" + [...el.parentNode.children].indexOf(el);
  const store = {};
  function remember(root) {
    root.querySelectorAll(".kpi-value, .fact-big, .globe-big").forEach(el => {
      const m = el.textContent.match(NUM);
      if (m) store[keyOf(el)] = parseFloat(m[0].replace(/,/g, ""));
    });
  }

  $(document).on("shiny:value", e => {
    const out = e.target;
    remember(out); // values before the update
    requestAnimationFrame(() => {
      out.classList.remove("updated"); void out.offsetWidth; out.classList.add("updated");
      out.querySelectorAll(".kpi-value, .fact-big, .globe-big").forEach(el => countUp(el, store[keyOf(el)]));
      const talker = out.closest(".narrator");
      if (talker) { talker.classList.remove("talking"); void talker.offsetWidth; talker.classList.add("talking"); }
      watch();
    });
  });

  // Live distance counters (Lu'um's fact): km travelled since the page opened.
  const opened = performance.now();
  setInterval(() => {
    document.querySelectorAll(".live-km").forEach(el => {
      el.textContent = Math.round(parseFloat(el.dataset.kms) * (performance.now() - opened) / 1000).toLocaleString("es-MX");
    });
  }, still ? 1000 : 100);
})();
