// Page motion: the hero globe recedes as you scroll; each block reveals once and its data
// unfolds (bars grow, curves draw, numbers count up); refreshed outputs ease in instead of
// blinking; mascots "talk" when their line changes; Lu'um's live km counter.
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const NUM = /-?\d[\d,]*(\.\d+)?/;
  const COUNTED = ".kpi-value, .fact-big, .globe-big, .stat-big";

  // Animate the first number inside `el` from `from` to its current value.
  function countUp(el, from) {
    const m = el.textContent.match(NUM);
    if (!m || from === undefined || still) return;
    const to = parseFloat(m[0].replace(/,/g, "")), dec = (m[1] || "").length - 1;
    if (from === to) return;
    const head = el.textContent.slice(0, m.index), tail = el.textContent.slice(m.index + m[0].length);
    const t0 = performance.now(), D = 900;
    (function step(t) {
      const k = Math.min(1, (t - t0) / D), e = 1 - Math.pow(1 - k, 3);
      el.textContent = head + (from + (to - from) * e).toFixed(Math.max(0, dec)) + tail;
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }

  // Unfold a block's data the first time it is seen.
  function unfold(block) {
    if (still) return;
    block.querySelectorAll(".bars .point path").forEach((p, i) => { p.style.transitionDelay = `${120 + i * 45}ms`; });
    block.querySelectorAll(".scatterlayer .js-line").forEach(p => {
      const L = p.getTotalLength ? p.getTotalLength() : 0;
      if (!L) return;
      p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
      p.getBoundingClientRect(); // commit the start state before transitioning
      p.style.transition = "stroke-dashoffset 1.6s cubic-bezier(.3,.7,.2,1)"; p.style.strokeDashoffset = 0;
      setTimeout(() => { p.style.strokeDasharray = ""; p.style.transition = ""; }, 1800);
    });
    block.querySelectorAll(COUNTED).forEach(el => countUp(el, 0));
  }

  const show = el => { if (!el.classList.contains("in")) { el.classList.add("in"); unfold(el); } };
  const io = new IntersectionObserver(entries => {
    for (const e of entries) if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
  }, { threshold: 0.08 });
  function watch() {
    document.querySelectorAll(".panel-section > *:not(.reveal)").forEach(el => {
      el.classList.add("reveal");
      still ? el.classList.add("in") : io.observe(el);
    });
  }
  watch();

  // Hero progress (0 at the top, 1 once the globe has scrolled away) drives its zoom and fade.
  // Blocks jumped over (nav links, tour) are shown so nothing stays hidden above the viewport.
  const hero = document.querySelector(".hero");
  addEventListener("scroll", () => {
    if (hero && !still) hero.style.setProperty("--hero-p", Math.min(1, scrollY / (hero.offsetHeight || 1)).toFixed(3));
    document.querySelectorAll(".reveal:not(.in)").forEach(el => { if (el.getBoundingClientRect().bottom < 0) show(el); });
  }, { passive: true });

  // Refreshes: remember numbers before the update, then count to the new value.
  const keyOf = el => el.closest("[id]")?.id + "|" + [...el.parentNode.children].indexOf(el);
  const store = {};
  $(document).on("shiny:value", e => {
    const out = e.target;
    out.querySelectorAll(COUNTED).forEach(el => {
      const m = el.textContent.match(NUM);
      if (m) store[keyOf(el)] = parseFloat(m[0].replace(/,/g, ""));
    });
    requestAnimationFrame(() => {
      out.classList.remove("updated"); void out.offsetWidth; out.classList.add("updated");
      const block = out.closest(".reveal");
      if (block && block.classList.contains("in")) out.querySelectorAll(COUNTED).forEach(el => countUp(el, store[keyOf(el)]));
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
