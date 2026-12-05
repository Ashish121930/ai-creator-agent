// The Detective Lex — 1930s rubber-hose style engine (canvas 2D)
// Page contract: window.READY, window.DUR, window.render(t) draws onto canvas#c.
'use strict';
const W = 1920, H = 1080;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const GOLD = '#E8B04B', GOLD2 = '#ffd77a', INK = '#0b0b0c', PAPER = '#f3efe6';
const FONT = { slab: "'Alfa Slab One'", type: "'Special Elite'", sans: "'Inter'" };

// ---------------- math ----------------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, u) => a + (b - a) * u;
const prog = (t, t0, d) => clamp((t - t0) / d);
const eio = u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const eout = u => 1 - Math.pow(1 - u, 3);
function spring(t, t0, d = .5) { const u = clamp((t - t0) / d); if (u <= 0) return 0; if (u >= 1) return 1; return 1 - Math.exp(-6 * u) * Math.cos(u * 10.5); }
function keys(t, ks, ease = eio) {
  if (t <= ks[0][0]) return ks[0][1]; const L = ks[ks.length - 1]; if (t >= L[0]) return L[1];
  for (let i = 0; i < ks.length - 1; i++) { const [a, va] = ks[i], [b, vb] = ks[i + 1]; if (t >= a && t <= b) { const u = ease((t - a) / (b - a)); return Array.isArray(va) ? va.map((v, k) => lerp(v, vb[k], u)) : lerp(va, vb, u); } }
}
const fade = (t, t0, t1, d = .25) => clamp((t - t0) / d) * clamp((t1 - t) / d);
const twos = t => Math.floor(t * 12) / 12;           // classic "animated on twos" timing for characters
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// ---------------- assets ----------------
const IMG = {}; let T = 0;
const NAMES = ['bg_cafe', 'bg_cafe_d', 'bg_vault', 'bg_plaza', 'lex_p1', 'lex_p2', 'lex_p3', 'lex_p4', 'bld_1', 'bld_2', 'bld_3',
  'cust_1', 'cust_2', 'cust_3', 'card_1', 'card_2', 'card_3', 'cash_1', 'cash_2',
  'cust_tap', 'cust_walkA', 'cust_walkB', 'cust_wave', 'lex_walkA', 'lex_walkB', 'lex_pointL', 'lex_think',
  'card_walkA', 'card_walkB', 'bg_store', 'bg_econ', 'bg_gas', 'bg_office', 'bg_houses', 'debit_wave', 'debit_walkA', 'debit_walkB', 'gold_arms', 'gold_coin',
  'cashier_1', 'cashier_2', 'econ_1', 'econ_2', 'lex_stamp', 'lex_clip', 'lex_thumb',
  'prop_tag', 'prop_receipt', 'prop_plane', 'prop_key', 'prop_stars', 'prop_gift', 'prop_paper', 'prop_clip', 'prop_bag',
  'monster_sneak', 'monster_chomp', 'monster_full', 'bg_map',
  'bg_cafe_far', 'bg_cafe_mid', 'bg_cafe_near', 'bg_vault_far', 'bg_vault_mid', 'bg_vault_near', 'bg_plaza_far', 'bg_plaza_mid', 'bg_plaza_near', 'bg_store_far', 'bg_store_mid', 'bg_store_near', 'bg_econ_far', 'bg_econ_mid', 'bg_econ_near', 'bg_office_far', 'bg_office_mid', 'bg_office_near', 'bg_gas_far', 'bg_gas_mid', 'bg_gas_near', 'bg_houses_far', 'bg_houses_mid', 'bg_houses_near', 'bg_map_far', 'bg_map_mid', 'bg_map_near',
  'lexhead_1', 'lexhead_2', 'lexhead_3', 'lexhead_4', 'lexhead_5', 'lexhead_6', 'lexhead_7', 'lexhead_8'];
function loadImg(n) {
  return new Promise(res => {
    const tries = n.endsWith('_far') ? [`assets/plates/rh/${n}.jpg`] : [`assets/plates/rh/${n}.png`, `assets/plates/rh/${n}.jpg`]; let i = 0;
    const im = new Image(); im.onload = () => { IMG[n] = im; res(); }; im.onerror = () => { if (++i < tries.length) im.src = tries[i]; else res(); }; im.src = tries[0];
  });
}
// near layer (foreground cut from depth) for 2.5D parallax
const NEAR = {};
function makeNear(name, thr = .64) {
  const bg = IMG[name], dp = IMG[name + '_d']; if (!bg || !dp) return;
  const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  g.drawImage(dp, 0, 0, W, H); const d = g.getImageData(0, 0, W, H);
  g.drawImage(bg, 0, 0, W, H); const im = g.getImageData(0, 0, W, H);
  for (let i = 0; i < d.data.length; i += 4) { const v = d.data[i] / 255; im.data[i + 3] = 255 * clamp((v - thr) / .06); }
  g.putImageData(im, 0, 0); NEAR[name] = c;
}

// ---------------- camera ----------------
let CAM = { x: 960, y: 540, z: 1, r: 0 };
function withCam(par, f) {
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate(CAM.r); const z = Math.pow(CAM.z, par);
  ctx.scale(z, z); ctx.translate(-(960 + (CAM.x - 960) * par), -(540 + (CAM.y - 540) * par)); f(); ctx.restore();
}
const COUNTER = new Set(['bg_cafe', 'bg_store', 'bg_econ', 'bg_office']);
let DOF = 1.4;
function drawBG(name, near = true) {
  const F = IMG[name + '_far'], M = IMG[name + '_mid'], N = IMG[name + '_near'];
  if (F && M) {
    withCam(.86, () => { ctx.filter = DOF > .1 ? `blur(${DOF}px)` : 'none'; ctx.drawImage(F, -90, -54, W + 180, H + 108); ctx.filter = 'none'; });
    withCam(1, () => { ctx.drawImage(M, -40, -24, W + 80, H + 48); if (!COUNTER.has(name) && N) ctx.drawImage(N, -40, -24, W + 80, H + 48); });
    ambient(name); return;
  }
  const im = IMG[name];
  withCam(1, () => { if (im) ctx.drawImage(im, -40, -24, W + 80, H + 48); else { ctx.fillStyle = '#2a2a2c'; ctx.fillRect(-40, -24, W + 80, H + 48); } });
}
function makeNearRows(name, y0) {
  const bg = IMG[name]; if (!bg) return; const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  g.drawImage(bg, 0, 0, W, H); g.globalCompositeOperation = 'destination-in'; const gr = g.createLinearGradient(0, y0 - 4, 0, y0 + 4); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, '#000'); g.fillStyle = gr; g.fillRect(0, 0, W, H); NEAR[name] = c;
}
const NEARPAR = { bg_cafe: 1.0, bg_vault: 1.05, bg_plaza: 1.05 };
function drawNear(name) {
  if (IMG[name + '_near'] && COUNTER.has(name)) { withCam(1.07, () => ctx.drawImage(IMG[name + '_near'], -40, -24, W + 80, H + 48)); return; }
  if (IMG[name + '_far']) return; const n = NEAR[name]; if (n) withCam(NEARPAR[name] ?? 1.05, () => ctx.drawImage(n, -40, -24, W + 80, H + 48)); }

const LAMPS = { bg_cafe: [[470, 330], [1590, 330]], bg_vault: [[1150, 150], [850, 260], [1500, 260]], bg_store: [[560, 200], [1380, 200]], bg_econ: [[600, 520]],
  bg_office: [[370, 560], [1040, 120]], bg_gas: [[330, 320], [560, 320], [1400, 230]], bg_plaza: [[160, 280], [1790, 280]], bg_map: [[330, 120]], bg_houses: [[1600, 120]] };
function ambient(name) {
  const L = LAMPS[name] || []; const t = T;
  withCam(1, () => {
    for (const [x, y] of L) glow(x, y + 40, 280, .10 + .035 * Math.sin(t * 2.1 + x));
    ctx.fillStyle = 'rgba(255,236,190,.55)';
    for (const [x, y] of L) for (let i = 0; i < 16; i++) { const ph = i * 2.399 + x * .01, r = 30 + ((i * 53) % 190);
      const px = x + Math.sin(t * .23 + ph) * r * .6 + Math.cos(ph) * 40, py = y + 60 + ((t * (8 + i % 5) + i * 37) % 300);
      ctx.globalAlpha = .25 + .25 * Math.sin(t * 1.3 + ph); ctx.beginPath(); ctx.arc(px, py, 1.4 + (i % 3) * .8, 0, 7); ctx.fill(); }
    ctx.globalAlpha = 1; });
}

