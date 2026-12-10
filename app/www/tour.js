// First-visit guided tour: the mascots walk the member through the four sections.
// Runs once (localStorage) after the intro; "Replay tour" in the top bar restarts it.
(() => {
  const KEY = "upystar-tour-done";
  const STEPS = [
    { target: "#inicio", who: "xook", name: "Xook",
      msg: "Hi! I'm Xook, a CubeSat. This is the live Earth: the green dot is the UPY and every icon is one of the six satellites the club studies, moving right now." },
    { target: "#ahora", who: "xook", name: "Xook",
      msg: "In Now, the radar shows what is above us right now and when your next chance comes." },
    { target: "#ventanas", who: "xook", name: "Xook",
      msg: "In Windows you see the next 48 hours: blue is radio and amber is photo. Filter by activity or satellite." },
    { target: "#preparate", who: "ek", name: "Ek'",
      msg: "I'm Ek'. Pick a pass and I'll tell you where to point, how high, and how much time you have." },
    { target: "#aprende", who: "luum", name: "Lu'um",
      msg: "I'm Lu'um. Here you'll see why satellites pass when they do: altitude, period and inclination." },
    { target: ".topbar", who: "xook", name: "Xook",
      msg: "Data refreshes by itself every minute (watch the green pill). You can replay this tour any time." },
  ];
  let i = 0, card = null, dim = null, lit = null;

  function clear() {
    lit?.classList.remove("tour-target");
    card?.remove(); dim?.remove();
    card = dim = lit = null;
    removeEventListener("keydown", onKey);
  }
  function finish() { localStorage.setItem(KEY, "1"); clear(); }
  const onKey = e => {
    if (e.key === "Escape") finish();
    if (e.key === "ArrowRight") next();
  };
  function next() { i < STEPS.length - 1 ? show(i + 1) : finish(); }

  function show(n) {
    i = n;
    const s = STEPS[n];
    lit?.classList.remove("tour-target");
    lit = document.querySelector(s.target);
    if (lit) {
      lit.classList.add("tour-target");
      lit.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    }
    const last = n === STEPS.length - 1;
    card.innerHTML = `
      <div class="tour-head"><img src="img/${s.who}.svg?v=2" alt="">
        <div><div class="tour-step">STEP ${n + 1} OF ${STEPS.length}</div><strong>${s.name}</strong></div></div>
      <p class="tour-msg">${s.msg}</p>
      <div class="tour-foot">
        <div class="tour-dots">${STEPS.map((_, k) => `<span class="${k === n ? "on" : ""}"></span>`).join("")}</div>
        <div class="tour-actions">
          ${last ? "" : '<button type="button" class="btn-ghost" data-act="skip">Skip tour</button>'}
          <button type="button" class="btn-primary-star" data-act="next">${n === 0 ? "Start" : last ? "Finish" : "Next"}</button>
        </div>
      </div>`;
    card.querySelector('[data-act="next"]').focus();
  }

  function start() {
    clear();
    dim = Object.assign(document.createElement("div"), { className: "tour-dim" });
    card = Object.assign(document.createElement("div"), { className: "tour-card" });
    card.setAttribute("role", "dialog");
    card.setAttribute("aria-label", "Guided tour");
    card.addEventListener("click", e => {
      const act = e.target.dataset.act;
      if (act === "next") next();
      if (act === "skip") finish();
    });
    dim.addEventListener("click", finish);
    document.body.append(dim, card);
    addEventListener("keydown", onKey);
    show(0);
  }

  document.getElementById("tour-replay")?.addEventListener("click", start);
  if (!localStorage.getItem(KEY)) {
    // Wait for the intro (if any) and for Shiny to render the first data.
    const go = () => setTimeout(start, 900);
    window.upystarIntroDone ? go() : document.addEventListener("upystar:intro-done", go, { once: true });
  }
})();
