// Live globe (hero): d3 orthographic Earth + the studied satellites moving in real time.
// The server sends sampled tracks every minute; the browser interpolates by clock time.
(() => {
  const C = {
    ocean: "#0B1B36", land: "#1E3A5F", coast: "#3B5B85", grid: "rgba(241,245,249,.07)",
    radio: "#0EA5E9", visible: "#D97706", live: "#10B981", text: "#F1F5F9", muted: "#94A3B8",
  };
  const RAD = Math.PI / 180;
  const FOOTPRINT_DEG = 12.5; // UPY reach for a 420 km orbit above 10° elevation
  const LAND_URL = "https://cdn.jsdelivr.net/npm/world-atlas@2/land-110m.json";
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const host = document.getElementById("globe");
  const canvas = document.createElement("canvas");
  host.appendChild(canvas);
  const ctx = canvas.getContext("2d");

  let land = null, data = null, W = 0, H = 0, R = 0, cx = 0, cy = 0;
  const HOME = [-88, 15]; // [lon, lat] at the centre of the disc: the UPY region
  let view = HOME.slice(), draggedAt = -1e9;
  const projection = d3.geoOrthographic().clipAngle(90);
  const path = d3.geoPath(projection, ctx);

  fetch(LAND_URL).then(r => r.json()).then(t => { land = topojson.feature(t, t.objects.land); });
  Shiny.addCustomMessageHandler("globe-tracks", msg => { data = msg; });

  function resize() {
    const dpr = window.devicePixelRatio || 1;
    W = host.clientWidth; H = host.clientHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    canvas.style.width = W + "px"; canvas.style.height = H + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    R = Math.min(W, H) * 0.42; cy = H / 2;
    cx = W > 900 ? W * 0.6 : W / 2; // leave room for the headline on wide screens
  }
  new ResizeObserver(resize).observe(host);

  // Drag to spin the globe.
  d3.select(canvas).call(d3.drag().on("drag", e => {
    view = [view[0] - e.dx * 0.3, Math.max(-80, Math.min(80, view[1] + e.dy * 0.3))];
    draggedAt = performance.now();
  }));

  // Screen position of a point at `r` Earth radii; z < 0 means the far side.
  function project(lat, lon, r) {
    const [l0, p0] = [view[0] * RAD, view[1] * RAD];
    const [la, lo] = [lat * RAD, lon * RAD];
    const x = Math.cos(la) * Math.sin(lo - l0);
    const y = Math.cos(p0) * Math.sin(la) - Math.sin(p0) * Math.cos(la) * Math.cos(lo - l0);
    const z = Math.sin(p0) * Math.sin(la) + Math.cos(p0) * Math.cos(la) * Math.cos(lo - l0);
    const sx = cx + R * r * x, sy = cy - R * r * y;
    const hidden = z < 0 && Math.hypot(sx - cx, sy - cy) < R;
    return { x: sx, y: sy, z, hidden };
  }
  const radius = altKm => 1.06 + 1.2 * altKm / 6371; // exaggerated so orbits read

  // Approximate subsolar point (±1°), enough to shade night.
  function subsolar(ms) {
    const d = ms / 864e5 - 10957.5;
    const g = (357.529 + 0.98560028 * d) * RAD;
    const L = (280.459 + 0.98564736 * d + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * RAD;
    const e = (23.439 - 3.6e-7 * d) * RAD;
    const dec = Math.asin(Math.sin(e) * Math.sin(L)) / RAD;
    const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)) / RAD;
    const gmst = ((18.697374558 + 24.06570982441908 * d) % 24) * 15;
    return [((ra - gmst + 540) % 360) - 180, dec];
  }

  function sample(s, now) {
    const f = (now - s.t0_ms) / s.step_ms, i = Math.max(0, Math.min(s.lat.length - 2, Math.floor(f)));
    const k = Math.max(0, Math.min(1, f - i));
    let dLon = s.lon[i + 1] - s.lon[i];
    if (Math.abs(dLon) > 180) dLon -= Math.sign(dLon) * 360; // crossing the antimeridian
    return { i, lat: s.lat[i] + (s.lat[i + 1] - s.lat[i]) * k, lon: s.lon[i] + dLon * k,
             alt: s.alt_km[i] + (s.alt_km[i + 1] - s.alt_km[i]) * k };
  }

  function drawSatellite(p, ang, col) {
    ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(ang);
    ctx.fillStyle = col; ctx.globalAlpha = 0.16; ctx.beginPath(); ctx.arc(0, 0, 15, 0, 7); ctx.fill();
    ctx.globalAlpha = 1;
    ctx.fillRect(-15, -5, 9, 10); ctx.fillRect(6, -5, 9, 10); // solar panels
    ctx.fillStyle = C.text; ctx.fillRect(-4.5, -4.5, 9, 9);
    ctx.restore();
  }

  // Idle drift: the globe sways ±35° around the UPY (so it never leaves the view) and
  // eases back after a drag. Paused under reduced motion.
  function drift(t) {
    if (reduceMotion || t - draggedAt < 4000) return;
    const target = [HOME[0] + 35 * Math.sin(t / 26000 * 2 * Math.PI), HOME[1] + 6 * Math.sin(t / 19000 * 2 * Math.PI)];
    view = [view[0] + (target[0] - view[0]) * 0.02, view[1] + (target[1] - view[1]) * 0.02];
  }

  function frame() {
    const now = Date.now();
    drift(performance.now());
    ctx.clearRect(0, 0, W, H);
    projection.rotate([-view[0], -view[1]]).scale(R).translate([cx, cy]);

    ctx.beginPath(); ctx.arc(cx, cy, R + 10, 0, 7); ctx.fillStyle = "rgba(14,165,233,.07)"; ctx.fill();
    ctx.beginPath(); path({ type: "Sphere" }); ctx.fillStyle = C.ocean; ctx.fill();
    ctx.beginPath(); path(d3.geoGraticule10()); ctx.strokeStyle = C.grid; ctx.lineWidth = 1; ctx.stroke();
    if (land) {
      ctx.beginPath(); path(land); ctx.fillStyle = C.land; ctx.fill();
      ctx.strokeStyle = C.coast; ctx.stroke();
    }
    const [sLon, sLat] = subsolar(now);
    ctx.beginPath(); path(d3.geoCircle().center([sLon + 180, -sLat]).radius(90)());
    ctx.fillStyle = "rgba(0,8,20,.5)"; ctx.fill();
    ctx.beginPath(); path({ type: "Sphere" }); ctx.strokeStyle = "rgba(14,165,233,.45)"; ctx.lineWidth = 1.5; ctx.stroke();

    if (data) {
      const [oLat, oLon] = data.observer;
      ctx.beginPath(); path(d3.geoCircle().center([oLon, oLat]).radius(FOOTPRINT_DEG)());
      ctx.fillStyle = "rgba(16,185,129,.10)"; ctx.fill();
      ctx.setLineDash([4, 5]); ctx.strokeStyle = C.live; ctx.lineWidth = 1.5; ctx.stroke(); ctx.setLineDash([]);
      const upy = project(oLat, oLon, 1);

      for (const s of data.sats) {
        const col = s.el_now > 0 ? C.visible : C.radio;
        const cur = sample(s, now);
        const pts = s.lat.map((la, j) => project(la, s.lon[j], radius(s.alt_km[j])));
        ctx.strokeStyle = col;
        for (let j = 0; j + 1 < pts.length; j++) {
          const [a, b] = [pts[j], pts[j + 1]];
          if (a.hidden || b.hidden) continue;
          const past = j < cur.i;
          ctx.globalAlpha = (past ? 1 : 0.35) * (a.z < 0 ? 0.4 : 1);
          ctx.lineWidth = past ? 2.5 : 1.2;
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
        }
        ctx.globalAlpha = 1;
        const p = project(cur.lat, cur.lon, radius(cur.alt));
        if (p.hidden) continue;
        if (s.el_now > 0) {
          ctx.setLineDash([3, 4]); ctx.strokeStyle = C.visible; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.moveTo(upy.x, upy.y); ctx.lineTo(p.x, p.y); ctx.stroke(); ctx.setLineDash([]);
        }
        const nxt = pts[Math.min(cur.i + 1, pts.length - 1)];
        drawSatellite(p, Math.atan2(nxt.y - p.y, nxt.x - p.x) + Math.PI / 2, col);
        ctx.fillStyle = C.text; ctx.font = "12px 'JetBrains Mono', monospace";
        ctx.fillText(s.name, p.x + 20, p.y + 4);
      }

      if (!upy.hidden) {
        const pulse = reduceMotion ? 0 : (now % 2000) / 2000;
        ctx.fillStyle = C.live; ctx.beginPath(); ctx.arc(upy.x, upy.y, 4.5, 0, 7); ctx.fill();
        ctx.strokeStyle = C.live; ctx.lineWidth = 1.5; ctx.globalAlpha = 1 - pulse;
        ctx.beginPath(); ctx.arc(upy.x, upy.y, 8 + 14 * pulse, 0, 7); ctx.stroke(); ctx.globalAlpha = 1;
        // Label with leader line: name + real coordinates of the observer.
        const [la, lo] = data.observer;
        const coords = `${Math.abs(la).toFixed(2)}° ${la >= 0 ? "N" : "S"} · ${Math.abs(lo).toFixed(2)}° ${lo >= 0 ? "E" : "W"}`;
        const lx = upy.x + 26, ly = upy.y - 26;
        ctx.strokeStyle = C.live; ctx.lineWidth = 1; ctx.globalAlpha = .7;
        ctx.beginPath(); ctx.moveTo(upy.x + 5, upy.y - 5); ctx.lineTo(lx, ly); ctx.lineTo(lx + 150, ly); ctx.stroke(); ctx.globalAlpha = 1;
        ctx.fillStyle = C.live; ctx.font = "600 12px 'JetBrains Mono', monospace"; ctx.fillText("UPY · Ucú, Yucatán", lx + 2, ly - 6);
        ctx.font = "11px 'JetBrains Mono', monospace"; ctx.fillStyle = C.text; ctx.fillText(coords, lx + 2, ly + 14);
      }
    }
    if (reduceMotion) setTimeout(() => requestAnimationFrame(frame), 1000);
    else requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