// ---------------- sprites ----------------
// x,y = feet point in world px; h = height in px; o: {flip, bob, ph, pop, popD, rot, alpha, sq}
function sprite(name, x, y, h, o = {}) {
  const im = IMG[name]; if (!im) return null;
  const tq = o.t ?? 0;
  let sx = 1, sy = 1, yo = 0;
  if (o.walk) { const s = Math.abs(Math.sin(Math.PI * 2 * (tq * (o.bpm ?? 100) / 120) + (o.ph ?? 0))); yo = -s * o.walk; sy = 1 + .03 * s - .015; sx = 1 - .02 * s + .01; }
  else if (o.still !== true) { const b = Math.sin(Math.PI * 2 * .38 * (o.tt ?? T) + (o.ph ?? 0)); sy = 1 + .008 * b; sx = 1 - .004 * b; }
  if (o.pop != null) { const k = spring(o.tt ?? tq, o.pop, o.popD ?? .5); if (k <= 0) return null; sx *= k * (1 + .18 * (1 - k)); sy *= k; }
  if (o.sq) { sx *= 1 + o.sq; sy *= 1 - o.sq; }
  const w = h * im.width / im.height;
  ctx.save(); ctx.globalAlpha = o.alpha ?? 1; ctx.translate(x, y + yo); ctx.rotate(o.rot ?? 0); ctx.scale((o.flip ? -1 : 1) * sx, sy);
  if (o.shadow !== false) { ctx.save(); ctx.scale(1, .22); ctx.beginPath(); ctx.ellipse(0, 0, w * .38, w * .38, 0, 0, 7); ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.fill(); ctx.restore(); }
  ctx.drawImage(im, -w / 2, -h, w, h);
  if (o.head) { const hd = IMG['lexhead_' + o.head]; if (hd) { const k = h / im.height * .78; ctx.drawImage(hd, -w / 2 + 34 * h / im.height, -h, hd.width * k, hd.height * k); } }
  ctx.restore(); return { w, h };
}

// Lex talking: mouth from the voice track, blinks every few seconds
function mouthAt(t) { const M = window.MOUTH || []; const i = Math.floor(t * 12); let m = M[i] ?? 1; const bt = t % 3.7; if (m === 1 && bt > 3.55) m = 7; return m; }
function walker(a, b, x, y, h, t, o = {}) {      // two-frame walk cycle on twos with a light step bounce
  const f = Math.floor(t * (o.rate ?? 6)) % 2; return sprite(f ? b : a, x, y, h, { t: twos(t), walk: o.hop ?? 10, bpm: (o.rate ?? 6) * 60, ...o });
}
function lexTalk(x, y, h, t, o = {}) { return sprite('lex_p1', x, y, h, { t: twos(t), shadow: false, ...o, head: o.head ?? mouthAt(t) }); }

// ---------------- props (drawn in the same ink + gold style) ----------------
function coin(x, y, r, spin = 0, o = {}) {
  const c = Math.cos(spin), ew = Math.max(.12, Math.abs(c));
  ctx.save(); ctx.translate(x, y); ctx.globalAlpha = o.alpha ?? 1;
  ctx.beginPath(); ctx.ellipse(r * .12, r * .1, r * ew, r, 0, 0, 7); ctx.fillStyle = INK; ctx.fill();
  const th = r * .22 * Math.sin(spin), rx = Math.max(r * ew, 1);           // rim seen edge-on
  if (Math.abs(th) > 1) { ctx.fillStyle = '#8a5a14'; ctx.beginPath(); ctx.ellipse(th, 0, rx, r, 0, 0, 7); ctx.fill(); ctx.lineWidth = Math.max(2, r * .1); ctx.strokeStyle = INK; ctx.stroke();
    ctx.fillStyle = '#b07a22'; ctx.fillRect(Math.min(0, th), -r, Math.abs(th), 2 * r); }
  const g = ctx.createLinearGradient(-r, -r, r, r); const hl = .2 + .3 * (1 + Math.sin(spin * 1.3)) / 2; g.addColorStop(0, GOLD2); g.addColorStop(hl, '#fff1c4'); g.addColorStop(Math.min(.95, hl + .25), GOLD); g.addColorStop(1, '#9a6a1c');
  ctx.beginPath(); ctx.ellipse(0, 0, r * ew, r, 0, 0, 7); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = Math.max(2, r * .12); ctx.strokeStyle = INK; ctx.stroke();
  if (ew > .45) { ctx.beginPath(); ctx.ellipse(0, 0, r * ew * .74, r * .74, 0, 0, 7); ctx.lineWidth = Math.max(1.5, r * .06); ctx.stroke();
    ctx.scale(ew, 1); ctx.fillStyle = INK; ctx.font = `${r * 1.05}px ${FONT.slab}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(o.label ?? '$', 0, r * .06); }
  ctx.restore();
}
function sparkle(x, y, s, t, t0) {
  const u = prog(t, t0, .45); if (u <= 0 || u >= 1) return;
  ctx.save(); ctx.translate(x, y); ctx.strokeStyle = GOLD2; ctx.lineWidth = 6 * (1 - u); ctx.lineCap = 'round';
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; ctx.beginPath(); ctx.moveTo(Math.cos(a) * s * (.4 + u * .6), Math.sin(a) * s * (.4 + u * .6)); ctx.lineTo(Math.cos(a) * s * (.7 + u), Math.sin(a) * s * (.7 + u)); ctx.stroke(); }
  ctx.restore();
}
function waves(x, y, t, t0, dur = 1) {            // contactless "tap" arcs
  const u = prog(t, t0, dur); if (u <= 0 || u >= 1) return;
  ctx.save(); ctx.strokeStyle = GOLD2; ctx.lineCap = 'round';
  for (let i = 0; i < 3; i++) { const k = clamp(u * 1.6 - i * .2); if (k <= 0) continue; ctx.globalAlpha = 1 - k; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(x, y, 30 + k * 120, -1, 1); ctx.stroke(); }
  ctx.restore();
}
function rainOver(x0, y0, x1, y1, t, n = 70) {
  ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, x1 - x0, y1 - y0); ctx.clip(); ctx.strokeStyle = 'rgba(230,230,230,.35)'; ctx.lineWidth = 2;
  for (let i = 0; i < n; i++) { const sx = x0 + ((i * 97.13) % 1) * 0 + ((i * 73) % (x1 - x0)), sp = 900 + (i % 7) * 90, yy = y0 + ((t * sp + i * 131) % (y1 - y0 + 60)) - 30;
    ctx.beginPath(); ctx.moveTo(sx, yy); ctx.lineTo(sx - 8, yy + 34); ctx.stroke(); }
  ctx.restore();
}
function glow(x, y, r, a) { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(255,205,110,${a})`); g.addColorStop(1, 'rgba(255,205,110,0)'); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); }

// ---------------- text in the house style ----------------
function bannerText(s, x, y, size, t, t0, t1, o = {}) {
  const a = fade(t, t0, t1, .2); if (a <= 0) return; const k = spring(t, t0, .45);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(o.rot ?? -.02); ctx.scale(.6 + .4 * k, .6 + .4 * k);
  ctx.font = `${size}px ${FONT.slab}`; const w = ctx.measureText(s).width + size * 1.1, h = size * 1.45;
  ctx.fillStyle = INK; ctx.beginPath(); ctx.roundRect(-w / 2 + 8, -h / 2 + 10, w, h, 18); ctx.fill();
  ctx.fillStyle = '#141416'; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 18); ctx.fill();
  ctx.lineWidth = 6; ctx.strokeStyle = o.border ?? GOLD; ctx.stroke(); ctx.lineWidth = 2.5; ctx.strokeStyle = PAPER; ctx.beginPath(); ctx.roundRect(-w / 2 + 10, -h / 2 + 10, w - 20, h - 20, 12); ctx.stroke();
  ctx.fillStyle = o.color ?? PAPER; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s, 0, size * .06); ctx.restore();
}
function inkText(s, x, y, size, o = {}) {            // big outlined title text
  if ((o.alpha ?? 1) <= 0) return;
  ctx.save(); ctx.globalAlpha = o.alpha ?? 1; ctx.translate(x, y); ctx.scale(o.scale ?? 1, o.scale ?? 1); ctx.rotate(o.rot ?? 0);
  ctx.font = `${size}px ${o.font ?? FONT.slab}`; ctx.textAlign = o.align ?? 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.lineWidth = size * .2; ctx.strokeStyle = INK; ctx.strokeText(s, size * .05, size * .07); ctx.strokeText(s, 0, 0);
  ctx.fillStyle = o.color ?? PAPER; ctx.fillText(s, 0, 0); ctx.restore();
}
function sourceCard(s, sub, t, t0, t1) {             // typewriter evidence tag
  const a = fade(t, t0, t1, .25); if (a <= 0) return; const k = eout(prog(t, t0, .4));
  ctx.save(); ctx.globalAlpha = a; ctx.translate(70 - (1 - k) * 60, 958); ctx.rotate(-.015);
  ctx.font = `30px ${FONT.type}`; const w = Math.max(ctx.measureText(s).width, sub ? ctx.measureText(sub).width * .8 : 0) + 190;
  ctx.fillStyle = PAPER; ctx.beginPath(); ctx.roundRect(0, -46, w, sub ? 104 : 70, 6); ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = INK; ctx.stroke();
  ctx.fillStyle = INK; ctx.font = `22px ${FONT.slab}`; ctx.fillText('SOURCE', 22, -2); ctx.font = `30px ${FONT.type}`; ctx.fillText(s, 150, 0);
  if (sub) { ctx.font = `24px ${FONT.type}`; ctx.fillStyle = '#5a5246'; ctx.fillText(sub, 150, 38); }
  ctx.restore();
}

