// "Every Time You Tap Your Card, 3 Companies Take a Cut" — The Detective Lex
// One continuous 3D world (three.js) + crisp 2D typography composited on top.
// Contract for studio/render_chunk.py: window.READY, window.DUR, render(t) draws on <canvas id="c">.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';

const W = 1920, H = 1080;
const out = document.getElementById('c');
const ctx = out.getContext('2d');

// ---------- palette ----------
const C = {
  bg: 0x0f1115, ink: '#F3EFE6', dim: '#A9A49A', gold: '#E8B04B', red: '#E5533D', teal: '#3FB6A8',
  goldH: 0xE8B04B, redH: 0xE5533D, tealH: 0x3FB6A8, navy: 0x17202c, wood: 0x5a3b26,
};

// ---------- math / easing ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;          // easeInOutCubic
const eout = x => 1 - Math.pow(1 - x, 3);
const eexpo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
const eback = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const prog = (t, a, d) => clamp((t - a) / d);
const spring = (t, a, d = .7) => { const u = (t - a) / d; if (u <= 0) return 0; if (u >= 1.6) return 1; return 1 - Math.exp(-5.5 * u) * Math.cos(8.5 * u); };
const fadeIO = (t, a, b, f = .35) => clamp(Math.min((t - a) / f, (b - t) / f));
function keys(t, ks, ease = eio) {           // ks: [[t, value(number|array)], ...]
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 0; i < ks.length - 1; i++) {
    const [t0, v0] = ks[i], [t1, v1] = ks[i + 1];
    if (t <= t1) { const k = ease((t - t0) / (t1 - t0)); return Array.isArray(v0) ? v0.map((x, j) => lerp(x, v1[j], k)) : lerp(v0, v1, k); }
  }
  return ks[ks.length - 1][1];
}
const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(42);

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.domElement.id = 'gl'; document.body.appendChild(renderer.domElement);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.82;
renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
scene.background = new THREE.Color(C.bg);
scene.fog = new THREE.FogExp2(C.bg, 0.018);
const pmrem = new THREE.PMREMGenerator(renderer);
const ROOMENV = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environment = ROOMENV; const BGCOL = new THREE.Color(C.bg);
scene.environmentIntensity = 0.55;
const camera = new THREE.PerspectiveCamera(32, W / H, 0.1, 400);
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.28, 0.5, 0.92);
composer.addPass(bloom);
const bokehPass = new BokehPass(scene, camera, { focus: 10, aperture: 0.0006, maxblur: 0.006 });
composer.addPass(bokehPass);
composer.addPass(new OutputPass());

// lights (shared)
const hemi = new THREE.HemisphereLight(0xffe9cc, 0x10141c, 0.55); scene.add(hemi);
const key = new THREE.SpotLight(0xffd9a8, 300, 60, Math.PI / 5.5, 0.6, 1.6);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.radius = 6;
scene.add(key, key.target);
const rim = new THREE.DirectionalLight(0x7fb8ff, 0.9); scene.add(rim);

// ---------- canvas textures ----------
function ctex(w, h, draw, srgb = true) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d'); draw(g, w, h);
  const tx = new THREE.CanvasTexture(cv); if (srgb) tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  tx.userData = { cv, g, draw }; return tx;
}
function woodTex() {
  return ctex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#4a2f1d'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260; i++) {
      const y = rnd() * h, a = .04 + rnd() * .08;
      g.strokeStyle = `rgba(${rnd() > .5 ? '255,210,160' : '20,10,4'},${a})`; g.lineWidth = 1 + rnd() * 5;
      g.beginPath(); g.moveTo(0, y);
      for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * .01 + i) * 6 + (rnd() - .5) * 3);
      g.stroke();
    }
    for (let p = 0; p < 6; p++) { g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, p * h / 6, w, 3); }
  });
}
const WOOD = woodTex(); WOOD.wrapS = WOOD.wrapT = THREE.RepeatWrapping; WOOD.repeat.set(2, 1);
function radialTex(col) {
  return ctex(128, 128, (g, w) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, col); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); });
}
const FONT = { sans: 'Inter', black: 'Archivo Black', mono: 'JetBrains Mono' };

// ---------- materials ----------
const M = {
  wood: new THREE.MeshStandardMaterial({ map: WOOD, roughness: .62, metalness: 0 }),
  gold: new THREE.MeshStandardMaterial({ color: C.goldH, metalness: 1, roughness: .28 }),
  dark: new THREE.MeshStandardMaterial({ color: 0x1c1f26, roughness: .5, metalness: .2 }),
  paper: new THREE.MeshStandardMaterial({ color: 0xcfc6b4, roughness: .95 }),
  red: new THREE.MeshStandardMaterial({ color: C.redH, roughness: .4, emissive: C.redH, emissiveIntensity: .25 }),
  teal: new THREE.MeshStandardMaterial({ color: C.tealH, roughness: .35, emissive: C.tealH, emissiveIntensity: .15 }),
  wall: new THREE.MeshStandardMaterial({ color: 0x1a1714, roughness: 1 }),
};

// ---------- reusable models ----------
function makeCard(brand = 'LEX BANK', premium = false) {
  const tx = ctex(1024, 646, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h);
    if (premium) { gr.addColorStop(0, '#2a2a2e'); gr.addColorStop(.5, '#121214'); gr.addColorStop(1, '#3a3530'); }
    else { gr.addColorStop(0, '#1f6f6a'); gr.addColorStop(.55, '#123c46'); gr.addColorStop(1, '#0c2430'); }
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.globalAlpha = .08; for (let i = 0; i < 40; i++) { g.strokeStyle = '#fff'; g.beginPath(); g.arc(w * .9, h * 1.1, 80 + i * 18, 0, 7); g.stroke(); } g.globalAlpha = 1;
    // chip
    const cg = g.createLinearGradient(110, 230, 250, 340); cg.addColorStop(0, '#f6d48a'); cg.addColorStop(1, '#b8862f');
    g.fillStyle = cg; g.beginPath(); g.roundRect(110, 230, 150, 112, 16); g.fill();
    g.strokeStyle = 'rgba(80,50,10,.6)'; g.lineWidth = 3; for (const y of [268, 304]) { g.beginPath(); g.moveTo(110, y); g.lineTo(260, y); g.stroke(); }
    g.beginPath(); g.moveTo(185, 230); g.lineTo(185, 342); g.stroke();
    // contactless
    g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 7; g.lineCap = 'round';
    for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(330, 286, 22 + i * 18, -0.75, 0.75); g.stroke(); }
    g.fillStyle = '#F3EFE6'; g.font = `800 52px ${FONT.sans}`; g.fillText(brand, 110, 140);
    g.font = `500 54px ${FONT.mono}`; g.fillText('••••  ••••  ••••  4417', 110, 470);
    g.font = `600 30px ${FONT.sans}`; g.globalAlpha = .7; g.fillText(brand === 'DEBIT' ? 'DEBIT' : premium ? 'PREMIUM REWARDS' : 'CARDHOLDER', 110, 560);
  });
  const geo = new RoundedBoxGeometry(3.37, 2.125, 0.045, 4, 0.16);
  const face = new THREE.MeshPhysicalMaterial({ map: tx, roughness: .32, metalness: .25, clearcoat: 1, clearcoatRoughness: .12 });
  const m = new THREE.Mesh(geo, face); m.castShadow = true;
  // planar UVs so the face texture maps on the front
  const pos = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / 3.37 + .5, pos.getY(i) / 2.125 + .5);
  return m;
}
function makeCoin(r = .5, h = .1) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 48), M.gold); m.castShadow = true; return m;
}
function makeCup() {
  const pts = [];
  for (let i = 0; i <= 20; i++) { const y = i / 20 * 1.6; pts.push(new THREE.Vector2(.42 + y * .13, y)); }
  const cup = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), new THREE.MeshStandardMaterial({ color: 0xf4efe6, roughness: .7, side: THREE.DoubleSide }));
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(.6, .55, .5, 48, 1, true), new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: .9, side: THREE.DoubleSide }));
  sleeve.position.y = .75;
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(.66, .66, .14, 48), new THREE.MeshStandardMaterial({ color: 0x1e1e20, roughness: .4 }));
  lid.position.y = 1.66;
  const g = new THREE.Group(); g.add(cup, sleeve, lid); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
function screenTex() { return ctex(512, 320, () => { }); }
function drawScreen(tx, mode, amt) {
  const { g, cv } = tx.userData; const w = cv.width, h = cv.height;
  g.fillStyle = mode === 'ok' ? '#0e3b2f' : '#0b1220'; g.fillRect(0, 0, w, h);
  g.textAlign = 'center'; g.fillStyle = '#F3EFE6';
  if (mode === 'ok') {
    g.strokeStyle = '#46e3a6'; g.lineWidth = 18; g.lineCap = 'round'; g.beginPath(); g.moveTo(190, 150); g.lineTo(240, 200); g.lineTo(330, 100); g.stroke();
    g.font = `800 44px ${FONT.sans}`; g.fillText('APPROVED', 256, 280);
  } else {
    g.font = `500 32px ${FONT.mono}`; g.fillStyle = '#9fb3c8'; g.fillText('TOTAL', 256, 90);
    g.font = `800 96px ${FONT.sans}`; g.fillStyle = '#F3EFE6'; g.fillText(amt, 256, 200);
    g.font = `600 30px ${FONT.sans}`; g.fillStyle = '#9fb3c8'; g.fillText('Tap to pay', 256, 270);
  }
  tx.needsUpdate = true;
}
function makeTerminal() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new RoundedBoxGeometry(1.9, 2.9, .5, 4, .16), new THREE.MeshStandardMaterial({ color: 0x23262d, roughness: .45, metalness: .3 }));
  body.castShadow = true; g.add(body);
  const st = screenTex(); drawScreen(st, 'amt', '$5.00');
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.56, .98), new THREE.MeshBasicMaterial({ map: st, toneMapped: false }));
  scr.position.set(0, .7, .26); g.add(scr);
  for (let i = 0; i < 12; i++) {
    const k = new THREE.Mesh(new RoundedBoxGeometry(.38, .22, .08, 2, .04), new THREE.MeshStandardMaterial({ color: 0x3a3f48, roughness: .5 }));
    k.position.set(-.48 + (i % 3) * .48, -.15 - Math.floor(i / 3) * .3, .27); g.add(k);
  }
  g.userData.screen = st; return g;
}
function makeBill() {
  const tx = ctex(512, 220, (g, w, h) => {
    g.fillStyle = '#c9d3bd'; g.fillRect(0, 0, w, h); g.strokeStyle = '#4c6a4c'; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = '#3d5a3d'; g.font = `800 110px ${FONT.black}`; g.textAlign = 'center'; g.fillText('$5', w / 2, 150);
  });
  const m = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.1, .01), new THREE.MeshStandardMaterial({ map: tx, roughness: .85 }));
  m.castShadow = true; return m;
}
function pedestal(kind) {
  const g = new THREE.Group();
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.25, .5, 48), new THREE.MeshStandardMaterial({ color: 0x23262d, roughness: .35, metalness: .6 }));
  ped.position.y = .25; ped.castShadow = ped.receiveShadow = true; g.add(ped);
  let obj;
  if (kind === 'cash') { obj = new THREE.Group(); for (let i = 0; i < 5; i++) { const b = makeBill(); b.scale.setScalar(.7); b.position.y = i * .03; b.rotation.z = (i - 2) * .05; obj.add(b); } obj.rotation.x = -.35; }
  else obj = makeCard(kind === 'debit' ? 'DEBIT' : 'LEX BANK', kind === 'debit');
  if (kind !== 'cash') obj.scale.setScalar(.62);
  obj.position.y = 1.5; g.add(obj); g.userData.obj = obj; return g;
}
function person(color) {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color, roughness: .6 });
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(.55, 1.3, 8, 24), mat); b.position.y = 1.2;
  const h = new THREE.Mesh(new THREE.SphereGeometry(.42, 32, 24), mat); h.position.y = 2.55;
  g.add(b, h); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
function floor(w = 60, d = 40, mat = M.wood) {
  const f = new THREE.Mesh(new THREE.BoxGeometry(w, .4, d), mat); f.position.y = -.2; f.receiveShadow = true; return f;
}
function bokeh(group, n, area, y, colors) {
  for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: radialTex(colors[i % colors.length]), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .55 }));
    const sz = 1.5 + rnd() * 3; s.scale.set(sz, sz, 1);
    s.position.set((rnd() - .5) * area, y + rnd() * 8, -14 - rnd() * 10); group.add(s);
  }
}

// ---------- loaded assets (CC0: Kenney, Poly Haven) ----------
const GLL = new GLTFLoader(); const GCACHE = {}; const NEED = new Set(); const PENDING = [];
const KP = (kit, name) => encodeURI(`assets/kenney/${kit}/Models/GLB format/${name}.glb`);
function mdl(kit, name, size, pos = [0, 0, 0], rotY = 0, tint = null) {
  const g = new THREE.Group(); g.position.set(...pos); g.rotation.y = rotY; const u = KP(kit, name); NEED.add(u);
  g.userData = { src: u, size, tint }; PENDING.push(g); return g;
}
async function loadModels() {
  await Promise.all([...NEED].map(async u => { GCACHE[u] = await GLL.loadAsync(u); }));
  for (const g of PENDING) {
    const sc = GCACHE[g.userData.src].scene.clone(true);
    const sz = new THREE.Box3().setFromObject(sc).getSize(new THREE.Vector3()); sc.scale.setScalar(g.userData.size / Math.max(sz.x, sz.z));
    const b2 = new THREE.Box3().setFromObject(sc); sc.position.set(-(b2.min.x + b2.max.x) / 2, -b2.min.y, -(b2.min.z + b2.max.z) / 2);
    sc.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.material = o.material.clone(); o.material.roughness = Math.max(.5, o.material.roughness ?? .6); o.material.metalness = Math.min(.15, o.material.metalness ?? 0); if (g.userData.tint) o.material.color.multiply(new THREE.Color(g.userData.tint)); } });
    g.add(sc);
  }
}
const TL = new THREE.TextureLoader(); const TEXP = [];
function pbr(name, rep = 4, extra = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1, ...extra });
  const L = (suf, srgb) => { const p = TL.loadAsync(`assets/polyhaven/${name}_${suf}.jpg`).then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }); TEXP.push(p); return p; };
  L('Diffuse', true).then(t => { m.map = t; m.needsUpdate = true; }); L('nor_gl').then(t => { m.normalMap = t; m.needsUpdate = true; }); L('Rough').then(t => { m.roughnessMap = t; m.needsUpdate = true; });
  return m;
}

