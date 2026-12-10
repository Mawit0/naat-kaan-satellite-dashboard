// Page background: three parallax star layers drifting slowly, with a soft twinkle.
(() => {
  const canvas = document.createElement("canvas");
  canvas.id = "starfield";
  document.body.prepend(canvas);
  const ctx = canvas.getContext("2d");
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const LAYERS = [ // px per minute, size, density per 10k px², colour
    { speed: 8, r: 0.6, n: 1.2, color: "241,245,249" },
    { speed: 16, r: 1.0, n: 0.5, color: "241,245,249" },
    { speed: 32, r: 1.5, n: 0.12, color: "125,211,252" },
  ];
  let stars = [], W = 0, H = 0;

  function resize() {
    const dpr = window.devicePixelRatio || 1;
    W = innerWidth; H = innerHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    canvas.style.width = W + "px"; canvas.style.height = H + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    stars = LAYERS.flatMap(l => Array.from({ length: Math.round(W * H / 1e4 * l.n) }, () => ({
      l, x: Math.random() * W, y: Math.random() * H, phase: Math.random() * 6.28,
    })));
  }
  addEventListener("resize", resize);
  resize();

  let last = performance.now();
  function frame(t) {
    const dt = (t - last) / 60000; last = t;
    ctx.clearRect(0, 0, W, H);
    for (const s of stars) {
      s.x = (s.x - s.l.speed * dt + W) % W;
      const a = still ? 0.7 : 0.45 + 0.35 * Math.sin(t / 900 + s.phase);
      ctx.fillStyle = `rgba(${s.l.color},${a})`;
      ctx.beginPath(); ctx.arc(s.x, s.y, s.l.r, 0, 6.29); ctx.fill();
    }
    if (!still) requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