// ---------------- film finishing ----------------
const grains = [...Array(6)].map(() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); const im = g.createImageData(512, 512);
  for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (Math.random() - .5) * 120; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); return c; });
const vig = (() => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'); const r = g.createRadialGradient(W / 2, H / 2, H * .38, W / 2, H / 2, H * .98); r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, 'rgba(0,0,0,.7)'); g.fillStyle = r; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'destination-out'; return c; })();
function filmFX(t) {
  const f = Math.floor(t * 24);
  // flicker
  const fl = .035 * Math.sin(f * 12.9898) * Math.sin(f * 4.1414);
  if (fl > 0) { ctx.fillStyle = `rgba(255,250,235,${fl})`; ctx.fillRect(0, 0, W, H); } else { ctx.fillStyle = `rgba(0,0,0,${-fl})`; ctx.fillRect(0, 0, W, H); }
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .16; ctx.fillStyle = ctx.createPattern(grains[f % 6], 'repeat'); ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  // scratches + dust
  seed = 1000 + f; for (let i = 0; i < 3; i++) { if (rnd() < .35) { const x = rnd() * W; ctx.strokeStyle = `rgba(240,235,225,${.12 + rnd() * .15})`; ctx.lineWidth = 1 + rnd() * 1.5; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + (rnd() - .5) * 30, H); ctx.stroke(); } }
  for (let i = 0; i < 6; i++) { if (rnd() < .5) { ctx.fillStyle = rnd() < .5 ? 'rgba(10,10,10,.5)' : 'rgba(240,235,225,.45)'; ctx.beginPath(); ctx.arc(rnd() * W, rnd() * H, 1 + rnd() * 3.5, 0, 7); ctx.fill(); } }
  ctx.drawImage(vig, 0, 0);
  // rounded old-film frame
  ctx.fillStyle = INK; ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.roundRect(14, 12, W - 28, H - 24, 46); ctx.fill('evenodd');
}
function iris(t, tc, d = .38) {        // classic iris wipe closing into tc and opening after
  const u = Math.abs(t - tc) / d; if (u >= 1) return;
  const r = Math.hypot(W, H) * .55 * eio(u);
  ctx.fillStyle = INK; ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.arc(W / 2, H / 2, Math.max(.1, r), 0, 7); ctx.fill('evenodd');
}

// =====================================================================
// SCENES (each: t0, t1, draw(t))
// =====================================================================
const TERM = [330, 830], SCR = [300, 797];                      // terminal screen point in cafe bg (world px)
const SC = [];
const scene = (t0, t1, draw) => SC.push({ t0, t1, draw });

function inkCard(x, y, w, rot) {            // the customer's card, drawn in the house style
  const h = w * .63; ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.fillStyle = INK; ctx.beginPath(); ctx.roundRect(-w / 2 + 8, -h / 2 + 8, w, h, w * .07); ctx.fill();
  ctx.fillStyle = '#1b1b1e'; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, w * .07); ctx.fill(); ctx.lineWidth = w * .025; ctx.strokeStyle = PAPER; ctx.stroke();
  ctx.fillStyle = GOLD; ctx.beginPath(); ctx.roundRect(-w * .36, -h * .18, w * .17, h * .26, 6); ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = INK; ctx.stroke();
  ctx.strokeStyle = PAPER; ctx.lineWidth = w * .018; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.arc(w * .26, -h * .05, w * (.05 + i * .045), -.8, .8); ctx.stroke(); }
  ctx.fillStyle = PAPER; for (let i = 0; i < 12; i++) { ctx.beginPath(); ctx.arc(-w * .34 + i * w * .055, h * .22, w * .012, 0, 7); ctx.fill(); }
  ctx.restore();
}
function tapInsert(t) {                        // close-up: card comes down, taps, terminal approves
  CAM = { x: TERM[0] + 40, y: TERM[1] - 70, z: keys(t, [[2.0, 2.9], [3.3, 3.1]]), r: 0 };
  drawBG('bg_cafe');
  withCam(1, () => {
    const u = eio(prog(t, 2.0, .42)); const cy = lerp(TERM[1] - 320, TERM[1] - 95, u) - (t > 2.6 ? eout(prog(t, 2.6, .5)) * 60 : 0);
    const ok = t > 2.48; if (ok) { ctx.fillStyle = `rgba(255,215,122,${.85 * fade(t, 2.48, 3.5, .06)})`; ctx.beginPath(); ctx.roundRect(SCR[0] - 52, SCR[1] - 20, 104, 40, 6); ctx.fill();
      ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(SCR[0] - 14, SCR[1]); ctx.lineTo(SCR[0] - 3, SCR[1] + 10); ctx.lineTo(SCR[0] + 16, SCR[1] - 12); ctx.stroke(); }
    waves(TERM[0] + 10, TERM[1] - 120, t, 2.42, .8); sparkle(TERM[0], TERM[1] - 100, 60, t, 2.5);
    const flip = Math.cos(Math.PI * 2 * (1 - eout(prog(t, 2.0, .42)))); ctx.save(); ctx.translate(TERM[0] + 20, cy); ctx.scale(Math.max(.08, Math.abs(flip)), 1 + .08 * (1 - Math.abs(flip))); inkCard(0, 0, 150, -.35 + u * .2); ctx.restore();
  });
  drawNear('bg_cafe');
}

// 1. CAFE — the tap (0 - 3.3)
scene(0, 3.3, t => {
  if (t >= 2.0) return tapInsert(t);
  CAM = { x: keys(t, [[0, 900], [2.0, 820]]), y: keys(t, [[0, 520], [2.0, 560]]), z: keys(t, [[0, 1.02], [2.0, 1.12]]), r: 0 };
  drawBG('bg_cafe');
  withCam(1, () => { rainOver(640, 120, 1390, 600, t); glow(470, 330, 260, .18 + .04 * Math.sin(t * 9)); glow(1590, 330, 260, .16 + .04 * Math.sin(t * 7 + 1));
    const tq = twos(t); const x = keys(t, [[0, -200], [1.4, 560]], eout);
    if (t < 1.4) walker('cust_walkA', 'cust_walkB', x, 1000, 560, t); else sprite('cust_tap', 560, 955, 560, { t: tq }); });
  drawNear('bg_cafe');
  bannerText('EVERY  TAP', 960, 150, 84, t, 0.9, 2.05);
});

// 2. PLAZA — three companies take a cut (3.3 - 6.8)
const BLD = [['bld_1', 470, 830, 470], ['bld_2', 960, 800, 610], ['bld_3', 1450, 830, 420]];
const SHARE = [[0, 5], [1, 2], [2, 16]];
scene(3.3, 6.8, t => {
  CAM = { x: 960, y: keys(t, [[3.3, 520], [6.8, 560]]), z: keys(t, [[3.3, 1.0], [6.8, 1.08]]), r: 0 };
  drawBG('bg_plaza', false);
  withCam(1, () => {
    const tq = twos(t);
    BLD.forEach(([n, x, y, h], i) => { const hit = t > 4.9 + i * .1 ? Math.max(0, Math.sin((t - 4.9) * 20) * Math.exp(-(t - 4.9) * 3)) * .05 : 0;
      sprite(n, x, y, h, { t: tq, pop: 3.64 + i * .18, popD: .55, still: true, sq: hit }); });
    const src = [960, 980]; if (t > 3.5 && t < 4.6) coin(src[0], src[1] - spring(t, 3.5) * 60, 70 * spring(t, 3.5), t * 5, { label: '$5' });
    // coins split into three streams — the bank takes the most
    if (t > 4.3) for (const [bi, n] of SHARE) for (let k = 0; k < n; k++) {
      const [, bx, by, bh] = BLD[bi]; const u = ((t - 4.3) / 1.1 + k / n) % 1; if (t - 4.3 < k / n * 1.1) continue;
      const x = lerp(src[0], bx, u), y = lerp(src[1] - 60, by - bh * .35, u) - Math.sin(u * Math.PI) * 260; coin(x, y, 24 * (1 - .3 * u), u * 14, { alpha: u > .9 ? (1 - u) * 10 : 1 });
    }
  });
  withCam(1, () => { if (t > 5.0) sprite('card_3', 1760, 1010, 330, { t: twos(t), pop: 5.0 }); });
  drawNear('bg_plaza');
  bannerText('3 COMPANIES TAKE A CUT', 960, 130, 70, t, 4.3, 6.9);
  if (t > 5.6) sprite('lex_p2', 140 + (1 - spring(t, 5.6)) * -260, 1100, 520, { t: twos(t), shadow: false });
});

