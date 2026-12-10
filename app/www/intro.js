// Entry animation: orbits draw around the El Caracol emblem, then the name appears.
// Shown once per browser (localStorage); click, Esc or reduced motion skip it.
(() => {
  const KEY = "upystar-intro-seen";
  const done = () => document.dispatchEvent(new Event("upystar:intro-done"));
  if (localStorage.getItem(KEY) || matchMedia("(prefers-reduced-motion: reduce)").matches) {
    window.upystarIntroDone = true;
    return;
  }
  const el = document.createElement("div");
  el.className = "intro";
  el.setAttribute("role", "presentation");
  el.innerHTML = `
    <svg class="intro-orbits" viewBox="0 0 560 560" aria-hidden="true">
      <ellipse cx="280" cy="280" rx="260" ry="70" transform="rotate(-18 280 280)" stroke="#0EA5E9"/>
      <ellipse cx="280" cy="280" rx="230" ry="95" transform="rotate(24 280 280)" stroke="#0EA5E9" stroke-opacity=".5" style="animation-delay:.2s"/>
      <ellipse cx="280" cy="280" rx="270" ry="50" transform="rotate(-4 280 280)" stroke="#D97706" style="animation-delay:.4s"/>
    </svg>
    <div class="intro-mark">
      <img src="img/logo-caracol.svg" alt="">
      <div class="intro-word">UPY STAR</div>
      <div class="intro-sub">OBSERVATORIO SATELITAL · CLUB DE RADIOASTRONOMÍA UPY</div>
    </div>
    <div class="intro-skip">clic o Esc para saltar</div>`;
  document.body.appendChild(el);

  let closed = false;
  function close() {
    if (closed) return;
    closed = true;
    localStorage.setItem(KEY, "1");
    el.classList.add("out");
    setTimeout(() => { el.remove(); window.upystarIntroDone = true; done(); }, 600);
    removeEventListener("keydown", onKey);
  }
  const onKey = e => { if (e.key === "Escape") close(); };
  el.addEventListener("click", close);
  addEventListener("keydown", onKey);
  setTimeout(close, 3600);
})();