// ---------- 2.5D photo plates (image + depth map) and Lex billboards ----------
const PLATES = [];
const LEXIMG = new Image(); LEXIMG.src = 'assets/plates/L3_lex_34_left.png'; TEXP.push(LEXIMG.decode().catch(() => {}));
function loadTex(f, srgb) { const p = TL.loadAsync(`assets/plates/${f}`).then(t => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }); TEXP.push(p); return p; }
function plate(s, name, o = {}) {      // world-anchored, depth-displaced backdrop for set s
  const m = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveIntensity: o.int ?? 1.3, roughness: 1, metalness: 0, fog: false, displacementScale: o.amt ?? .22 });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(16 / 9, 1, 320, 180), m); mesh.visible = false; mesh.renderOrder = -1; scene.add(mesh);
  loadTex(name + '.jpg', true).then(t => { m.emissiveMap = t; m.needsUpdate = true; });
  loadTex(name + '_d.png').then(t => { m.displacementMap = t; m.needsUpdate = true; });
  const P = { s, mesh, o, placed: false }; PLATES.push(P); s.plate = P; return P;
}
function placePlate(P, live) {
  const o = P.o, r = live || P.s.update(o.ref ?? (P.s.t0 + P.s.t1) / 2) || {};
  const cp = new THREE.Vector3(...r.cp), ct = new THREE.Vector3(...r.ct);
  const dir = ct.clone().sub(cp); const d0 = dir.length(); dir.normalize();
  const D = o.dist ?? d0 * (o.k ?? 2.4);
  const c = cp.clone().addScaledVector(dir, D); c.y += (o.dy ?? 0) * D; c.x += (o.dx ?? 0) * D;
  P.mesh.position.copy(c); P.mesh.lookAt(cp.x, c.y, cp.z);
  P.mesh.scale.setScalar(2 * D * Math.tan(THREE.MathUtils.degToRad(16)) * (o.over ?? 1.55));
  P.mesh.updateMatrixWorld(); P.placed = true;
}
function plateAt(P, u, v, dz = 0) { const w = P.mesh.localToWorld(new THREE.Vector3((u - .5) * 16 / 9, .5 - v, 0)); const n = new THREE.Vector3(0, 0, 1).applyQuaternion(P.mesh.quaternion); return w.addScaledVector(n, dz); }
function lexBill(g, name, h, pos) {      // cut-out character card that faces the camera
  const m = new THREE.MeshBasicMaterial({ transparent: true, alphaTest: .05, depthWrite: true, fog: false });
  const geo = new THREE.PlaneGeometry(1, 1); geo.translate(0, .5, 0);
  const b = new THREE.Mesh(geo, m); b.position.set(...pos); b.userData.h = h; g.add(b);
  loadTex(name + '.png', true).then(t => { m.map = t; m.needsUpdate = true; b.userData.ar = t.image.width / t.image.height; });
  const sh = new THREE.Mesh(new THREE.CircleGeometry(.5, 40), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: .35, depthWrite: false }));
  sh.rotation.x = -Math.PI / 2; sh.position.set(pos[0], pos[1] + .02, pos[2]); sh.scale.set(h * .32, h * .14, 1); g.add(sh);
  b.userData.shadow = sh; return b;
}
function lexLive(b, t, vis = 1) {        // breathing + gentle sway, always turned to camera
  const h = b.userData.h, ar = b.userData.ar || .45, br = 1 + Math.sin(t * 2.3) * .012;
  const v = clamp(vis); b.visible = v > .01; b.userData.shadow.visible = b.visible;
  b.scale.set(h * ar * (2 - br) * (.9 + .1 * v), h * br * v, 1);
  b.rotation.set(0, Math.atan2(camera.position.x - b.position.x, camera.position.z - b.position.z), Math.sin(t * 1.1) * .012);
}
const ENV = {};
async function loadEnvs() {
  const rl = new RGBELoader();
  for (const [k, f] of Object.entries({ day: 'kloofendal_48d_partly_cloudy_puresky', sunset: 'the_sky_is_on_fire', night: 'satara_night', studio: 'brown_photostudio_02' })) {
    const tx = await rl.loadAsync(`assets/polyhaven/${f}.hdr`); tx.mapping = THREE.EquirectangularReflectionMapping;
    ENV[k] = { eq: tx, pm: pmrem.fromEquirectangular(tx).texture };
  }
}
const MARBLE = pbr('marble_01', 3, { roughness: .35 });
const ASPHALT = pbr('asphalt_02', 8);
const LAMINATE = pbr('laminate_floor_02', 6);
const CONCRETE = pbr('concrete_floor_worn_001', 5);
const BRONZE = new THREE.MeshStandardMaterial({ color: 0x8a6a3a, metalness: 1, roughness: .3 });
function makeBank() {
  const g = new THREE.Group();
  [[14, 8.4], [13.2, 7.8], [12.4, 7.2]].forEach(([w, d], i) => { const st = new THREE.Mesh(new THREE.BoxGeometry(w, .3, d), MARBLE); st.position.y = .15 + i * .3; st.castShadow = st.receiveShadow = true; g.add(st); });
  const block = new THREE.Mesh(new THREE.BoxGeometry(11.2, 5.4, 5), MARBLE); block.position.set(0, .9 + 2.7, -1); block.castShadow = true; g.add(block);
  for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.34, .4, 5.2, 32), MARBLE); c.position.set(-5 + i * 2, .9 + 2.6, 2.6); c.castShadow = true; g.add(c); }
  const ent = new THREE.Mesh(new THREE.BoxGeometry(12.6, .8, 7.2), MARBLE); ent.position.set(0, 6.5, .2); ent.castShadow = true; g.add(ent);
  const tri = new THREE.Shape([new THREE.Vector2(-6.3, 0), new THREE.Vector2(6.3, 0), new THREE.Vector2(0, 2.0)]);
  const ped = new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: 7.2, bevelEnabled: false }), MARBLE); ped.position.set(0, 6.9, -3.4); ped.castShadow = true; g.add(ped);
  const door = new THREE.Mesh(new THREE.BoxGeometry(2.2, 3.4, .2), BRONZE); door.position.set(0, .9 + 1.7, 1.55); g.add(door);
  for (const x of [-3.6, 3.6]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.2), new THREE.MeshStandardMaterial({ color: 0xffd9a0, emissive: 0xffc070, emissiveIntensity: .9 })); w.position.set(x, 3.3, 1.52); g.add(w); }
  return g;
}
function cashBrickTex() {
  return ctex(512, 220, (g, w, h) => { g.fillStyle = '#6f8f5c'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2f4a2a'; g.lineWidth = 8; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#25401f'; g.font = `400 110px ${FONT.black}`; g.textAlign = 'center'; g.fillText('$100', w / 2, 150); g.fillStyle = '#e9e2cf'; g.fillRect(w / 2 - 34, 0, 68, h); });
}
// =====================================================================
// SETS (each a group; one is visible at a time)
// =====================================================================
const SETS = [];
function set(t0, t1, build) { const g = new THREE.Group(); g.visible = false; scene.add(g); const s = { t0, t1, g, ...build(g) }; SETS.push(s); return s; }

// ---------- S1 CAFE (0 - 21) ----------
const S1 = set(0, 21.0, g => {
  g.add(floor(60, 14));
  const street = new THREE.Group(); street.position.set(0, -3.2, -24); g.add(street);
  const road = new THREE.Mesh(new THREE.BoxGeometry(160, .2, 10), ASPHALT); road.receiveShadow = true; street.add(road);
  for (const z of [-7, 7]) { const w = new THREE.Mesh(new THREE.BoxGeometry(160, .5, 4), CONCRETE); w.position.set(0, .15, z); w.receiveShadow = true; street.add(w); }
  const bn = ['building-a', 'building-c', 'building-e', 'building-f', 'building-h', 'building-b', 'building-g', 'building-d', 'building-k', 'building-i'];
  bn.forEach((n, i) => street.add(mdl('city-kit-commercial', n, 9, [-45 + i * 10, .4, -14], 0)));
  [['sedan', -18, -3.2, 0], ['taxi', -6, -3.2, 0], ['suv', 9, -3.2, Math.PI], ['van', 20, -3.2, 0], ['sedan-sports', 30, 3.2, Math.PI]].forEach(([n, x, z, r]) => street.add(mdl('car-kit', n, 4.4, [x, .1, z], r + Math.PI / 2)));
  const mover = mdl('car-kit', 'hatchback-sports', 4.4, [0, .1, 3.0], -Math.PI / 2); street.add(mover);
  for (let i = 0; i < 8; i++) { const l = new THREE.PointLight(0xffb36b, 20, 14); l.position.set(-36 + i * 10, 5, 6); street.add(l); }
  bokeh(g, 18, 60, -1, ['rgba(255,190,120,1)', 'rgba(255,150,90,1)', 'rgba(120,170,255,1)']);
  const cup = makeCup(); cup.position.set(-2.4, 0, -.6); g.add(cup);
  const term = makeTerminal(); term.position.set(1.6, 1.45, 0); term.rotation.x = -.18; g.add(term);
  const card = makeCard(); g.add(card);
  const coin = makeCoin(.32, .06); coin.visible = false; g.add(coin);
  const bill = makeBill(); bill.position.set(-5.8, .02, 1.6); bill.rotation.set(-Math.PI / 2, 0, .3); g.add(bill);
  return { cup, term, card, coin, bill, mover, street };
});
S1.street.visible = false; plate(S1, 'B4_cafe', { k: 2.8, ref: 8, over: 1.7, dy: .05 });
S1.update = (t) => {
  const s = S1;
  // card arcs in and taps at 2.42
  const k = prog(t, .4, 2.0);
  const p = keys(t, [[0, [4.8, 3.2, 3.5]], [1.4, [3.4, 3.0, 2.2]], [2.42, [1.6, 1.55, .55]], [3.1, [1.62, 1.62, .62]], [5.2, [4.6, .05, 1.8]]]);
  s.card.position.set(...p); s.card.rotation.set(keys(t, [[0, -1.0], [2.42, -.18], [3.1, -.18], [5.2, -Math.PI / 2]]), keys(t, [[0, -.8], [2.42, 0], [5.2, 0]]), keys(t, [[0, .4], [2.42, 0], [5.2, .5]]));
  drawScreenOnce(s.term.userData.screen, t >= 2.6 ? 'ok' : 'amt', '$5.00');
  // the 12 cents coin pops out of the terminal and flies away (10.2 -> 12.8)
  s.coin.visible = t > 9.9 && t < 14;
  if (s.coin.visible) {
    const u = prog(t, 9.9, 2.8);
    s.coin.position.set(lerp(1.6, 7.5, eio(u)), 2.2 + Math.sin(u * Math.PI) * 2.6, lerp(.4, -3, u));
    s.coin.rotation.set(u * 9, u * 4, Math.PI / 2);
  }
  const bl = spring(t, 16.6, .9); s.bill.position.y = .02 + bl * 1.3; s.bill.rotation.set(-Math.PI / 2 + bl * 1.25, bl * .2, .3 - bl * .3);
  s.mover.position.x = -60 + ((t * 7) % 120);
  // camera
  const cp = keys(t, [[0, [6.5, 4.6, 9.5]], [3.4, [3.5, 3.1, 6.2]], [6.6, [1.2, 3.2, 8.0]], [9.4, [2.8, 2.6, 5.4]], [13.6, [3.2, 3.3, 7.4]], [15.6, [-2.0, 3.2, 9.0]], [20.6, [-4.4, 2.5, 6.4]]]);
  const ct = keys(t, [[0, [1.2, 1.2, 0]], [3.4, [1.6, 1.4, .3]], [6.6, [-.6, 1.0, 0]], [9.4, [1.6, 1.6, 0]], [13.6, [1.4, 1.4, 0]], [15.6, [-4, 1.0, 0]], [20.6, [-6, 1.6, 0]]]);
  return { cp, ct, light: { pos: [3, 9, 5], target: [0, 0, 0] }, env: 'sunset', bg: 'hdr', blur: .25, bgI: .55, envI: .7, fog: .004, ap: .0009 };
};
let _scr = '';
function drawScreenOnce(tx, mode, amt) { const k = mode + amt; if (k !== _scr) { _scr = k; drawScreen(tx, mode, amt); } }