// 3. CAFE — the $5 coffee (6.8 - 9.6)
scene(6.8, 9.6, t => {
  CAM = { x: keys(t, [[6.8, 700], [9.6, 640]]), y: 640, z: keys(t, [[6.8, 1.35], [9.6, 1.45]]), r: 0 };
  drawBG('bg_cafe');
  withCam(1, () => { glow(470, 330, 260, .2); sprite('cust_2', 620, 1000, 640, { t: twos(t) }); });
  drawNear('bg_cafe');
  inkText('$5.00', 1360, 420, 170 * (.8 + .2 * spring(t, 6.92)), { color: GOLD, alpha: fade(t, 6.92, 9.7, .15) });
  inkText('ONE COFFEE', 1360, 545, 54, { alpha: fade(t, 7.2, 9.7, .2) });
  if (t > 8.4) inkText('average credit card', 1360, 610, 40, { font: FONT.type, alpha: fade(t, 8.4, 9.7, .2), color: PAPER });
});

// 4. TERMINAL — 12 cents gone before the shop sees it (9.6 - 13.3)
scene(9.6, 13.3, t => {
  CAM = { x: keys(t, [[9.6, 420], [13.3, 470]]), y: keys(t, [[9.6, 760], [13.3, 740]]), z: keys(t, [[9.6, 2.0], [13.3, 1.85]]), r: 0 };
  drawBG('bg_cafe'); drawNear('bg_cafe');
  withCam(1, () => {
    const tq = twos(t);
    const pop = spring(t, 9.86, .5); const cx = keys(t, [[9.86, TERM[0]], [11.0, TERM[0] + 120], [12.6, 900]]), cy = keys(t, [[9.86, TERM[1] - 40], [10.4, TERM[1] - 170], [11.0, TERM[1] - 120], [12.6, TERM[1] - 160]]);
    if (t > 9.86 && t < 11.0) coin(cx, cy, 46 * pop, t * 4, { label: '12¢' });
    sparkle(TERM[0], TERM[1] - 60, 60, t, 9.9);
    // the card sneaks in and grabs it
    const vx = keys(t, [[10.6, 1250], [11.0, 520], [12.6, 900]]);
    if (t > 10.6) sprite(t < 11.0 ? 'card_1' : 'card_2', vx, 845, 300, { t: tq, walk: t < 11 || t > 12.2 ? 12 : 0, bpm: 240 });
  });
  inkText('12¢', 560, 230, 150, { color: GOLD, alpha: fade(t, 9.86, 13.4, .15), scale: .8 + .2 * spring(t, 9.86) });
  inkText('GONE before the shop sees it', 560, 345, 44, { alpha: fade(t, 11.0, 13.4, .2) });
  sourceCard('Merchants Payments Coalition', 'avg. credit card swipe fee ≈ 2.36% (2025)', t, 10.0, 13.3);
});

// 5. "Sometimes more" + "here's the weird part" (13.3 - 16.2)
scene(13.3, 16.2, t => {
  CAM = { x: 960, y: 560, z: keys(t, [[13.3, 1.0], [16.2, 1.1]]), r: 0 };
  drawBG('bg_cafe'); ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fillRect(0, 0, W, H);
  withCam(1, () => { const tq = twos(t);
    if (t < 14.8) sprite('card_3', 960, 1000, 640, { t: tq, pop: 13.3, shadow: false });
    else lexTalk(960, 1090, 780, t, { pop: 14.8, head: t > 15.0 && t < 15.5 ? 8 : undefined }); });
  drawNear('bg_cafe');
  inkText('SOMETIMES MORE', 960, 160, 80, { color: GOLD, alpha: fade(t, 13.42, 14.8, .15) });
  inkText("HERE'S THE WEIRD PART", 960, 160, 76, { alpha: fade(t, 14.9, 16.3, .15) });
});

// 6. The cash payer helps cover it (16.2 - 21.0)
scene(16.2, 21.0, t => {
  CAM = { x: keys(t, [[16.2, 1000], [21, 900]]), y: 600, z: keys(t, [[16.2, 1.15], [21, 1.25]]), r: 0 };
  drawBG('bg_cafe');
  withCam(1, () => { const tq = twos(t);
    sprite('cust_1', 520, 1000, 600, { t: tq });
    sprite('cash_1', 1180, 1000, 640, { t: tq, ph: 1.3, pop: 16.36 });
    // a little coin hops from the cash payer's hand toward the card fee
    if (t > 18.6) { const u = ((t - 18.6) / 1.1) % 1; coin(lerp(1120, 640, u), 640 - Math.sin(u * Math.PI) * 180, 20, u * 12); } });
  drawNear('bg_cafe');
  inkText('PAYING CASH?', 1180, 210, 70, { color: GOLD, alpha: fade(t, 16.5, 21.1, .2) });
  inkText('still helps cover it', 1180, 290, 46, { font: FONT.type, alpha: fade(t, 18.6, 21.1, .2) });
});

// 7. VAULT — 12 cents × every swipe in America (21.0 - 31.3)
scene(21.0, 31.3, t => {
  CAM = { x: 960, y: keys(t, [[21, 600], [31.3, 520]]), z: keys(t, [[21, 1.25], [25.5, 1.25], [27, 1.0], [31.3, 1.05]]), r: 0 };
  drawBG('bg_vault', false);
  withCam(1, () => { const tq = twos(t);
    // one lonely coin, then it rains coins
    coin(960, 900 - spring(t, 21.1) * 40, 34 * spring(t, 21.1), t * 3, { label: '12¢' });
    if (t > 23.4) { seed = 42; for (let i = 0; i < 140; i++) { const st = 23.4 + rnd() * 4.2, x = 120 + rnd() * 1680, sp = 900 + rnd() * 500; if (t < st) continue;
      const fy = 1000 - (i % 9) * 18, tl = (fy + 60) / sp; let y = -60 + (t - st) * sp, sp2 = (t - st) * 9 + i;
      if (t - st > tl) { const dt2 = t - st - tl; y = fy - Math.abs(Math.sin(dt2 * 9)) * 60 * Math.exp(-dt2 * 4); sp2 = tl * 9 + i + dt2 * 3 * Math.exp(-dt2 * 3); }
      coin(x, y, 22, sp2); } }
    if (t > 28.0) sprite('card_2', 1500, 1020, 520, { t: tq, pop: 28.0, shadow: false });
  });
  drawNear('bg_vault');
  bannerText('12¢ × EVERY SWIPE', 960, 140, 72, t, 23.6, 26.3);
  if (t > 26.4) { const v = 198.25 * eout(prog(t, 26.5, 1.6)); inkText('$' + v.toFixed(2) + 'B', 860, 470, 190, { color: GOLD, scale: .85 + .15 * spring(t, 26.5) });
    inkText('IN CARD FEES · 2025', 860, 610, 56, { alpha: clamp((t - 29.2) / .3) }); }
});

// 8. EVIDENCE — who said it (31.3 - 37.7)
scene(31.3, 37.7, t => {
  CAM = { x: 960, y: 540, z: keys(t, [[31.3, 1.0], [37.7, 1.06]]), r: 0 };
  drawBG('bg_vault', false); ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.fillRect(0, 0, W, H);
  // newspaper-style evidence card
  const k = spring(t, 31.4, .6);
  ctx.save(); ctx.translate(820, 520); ctx.rotate(-.04 + (1 - k) * .4); ctx.scale(k, k);
  ctx.fillStyle = PAPER; ctx.fillRect(-470, -300, 940, 600); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.strokeRect(-470, -300, 940, 600);
  ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.font = `30px ${FONT.type}`; ctx.fillText('EVIDENCE  #1', 0, -230);
  ctx.font = `62px ${FONT.slab}`; ctx.fillText('MERCHANTS PAYMENTS', 0, -140); ctx.fillText('COALITION', 0, -70);
  ctx.font = `34px ${FONT.type}`; ctx.fillText('"$198.25 billion in card fees, 2025"', 0, 20);
  ctx.fillStyle = '#7a1f14'; ctx.font = `40px ${FONT.slab}`; if (t > 34.1) { ctx.globalAlpha = clamp((t - 34.1) / .2); ctx.fillText('NOTE: THEY REPRESENT RETAILERS', 0, 160); }
  ctx.restore();
  withCam(1, () => lexTalk(1580, 1090, 780, t, { pop: 31.6, head: t > 34.1 && t < 35.4 ? 8 : undefined }));
});

