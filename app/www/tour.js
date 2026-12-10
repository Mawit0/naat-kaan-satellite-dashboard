// First-visit guided tour: the mascots walk the member through the four sections.
// Runs once (localStorage) after the intro; "Repetir tour" in the top bar restarts it.
(() => {
  const KEY = "upystar-tour-done";
  const STEPS = [
    { target: "#inicio", who: "xook", name: "Xook",
      msg: "¡Hola! Soy Xook, un CubeSat. Esta es la Tierra en vivo: el punto verde es la UPY y cada ícono es un satélite del club moviéndose ahora mismo." },
    { target: "#ahora", who: "xook", name: "Xook",
      msg: "En Ahora te cuento qué hay sobre nosotros en este momento y cuál es tu próxima oportunidad." },
    { target: "#ventanas", who: "xook", name: "Xook",
      msg: "En Ventanas ves las próximas 48 horas: azul es radio y ámbar es foto. Filtra por actividad o satélite." },
    { target: "#preparate", who: "ek", name: "Ek'",
      msg: "Soy Ek'. Elige una pasada y te digo hacia dónde apuntar, a qué altura y cuánto tiempo tienes." },
    { target: "#aprende", who: "luum", name: "Lu'um",
      msg: "Soy Lu'um. Aquí entiendes por qué los satélites pasan cuando pasan: altura, periodo e inclinación." },
    { target: ".topbar", who: "xook", name: "Xook",
      msg: "Los datos se actualizan solos cada minuto (mira la pastilla verde). Puedes repetir este tour cuando quieras." },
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
        <div><div class="tour-step">PASO ${n + 1} DE ${STEPS.length}</div><strong>${s.name}</strong></div></div>
      <p class="tour-msg">${s.msg}</p>
      <div class="tour-foot">
        <div class="tour-dots">${STEPS.map((_, k) => `<span class="${k === n ? "on" : ""}"></span>`).join("")}</div>
        <div class="tour-actions">
          ${last ? "" : '<button type="button" class="btn-ghost" data-act="skip">Saltar tour</button>'}
          <button type="button" class="btn-primary-star" data-act="next">${n === 0 ? "Empezar" : last ? "Terminar" : "Siguiente"}</button>
        </div>
      </div>`;
    card.querySelector('[data-act="next"]').focus();
  }

  function start() {
    clear();
    dim = Object.assign(document.createElement("div"), { className: "tour-dim" });
    card = Object.assign(document.createElement("div"), { className: "tour-card" });
    card.setAttribute("role", "dialog");
    card.setAttribute("aria-label", "Tour guiado");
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