// ---------- S1T THREE COMPANIES (3.3 - 6.8) : the swipe splits into 3 cuts ----------
function windowTex(col, rows = 48, cols = 16) {
  return ctex(512, 1024, (c, w, h) => { c.fillStyle = '#04070a'; c.fillRect(0, 0, w, h);
    for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) { const v = Math.sin(r * 12.9898 + k * 78.233) * 43758.5453, f = v - Math.floor(v), on = f > .38; c.fillStyle = on ? col : '#0b1219'; c.globalAlpha = on ? .25 + f * .6 : 1; c.fillRect(k * w / cols + 4, r * h / rows + 5, w / cols - 8, h / rows - 9); }
    c.globalAlpha = 1; });
}
const S1T = set(3.3, 6.8, g => {
  const plaza = new THREE.Mesh(new THREE.BoxGeometry(120, .4, 80), MARBLE); plaza.position.y = -.2; plaza.receiveShadow = true; g.add(plaza);
  // processor: glass tech tower with teal windows + antenna
  const proc = new THREE.Group(); proc.position.set(-8.5, 0, -1); g.add(proc);
  const wt = windowTex('#7fe8da');
  const pt = new THREE.Mesh(new RoundedBoxGeometry(4.2, 9, 4.2, 3, .15), new THREE.MeshStandardMaterial({ color: 0x0e1a22, metalness: .85, roughness: .15, emissive: 0xffffff, emissiveMap: wt, emissiveIntensity: .7 })); pt.position.y = 4.5; pt.castShadow = true; proc.add(pt);
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(.06, .1, 2.4, 12), M.dark); ant.position.y = 10.2; proc.add(ant);
  const blink = new THREE.Mesh(new THREE.SphereGeometry(.16, 16, 12), new THREE.MeshBasicMaterial({ color: 0xff4a3a })); blink.position.y = 11.45; proc.add(blink);
  // network: round tower with a glowing wire globe
  const net = new THREE.Group(); net.position.set(0, 0, -3); g.add(net);
  const nt = new THREE.Mesh(new THREE.CylinderGeometry(1.9, 2.3, 10.5, 48), new THREE.MeshStandardMaterial({ color: 0x0c1426, metalness: .85, roughness: .15, emissive: 0xffffff, emissiveMap: windowTex('#9cc4ff', 56, 30), emissiveIntensity: .7 })); nt.position.y = 5.25; nt.castShadow = true; net.add(nt);
  const globe = new THREE.Group(); globe.position.y = 12.4; net.add(globe);
  globe.add(new THREE.Mesh(new THREE.SphereGeometry(1.75, 48, 32), new THREE.MeshStandardMaterial({ color: 0x10306a, metalness: .3, roughness: .3, emissive: 0x1b4bb0, emissiveIntensity: .6 })));
  globe.add(new THREE.Mesh(new THREE.SphereGeometry(1.8, 24, 12), new THREE.MeshBasicMaterial({ color: 0x8fc4ff, wireframe: true, transparent: true, opacity: .55 })));
  // bank: photo cut-out of the classical bank
  const bank = lexBill(g, 'P1_bank', 8.2, [8.8, 0, -1]); bank.userData.shadow.visible = false;
  // the $5 swipe and the coin streams
  const src = makeCoin(1.3, .2); src.rotation.x = Math.PI / 2; g.add(src);
  const share = [[proc, 5, new THREE.Vector3(-8.5, 1.4, 1.3)], [net, 2, new THREE.Vector3(0, 1.4, -.6)], [bank, 16, new THREE.Vector3(8.8, 1.2, .6)]];
  const streams = []; share.forEach(([b, n, to], j) => { for (let i = 0; i < n; i++) { const c = makeCoin(.5, .09); g.add(c); streams.push({ c, to, j, d: i / n }); } });
  const glow = new THREE.PointLight(0xffc46b, 0, 14); glow.position.set(0, 3, 9); g.add(glow);
  return { proc, net, bank, globe, blink, src, streams, glow };
});
S1T.update = t => {
  const s = S1T;
  [[s.proc, 3.64], [s.net, 3.82]].forEach(([b, a]) => { const k = spring(t, a, .55); b.scale.set(1, Math.max(.001, k), 1); });
  s.globe.rotation.y = t * .8; s.blink.visible = Math.floor(t * 2.5) % 2 === 0;
  const kb = spring(t, 4.0, .55); s._kb = kb;
  const src0 = new THREE.Vector3(0, 2.4 + Math.sin(t * 3) * .08, 16);
  const ks = spring(t, 3.4, .5); s.src.position.copy(src0); s.src.scale.setScalar(Math.max(.001, ks * (t > 4.3 ? 1 - .35 * clamp((t - 4.3) / .5) : 1))); s.src.rotation.set(Math.PI / 2, 0, t * 2);
  s.glow.intensity = t > 4.3 ? 60 : 0;
  for (const q of s.streams) {
    const u = t < 4.3 ? -1 : ((t - 4.3) / 1.25 + q.d * (q.j === 2 ? 1 : 1)) % 1;
    q.c.visible = u >= 0 && t > 4.3;
    if (!q.c.visible) continue;
    const h = q.j === 1 ? 5.5 : 3.6;
    q.c.position.set(lerp(src0.x, q.to.x, u), lerp(src0.y, q.to.y, u) + Math.sin(u * Math.PI) * h, lerp(src0.z, q.to.z, u));
    q.c.rotation.set(u * 8, u * 3, Math.PI / 2); q.c.scale.setScalar(u > .92 ? (1 - u) / .08 : 1);
  }
  const cp = keys(t, [[3.3, [-2, 7.5, 46]], [6.8, [1.5, 6.4, 37]]]);
  const ct = keys(t, [[3.3, [0, 7.2, 0]], [6.8, [0, 6.8, 0]]]);
  return { cp, ct, light: { pos: [14, 22, 16], target: [0, 0, 0], int: 700 }, env: 'sunset', envI: .9, fog: .004, ap: .0003 };
};
plate(S1T, 'B1_skyline', { follow: true, dist: 95, over: 1.12, amt: .08, int: 1.15 });
S1T.post = t => { const k = S1T._kb ?? 0; lexLive(S1T.bank, 0, 1); S1T.bank.scale.y = S1T.bank.userData.h * Math.max(.001, k); S1T.bank.userData.shadow.visible = false; };
// ---------- S2 COIN TOWERS (21 - 41.8) ----------
const S2 = set(21.0, 41.8, g => {
  g.add(floor(80, 60, CONCRETE));
  const vwall = new THREE.Mesh(new THREE.CylinderGeometry(26, 26, 22, 64, 1, true, Math.PI * .1, Math.PI * .8), new THREE.MeshStandardMaterial({ color: 0x5d6168, metalness: .9, roughness: .35, side: THREE.DoubleSide })); vwall.rotation.y = Math.PI; vwall.position.y = 11; g.add(vwall);
  const btx = cashBrickTex(); const side = new THREE.MeshStandardMaterial({ color: 0x5f7d4e, roughness: .8 }), top = new THREE.MeshStandardMaterial({ map: btx, roughness: .8 });
  const cash = new THREE.InstancedMesh(new THREE.BoxGeometry(1.56, .42, .66), [side, side, top, side, side, side], 9000); cash.castShadow = true; cash.receiveShadow = true; g.add(cash);
  const pallets = []; for (let i = 0; i < 26; i++) { const a = Math.PI * (.18 + .64 * i / 25), r = 15 + (i % 3) * 3.2; pallets.push({ x: Math.cos(a) * r, z: -Math.sin(a) * r, rot: -a + Math.PI / 2, h: 10 + Math.floor(rnd() * 14), d: rnd() * .5 }); }
  const N = 64, rows = 8; const towers = [];
  const geo = new THREE.CylinderGeometry(.42, .42, .09, 40);
  const inst = new THREE.InstancedMesh(geo, M.gold, N * 40); inst.castShadow = true; inst.receiveShadow = true; g.add(inst);
  for (let i = 0; i < N; i++) {
    const x = (i % rows - rows / 2 + .5) * 1.25, z = (Math.floor(i / rows) - rows / 2 + .5) * 1.25;
    towers.push({ x, z, h: 10 + Math.floor(rnd() * 30), d: rnd() * .8 + Math.hypot(x, z) * .06 });
  }
  const card = makeCard(); card.position.set(0, 9, 0); card.visible = false; g.add(card);
  return { inst, towers, card, cash, pallets, vwall };
});
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(1, 1, 1);
S2.vwall.visible = false; S2.cash.visible = false; S2.g.children[0].visible = false;
{ const sc = new THREE.Mesh(new THREE.PlaneGeometry(80, 60), new THREE.ShadowMaterial({ opacity: .45 })); sc.rotation.x = -Math.PI / 2; sc.position.y = .01; sc.receiveShadow = true; S2.g.add(sc); }
 plate(S2, 'B7_vault', { follow: true, dist: 46, over: 1.15, amt: .16 });
S2.update = (t) => {
  const s = S2; let n = 0;
  const grow = prog(t, 20.4, 6.8);
  for (const tw of s.towers) {
    const hh = Math.floor(tw.h * eout(clamp((grow * 1.6) - tw.d + .12)));
    for (let k = 0; k < hh; k++) {
      _v.set(tw.x + Math.sin(k * 1.7 + tw.x) * .03, .05 + k * .095, tw.z + Math.cos(k * 2.3) * .03);
      _q.setFromAxisAngle(_v.clone().set(0, 1, 0), k * .7); _m4.compose(_v, _q, _s); s.inst.setMatrixAt(n++, _m4);
    }
  }
  s.inst.count = n; s.inst.instanceMatrix.needsUpdate = true;
  let m = 0; const pg = prog(t, 20.6, 7.4);
  for (const p of s.pallets) { const hh = Math.floor(p.h * eout(clamp(pg * 1.5 - p.d))); _q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), p.rot);
    for (let k = 0; k < hh; k++) for (let a = 0; a < 3; a++) for (let b = 0; b < 2; b++) { _v.set(-1.6 + a * 1.6, .21 + k * .43, -.34 + b * .68).applyQuaternion(_q).add(new THREE.Vector3(p.x, 0, p.z)); _m4.compose(_v, _q, _s); if (m < 9000) s.cash.setMatrixAt(m++, _m4); } }
  s.cash.count = m; s.cash.instanceMatrix.needsUpdate = true;
  // card dives in at the end ("let's follow one swipe")
  s.card.visible = t > 38.2;
  if (s.card.visible) { const u = prog(t, 38.2, 3.4); s.card.position.set(0, lerp(10, 4.2, eout(u)), lerp(-2, 3, u)); s.card.rotation.set(-1.2 + u * .9, u * 6.28 * .25, .2); }
  const cp = keys(t, [[21, [9, 10, 15]], [26, [11, 9, 13]], [31, [8, 5, 11]], [37.5, [-9, 7, 12]], [41.8, [0, 6.0, 7.5]]]);
  const ct = keys(t, [[21, [0, 2, 0]], [26, [0, 2.2, 0]], [31, [0, 2.4, 0]], [37.5, [0, 2.5, 0]], [41.8, [0, 4.2, 2.6]]]);
  return { cp, ct, light: { pos: [6, 22, 10], target: [0, 0, 0], int: 420 }, env: 'studio', envI: .9, fog: .012 };
};

// ---------- S3 US MAP JOURNEY (41.8 - 72.8) ----------
let MAP = null;
const S3 = set(41.8, 72.8, g => ({}));
function buildMap(topo) {
  const g = S3.g;
  const fc = topojson.feature(topo, topo.objects.states);
  const mat = new THREE.MeshStandardMaterial({ color: 0x1d2a3a, roughness: .55, metalness: .15 });
  const side = new THREE.MeshStandardMaterial({ color: 0x0e151f, roughness: .8 });
  const S = .045, OX = 975 / 2, OY = 610 / 2;
  const P = (x, y) => new THREE.Vector2((x - OX) * S, -(y - OY) * S);
  const root = new THREE.Group(); root.rotation.x = -Math.PI / 2; g.add(root);
  const edges = [];
  for (const f of fc.features) {
    const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
    for (const poly of polys) {
      const shape = new THREE.Shape(poly[0].map(([x, y]) => P(x, y)));
      for (let h = 1; h < poly.length; h++) shape.holes.push(new THREE.Path(poly[h].map(([x, y]) => P(x, y))));
      const geo = new THREE.ExtrudeGeometry(shape, { depth: .35, bevelEnabled: true, bevelThickness: .04, bevelSize: .03, bevelSegments: 1, curveSegments: 1 });
      const m = new THREE.Mesh(geo, [mat, side]); m.castShadow = true; m.receiveShadow = true; root.add(m);
      const ring = poly[0]; for (let i = 0; i < ring.length - 1; i++) { const a = P(...ring[i]), b = P(...ring[i + 1]); edges.push(a.x, a.y, .4, b.x, b.y, .4); }
    }
  }
  const eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.Float32BufferAttribute(edges, 3));
  root.add(new THREE.LineSegments(eg, new THREE.LineBasicMaterial({ color: 0x6fb7ff, transparent: true, opacity: .35 })));
  const base = new THREE.Mesh(new THREE.BoxGeometry(70, .4, 46), new THREE.MeshStandardMaterial({ color: 0x0c1016, roughness: .9 })); base.position.y = -.2; base.receiveShadow = true; g.add(base);
  // journey nodes (illustrative positions)
  const node = (x, y, col) => { const v = P(x, y); return new THREE.Vector3(v.x, .45, -v.y); };
  const N = {
    cafe: node(640, 205), proc: node(300, 330), net: node(830, 180), bank: node(500, 430),
  };
  const pillars = {};
  for (const [k, v] of Object.entries(N)) {
    const col = k === 'cafe' ? C.tealH : k === 'bank' ? C.goldH : 0xffffff;
    const pil = new THREE.Mesh(new THREE.CylinderGeometry(.18, .18, 1, 24), new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 1.4 }));
    pil.position.copy(v); pil.scale.y = .001; g.add(pil);
    const ring = new THREE.Mesh(new THREE.RingGeometry(.35, .5, 48), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, side: THREE.DoubleSide, toneMapped: false }));
    ring.rotation.x = -Math.PI / 2; ring.position.copy(v).setY(.47); g.add(ring);
    pillars[k] = { pil, ring, col };
  }
  const legs = [['cafe', 'proc', 42.3, 47.5], ['proc', 'net', 52.9, 55.0], ['net', 'bank', 63.9, 65.8], ['bank', 'cafe', 70.6, 72.4]];
  const arcs = legs.map(([a, b, t0, t1]) => {
    const A = N[a], B = N[b], mid = A.clone().add(B).multiplyScalar(.5); mid.y = 4 + A.distanceTo(B) * .22;
    const curve = new THREE.QuadraticBezierCurve3(A, mid, B);
    const geo = new THREE.TubeGeometry(curve, 160, .07, 10);
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: b === 'cafe' ? C.goldH : 0x9fd8ff, toneMapped: false }));
    geo.setDrawRange(0, 0); g.add(m); return { curve, m, t0, t1, n: geo.index.count };
  });
  const pulse = new THREE.Mesh(new THREE.SphereGeometry(.28, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }));
  const plight = new THREE.PointLight(0x9fd8ff, 30, 8); pulse.add(plight); g.add(pulse);
  const place = (o, v, dx, dz) => { o.position.set(v.x + dx, .45, v.z + dz); g.add(o); };
  place(mdl('city-kit-commercial', 'building-f', 1.6), N.proc, -1.6, -.4);
  place(mdl('city-kit-commercial', 'building-skyscraper-a', 1.3), N.net, -1.5, -.6);
  const bk = makeBank(); bk.scale.setScalar(.16); place(bk, N.bank, -1.9, -.6);
  place(mdl('city-kit-commercial', 'building-c', 1.4), N.cafe, 1.5, -.5);
  MAP = { N, pillars, arcs, pulse };
}
S3.update = (t) => {
  if (!MAP) return { cp: [0, 30, 30], ct: [0, 0, 0] };
  const { N, pillars, arcs, pulse } = MAP;
  const pop = { cafe: 42.2, proc: 47.6, net: 55.0, bank: 65.8 };
  for (const [k, p] of Object.entries(pillars)) {
    const sp = spring(t, pop[k], .9); p.pil.scale.y = Math.max(.001, sp * (k === 'bank' ? 4.2 : k === 'net' ? 1.3 : 2.2)); p.pil.position.y = .45 + p.pil.scale.y / 2;
    const u = ((t - pop[k]) % 1.6) / 1.6; p.ring.material.opacity = t > pop[k] ? (1 - u) * .8 : 0; p.ring.scale.setScalar(1 + u * 3);
  }
  let active = null;
  for (const a of arcs) {
    const u = prog(t, a.t0, a.t1 - a.t0);
    a.m.geometry.setDrawRange(0, Math.floor(a.n * eio(u) / 6) * 6);
    if (u > 0 && u < 1) active = a.curve.getPoint(eio(u));
  }
  pulse.visible = !!active; if (active) pulse.position.copy(active);
  const focus = t < 47 ? N.cafe : t < 53.5 ? N.proc : t < 64.5 ? N.net : t < 70.4 ? N.bank : N.cafe;
  const cp = keys(t, [[41.8, [0, 34, 26]], [44.2, [4, 26, 20]], [47.3, [N.proc.x + 8, 9, N.proc.z + 10]], [52.6, [N.proc.x + 6, 7, N.proc.z + 8]], [55.2, [N.net.x - 7, 8, N.net.z + 10]], [63.6, [N.net.x - 5, 7, N.net.z + 8]], [66.0, [N.bank.x + 9, 10, N.bank.z + 11]], [70.2, [N.bank.x + 6, 7, N.bank.z + 9]], [72.8, [0, 26, 22]]]);
  const ct = keys(t, [[41.8, [0, 0, 0]], [44.2, [0, 0, 0]], [47.3, [N.proc.x, 1, N.proc.z]], [52.6, [N.proc.x, 1, N.proc.z]], [55.2, [N.net.x, 1, N.net.z]], [63.6, [N.net.x, 1, N.net.z]], [66.0, [N.bank.x, 1.5, N.bank.z]], [70.2, [N.bank.x, 1.5, N.bank.z]], [72.8, [0, 0, 0]]]);
  return { cp, ct, light: { pos: [focus.x + 6, 24, focus.z + 10], target: [focus.x, 0, focus.z] }, fog: .006, env: 'night', envI: .6, ap: .0004 };
};