// 9. "Where does it go? Let's follow one swipe" (37.7 - 42.0)
scene(37.7, 42.0, t => {
  CAM = { x: keys(t, [[37.7, 900], [42, 1100]]), y: 560, z: 1.12, r: 0 };
  drawBG('bg_cafe');
  withCam(1, () => { const tq = twos(t); 
    if (t < 39.9) lexTalk(960, 1090, 760, t); else walker('lex_walkA', 'lex_walkB', lerp(960, 1750, prog(t, 40.0, 1.9)), 1060, 600, t, { shadow: false }); });
  drawNear('bg_cafe');
  inkText('WHERE DOES IT GO?', 960, 170, 84, { color: GOLD, alpha: fade(t, 38.1, 40.0, .15) });
  inkText("LET'S FOLLOW ONE SWIPE", 960, 170, 80, { alpha: fade(t, 40.05, 42.1, .15) });
});

// 10. PLAZA — the swipe races out; stop 1 processor; stop 2 network (42.0 - 61.0)
// 10a. MAP — the swipe races across the country and back (42.0 - 47.3)
const PINS = [[1415, 597], [1140, 411], [453, 289], [559, 620], [902, 761], [1415, 597]];
function pathPt(u) { const n = PINS.length - 1, f = Math.min(n - 1e-6, u * n), i = Math.floor(f), k = f - i; const [ax, ay] = PINS[i], [bx, by] = PINS[i + 1];
  return [lerp(ax, bx, k), lerp(ay, by, k) - Math.sin(k * Math.PI) * 60]; }
scene(42.0, 47.3, t => {
  const p = eio(prog(t, 43.0, 3.4)); const [hx, hy] = pathPt(p);
  CAM = t < 43.0 ? { x: keys(t, [[42, 1380], [43, 1250]]), y: keys(t, [[42, 600], [43, 560]]), z: keys(t, [[42, 1.9], [43, 1.5]]), r: 0 }
                 : { x: lerp(1250, 960, eio(prog(t, 43.0, 1.2))) * .5 + hx * .5, y: lerp(560, 540, eio(prog(t, 43, 1.2))) * .6 + hy * .4, z: keys(t, [[43, 1.5], [44.2, 1.15], [46.6, 1.15], [47.3, 1.3]]), r: keys(t, [[42, -.02], [47.3, .015]]) };
  drawBG('bg_map');
  withCam(1, () => {
    // pulse at the cafe pin when you tap
    if (t > 42.24) { const u = prog(t, 42.24, .8); ctx.strokeStyle = GOLD2; ctx.lineWidth = 6 * (1 - u); ctx.beginPath(); ctx.arc(PINS[0][0], PINS[0][1] - 20, 20 + u * 90, 0, 7); ctx.stroke(); }
    if (t > 43.0) { ctx.save(); ctx.lineCap = 'round'; const N = 90;
      ctx.beginPath(); for (let i = 0; i <= N * p; i++) { const [x, y] = pathPt(i / N); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.lineTo(hx, hy);
      ctx.strokeStyle = INK; ctx.lineWidth = 12; ctx.stroke(); ctx.setLineDash([18, 14]); ctx.lineDashOffset = -t * 90; ctx.strokeStyle = GOLD2; ctx.lineWidth = 6; ctx.stroke(); ctx.restore();
      for (let k = 0; k < 8; k++) { const [x, y] = pathPt(Math.max(0, p - k * .01)); coin(x, y - 10, 26 - k * 2.4, t * 8, { alpha: 1 - k * .1 }); } }
    PINS.slice(1, 5).forEach(([x, y], i) => { const hit = p * 5 > i + 1; if (hit) sparkle(x, y - 20, 50, t, 43.0 + 3.4 * eio((i + 1) / 5) * 0 + (i + 1) * .68); });
  });
  inkText('YOU TAP', 960, 160, 96, { color: GOLD, alpha: fade(t, 42.1, 44.2, .15), scale: .85 + .15 * spring(t, 42.1) });
  inkText('…it races across the country and back', 960, 960, 50, { font: FONT.type, alpha: fade(t, 43.6, 47.2, .2) });
  inkText('in a couple of seconds', 960, 160, 64, { alpha: fade(t, 44.3, 47.2, .2) });
});

scene(47.3, 64.7, t => {
  const focus = t < 47.3 ? [960, 560, 1.0] : t < 53.8 ? [520, 560, 1.55] : [960, 520, 1.5];
  const prev = t < 47.3 ? focus : t < 53.8 ? [960, 560, 1.0] : [520, 560, 1.55];
  const tc = t < 47.3 ? 42 : t < 53.8 ? 47.3 : 53.8; const u = eio(prog(t, tc, .9));
  CAM = { x: lerp(prev[0], focus[0], u), y: lerp(prev[1], focus[1], u), z: lerp(prev[2], focus[2], u), r: 0 };
  drawBG('bg_plaza', false);
  withCam(1, () => { const tq = twos(t);
    BLD.forEach(([n, x, y, h], i) => { const eat = i === 0 && t > 51.9 && t < 53 ? Math.sin((t - 51.9) * 18) * .05 : 0; sprite(n, x, y, h, { t: tq, still: true, sq: eat }); });
    // the swipe: a gold comet racing from the cafe card to the processor
    if (t > 42.1 && t < 47.6) { const p = prog(t, 43.0, 3.6); const x = lerp(-80, 470, eio(p)), y = 700 - Math.sin(p * Math.PI) * 420;
      for (let k = 0; k < 10; k++) { const pp = Math.max(0, p - k * .012); coin(lerp(-80, 470, eio(pp)), 700 - Math.sin(pp * Math.PI) * 420, 30 - k * 2.4, t * 8, { alpha: 1 - k * .09 }); } }
    if (t > 52.1 && t < 53.6) coin(470, 600 - spring(t, 52.1) * 80, 30, t * 6, { label: '¢' });
    if (t < 47.3) walker('lex_walkA', 'lex_walkB', lerp(-160, 260, prog(t, 43.0, 4.0)), 1010, 430, t);
    else if (t < 53.8) sprite('lex_pointL', 960, 890, 430, { t: tq, pop: 47.5 });
    else if (t < 60.0) sprite('lex_think', 640, 875, 420, { t: tq, pop: 54.2 });
    else lexTalk(640, 880, 470, t, { head: 8 });
  });
  inkText('YOU TAP', 960, 160, 90, { color: GOLD, alpha: fade(t, 42.1, 44.2, .15) });
  inkText('…it races across the country and back', 960, 250, 46, { font: FONT.type, alpha: fade(t, 43.6, 47.0, .2) });
  bannerText('STOP 1 · PAYMENT PROCESSOR', 1150, 170, 60, t, 47.4, 53.7);
  inkText('the company behind the card reader', 1150, 270, 40, { font: FONT.type, alpha: fade(t, 49.9, 53.7, .2) });
  inkText('takes a small markup', 1150, 330, 52, { color: GOLD, alpha: fade(t, 52.1, 53.7, .2) });
  bannerText('STOP 2 · CARD NETWORK', 1300, 170, 60, t, 54.0, 61.2);
  inkText('Visa or Mastercard', 1300, 270, 44, { font: FONT.type, alpha: fade(t, 56.1, 61.2, .2) });
  if (t > 57.8) { const pile = t < 60.04 ? spring(t, 57.8) : 1 - spring(t, 60.04, .35);  // "most people think they keep the most" — then "They don't."
    withCam(1, () => { for (let i = 0; i < 28; i++) coin(820 + (i % 7) * 46, 820 - Math.floor(i / 7) * 34 - (1 - pile) * 40, 26 * Math.max(0, pile), 0); }); }
  if (t > 60.04) { inkText("THEY DON'T.", 1300, 400, 86, { color: GOLD, scale: .8 + .2 * spring(t, 60.04), alpha: fade(t, 60.04, 61.4, .15) }); }
  if (t > 61.5) { inkText('≈ 0.1%', 1300, 520, 120, { color: GOLD, scale: .8 + .2 * spring(t, 62.4) }); inkText('a tiny slice', 1300, 610, 44, { font: FONT.type, alpha: clamp((t - 61.5) / .3) }); }
});


// 11. PLAZA — stop 3, your bank: the big one (64.7 - 73.1)
scene(64.7, 73.1, t => {
  CAM = { x: keys(t, [[64.7, 1100], [73.1, 1380]]), y: keys(t, [[64.7, 560], [73.1, 600]]), z: keys(t, [[64.7, 1.3], [73.1, 1.6]]), r: 0 };
  drawBG('bg_plaza', false);
  withCam(1, () => { const tq = twos(t);
    BLD.forEach(([n, x, y, h], i) => { const gulp = i === 2 && t > 68.5 ? Math.max(0, Math.sin((t - 68.5) * 16)) * Math.exp(-(t - 68.5) * 1.5) * .05 : 0; sprite(n, x, y, h, { t: tq, still: true, sq: gulp }); });
    if (t > 68.5) for (let k = 0; k < 18; k++) { const u = ((t - 68.5) / 1.0 + k / 18) % 1; if (t - 68.5 < k / 18) continue;
      coin(lerp(820, 1450, u), lerp(980, 700, u) - Math.sin(u * Math.PI) * 220, 22, u * 12, { alpha: u > .9 ? (1 - u) * 10 : 1 }); }
    sprite('lex_pointL', 1780, 930, 430, { t: tq, pop: 65.9 });
  });
  drawNear('bg_plaza');
  bannerText('STOP 3 · YOUR BANK', 960, 150, 62, t, 64.85, 73.2);
  inkText('the bank that gave you the card', 960, 250, 40, { font: FONT.type, alpha: fade(t, 65.8, 68.4, .2) });
  inkText('THE BIG ONE', 960, 250, 70, { color: GOLD, alpha: fade(t, 68.5, 69.7, .15) });
  if (t > 69.8) { inkText('INTERCHANGE', 960, 260, 92, { color: GOLD, scale: .8 + .2 * spring(t, 69.8) }); inkText('= most of the fee', 960, 350, 48, { font: FONT.type, alpha: clamp((t - 71.2) / .3) }); }
});

// 12. VAULT — the bank pays you rewards (73.1 - 89.5)
scene(73.1, 89.5, t => {
  CAM = { x: keys(t, [[73.1, 900], [82, 1000], [89.5, 940]]), y: 560, z: keys(t, [[73.1, 1.15], [82.2, 1.2], [82.4, 1.05], [89.5, 1.12]]), r: 0 };
  drawBG('bg_vault');
  withCam(1, () => { const tq = twos(t);
    if (t < 82.3) {
      if (t < 75.3) sprite('lex_think', 960, 1000, 560, { t: tq, pop: 73.2 });
      else sprite('cust_2', 1350, 1010, 560, { t: tq, pop: 75.3 });
      // rewards fly out of the vault to the customer
      const R = [['coin', 76.5], ['prop_plane', 77.4], ['prop_key', 78.4], ['prop_stars', 78.6]];
      R.forEach(([n, t0], i) => { if (t < t0) return; const u = eio(prog(t, t0, .9)); const x = lerp(420, 1080 + i * 70, u), y = lerp(560, 430 - i * 60, u) - Math.sin(u * Math.PI) * 160;
        if (n === 'coin') coin(x, y, 46, t * 4); else sprite(n, x, y + 80, 150, { t: tq, still: true, shadow: false, rot: Math.sin(t * 3 + i) * .08 }); });
    } else {
      sprite(t < 85.1 ? 'gold_arms' : 'gold_coin', 960, 1010, 560, { t: tq, pop: 82.4 });
      if (t > 85.1) sprite('lex_think', 1600, 1040, 520, { t: tq, pop: 85.3 });
    }
  });
  drawNear('bg_vault');
  inkText('WHAT DOES THE BANK DO WITH IT?', 960, 150, 64, { alpha: fade(t, 73.2, 75.2, .15) });
  inkText('IT PAYS YOU', 960, 150, 90, { color: GOLD, alpha: fade(t, 75.3, 80.3, .15), scale: .85 + .15 * spring(t, 75.3) });
  const lbl = [['CASH BACK', 76.5], ['AIRLINE MILES', 77.4], ['HOTEL POINTS', 78.4]];
  lbl.forEach(([w, t0], i) => inkText(w, 1500, 330 + i * 70, 46, { color: i ? PAPER : GOLD, alpha: fade(t, t0, 82.2, .15) }));
  inkText('…funded by the swipe fee', 960, 960, 50, { font: FONT.type, alpha: fade(t, 80.4, 82.2, .2) });
  inkText('FANCIER CARD = BIGGER FEE', 960, 150, 74, { color: GOLD, alpha: fade(t, 82.4, 89.6, .15) });
  if (t > 87.6) { inkText('UP TO 4%', 960, 330, 150, { color: GOLD, scale: .8 + .2 * spring(t, 87.6) }); }
  sourceCard('National Retail Federation (retailer group)', 'premium rewards card fees can reach ~4%', t, 85.6, 89.4);
});

// 13. STORE — one price for everybody (89.5 - 105.2)
scene(89.5, 105.2, t => {
  CAM = { x: keys(t, [[89.5, 960], [99, 960], [105.2, 1000]]), y: keys(t, [[89.5, 560], [105.2, 600]]), z: keys(t, [[89.5, 1.05], [93, 1.1], [93.1, 1.5], [98.9, 1.55], [99.0, 1.05], [105.2, 1.12]]), r: 0 };
  if (t > 93.1 && t < 99.0) { CAM.x = 970; CAM.y = 345; }
  drawBG('bg_store');
  withCam(1, () => { const tq = twos(t);
    // hanging price sign
    ctx.save(); ctx.translate(970, 184); ctx.rotate(Math.sin(t * 1.3) * .012); ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = `74px ${FONT.slab}`; ctx.fillText('$4.99', -20, 6);
    if (t > 94.8) { const k = eout(prog(t, 94.8, .6)); ctx.fillStyle = `rgba(232,176,75,${.85 * k})`; ctx.fillRect(110, -40, 26 * k, 80); ctx.font = `24px ${FONT.type}`; ctx.fillStyle = INK; if (t > 95.6) ctx.fillText('↑ card fee', 123, 62); }
    ctx.restore();
    if (t < 99.0) sprite(t < 95.4 ? 'cashier_1' : 'cashier_2', 1300, 1060, 720, { t: tq, pop: 89.6 });
    else {
      sprite('cash_1', 430, 1060, 640, { t: tq, pop: 99.1 });
      walker('debit_walkA', 'debit_walkB', lerp(1900, 1050, prog(t, 100.7, 1.0)), 1040, 430, t, { hop: t < 101.7 ? 10 : 0 });
      if (t > 102.8) sprite('cust_1', 1550, 1060, 640, { t: tq, pop: 102.8 });
    }
  });
  drawNear('bg_store');
  inkText('NO EXTRA CHARGE FOR CARDS', 960, 950, 56, { alpha: fade(t, 89.6, 93.0, .15) });
  inkText('ONE PRICE ON THE SHELF', 960, 950, 60, { color: GOLD, alpha: fade(t, 93.1, 95.4, .15) });
  inkText('the fee is BAKED INTO the price', 960, 950, 52, { font: FONT.type, alpha: fade(t, 95.5, 98.9, .15) });
  if (t > 99.0) {
    const tick = (x, y, ok, t0) => { if (t < t0) return; const k = spring(t, t0, .4); inkText(ok ? '✓ CASH BACK' : 'pays the sliver', x, y, ok ? 50 : 40, { color: ok ? GOLD : PAPER, scale: k, font: ok ? FONT.slab : FONT.type }); };
    tick(430, 330, false, 99.6); tick(1050, 520, false, 101.3); tick(1550, 330, true, 103.5);
    inkText('ONLY ONE GETS CASH BACK', 960, 960, 66, { color: GOLD, alpha: fade(t, 102.8, 105.3, .15) });
  }
});

// 14. EVIDENCE #2 — the Boston Fed study (105.2 - 109.7)
scene(105.2, 109.7, t => {
  CAM = { x: keys(t, [[105.2, 980], [109.7, 1020]]), y: 560, z: keys(t, [[105.2, 1.05], [109.7, 1.12]]), r: 0 };
  drawBG('bg_econ');
  withCam(1, () => sprite('econ_1', 1250, 1060, 700, { t: twos(t), pop: 105.3 }));
  drawNear('bg_econ');
  bannerText('EVIDENCE #2', 700, 170, 66, t, 105.4, 109.8);
  inkText('Federal Reserve Bank of Boston', 700, 270, 46, { font: FONT.type, alpha: fade(t, 106.1, 109.8, .2) });
  inkText('economists MEASURED it', 700, 340, 50, { color: GOLD, alpha: fade(t, 108.2, 109.8, .15) });
  sourceCard('Schuh, Shy & Stavins — Federal Reserve Bank of Boston', 'Public Policy Discussion Paper 10-03 (2010)', t, 105.6, 109.7);
});

// 15. TWO HOUSES — $149 a year from cash households to card households (109.7 - 116.4)
scene(109.7, 116.4, t => {
  CAM = { x: 1020, y: keys(t, [[109.7, 560], [116.4, 520]]), z: keys(t, [[109.7, 1.0], [116.4, 1.06]]), r: 0 };
  drawBG('bg_houses');
  withCam(1, () => { const tq = twos(t);
    sprite('cash_1', 330, 1060, 470, { t: tq, pop: 110.8 });
    sprite('cust_2', 1720, 1060, 470, { t: tq, pop: 111.4 });
    if (t > 112.2) for (let k = 0; k < 8; k++) { const u = ((t - 112.2) / 1.4 + k / 8) % 1; if (t - 112.2 < k / 8 * 1.4) continue;
      coin(lerp(560, 1500, u), 560 - Math.sin(u * Math.PI) * 260, 26, u * 10); }
  });
  drawNear('bg_houses');
  inkText('CASH HOUSEHOLD', 520, 300, 46, { alpha: fade(t, 110.8, 116.5, .2) });
  inkText('CARD HOUSEHOLD', 1500, 300, 46, { color: GOLD, alpha: fade(t, 111.4, 116.5, .2) });
  if (t > 112.6) { inkText('$' + Math.round(149 * eout(prog(t, 112.7, 1.0))), 1010, 160, 130, { color: GOLD }); inkText('PER YEAR (EST.)', 1010, 250, 40, { alpha: clamp((t - 114.3) / .3) }); }
  sourceCard('Federal Reserve Bank of Boston (2010)', 'avg. cash-paying household → card users ≈ $149/yr', t, 112.4, 116.4);
});

// 16. FAIR WARNING — old data (116.4 - 126.3)
scene(116.4, 126.3, t => {
  CAM = { x: keys(t, [[116.4, 900], [126.3, 980]]), y: 560, z: keys(t, [[116.4, 1.1], [121.6, 1.18], [121.7, 1.05], [126.3, 1.1]]), r: 0 };
  drawBG('bg_econ');
  withCam(1, () => { const tq = twos(t);
    if (t < 121.7) { lexTalk(1350, 1080, 720, t, { head: t > 116.4 && t < 117.4 ? 8 : undefined });
      const k = spring(t, 118.0, .5); sprite('prop_paper', 640, 930, 420 * Math.max(.001, k), { t: tq, still: true, shadow: false, rot: -.06 }); }
    else sprite('econ_2', 1250, 1060, 700, { t: tq, pop: 121.7 });
  });
  drawNear('bg_econ');
  if (t > 118.4 && t < 121.7) { const k = spring(t, 118.5, .35); ctx.save(); ctx.translate(560, 470); ctx.rotate(-.18); ctx.scale(2 - k, 2 - k); ctx.globalAlpha = clamp(k * 1.5);
    ctx.strokeStyle = '#b3261e'; ctx.lineWidth = 8; ctx.strokeRect(-150, -52, 300, 104); ctx.fillStyle = '#b3261e'; ctx.font = `70px ${FONT.slab}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('2010', 0, 4); ctx.restore(); }
  inkText('FAIR WARNING', 960, 150, 76, { color: GOLD, alpha: fade(t, 116.4, 119.6, .15) });
  inkText('fees have grown since', 960, 150, 64, { alpha: fade(t, 119.7, 121.6, .15) });
  inkText('THE SHAPE OF THE PROBLEM', 700, 200, 62, { color: GOLD, alpha: fade(t, 122.4, 126.4, .15) });
  inkText("— not today's exact bill", 700, 280, 46, { font: FONT.type, alpha: fade(t, 124.1, 126.4, .2) });
});

// 17. THE DEBIT CLUE — receipts (126.3 - 146.2)
function receipt(x, y, h, title, fee, col, k, t0, t) {
  sprite('prop_receipt', x, y, h * Math.max(.001, k), { t, still: true, shadow: false });
  if (k < .9) return; const top = y - h;
  ctx.save(); ctx.textAlign = 'center'; ctx.fillStyle = INK; ctx.font = `${h * .038}px ${FONT.type}`;
  ctx.fillText('GROCERIES  $100.00', x + h * .045, top + h * .3); ctx.fillText(title, x + h * .045, top + h * .42);
  ctx.font = `${h * .038}px ${FONT.slab}`; ctx.fillText('HIDDEN SWIPE FEE', x + h * .045, top + h * .58);
  ctx.fillStyle = col; ctx.font = `${h * .11}px ${FONT.slab}`; if (t > t0) ctx.fillText(fee, x + h * .045, top + h * .76); ctx.restore();
}
scene(126.3, 146.2, t => {
  const close = t > 135.0;
  CAM = close ? { x: 960, y: keys(t, [[135, 600], [146.2, 560]]), z: keys(t, [[135, 1.25], [142.7, 1.3], [142.8, 1.1], [146.2, 1.15]]), r: 0 }
              : { x: keys(t, [[126.3, 900], [135, 1000]]), y: 560, z: keys(t, [[126.3, 1.05], [135, 1.12]]), r: 0 };
  drawBG('bg_office');
  withCam(1, () => { const tq = twos(t);
    if (!close) {
      sprite(t < 128.8 ? 'lex_p2' : 'lex_pointL', 1350, 1060, 700, { t: tq, pop: 126.4 });
      if (t > 128.9) sprite('debit_wave', 640, 1000, 430, { t: tq, pop: 128.9 });
    } else {
      if (t > 142.8) { sprite('card_3', 1700, 1050, 360, { t: tq, pop: 142.8 }); }
    }
  });
  drawNear('bg_office');
  if (close) withCam(1, () => { const tq = twos(t);
    receipt(720, 900, 560, 'PAID WITH DEBIT', '$0.27', '#1f7a4a', spring(t, 135.2, .5), 136.6, tq);
    receipt(1230, 900, 560, 'PAID WITH CREDIT', '$2.36', '#b3261e', spring(t, 138.5, .5), 140.1, tq); });
  if (!close) {
    inkText('A CLUE MOST PEOPLE MISS', 960, 150, 70, { color: GOLD, alpha: fade(t, 126.3, 128.8, .15) });
    inkText('DEBIT PLAYS BY DIFFERENT RULES', 960, 150, 64, { alpha: fade(t, 128.9, 135.0, .15) });
    inkText('federal rules CAP the debit fee', 960, 235, 46, { font: FONT.type, alpha: fade(t, 131.3, 135.0, .2) });
    sourceCard('Federal Reserve Regulation II — debit cap 21¢ + 0.05% (+1¢)', 'note: a federal appeals court struck this cap down in Oct 2026 — it may change', t, 131.4, 135.0);
  } else {
    inkText('ON A $100 PURCHASE', 960, 150, 64, { alpha: fade(t, 135.1, 142.7, .15) });
    if (t > 142.8) { inkText('SAME GROCERIES', 960, 150, 64, { alpha: clamp((t - 142.8) / .2) }); inkText('≈ 9× THE FEE', 960, 250, 110, { color: GOLD, scale: .8 + .2 * spring(t, 143.6) }); }
    sourceCard('Reg II debit cap · MPC avg. credit fee 2.36% (2025)', '', t, 142.9, 146.2);
  }
});

// 18. YOUR CALL — not financial advice (146.2 - 152.6)
scene(146.2, 152.6, t => {
  CAM = { x: keys(t, [[146.2, 960], [152.6, 1040]]), y: 560, z: keys(t, [[146.2, 1.05], [152.6, 1.12]]), r: 0 };
  drawBG('bg_office');
  withCam(1, () => { if (t < 151.0) lexTalk(960, 1080, 720, t); else sprite('lex_clip', 960, 1070, 700, { t: twos(t), pop: 151.0 }); });
  drawNear('bg_office');
  inkText("THAT'S YOUR CALL", 960, 150, 74, { color: GOLD, alpha: fade(t, 148.1, 151.0, .15) });
  inkText('This is NOT financial advice — evidence only.', 960, 240, 42, { font: FONT.type, alpha: fade(t, 149.2, 152.7, .2) });
  inkText("HERE'S WHAT YOU CAN CHECK", 960, 150, 70, { alpha: fade(t, 151.0, 152.7, .15) });
});

// 19. GAS STATION — cash prices exist (152.6 - 157.0)
scene(152.6, 157.0, t => {
  CAM = { x: keys(t, [[152.6, 1100], [157, 1480]]), y: keys(t, [[152.6, 540], [157, 420]]), z: keys(t, [[152.6, 1.0], [157, 1.5]]), r: 0 };
  drawBG('bg_gas');
  withCam(1, () => {
    ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const panel = (y, lab, pr, col) => { ctx.fillStyle = INK; ctx.font = `30px ${FONT.slab}`; ctx.fillText(lab, 1728, y - 34); ctx.fillStyle = col; ctx.font = `64px ${FONT.slab}`; ctx.fillText(pr, 1728, y + 18); };
    panel(234, 'CASH', '$3.39', '#1f7a4a'); panel(372, 'CREDIT', '$3.49', '#b3261e');
    ctx.fillStyle = '#5a5246'; ctx.font = `20px ${FONT.type}`; ctx.fillText('EXAMPLE PRICES', 1728, 455); ctx.restore();
    walker('cust_walkA', 'cust_walkB', lerp(-100, 760, prog(t, 152.8, 2.6)), 1040, 430, t);
  });
  drawNear('bg_gas');
  inkText('✓ LOOK FOR CASH PRICES', 760, 150, 70, { color: GOLD, scale: .85 + .15 * spring(t, 152.9) });
  inkText('now you know why they exist', 760, 240, 46, { font: FONT.type, alpha: fade(t, 155.3, 157.1, .2) });
});

// 20. CHECKLIST (157.0 - 168.4)
scene(157.0, 168.4, t => {
  CAM = { x: 960, y: 560, z: keys(t, [[157, 1.0], [168.4, 1.06]]), r: 0 };
  drawBG('bg_office'); ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fillRect(0, 0, W, H);
  // big clipboard
  const k = spring(t, 157.0, .5);
  ctx.save(); ctx.translate(820, 560); ctx.scale(k, k); ctx.rotate(-.02);
  ctx.fillStyle = '#7a5a2e'; ctx.beginPath(); ctx.roundRect(-430, -420, 860, 860, 30); ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke();
  ctx.fillStyle = PAPER; ctx.fillRect(-380, -360, 760, 770); ctx.strokeRect(-380, -360, 760, 770);
  ctx.fillStyle = GOLD; ctx.beginPath(); ctx.roundRect(-120, -450, 240, 90, 18); ctx.fill(); ctx.stroke();
  ctx.fillStyle = INK; ctx.font = `52px ${FONT.slab}`; ctx.textAlign = 'center'; ctx.fillText('WHAT YOU CAN CHECK', 0, -270);
  const items = [['Cash prices at gas stations', 157.0], ['Rewards card? Pay it in full', 158.7], ['Watch receipts for a card surcharge', 163.0]];
  items.forEach(([s0, t0], i) => { const y = -150 + i * 170; ctx.lineWidth = 6; ctx.strokeStyle = INK; ctx.strokeRect(-330, y - 40, 70, 70);
    ctx.textAlign = 'left'; ctx.font = `40px ${FONT.type}`; ctx.fillStyle = INK; ctx.globalAlpha = clamp((t - t0 + .6) / .3); ctx.fillText(s0, -230, y + 8); ctx.globalAlpha = 1;
    if (t > t0 + .4) { const u = eout(prog(t, t0 + .4, .3)); ctx.strokeStyle = '#1f7a4a'; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-318, y - 5); ctx.lineTo(-318 + 22 * Math.min(1, u * 2), y + 18 * Math.min(1, u * 2)); if (u > .5) ctx.lineTo(-296 + 50 * (u - .5) * 2, y + 18 - 60 * (u - .5) * 2); ctx.stroke(); } });
  ctx.restore();
  withCam(1, () => { const tq = twos(t);
    if (t > 159.4 && t < 163.0) { const m = t < 160.5 ? 'monster_sneak' : t < 161.8 ? 'monster_chomp' : 'monster_full'; sprite(m, 1600, 1040, 520, { t: tq, pop: 159.4, walk: t < 160.5 ? 8 : 0, bpm: 200 });
      if (t < 160.5) sprite('prop_stars', 1330, 760, 120, { t: tq, still: true, shadow: false }); }
    else sprite('lex_clip', 1600, 1060, 640, { t: tq, pop: t < 160 ? 157.2 : 163.0 }); });
  inkText('INTEREST eats the rewards — fast', 960, 1000, 50, { font: FONT.type, alpha: fade(t, 160.5, 162.9, .2) });
  inkText('= the swipe fee, finally out in the open', 960, 1000, 44, { font: FONT.type, color: GOLD, alpha: fade(t, 165.6, 168.5, .2) });
});

// 21. SUBSCRIBE + CASE CLOSED (168.4 - 178.0)
scene(168.4, 178.0, t => {
  CAM = { x: 960, y: 560, z: keys(t, [[168.4, 1.05], [178, 1.12]]), r: 0 };
  drawBG('bg_office');
  withCam(1, () => { const tq = twos(t);
    if (t < 174.4) sprite('lex_thumb', 1450, 1070, 700, { t: tq, pop: 168.5 });
    else sprite('lex_stamp', 1450, 1070, 720, { t: tq, pop: 174.4, sq: t > 174.6 && t < 174.9 ? .08 : 0 }); });
  drawNear('bg_office');
  if (t < 174.4) {
    const k = spring(t, 169.8, .5); ctx.save(); ctx.globalAlpha = fade(t, 168.5, 174.4, .2); ctx.translate(700, 420); ctx.scale(.8 + .2 * k, .8 + .2 * k);
    ctx.fillStyle = '#c8352a'; ctx.beginPath(); ctx.roundRect(-260, -70, 520, 140, 70); ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = INK; ctx.stroke();
    ctx.fillStyle = PAPER; ctx.font = `70px ${FONT.slab}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('SUBSCRIBE', 0, 6); ctx.restore();
    inkText('Which money trap should Lex', 700, 620, 50, { alpha: fade(t, 170.9, 174.4, .2) });
    inkText('investigate next?  ↓ comment', 700, 690, 50, { color: GOLD, alpha: fade(t, 171.4, 174.4, .2) });
  } else {
    if (t > 174.6) { const k = spring(t, 174.6, .3); ctx.save(); ctx.translate(700, 450); ctx.rotate(-.12); ctx.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k); ctx.globalAlpha = clamp(k * 2);
      ctx.strokeStyle = '#b3261e'; ctx.lineWidth = 12; ctx.strokeRect(-330, -80, 660, 160); ctx.fillStyle = '#b3261e'; ctx.font = `100px ${FONT.slab}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('CASE CLOSED', 0, 6); ctx.restore(); }
    inkText("I'M LEX.", 700, 680, 70, { alpha: clamp((t - 174.6) / .2) });
    inkText('FOLLOW THE MONEY.', 700, 770, 70, { color: GOLD, alpha: clamp((t - 175.6) / .3) });
  }
  if (t > 177.0) { const u = prog(t, 177.0, 1.0); const r = Math.hypot(W, H) * .55 * (1 - eio(u)); ctx.fillStyle = INK; ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.arc(1450, 520, Math.max(.1, r), 0, 7); ctx.fill('evenodd'); }
});

const tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; const tctx = tmp.getContext('2d');
// ---------------- render ----------------
const CUTS = SC.slice(1).map(s => s.t0);
const IRIS = [3.3, 21.0, 42.0, 73.1, 89.5, 105.2, 126.3, 146.2];
const WHIP = CUTS.filter(c => !IRIS.some(i => Math.abs(i - c) < .05) && c !== 2.0);
window.render = function (t) {
  T = t; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
  let s = SC[0]; for (const q of SC) if (t >= q.t0 && t < q.t1) s = q;
  // gentle gate weave (old projector)
  const f = Math.floor(t * 24); const gx = Math.sin(f * 1.7) * 1.2, gy = Math.sin(f * 2.3) * 1.5;
  ctx.save(); ctx.translate(gx, gy); s.draw(t); ctx.restore();
  let wm = 0; for (const c of WHIP) { const d = Math.abs(t - c); if (d < .15) wm = Math.max(wm, 1 - d / .15); }
  if (wm > .03) { tctx.clearRect(0, 0, W, H); tctx.drawImage(cv, 0, 0); ctx.fillStyle = INK; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 8; i++) { ctx.globalAlpha = 1 / (i + 1.15); ctx.drawImage(tmp, (i - 4) * wm * 45, 0); } ctx.globalAlpha = 1; }
  for (const c of IRIS) iris(t, c);
  filmFX(t);
};

// ---------------- boot ----------------
(async () => {
  const fonts = [['Alfa Slab One', 'node_modules/@fontsource/alfa-slab-one/files/alfa-slab-one-latin-400-normal.woff2'],
    ['Special Elite', 'node_modules/@fontsource/special-elite/files/special-elite-latin-400-normal.woff2'],
    ['Inter', 'node_modules/@fontsource/inter/files/inter-latin-700-normal.woff2']];
  await Promise.all(fonts.map(async ([fam, u]) => { const ff = new FontFace(fam, `url(${u})`); await ff.load(); document.fonts.add(ff); }));
  await Promise.all(NAMES.map(loadImg));
  makeNearRows('bg_cafe', 796); makeNear('bg_vault', .7); makeNear('bg_plaza', .72);
  makeNearRows('bg_store', 814); makeNearRows('bg_econ', 806); makeNearRows('bg_office', 812); makeNear('bg_gas', .78); makeNear('bg_houses', .8);
  window.render(0); window.READY = true;
})();