// ---------- S4 VAULT + REWARDS (72.8 - 89.3) ----------
function iconTex(kind, col) {
  return ctex(256, 256, (g) => {
    g.fillStyle = col; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill();
    g.fillStyle = '#10141a'; g.strokeStyle = '#10141a'; g.lineWidth = 16; g.lineCap = 'round'; g.lineJoin = 'round';
    if (kind === 'plane') { g.beginPath(); g.moveTo(60, 140); g.lineTo(200, 100); g.lineTo(210, 120); g.lineTo(80, 160); g.closePath(); g.fill(); g.beginPath(); g.moveTo(120, 128); g.lineTo(100, 70); g.lineTo(125, 66); g.lineTo(160, 118); g.fill(); g.beginPath(); g.moveTo(120, 148); g.lineTo(110, 195); g.lineTo(132, 192); g.lineTo(150, 140); g.fill(); }
    else if (kind === 'bed') { g.fillRect(55, 140, 150, 30); g.fillRect(55, 100, 18, 90); g.fillRect(190, 120, 15, 70); g.beginPath(); g.arc(100, 125, 16, 0, 7); g.fill(); g.fillRect(120, 115, 80, 25); }
    else { g.font = `400 150px ${FONT.black}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('$', 128, 138); }
  });
}
const S4X = set(72.8, 74.8, g => {
  const plaza = new THREE.Mesh(new THREE.BoxGeometry(140, .4, 100), CONCRETE); plaza.position.y = -.2; plaza.receiveShadow = true; g.add(plaza);
  const road = new THREE.Mesh(new THREE.BoxGeometry(140, .1, 9), ASPHALT); road.position.set(0, .02, 14); g.add(road);
  const bank = lexBill(g, 'P1_bank', 10.5, [0, 0, -1.5]); bank.userData.shadow.visible = false; bank.userData.noShadow = true;
  const lex = lexBill(g, 'L2_lex_34_mag', 3.6, [-6.2, 0, 7.5]);
  return { bank, lex };
});
plate(S4X, 'B1_skyline', { dist: 70, ref: 73.8, over: 1.9, dy: .12, amt: .12 });
S4X.post = t => { lexLive(S4X.lex, t, spring(t, 73.2, .5)); lexLive(S4X.bank, 0, 1); S4X.bank.scale.y = S4X.bank.userData.h; S4X.bank.userData.shadow.visible = false; };
S4X.update = (t) => {
  const cp = keys(t, [[72.8, [10, 4, 30]], [74.8, [1.5, 3.2, 12]]]);
  const ct = keys(t, [[72.8, [0, 4.5, 0]], [74.8, [0, 3.4, 1.5]]]);
  return { cp, ct, light: { pos: [18, 26, 20], target: [0, 0, 0], int: 900 }, env: 'sunset', bg: 'hdr', blur: .12, bgI: .7, envI: .9, fog: .002, ap: .0003 };
};
const S4 = set(74.8, 89.3, g => {
  g.add(floor(60, 40, MARBLE));
  const wall = new THREE.Mesh(new THREE.BoxGeometry(40, 18, 1), MARBLE); wall.position.set(0, 9, -4); g.add(wall);
  for (const x of [-12, -8, 8, 12]) for (const z of [-1, 7]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.55, .65, 16, 32), MARBLE); c.position.set(x, 8, z); c.castShadow = true; g.add(c); }
  for (const x of [-9, 0, 9]) { const ch = new THREE.Mesh(new THREE.SphereGeometry(.7, 24, 16), new THREE.MeshStandardMaterial({ color: 0xffe2a8, emissive: 0xffc46b, emissiveIntensity: 2.5 })); ch.position.set(x, 12, 4); g.add(ch); const pl = new THREE.PointLight(0xffd29a, 60, 20); pl.position.copy(ch.position); g.add(pl); }
  const counter = new THREE.Mesh(new THREE.BoxGeometry(14, 2.2, 1.6), MARBLE); counter.position.set(0, 1.1, 10.5); counter.castShadow = true; g.add(counter);
  const door = new THREE.Group(); door.position.set(-3.2, 4.2, -3.3);
  const disk = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.2, .8, 64), new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 1, roughness: .25 }));
  disk.rotation.x = Math.PI / 2; disk.position.x = 3.2; door.add(disk);
  const wheel = new THREE.Group(); for (let i = 0; i < 3; i++) { const sp = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, 3.4, 16), M.gold); sp.rotation.z = i * Math.PI / 3; wheel.add(sp); }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(.45, .45, .4, 32), M.gold); hub.rotation.x = Math.PI / 2; wheel.add(hub);
  wheel.position.set(3.2, 0, .55); door.add(wheel); g.add(door);
  const frame = new THREE.Mesh(new THREE.TorusGeometry(3.45, .32, 24, 96), new THREE.MeshStandardMaterial({ color: 0x5d6168, metalness: 1, roughness: .3 })); frame.position.set(0, 4.2, -3.35); g.add(frame);
  for (let i = 0; i < 16; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(.13, 16, 12), M.gold); const a = i / 16 * Math.PI * 2; b.position.set(3.2 + Math.cos(a) * 2.7, Math.sin(a) * 2.7, .42); door.add(b); }
  const rings = new THREE.Mesh(new THREE.TorusGeometry(2.2, .05, 12, 96), new THREE.MeshStandardMaterial({ color: 0x6d7178, metalness: 1, roughness: .35 })); rings.position.set(3.2, 0, .41); door.add(rings);
  const glow = new THREE.PointLight(0xffc46b, 0, 18); glow.position.set(0, 4.2, -2.4); g.add(glow);
  const tokens = []; const kinds = ['dollar', 'plane', 'bed', 'dollar', 'plane', 'dollar', 'bed', 'dollar', 'plane', 'dollar', 'bed', 'dollar'];
  kinds.forEach((k, i) => {
    const mat = new THREE.MeshStandardMaterial({ map: iconTex(k, k === 'dollar' ? '#E8B04B' : k === 'plane' ? '#8fd3ff' : '#f2a7c3'), roughness: .35, metalness: .2 });
    const m = new THREE.Mesh(new THREE.CylinderGeometry(.6, .6, .14, 40), [new THREE.MeshStandardMaterial({ color: 0xdfe3e8, metalness: .8, roughness: .3 }), mat, mat]);
    m.castShadow = true; g.add(m); tokens.push({ m, d: i * .22, a: rnd() * 6.28, r: 1.5 + rnd() * 2.5 });
  });
  const holder = new THREE.Group(); const wal = new THREE.Mesh(new RoundedBoxGeometry(2.4, 1.7, .5, 4, .18), new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: .55 })); wal.castShadow = true; holder.add(wal); const sti = new THREE.Mesh(new THREE.BoxGeometry(2.3, .04, .52), new THREE.MeshStandardMaterial({ color: 0x8a6440 })); holder.add(sti); holder.position.set(6.5, 2.4, 3); holder.rotation.set(-.2, -.4, 0); g.add(holder);
  const basic = makeCard('LEX BANK', false), prem = makeCard('LEX BANK', true);
  basic.position.set(-2.4, 3.2, 4.2); prem.position.set(2.4, 3.2, 4.2); g.add(basic, prem);
  const barB = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1, 1.2), M.teal), barP = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1, 1.2), M.red);
  barB.position.set(-2.4, 0, 6.6); barP.position.set(2.4, 0, 6.6); g.add(barB, barP);
  return { door, wheel, glow, tokens, holder, basic, prem, barB, barP };
});
S4.update = (t) => {
  const s = S4;
  s.wheel.rotation.z = keys(t, [[74.9, 0], [75.7, Math.PI * 1.5]]);
  s.door.rotation.y = -keys(t, [[75.6, 0], [76.4, 1.75]], eback);
  s.glow.intensity = keys(t, [[75.6, 0], [76.3, 150]]);
  const cardsIn = t > 81.6;
  for (const k of s.tokens) {
    const u = prog(t, 76.3 + k.d, 2.4);
    k.m.visible = u > 0 && !cardsIn;
    const from = new THREE.Vector3(0, 4.2, -2.6), to = new THREE.Vector3(6.5 + Math.cos(k.a) * .9, 2.4 + Math.sin(k.a) * .9, 3);
    const p = from.clone().lerp(to, eio(u)); p.y += Math.sin(u * Math.PI) * k.r; p.x += Math.sin(u * Math.PI) * Math.cos(k.a) * 1.4;
    k.m.position.copy(p); k.m.rotation.set(Math.PI / 2 + u * 4, u * 3 + k.a, 0);
  }
  for (const [c, a] of [[s.basic, 82.0], [s.prem, 82.6]]) { const sp = spring(t, a, .8); c.visible = cardsIn; c.scale.setScalar(Math.max(.001, sp)); c.rotation.set(-.25, Math.sin(t * .6) * .15, 0); }
  const hb = keys(t, [[83.4, .001], [84.6, 1.6]], eback), hp = keys(t, [[84.0, .001], [85.4, 3.4]], eback);
  s.barB.visible = s.barP.visible = cardsIn;
  s.barB.scale.y = hb; s.barB.position.y = hb / 2; s.barP.scale.y = hp; s.barP.position.y = hp / 2;
  s.holder.visible = !cardsIn;
  const cp = keys(t, [[74.8, [0, 5, 18]], [75.5, [-.5, 5.2, 15]], [78.5, [5, 4.6, 13]], [81.4, [6, 4, 12]], [82.0, [0, 6, 16]], [89.3, [0, 7.2, 14.5]]]);
  const ct = keys(t, [[74.8, [0, 4.5, -3]], [75.5, [0, 4, -3]], [78.5, [5, 3, 2]], [81.4, [5.5, 3, 2.5]], [82.0, [0, 3, 4.5]], [89.3, [0, 3, 4.5]]]);
  return { cp, ct, light: { pos: [2, 14, 12], target: [0, 2, 2] }, env: 'studio', envI: .8, fog: .008 };
};

// ---------- S5 PRICE TAG (89.3 - 104.9) ----------
function makeAisle(g, z0 = -1.6, len = 34) {
  const cols = [0xe0a33a, 0xc8443a, 0x3a7bc8, 0x5aa36a, 0xe3d6b0, 0x8a5ad0, 0xf08a3a, 0x2f9c8f];
  const box = new THREE.BoxGeometry(.9, 1.3, .6); const prod = new THREE.InstancedMesh(box, new THREE.MeshStandardMaterial({ roughness: .5 }), 2400); prod.castShadow = true; let n = 0;
  const unitMat = new THREE.MeshStandardMaterial({ color: 0xdedad2, roughness: .6 });
  for (const sx of [-8.5, 8.5]) {
    const back = new THREE.Mesh(new THREE.BoxGeometry(.3, 7, len), unitMat); back.position.set(sx + Math.sign(sx) * .9, 3.5, z0 - len / 2); g.add(back);
    for (let lv = 0; lv < 4; lv++) { const sh = new THREE.Mesh(new THREE.BoxGeometry(1.8, .12, len), unitMat); sh.position.set(sx, .5 + lv * 1.7, z0 - len / 2); sh.castShadow = sh.receiveShadow = true; g.add(sh);
      for (let k = 0; k < len / 1.0; k++) { if (n >= 2400) break; _m4.makeTranslation(sx + (rnd() - .5) * .2, .5 + lv * 1.7 + .71, z0 - .5 - k * 1.0); prod.setMatrixAt(n, _m4); prod.setColorAt(n, new THREE.Color(cols[Math.floor(rnd() * cols.length)])); n++; } }
  }
  prod.count = n; g.add(prod);
  for (let i = 0; i < 6; i++) { const lt = new THREE.Mesh(new THREE.BoxGeometry(1.2, .1, 5), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 2 })); lt.position.set(0, 9, z0 - 3 - i * 6); g.add(lt); }
}
const S5 = set(89.3, 104.9, g => {
  g.add(floor(60, 60, LAMINATE)); makeAisle(g, -3.4, 40);
  const shelf = new THREE.Group(); g.add(shelf);
  const board = new THREE.Mesh(new THREE.BoxGeometry(16, .25, 3), new THREE.MeshStandardMaterial({ color: 0xd9d2c4, roughness: .6 })); board.position.set(0, 3, -1.5); board.castShadow = board.receiveShadow = true; shelf.add(board);
  const cols = [0xe0a33a, 0xc8443a, 0x3a7bc8, 0x5aa36a, 0xe3d6b0, 0x8a5ad0];
  for (let i = 0; i < 12; i++) {
    const box = new THREE.Mesh(new RoundedBoxGeometry(1.0, 1.5 + rnd() * .6, .7, 2, .05), new THREE.MeshStandardMaterial({ color: cols[i % 6], roughness: .55 }));
    box.position.set(-7.2 + i * 1.3, 3.12 + box.geometry.parameters.height / 2, -1.6); box.castShadow = true; shelf.add(box);
  }
  const tagTex = ctex(512, 300, (g2, w, h) => {
    g2.fillStyle = '#ddd6c7'; g2.fillRect(0, 0, w, h); g2.fillStyle = '#c8443a'; g2.fillRect(0, 0, w, 50);
    g2.fillStyle = '#fff'; g2.font = `800 34px ${FONT.sans}`; g2.fillText('COFFEE BEANS', 24, 37);
    g2.fillStyle = '#16181d'; g2.font = `400 150px ${FONT.black}`; g2.fillText('$4.99', 26, 220);
    g2.font = `500 26px ${FONT.mono}`; g2.fillStyle = '#6d6a63'; g2.fillText('ONE PRICE · ALL PAYMENTS', 26, 278);
  });
  const tag = new THREE.Mesh(new THREE.BoxGeometry(3.4, 2, .08), new THREE.MeshStandardMaterial({ map: tagTex, roughness: .7 }));
  tag.position.set(0, 2.0, 0.05); tag.castShadow = true; g.add(tag);
  const sliver = new THREE.Mesh(new THREE.BoxGeometry(.18, 2, .1), M.red); sliver.position.set(1.4, 2.0, .06); g.add(sliver);
  const ppl = [pedestal('cash'), pedestal('debit'), pedestal('credit')];
  ppl.forEach((p, i) => { p.position.set(-4.2 + i * 4.2, 0, 5.5); g.add(p); });
  const slivers = ppl.map(() => { const m = new THREE.Mesh(new THREE.BoxGeometry(.18, .9, .1), M.red); g.add(m); return m; });
  const back = makeCoin(.35, .07); g.add(back);
  return { tag, sliver, ppl, slivers, back };
});
plate(S5, 'B6_aisle', { follow: true, dist: 70, over: 1.12, amt: .1 });
S5.update = (t) => {
  const s = S5;
  s.sliver.position.z = keys(t, [[95.6, .06], [96.4, .7]], eback); s.sliver.material.emissiveIntensity = .25 + Math.max(0, Math.sin((t - 95.6) * 6)) * .6 * (t > 95.6 ? 1 : 0);
  s.ppl.forEach((p, i) => { const sp = spring(t, 97.2 + i * .25, .8); p.scale.setScalar(Math.max(.001, sp)); p.userData.obj.rotation.y = Math.sin(t * .8 + i) * .25; });
  s.slivers.forEach((m, i) => {
    const a = i === 0 ? 99.1 : i === 1 ? 100.7 : 101.9; const u = prog(t, a, 1.0);
    m.visible = u > 0; const from = new THREE.Vector3(1.4, 2, .6), to = new THREE.Vector3(-4.2 + i * 4.2, 2.5, 5.5);
    m.position.copy(from.lerp(to, eio(u))); m.position.y += Math.sin(u * Math.PI) * 1.6; m.rotation.z = u * 6;
  });
  const ub = prog(t, 103.4, 1.2); s.back.visible = ub > 0;
  s.back.position.set(4.2, 2.6 + eout(ub) * 1.8, 5.5); s.back.rotation.set(Math.PI / 2, 0, ub * 12);
  const cp = keys(t, [[89.3, [0, 3.2, 9]], [93.0, [0, 2.6, 6.2]], [96.8, [1.2, 2.3, 4.8]], [97.6, [0, 6.5, 17]], [104.9, [0, 6.2, 16]]]);
  const ct = keys(t, [[89.3, [0, 2.6, 0]], [93.0, [0, 2.2, 0]], [96.8, [1.1, 2.0, 0]], [97.6, [0, 2.4, 3]], [104.9, [0, 2.6, 3.4]]]);
  return { cp, ct, light: { pos: [2, 12, 9], target: [0, 1, 1], int: 190 }, env: 'studio', envI: .9, fog: .01 };
};

// ---------- S6 EVIDENCE DESK (104.9 - 126) ----------
function deskBuild(g) {
  g.add(floor());
  const lamp = new THREE.Group(); const shade = new THREE.Mesh(new THREE.ConeGeometry(1.2, 1.2, 40, 1, true), new THREE.MeshStandardMaterial({ color: 0x2f5a3c, metalness: .5, roughness: .35, side: THREE.DoubleSide }));
  shade.position.set(-5, 6.2, -2); shade.rotation.z = .5; lamp.add(shade);
  const bulb = new THREE.PointLight(0xffc98a, 18, 14); bulb.position.set(-4.7, 5.6, -1.8); lamp.add(bulb); g.add(lamp);
  const docTex = ctex(800, 1040, (d, w, h) => {
    d.fillStyle = '#d8d0bf'; d.fillRect(0, 0, w, h);
    d.fillStyle = '#20242b'; d.font = `800 30px ${FONT.sans}`; d.fillText('FEDERAL RESERVE BANK OF BOSTON', 60, 100);
    d.font = `500 24px ${FONT.mono}`; d.fillStyle = '#6d6a63'; d.fillText('Public Policy Discussion Paper No. 10-3 · 2010', 60, 145);
    d.fillStyle = '#20242b'; d.font = `800 46px ${FONT.sans}`;
    ['Who Gains and Who Loses', 'from Credit Card Payments?'].forEach((l, i) => d.fillText(l, 60, 250 + i * 60));
    d.font = `500 24px ${FONT.sans}`; d.fillStyle = '#4a4740'; d.fillText('Scott Schuh · Oz Shy · Joanna Stavins', 60, 400);
    d.fillStyle = '#c9c2b2'; for (let i = 0; i < 16; i++) d.fillRect(60, 470 + i * 34, 520 + (i % 4) * 40, 12);
  });
  const doc = new THREE.Mesh(new THREE.BoxGeometry(4, 5.2, .02), new THREE.MeshStandardMaterial({ map: docTex, roughness: .9 }));
  doc.rotation.x = -Math.PI / 2; doc.position.set(-1.6, .05, 0); doc.castShadow = true; doc.receiveShadow = true; g.add(doc);
  const folder = new THREE.Mesh(new THREE.BoxGeometry(4.6, 5.8, .03), new THREE.MeshStandardMaterial({ color: 0xc9a46a, roughness: .8 }));
  folder.geometry.translate(-2.3, 0, 0); folder.position.set(.7, .08, 0); folder.rotation.x = -Math.PI / 2; g.add(folder);
  const house = (col) => { const h = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.2, 1.4), new THREE.MeshStandardMaterial({ color: col, roughness: .6 })); b.position.y = .6;
    const r = new THREE.Mesh(new THREE.ConeGeometry(1.25, .9, 4), new THREE.MeshStandardMaterial({ color: 0x3b2a20, roughness: .7 })); r.position.y = 1.65; r.rotation.y = Math.PI / 4; h.add(b, r); h.traverse(o => { if (o.isMesh) o.castShadow = true; }); return h; };
  const hA = house(0x8f9aa8), hB = house(C.tealH); hA.position.set(3.2, 0, -1.2); hB.position.set(7.4, 0, -1.2); g.add(hA, hB);
  const coins = []; for (let i = 0; i < 7; i++) { const c = makeCoin(.22, .05); g.add(c); coins.push(c); }
  hA.visible = hB.visible = false;
  return { folder, doc, hA, hB, coins };
}
const S6 = set(104.9, 109.3, deskBuild);
S6.update = (t) => {
  const s = S6;
  s.folder.rotation.y = -keys(t, [[105.4, 0], [106.6, Math.PI * .96]], eio);
  for (const [h, a] of [[s.hA, 109.6], [s.hB, 110.1]]) { const sp = spring(t, a, .8); h.scale.setScalar(Math.max(.001, sp)); }
  s.coins.forEach((c, i) => {
    const u = ((t - 112.2 - i * .3) % 2.1) / 2.1; c.visible = t > 112.2 + i * .3 && t < 120;
    c.position.set(lerp(3.2, 7.4, u), 1.9 + Math.sin(u * Math.PI) * 1.4, -1.2); c.rotation.set(Math.PI / 2, 0, u * 10);
  });
  const cp = keys(t, [[104.9, [-1.2, 10.5, 4.5]], [108.6, [-1.4, 7.6, 3.2]], [109.4, [5.2, 4.6, 7.6]], [115.8, [5.4, 4.2, 6.8]], [116.3, [-1.0, 8.5, 4.8]], [126, [-1.2, 7.4, 4.4]]]);
  const ct = keys(t, [[104.9, [-1.4, 0, -.2]], [108.6, [-1.5, 0, -.2]], [109.4, [5.3, 1.2, -1.2]], [115.8, [5.3, 1.2, -1.2]], [116.3, [-1.4, 0, -.3]], [126, [-1.4, 0, -.3]]]);
  return { cp, ct, light: { pos: [-6, 11, 6], target: [0, 0, 0], int: 85 }, env: 'studio', envI: .5 };
};
const S6C = set(109.3, 116.2, g => {
  const grass = new THREE.Mesh(new THREE.BoxGeometry(160, .4, 120), new THREE.MeshStandardMaterial({ color: 0x5f8f4e, roughness: .95 })); grass.position.y = -.2; grass.receiveShadow = true; g.add(grass);
  const road = new THREE.Mesh(new THREE.BoxGeometry(160, .12, 7), ASPHALT); road.position.y = .02; road.receiveShadow = true; g.add(road);
  for (const z of [-4.6, 4.6]) { const w = new THREE.Mesh(new THREE.BoxGeometry(160, .2, 2), CONCRETE); w.position.set(0, .06, z); w.receiveShadow = true; g.add(w); }
  const types = 'abcdefghijklmnopqrstu'.split('');
  const houses = {};
  for (let i = 0; i < 9; i++) for (const side of [-1, 1]) {
    const x = -32 + i * 8, z = side * 11; const ty = types[(i * 3 + (side > 0 ? 5 : 0)) % types.length];
    const tint = (side < 0 && x === -8) ? 0xb8bcc4 : null;
    const h = mdl('city-kit-suburban', 'building-type-' + ty, 6.2, [x, 0, z], side < 0 ? 0 : Math.PI, tint); g.add(h);
    if (side < 0 && (x === -8 || x === 8)) houses[x] = h;
    g.add(mdl('city-kit-suburban', i % 2 ? 'tree-large' : 'tree-small', 2.2, [x + 4, 0, side * 7.4]));
  }
  [['sedan', -20, -1.6, Math.PI / 2], ['suv', 14, 1.6, -Math.PI / 2], ['van', 30, -1.6, Math.PI / 2]].forEach(([n, x, z, r]) => g.add(mdl('car-kit', n, 4.4, [x, .1, z], r)));
  const ring = (x, col) => { const r = new THREE.Mesh(new THREE.RingGeometry(4.2, 4.6, 64), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: .85, toneMapped: false, side: THREE.DoubleSide })); r.rotation.x = -Math.PI / 2; r.position.set(x, .25, -11); g.add(r); return r; };
  const rA = ring(-8, 0xdfe3ea), rB = ring(8, C.tealH);
  const coins = []; for (let i = 0; i < 7; i++) { const c = makeCoin(.42, .09); g.add(c); coins.push(c); }
  g.children.forEach(o => o.visible = false); coins.forEach(c => { c.visible = true; c.scale.setScalar(1.5); });
  const lex = lexBill(g, 'L3_lex_34_left', 2.5, [2.7, -.25, 5.6]);
  return { rA, rB, coins, lex };
});
plate(S6C, 'B2_colony_a', { dist: 30, ref: 109.3, over: 1.25, amt: .18 });
S6C.post = t => lexLive(S6C.lex, t, spring(t, 109.8, .5));
S6C.update = (t) => {
  const s = S6C;
  for (const [r, a] of [[s.rA, 109.6], [s.rB, 110.1]]) { const k = spring(t, a, .8); r.scale.setScalar(Math.max(.001, k)); }
  s.coins.forEach((c, i) => { const u = ((t - 112.2 - i * .3) % 2.1) / 2.1; c.visible = t > 112.2 + i * .3;
    if (s.pA) { const a = s.pA, b = s.pB; c.position.set(lerp(a.x, b.x, u), lerp(a.y, b.y, u) + 1.2 + Math.sin(u * Math.PI) * 3.2, lerp(a.z, b.z, u) + 3); }
    c.rotation.set(Math.PI / 2, 0, u * 10); });
  if (s.plate.placed && !s.pA) { s.pA = plateAt(s.plate, .24, .43, 3); s.pB = plateAt(s.plate, .53, .41, 3); }
  const cp = keys(t, [[109.3, [0, 2, 12]], [116.2, [.7, 2.15, 9.8]]]);
  const ct = keys(t, [[109.3, [0, 2, 0]], [116.2, [.5, 2.15, 0]]]);
  return { cp, ct, light: { pos: [20, 30, 18], target: [0, 0, -6], int: 1100 }, env: 'day', bg: 'hdr', blur: .2, bgI: .8, envI: 1.0, fog: .003, ap: .0012 };
};
const S6B = set(116.2, 126.0, deskBuild);
S6B.update = (t) => {
  S6B.folder.rotation.y = -Math.PI * .96;
  const cp = keys(t, [[116.2, [-1.0, 8.5, 4.8]], [126, [-1.2, 7.4, 4.4]]]);
  const ct = keys(t, [[116.2, [-1.4, 0, -.3]], [126, [-1.4, 0, -.3]]]);
  return { cp, ct, light: { pos: [-6, 11, 6], target: [0, 0, 0], int: 85 }, env: 'studio', envI: .5 };
};

// ---------- S7 RECEIPTS (126 - 146) ----------
function receiptTex(title, line, fee, col) {
  return ctex(420, 900, (g, w, h) => {
    g.fillStyle = '#d9d2c3'; g.fillRect(0, 0, w, h); g.fillStyle = '#20242b'; g.textAlign = 'center';
    g.font = `800 34px ${FONT.mono}`; g.fillText(title, w / 2, 80); g.font = `500 22px ${FONT.mono}`; g.fillStyle = '#6d6a63';
    g.fillText('--------------------------', w / 2, 120);
    g.textAlign = 'left'; g.fillStyle = '#20242b'; g.font = `500 26px ${FONT.mono}`;
    [['GROCERIES', '$100.00'], ['TAX', '$0.00'], ['', '']].forEach(([a, b], i) => { g.fillText(a, 40, 190 + i * 46); g.textAlign = 'right'; g.fillText(b, w - 40, 190 + i * 46); g.textAlign = 'left'; });
    g.fillText(line, 40, 360); g.fillStyle = '#6d6a63'; g.fillText('--------------------------', 30, 420);
    g.fillStyle = '#20242b'; g.font = `800 28px ${FONT.mono}`; g.fillText('HIDDEN SWIPE FEE', 40, 480);
    g.fillStyle = col; g.font = `800 92px ${FONT.mono}`; g.textAlign = 'center'; g.fillText(fee, w / 2, 600);
    g.fillStyle = '#c9c2b2'; for (let i = 0; i < 6; i++) g.fillRect(60, 680 + i * 26, 300, 8);
  });
}
const S7 = set(126.0, 146.0, g => {
  g.add(floor(60, 60, LAMINATE)); makeAisle(g, -7, 30);
  const mk = (tx) => { const geo = new THREE.PlaneGeometry(2.6, 5.6, 1, 40); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getY(i) * .9) * .12); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tx, roughness: .9, side: THREE.DoubleSide })); m.castShadow = true; return m; };
  const rD = mk(receiptTex('DEBIT', 'PAID WITH DEBIT', '$0.27', '#2f8f6a')), rC = mk(receiptTex('CREDIT', 'PAID WITH CREDIT', '$2.36', '#c8443a'));
  rD.position.set(-1.8, 2.8, 0); rC.position.set(1.8, 2.8, 0); g.add(rD, rC);
  const cD = makeCard('DEBIT', true), cC = makeCard('LEX BANK', false); cD.position.set(-2.1, 3.0, 1.2); cC.position.set(2.1, 3.0, 1.2); cD.scale.setScalar(.85); cC.scale.setScalar(.85); g.add(cD, cC);
  return { rD, rC, cD, cC };
});
plate(S7, 'B6_aisle', { follow: true, dist: 70, over: 1.12, amt: .1 });
S7.update = (t) => {
  const s = S7;
  for (const [c, a] of [[s.cD, 126.3], [s.cC, 126.7]]) { const k = spring(t, a, .8) * (1 - eio(prog(t, 134.4, .6))); c.visible = k > .01; c.scale.setScalar(Math.max(.001, k) * .85); c.rotation.set(-.15, Math.sin(t * .7) * .2, 0); }
  s.rD.position.y = keys(t, [[134.9, -3.2], [136.2, 2.8]], eout); s.rC.position.y = keys(t, [[138.2, -3.2], [139.6, 2.8]], eout);
  s.rD.rotation.z = keys(t, [[134.9, .2], [136.6, -.04]], eback); s.rC.rotation.z = keys(t, [[138.2, -.2], [139.9, .04]], eback);
  const cp = keys(t, [[126, [0, 6, 14]], [130.5, [-.5, 4.6, 12]], [134.6, [-1.0, 3.0, 11.2]], [138.0, [-.6, 3.0, 11.4]], [141.6, [1.0, 3.0, 11.6]], [146, [0, 3.2, 12.4]]]);
  const ct = keys(t, [[126, [0, 3, 0]], [130.5, [0, 2.8, 0]], [134.6, [-1.6, 2.6, 0]], [138.0, [-1.2, 2.6, 0]], [141.6, [1.2, 2.6, 0]], [146, [0, 2.6, 0]]]);
  return { cp, ct, light: { pos: [0, 10, 8], target: [0, 2, 0], int: 170 }, env: 'studio', envI: .7, fog: .02, ap: .0012 };
};

// ---------- S8 CHECKLIST + CASE CLOSED (146 - 178) ----------
function clipBuild(g) {
  g.add(floor());
  const board = new THREE.Mesh(new RoundedBoxGeometry(5.6, 7.2, .2, 3, .2), new THREE.MeshStandardMaterial({ color: 0x6b4a2e, roughness: .6 })); board.rotation.x = -Math.PI / 2; board.position.set(0, .12, 0); board.receiveShadow = true; board.castShadow = true; g.add(board);
  const paper = new THREE.Mesh(new THREE.BoxGeometry(4.8, 6.2, .02), M.paper); paper.rotation.x = -Math.PI / 2; paper.position.set(0, .24, .2); paper.receiveShadow = true; g.add(paper);
  const clip = new THREE.Mesh(new RoundedBoxGeometry(2, .5, .5, 2, .1), new THREE.MeshStandardMaterial({ color: 0xbfc4cc, metalness: 1, roughness: .25 })); clip.position.set(0, .4, -3.4); g.add(clip);
  const folder = new THREE.Mesh(new THREE.BoxGeometry(5.4, .1, 3.8), new THREE.MeshStandardMaterial({ color: 0xc9a46a, roughness: .8 })); folder.position.set(6.2, .06, 1.4); folder.rotation.y = -.25; folder.castShadow = true; g.add(folder);
  const lampL = new THREE.PointLight(0xffc98a, 0, 16); lampL.position.set(4, 5, 2); g.add(lampL);
  return { paper, folder, lampL };
}
const S8 = set(146.0, 152.6, clipBuild);
const clipUpdate = (S) => (t) => {
  const s = S;
  s.lampL.intensity = keys(t, [[172.8, 0], [174.2, 90]]);
  const cp = keys(t, [[146, [0, 12, 7]], [151.5, [0, 10, 5.5]], [167.6, [0, 9.4, 5]], [170.4, [3.6, 8.6, 6.6]], [178, [5.2, 7.4, 6.4]]]);
  const ct = keys(t, [[146, [0, 0, 0]], [151.5, [0, 0, .2]], [167.6, [0, 0, .2]], [170.4, [4.6, 0, 1.2]], [178, [6, 0, 1.4]]]);
  return { cp, ct, light: { pos: [0, 12, 6], target: [0, 0, 0], int: 150 }, env: 'studio', envI: .5 };
};
S8.update = clipUpdate(S8);
const S8G = set(152.6, 157.0, g => {
  const ground = new THREE.Mesh(new THREE.BoxGeometry(120, .4, 90), ASPHALT); ground.position.y = -.2; ground.receiveShadow = true; g.add(ground);
  const white = new THREE.MeshStandardMaterial({ color: 0xeeeeee, roughness: .5 }), red = new THREE.MeshStandardMaterial({ color: 0xc8443a, roughness: .45 });
  const roof = new THREE.Mesh(new THREE.BoxGeometry(18, .8, 11), white); roof.position.set(0, 6.4, 0); roof.castShadow = true; g.add(roof);
  const band = new THREE.Mesh(new THREE.BoxGeometry(18.2, .35, 11.2), red); band.position.set(0, 6.0, 0); g.add(band);
  const under = new THREE.Mesh(new THREE.BoxGeometry(17, .05, 10), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 1.6 })); under.position.set(0, 5.95, 0); g.add(under);
  for (const x of [-6, 6]) for (const z of [-3, 3]) { const p = new THREE.Mesh(new THREE.BoxGeometry(.6, 6, .6), white); p.position.set(x, 3, z); p.castShadow = true; g.add(p); }
  for (const x of [-4, 4]) { const isl = new THREE.Mesh(new THREE.BoxGeometry(1.6, .35, 6), CONCRETE); isl.position.set(x, .17, 0); g.add(isl);
    for (const z of [-1.6, 1.6]) { const pump = new THREE.Mesh(new RoundedBoxGeometry(1.1, 2.4, .8, 3, .1), red); pump.position.set(x, 1.55, z); pump.castShadow = true; g.add(pump);
      const scr2 = new THREE.Mesh(new THREE.PlaneGeometry(.7, .45), new THREE.MeshStandardMaterial({ color: 0x0b1220, emissive: 0x3fb6a8, emissiveIntensity: .6 })); scr2.position.set(x + .56, 2.1, z); scr2.rotation.y = Math.PI / 2; g.add(scr2); } }
  for (let i = 0; i < 4; i++) { const l = new THREE.PointLight(0xf4f8ff, 45, 14); l.position.set(-6 + i * 4, 5.5, 0); g.add(l); }
  const signTex = ctex(512, 640, (c, w, h) => { c.fillStyle = '#111418'; c.fillRect(0, 0, w, h); c.fillStyle = '#c8443a'; c.fillRect(0, 0, w, 90);
    c.fillStyle = '#fff'; c.font = `800 52px ${FONT.sans}`; c.textAlign = 'center'; c.fillText('REGULAR', w / 2, 65);
    c.textAlign = 'left'; c.font = `800 46px ${FONT.sans}`; c.fillStyle = '#9fe3c9'; c.fillText('CASH', 34, 210); c.fillStyle = '#ffd36b'; c.fillText('CREDIT', 34, 430);
    c.font = `400 120px ${FONT.black}`; c.textAlign = 'right'; c.fillStyle = '#9fe3c9'; c.fillText('3.39', w - 30, 320); c.fillStyle = '#ffd36b'; c.fillText('3.49', w - 30, 540);
    c.font = `500 26px ${FONT.mono}`; c.fillStyle = '#8a8f98'; c.textAlign = 'center'; c.fillText('EXAMPLE PRICES', w / 2, 610); });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.22, .22, 7, 16), new THREE.MeshStandardMaterial({ color: 0x3a3f48, metalness: .7, roughness: .4 })); pole.position.set(13, 3.5, 5.4); g.add(pole);
  const sign = new THREE.Mesh(new THREE.BoxGeometry(4, 5, .3), [white, white, white, white, new THREE.MeshStandardMaterial({ map: signTex, emissive: 0xffffff, emissiveMap: signTex, emissiveIntensity: .9 }), white]);
  sign.position.set(13, 9.5, 6); sign.rotation.y = -.45; sign.castShadow = true; g.add(sign);
  g.add(mdl('city-kit-commercial', 'building-e', 16, [0, 0, -16], 0));
  g.add(mdl('car-kit', 'sedan', 4.4, [-1.6, .05, 0], 0));
  const passer = mdl('car-kit', 'suv', 4.6, [0, .05, 14], Math.PI / 2); g.add(passer);
  g.children.forEach(o => o.visible = false);
  const lex = lexBill(g, 'L1_lex_front', 2.7, [-2.9, -.55, 5.2]);
  return { passer, sign, lex };
});
plate(S8G, 'B3_gas', { dist: 22, ref: 152.6, over: 1.32, amt: .2 });
S8G.post = t => lexLive(S8G.lex, t, spring(t, 152.9, .5));
S8G.update = (t) => {
  S8G.passer.position.x = keys(t, [[152.6, -40], [157, 40]], x => x);
  const cp = keys(t, [[152.6, [-.6, 2.0, 12]], [157, [1.0, 2.25, 9.6]]]);
  const ct = keys(t, [[152.6, [-.2, 2.0, 0]], [157, [2.2, 2.6, 0]]]);
  return { cp, ct, light: { pos: [10, 20, 16], target: [0, 0, 0], int: 260 }, env: 'night', bg: 'hdr', blur: .25, bgI: .4, envI: .55, fog: .006, ap: .0004 };
};
const S8B = set(157.0, 178.0, clipBuild);
S8B.update = clipUpdate(S8B);

// =====================================================================
// 2D OVERLAY
// =====================================================================
function txt(s, x, y, o = {}) {
  const { size = 64, font = FONT.sans, weight = 800, color = C.ink, align = 'left', alpha = 1, scale = 1, track = 0, base = 'alphabetic', shadow = true } = o;
  if (alpha <= 0.001) return;
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.scale(scale, scale);
  ctx.font = `${weight} ${size}px ${font}`; ctx.textAlign = align; ctx.textBaseline = base; ctx.fillStyle = color;
  if (track) ctx.letterSpacing = track + 'px';
  if (shadow) { ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 4; }
  ctx.fillText(s, 0, 0); ctx.restore();
}
function headline(t, words, t0, x, y, o = {}) {   // words pop in one by one: [[word, time], ...]
  const size = o.size || 96; ctx.save(); ctx.font = `${o.weight || 800} ${size}px ${o.font || FONT.black}`;
  const sp = ctx.measureText(' ').width; const ws = words.map(([w]) => ctx.measureText(w).width);
  const total = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1); ctx.restore();
  let cx = o.align === 'center' ? x - total / 2 : x;
  words.forEach(([w, tt, col], i) => {
    const k = spring(t, tt, .55), a = clamp((t - tt) / .18) * (o.alpha ?? 1);
    txt(w, cx + ws[i] / 2, y + (1 - k) * 40, { size, font: o.font || FONT.black, weight: o.weight || 400, color: col || o.color || C.ink, align: 'center', alpha: a, scale: .85 + .15 * k });
    cx += ws[i] + sp;
  });
}
function chip(t, s, t0, t1, x = 80, y = 990) {     // source chip
  const a = fadeIO(t, t0, t1, .3); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.font = `600 26px ${FONT.sans}`;
  const w = ctx.measureText(s).width + 120; const dx = (1 - eout(clamp((t - t0) / .4))) * -40;
  ctx.fillStyle = 'rgba(12,14,18,.78)'; ctx.beginPath(); ctx.roundRect(x + dx, y - 34, w, 56, 28); ctx.fill();
  ctx.strokeStyle = 'rgba(232,176,75,.6)'; ctx.lineWidth = 2; ctx.stroke();
  ctx.fillStyle = C.gold; ctx.font = `800 20px ${FONT.mono}`; ctx.fillText('SOURCE', x + dx + 24, y + 2);
  ctx.fillStyle = C.ink; ctx.font = `600 26px ${FONT.sans}`; ctx.fillText(s, x + dx + 112, y + 3); ctx.restore();
}
const _p = new THREE.Vector3();
function scr(v) { _p.copy(v).project(camera); return [(_p.x * .5 + .5) * W, (-_p.y * .5 + .5) * H]; }
function label(t, worldPos, s, t0, t1, o = {}) {     // leader line from a 3D point to a text card
  const a = fadeIO(t, t0, t1, .3); if (a <= 0) return; const [px, py] = scr(worldPos);
  const dx = o.dx ?? 140, dy = o.dy ?? -140, k = eout(clamp((t - t0) / .5));
  const lx = px + dx * k, ly = py + dy * k;
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = o.color || C.ink; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(px, py, 7, 0, 7); ctx.fillStyle = o.color || C.ink; ctx.fill();
  ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(lx, ly); ctx.lineTo(lx + (dx > 0 ? 40 : -40), ly); ctx.stroke(); ctx.restore();
  txt(s, lx + (dx > 0 ? 54 : -54), ly + 14, { size: o.size || 44, color: o.color || C.ink, align: dx > 0 ? 'left' : 'right', alpha: a });
  if (o.sub) txt(o.sub, lx + (dx > 0 ? 54 : -54), ly + 58, { size: 28, weight: 600, color: C.dim, align: dx > 0 ? 'left' : 'right', alpha: a });
}
function scrim(a, x, y, w, h) { if (a <= 0) return; ctx.save(); ctx.globalAlpha = a * .55; const g = ctx.createLinearGradient(x, 0, x + w, 0); g.addColorStop(0, 'rgba(8,9,12,0)'); g.addColorStop(.25, 'rgba(8,9,12,.85)'); g.addColorStop(1, 'rgba(8,9,12,.85)'); ctx.fillStyle = g; ctx.fillRect(x, y, w, h); ctx.restore(); }
const money = (v, d = 2) => '$' + v.toFixed(d);
function counter(t, t0, t1, a, b, fmt) { return fmt(lerp(a, b, eexpo(prog(t, t0, t1 - t0)))); }
function stamp(t, s, t0, x, y, col = C.red, size = 120, rot = -.12) {
  if (t < t0) return; const u = clamp((t - t0) / .35); const sc = lerp(2.2, 1, eout(u));
  ctx.save(); ctx.translate(x + (u < 1 ? (Math.random() - .5) * 0 : 0), y); ctx.rotate(rot); ctx.scale(sc, sc); ctx.globalAlpha = clamp(u * 1.6) * .92;
  ctx.font = `400 ${size}px ${FONT.black}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const w = ctx.measureText(s).width + 70; ctx.strokeStyle = col; ctx.lineWidth = 10; ctx.strokeRect(-w / 2, -size * .72, w, size * 1.44);
  ctx.fillStyle = col; ctx.fillText(s, 0, 8); ctx.restore();
}
function checkRow(t, s, t0, x, y) {
  const a = clamp((t - t0) / .3); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = '#1d1f24'; ctx.lineWidth = 5; ctx.strokeRect(x, y - 44, 56, 56);
  const k = clamp((t - t0 - .25) / .35); ctx.strokeStyle = '#1f7f74'; ctx.lineWidth = 10; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(x + 10, y - 16); ctx.lineTo(x + 10 + 14 * clamp(k * 2), y - 16 + 14 * clamp(k * 2)); if (k > .5) ctx.lineTo(x + 24 + 30 * clamp((k - .5) * 2), y - 2 - 40 * clamp((k - .5) * 2)); ctx.stroke(); ctx.restore();
  txt(s, x + 90, y, { size: 52, alpha: a, color: '#1d1f24', shadow: false });
}

function overlay(t) {
  // ---- S1
  if (t < 21.2) {
    headline(t, [['EVERY', 1.0], ['TAP', 2.42, C.teal], ['=', 3.4], ['3', 3.64, C.gold], ['CUTS', 4.3]], 0, W / 2, 190, { align: 'center', size: 110, alpha: fadeIO(t, 1.0, 6.6, .4) });
    if (t > 4.3 && t < 6.8) {
      label(t, new THREE.Vector3(-7.5, 1.2, 1.2), 'PAYMENT PROCESSOR', 4.4, 6.75, { dx: 40, dy: 150, size: 34, sub: 'a small markup', color: C.teal });
      label(t, new THREE.Vector3(1.9, 8.5, -3), 'CARD NETWORK', 4.6, 6.75, { dx: 90, dy: -70, size: 34, sub: '≈ 0.1% — tiny', color: '#8fc4ff' });
      label(t, new THREE.Vector3(12, 4.2, -1), 'YOUR BANK', 4.8, 6.75, { dx: 70, dy: 70, size: 34, sub: 'the biggest cut', color: C.gold });
    }
    if (t > 6.9 && t < 13.6) {
      const a = fadeIO(t, 6.9, 13.6, .3);
      scrim(a, W / 2 + 250, 300, 720, 420);
      txt('$5.00', W / 2 + 330, 470, { size: 150, font: FONT.black, weight: 400, alpha: a, color: C.ink, scale: .9 + .1 * spring(t, 6.9) });
      if (t > 9.6) { const v = counter(t, 9.8, 11.2, 5.0, 4.88, money); txt('SHOP KEEPS', W / 2 + 335, 560, { size: 34, weight: 700, color: C.dim, alpha: a * clamp((t - 9.6) / .3) }); txt(v, W / 2 + 335, 650, { size: 96, font: FONT.black, weight: 400, color: C.teal, alpha: a * clamp((t - 9.6) / .3) }); }
      if (t > 10.2) txt('−12¢', W / 2 + 700, 400 - eout(prog(t, 10.2, 1.2)) * 60, { size: 84, font: FONT.black, weight: 400, color: C.red, alpha: a * clamp((t - 10.2) / .2) });
      chip(t, 'Merchants Payments Coalition · avg. credit card fee 2.36% (2025 data)', 10.0, 13.6);
    }
    if (t > 16.2) label(t, new THREE.Vector3(-5.8, 1.9, 1.6), 'PAYING CASH', 16.8, 20.8, { dx: 160, dy: -60, sub: 'still helps cover it', color: C.gold });
  }
  // ---- S2
  if (t > 21 && t < 41.9) {
    headline(t, [['12¢', 21.03, C.gold], ['×', 22.0], ['EVERY', 23.6], ['SWIPE', 24.2]], 0, W / 2, 200, { align: 'center', size: 92, alpha: fadeIO(t, 21.1, 26.2, .4) });
    if (t > 26.2 && t < 37.4) {
      const a = fadeIO(t, 26.2, 37.4, .35);
      const v = counter(t, 26.4, 28.4, 0, 198.25, x => '$' + x.toFixed(x < 198 ? 0 : 2) + 'B');
      txt(v, W / 2, 520, { size: 210, font: FONT.black, weight: 400, align: 'center', color: C.gold, alpha: a, scale: 1 + .06 * (1 - clamp((t - 28.3) / .4)) * (t > 28.3 ? 1 : 0) });
      txt('IN CARD SWIPE FEES · 2025', W / 2, 610, { size: 42, weight: 700, align: 'center', alpha: a * clamp((t - 28.6) / .4), track: 6, color: C.ink });
      chip(t, 'Merchants Payments Coalition — a retail industry group', 31.4, 37.4);
    }
    headline(t, [['FOLLOW', 40.27], ['ONE', 40.47], ['SWIPE', 40.87, C.teal]], 0, W / 2, 200, { align: 'center', size: 100, alpha: fadeIO(t, 39.9, 41.9, .3) });
  }
  // ---- S3
  if (t > 41.8 && t < 72.9 && MAP) {
    const { N } = MAP;
    txt('ILLUSTRATIVE ROUTE', 80, 110, { size: 26, font: FONT.mono, weight: 800, color: C.dim, alpha: fadeIO(t, 42.2, 72.6, .4), track: 3 });
    label(t, N.cafe, 'YOUR TAP', 42.3, 47.0, { dx: 160, dy: -150, color: C.teal });
    headline(t, [['ACROSS', 44.7], ['THE', 45.1], ['COUNTRY', 45.6], ['&', 46.0], ['BACK', 46.4]], 0, W / 2, 990, { align: 'center', size: 64, alpha: fadeIO(t, 44.6, 47.2, .3) });
    label(t, N.proc, 'STOP 1 · PROCESSOR', 47.6, 53.6, { dx: 170, dy: -170, sub: 'the company behind the card reader', size: 50 });
    if (t > 52.2) txt('small markup', W / 2 + 330, 760, { size: 46, weight: 700, color: C.gold, alpha: fadeIO(t, 52.3, 53.6, .25) });
    label(t, N.net, 'STOP 2 · NETWORK', 55.0, 64.4, { dx: -170, dy: -170, sub: 'Visa or Mastercard', size: 50 });
    if (t > 60.0 && t < 64.4) { txt('≈ 0.1%', W / 2 - 360, 800, { size: 120, font: FONT.black, weight: 400, color: C.ink, alpha: fadeIO(t, 60.9, 64.4, .3), scale: .9 + .1 * spring(t, 60.9) }); txt('tiny slice', W / 2 - 360, 860, { size: 40, weight: 700, color: C.dim, alpha: fadeIO(t, 61.5, 64.4, .3) }); }
    label(t, N.bank, 'STOP 3 · YOUR BANK', 65.8, 72.4, { dx: 170, dy: -190, color: C.gold, size: 52 });
    if (t > 69.6) headline(t, [['INTERCHANGE', 69.84, C.gold]], 0, W / 2, 200, { align: 'center', size: 110, alpha: fadeIO(t, 69.8, 72.5, .3) });
    // proportional bar of the fee
    if (t > 70.6) {
      const a = fadeIO(t, 70.6, 72.7, .3), x0 = 560, w = 800, y = 900;
      const parts = [['bank', .80, C.gold], ['processor', .14, '#9fd8ff'], ['network', .06, C.ink]];
      let x = x0; parts.forEach(([n, f, col], i) => { const k = eout(clamp((t - 70.8 - i * .15) / .6)); ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = col; ctx.fillRect(x, y, w * f * k, 34); ctx.restore(); txt(n.toUpperCase(), x + (i ? w * f + 10 + (i - 1) * 0 : 10), y + 76 + (i === 2 ? 34 : 0), { size: 24, font: FONT.mono, color: col, alpha: a * k }); x += w * f; });
      txt('ROUGH SHARE OF THE SWIPE FEE (ILLUSTRATIVE)', x0, y - 18, { size: 22, font: FONT.mono, color: C.dim, alpha: a });
    }
    chip(t, 'Federal Reserve explainers; Visa/Mastercard published fee schedules', 56.2, 64.4);
  }
  // ---- S4
  if (t > 72.8 && t < 89.4) {
    headline(t, [['IT', 75.34], ['PAYS', 75.36], ['YOU', 75.56, C.gold]], 0, W / 2, 190, { align: 'center', size: 110, alpha: fadeIO(t, 75.3, 79.3, .3) });
    if (t > 76.4 && t < 81.5) {
      const a = fadeIO(t, 76.4, 81.5, .3); ctx.save(); ctx.globalAlpha = a * .6; const lg = ctx.createLinearGradient(0, 0, 900, 0); lg.addColorStop(0, 'rgba(8,9,12,.9)'); lg.addColorStop(1, 'rgba(8,9,12,0)'); ctx.fillStyle = lg; ctx.fillRect(0, 300, 900, 480); ctx.restore();
      [['CASH BACK', 76.5], ['MILES', 77.4], ['POINTS', 78.4]].forEach(([s, tt], i) => txt(s, 160, 420 + i * 92, { size: 64, font: FONT.black, weight: 400, color: [C.gold, '#8fd3ff', '#f2a7c3'][i], alpha: a * clamp((t - tt) / .25), scale: .9 + .1 * spring(t, tt) }));
      txt('funded largely by swipe fees', 160, 720, { size: 36, weight: 600, color: C.dim, alpha: a * clamp((t - 80.4) / .3) });
    }
    if (t > 81.8) {
      const a = fadeIO(t, 81.8, 89.3, .3);
      txt('BASIC CARD', W / 2 - 330, 220, { size: 44, align: 'center', alpha: a, color: C.teal });
      txt('PREMIUM CARD', W / 2 + 330, 220, { size: 44, align: 'center', alpha: a, color: C.red });
      if (t > 87.6) { txt('UP TO 4%', W / 2 + 330, 330, { size: 110, font: FONT.black, weight: 400, align: 'center', color: C.red, alpha: a, scale: .85 + .15 * spring(t, 87.8) }); }
      chip(t, 'National Retail Federation — premium card rates up to 4%', 85.4, 89.2);
    }
  }
  // ---- S5
  if (t > 89.3 && t < 105.0) {
    scrim(fadeIO(t, 93.1, 97.2, .3), 0, 60, W, 170); headline(t, [['ONE', 93.3], ['PRICE', 93.53], ['FOR', 93.8], ['EVERYONE', 94.1]], 0, W / 2, 170, { align: 'center', size: 96, alpha: fadeIO(t, 93.1, 97.2, .3) });
    if (t > 95.8 && t < 97.6) label(t, new THREE.Vector3(1.4, 3.1, .7), 'SWIPE FEE', 95.9, 97.5, { dx: 150, dy: -120, color: C.red });
    if (t > 97.6) {
      const a = fadeIO(t, 97.6, 104.9, .3);
      [['CASH', -4.2, 99.1], ['DEBIT', 0, 100.7], ['CREDIT', 4.2, 101.9]].forEach(([n, x, tt]) => {
        const [sx, sy] = scr(new THREE.Vector3(x, 0, 5.5)); txt(n, sx, Math.min(sy + 60, 1000), { size: 46, align: 'center', alpha: a, color: n === 'CREDIT' ? C.teal : C.ink });
        txt('pays the sliver', sx, Math.min(sy + 106, 1046), { size: 32, weight: 800, align: 'center', color: '#ff7a63', alpha: a * clamp((t - tt - .6) / .3) });
      });
      if (t > 103.4) { const [sx, sy] = scr(new THREE.Vector3(4.2, 4.9, 5.5)); txt('+ CASH BACK', sx, sy - 30, { size: 46, align: 'center', color: C.gold, alpha: a * clamp((t - 103.5) / .3) }); }
    }
  }
  // ---- S6
  if (t > 104.9 && t < 126.1) {
    if (t > 109.3 && t < 116.1) {
      const a = fadeIO(t, 109.4, 116.1, .3); const [x1, y1] = scr(S6C.pA), [x2, y2] = scr(S6C.pB);
      txt('CASH HOUSEHOLD', x1, y1 - 30, { size: 34, align: 'center', alpha: a }); txt('CARD HOUSEHOLD', x2, y2 - 30, { size: 34, align: 'center', alpha: a, color: '#6ff0de' });
      txt(counter(t, 112.6, 113.8, 0, 149, x => '$' + Math.round(x)), W * .74, 300, { size: 120, font: FONT.black, weight: 400, align: 'center', color: C.gold, alpha: a * clamp((t - 112.5) / .3) });
      txt('PER YEAR (EST.)', W * .74, 350, { size: 30, weight: 700, align: 'center', color: C.dim, alpha: a * clamp((t - 114.4) / .3), track: 3 });
    }
    chip(t, 'Schuh, Shy & Stavins · Federal Reserve Bank of Boston · 2010', 106.0, 125.8);
    stamp(t, '2010 DATA', 116.5, W / 2 + 420, 430, C.red, 96, -.1);
    if (t > 121.7) txt('the shape of the problem — not today’s bill', W / 2, 900, { size: 44, weight: 600, align: 'center', alpha: fadeIO(t, 121.7, 125.9, .3), color: C.ink });
  }
  // ---- S7
  if (t > 126 && t < 146.1) {
    headline(t, [['DEBIT', 128.88, C.teal], ['PLAYS', 129.24], ['BY', 129.66], ['DIFFERENT', 129.86], ['RULES', 130.14]], 0, W / 2, 170, { align: 'center', size: 84, alpha: fadeIO(t, 128.8, 134.6, .3) });
    if (t > 131.3 && t < 135) txt('federal cap on big-bank debit fees', W / 2, 260, { size: 40, weight: 600, align: 'center', color: C.dim, alpha: fadeIO(t, 131.4, 134.8, .3) });
    chip(t, 'Federal Reserve Regulation II: 21¢ + 0.05% (+1¢ fraud adj.) · MPC avg. credit 2.36%', 131.4, 145.8);
    scrim(fadeIO(t, 135.2, 145.9, .3), 0, 50, W, 110); txt('ON A $100 PURCHASE', W / 2, 122, { size: 40, weight: 700, align: 'center', color: C.dim, alpha: fadeIO(t, 135.2, 145.9, .3), track: 4 });
    if (t > 143.6) txt('≈ 9×', W / 2, 880, { size: 150, font: FONT.black, weight: 400, align: 'center', color: C.red, alpha: fadeIO(t, 143.6, 145.9, .25), scale: .85 + .15 * spring(t, 143.96) });
  }
  // ---- S8
  if (t > 146) {
    if (t > 152.6 && t < 157.0) {
      const a = fadeIO(t, 152.7, 156.9, .3); const [sx, sy] = scr(new THREE.Vector3(13, 9.5, 6));
      headline(t, [['SAME', 153.2], ['GAS', 153.4], ['·', 153.6], ['TWO', 153.8], ['PRICES', 154.0, C.gold]], 0, W / 2 - 300, 170, { align: 'center', size: 84, alpha: a });
      if (t > 155.3) txt('the gap = the swipe fee', W / 2 - 300, 250, { size: 44, weight: 700, align: 'center', color: C.ink, alpha: a * clamp((t - 155.3) / .3) });
    }
    if (t < 168.2 && !(t > 152.6 && t < 157.0)) {
      const a = fadeIO(t, 146.2, 168.1, .4);
      scrim(a, 0, 70, W, 170); txt('WHAT YOU CAN CHECK', W / 2, 150, { size: 64, font: FONT.black, weight: 400, align: 'center', alpha: a, track: 2 });
      txt('Not financial advice — evidence only.', W / 2, 210, { size: 32, weight: 600, align: 'center', color: C.dim, alpha: a * clamp((t - 149.2) / .3) });
      ctx.save(); ctx.globalAlpha = a; checkRow(t, 'Cash prices at gas stations', 152.9, 470, 420); checkRow(t, 'Rewards card? Pay in full', 157.1, 470, 560); checkRow(t, 'Watch for a card surcharge', 162.9, 470, 700); ctx.restore();
    }
    if (t > 168.4 && t < 174.4) {
      const a = fadeIO(t, 168.5, 174.3, .3), k = spring(t, 169.8, .6); scrim(a, 0, 360, W, 420);
      ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2, 470); ctx.scale(.8 + .2 * k, .8 + .2 * k); ctx.fillStyle = '#e5533d'; ctx.beginPath(); ctx.roundRect(-230, -60, 460, 120, 60); ctx.fill(); ctx.restore();
      txt('SUBSCRIBE', W / 2, 492, { size: 62, font: FONT.black, weight: 400, align: 'center', alpha: a, scale: .8 + .2 * k, shadow: false });
      txt('Which money trap should I investigate next?', W / 2, 650, { size: 48, weight: 700, align: 'center', alpha: a * clamp((t - 170.9) / .3) });
      txt('Tell me in the comments ↓', W / 2, 720, { size: 38, weight: 600, align: 'center', color: C.gold, alpha: a * clamp((t - 171.4) / .3) });
    }
    if (t > 168.4 && LEXIMG.naturalWidth) {      // Lex signs off
      const k = spring(t, 168.6, .7), a = clamp((t - 168.5) / .35), h = 840 * (1 + Math.sin(t * 2.3) * .01), w = h * LEXIMG.naturalWidth / LEXIMG.naturalHeight;
      ctx.save(); ctx.globalAlpha = a; ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 40; ctx.drawImage(LEXIMG, 60 - (1 - k) * 300, H - h + 40, w, h); ctx.restore();
    }
    stamp(t, 'CASE CLOSED', 174.6, W / 2, 470, C.red, 130, -.08);
    if (t > 175.5) txt('FOLLOW THE MONEY.', W / 2, 760, { size: 70, font: FONT.black, weight: 400, align: 'center', color: C.gold, alpha: clamp((t - 175.6) / .4), track: 4 });
  }
}

// ---------- finishing: grain + vignette + whip transitions ----------
const grains = [...Array(6)].map(() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); const im = g.createImageData(512, 512);
  for (let i = 0; i < im.data.length; i += 4) { const v = 128 + (Math.random() - .5) * 90; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; } g.putImageData(im, 0, 0); return c; });
const vig = (() => { const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'); const r = g.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * .95); r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, 'rgba(0,0,0,.62)'); g.fillStyle = r; g.fillRect(0, 0, W, H); return c; })();
SETS.sort((a, b) => a.t0 - b.t0);
const CUTS = [...SETS.slice(1).map(s => s.t0), 6.8];
function whipAmt(t) { let m = 0; for (const c of CUTS) { const d = Math.abs(t - c); if (d < .32) m = Math.max(m, 1 - d / .32); } return m; }
const tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; const tctx = tmp.getContext('2d');

function sway(t, amp = 1) { return [Math.sin(t * .63) * .06 * amp + Math.sin(t * 1.37) * .025 * amp, Math.sin(t * .51 + 1) * .04 * amp, 0]; }

window.render = function (t) {
  let st = SETS[0]; for (const s of SETS) { s.g.visible = false; if (t >= s.t0 && t < s.t1) st = s; }
  st.g.visible = true;
  for (const P of PLATES) P.mesh.visible = false;
  if (st.plate && !st.plate.placed) placePlate(st.plate);
  const r = st.update(t) || {};
  if (st.plate) { st.plate.mesh.visible = true; r.bg = 'none'; }
  const _post = st.post;
  const sw = sway(t);
  camera.position.set(r.cp[0] + sw[0], r.cp[1] + sw[1], r.cp[2]); camera.lookAt(r.ct[0], r.ct[1], r.ct[2]); camera.updateMatrixWorld();
  if (_post) _post(t);
  if (st.plate && st.plate.o.follow) placePlate(st.plate, { cp: camera.position.toArray(), ct: camera.position.clone().add(camera.getWorldDirection(new THREE.Vector3())).toArray() });
  if (r.light) { key.intensity = r.light.int ?? 300; key.position.set(...r.light.pos); key.target.position.set(...r.light.target); rim.position.set(-r.light.pos[0], r.light.pos[1] * .6, -r.light.pos[2]); }
  scene.fog.density = r.fog ?? .018;
  const E = r.env && ENV[r.env];
  scene.environment = E ? E.pm : ROOMENV; scene.environmentIntensity = r.envI ?? .55;
  if (E && r.bg === 'hdr') { scene.background = E.eq; scene.backgroundBlurriness = r.blur ?? .3; scene.backgroundIntensity = r.bgI ?? .6; }
  else { scene.background = BGCOL; }
  bokehPass.uniforms.focus.value = Math.hypot(r.cp[0] - r.ct[0], r.cp[1] - r.ct[1], r.cp[2] - r.ct[2]);
  bokehPass.uniforms.aperture.value = r.ap ?? .0006;
  composer.render();
  const wm = whipAmt(t);
  if (wm > 0.02) {           // directional smear across the cut
    tctx.clearRect(0, 0, W, H); tctx.drawImage(renderer.domElement, 0, 0);
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    const n = 8; for (let i = 0; i < n; i++) { ctx.globalAlpha = 1 / (i + 1.2); ctx.drawImage(tmp, (i - n / 2) * wm * 70, 0); }
    ctx.globalAlpha = 1;
  } else ctx.drawImage(renderer.domElement, 0, 0);
  overlay(t);
  ctx.globalAlpha = 1; ctx.drawImage(vig, 0, 0);
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .07;
  const gi = Math.floor(t * 24) % grains.length; const pat = ctx.createPattern(grains[gi], 'repeat'); ctx.fillStyle = pat; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
};

// ---------- boot ----------
(async () => {
  const fonts = [
    ['Inter', 'node_modules/@fontsource/inter/files/inter-latin-400-normal.woff2', '400'],
    ['Inter', 'node_modules/@fontsource/inter/files/inter-latin-600-normal.woff2', '600'],
    ['Inter', 'node_modules/@fontsource/inter/files/inter-latin-700-normal.woff2', '700'],
    ['Inter', 'node_modules/@fontsource/inter/files/inter-latin-800-normal.woff2', '800'],
    ['Archivo Black', 'node_modules/@fontsource/archivo-black/files/archivo-black-latin-400-normal.woff2', '400'],
    ['JetBrains Mono', 'node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-500-normal.woff2', '500'],
    ['JetBrains Mono', 'node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-800-normal.woff2', '800'],
  ];
  await Promise.all(fonts.map(async ([f, u, w]) => { const ff = new FontFace(f, `url(${u})`, { weight: w }); await ff.load(); document.fonts.add(ff); }));
  // redraw canvas textures now that fonts are loaded
  scene.traverse(o => { const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []; for (const m of mats) { const tx = m.map; if (tx && tx.userData && tx.userData.draw) { const { g, cv, draw } = tx.userData; g.clearRect(0, 0, cv.width, cv.height); draw(g, cv.width, cv.height); tx.needsUpdate = true; } } });
  _scr = '';
  const topo = await (await fetch('node_modules/us-atlas/states-albers-10m.json')).json();
  buildMap(topo);
  await loadEnvs(); await loadModels(); await Promise.all(TEXP);
  // warm up every set once so shaders compile before frame 0
  for (const s of SETS) window.render((s.t0 + s.t1) / 2);
  window.render(0);
  window.READY = true;
})();
