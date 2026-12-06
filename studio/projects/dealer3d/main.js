// "The Car Is the Bait" — The Detective Lex, 3D reel (9:16). One continuous night world, one camera.
// Contract: window.READY, window.DUR, render(t) draws on <canvas id="c"> (1080x1920).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';

const W = 1080, H = 1920;
const out = document.getElementById('c');
const ctx = out.getContext('2d');
const GOLD = '#F2B544', INK = '#F4EFE4', DIM = '#9AA3B2', NAVY = 0x0b1220;

// ---------- math ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eout = x => 1 - Math.pow(1 - x, 3);
const eback = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const prog = (t, a, d) => clamp((t - a) / d);
const spring = (t, a, d = .7) => { const u = (t - a) / d; if (u <= 0) return 0; if (u >= 1.6) return 1; return 1 - Math.exp(-5.5 * u) * Math.cos(8.5 * u); };
const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(7);
// Catmull-Rom through keyframes with eased time between keys -> smooth drone path
function path(t, ks) {
  if (t <= ks[0][0]) return ks[0][1].slice();
  const n = ks.length;
  for (let i = 0; i < n - 1; i++) {
    const [t0, p1] = ks[i], [t1, p2] = ks[i + 1];
    if (t <= t1) {
      const p0 = (ks[i - 1] || ks[i])[1], p3 = (ks[i + 2] || ks[i + 1])[1];
      const u = eio((t - t0) / (t1 - t0)), u2 = u * u, u3 = u2 * u;
      return p1.map((_, j) => .5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3));
    }
  }
  return ks[n - 1][1].slice();
}

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.domElement.id = 'gl'; document.body.appendChild(renderer.domElement);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.85;
renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
scene.background = new THREE.Color(NAVY);
scene.fog = new THREE.FogExp2(NAVY, 0.009);
const pmrem = new THREE.PMREMGenerator(renderer);
const camera = new THREE.PerspectiveCamera(52, W / H, 0.05, 300);
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.22, 0.35, 0.96);
composer.addPass(bloom);
composer.addPass(new OutputPass());

// ---------- textures ----------
const TL = new THREE.TextureLoader(); const TEXP = [];
function ctex(w, h, draw, srgb = true) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d'); draw(g, w, h);
  const tx = new THREE.CanvasTexture(cv); if (srgb) tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  tx.userData = { cv, g, draw }; return tx;
}
function pbr(name, rep = 4, extra = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1, ...extra });
  const L = (suf, srgb) => { const p = TL.loadAsync(`assets/polyhaven/${name}_${suf}.jpg`).then(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }); TEXP.push(p); return p; };
  L('Diffuse', true).then(t => { m.map = t; m.needsUpdate = true; }); L('nor_gl').then(t => { m.normalMap = t; m.needsUpdate = true; });
  if (!('roughness' in extra)) L('Rough').then(t => { m.roughnessMap = t; m.needsUpdate = true; });
  return m;
}
function glowTex(col) { return ctex(128, 128, (g, w) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, col); r.addColorStop(.35, col.replace('1)', '.35)')); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); }); }
const GLOW = glowTex('rgba(255,200,110,1)');

// ---------- materials ----------
const ASPHALT = pbr('asphalt_02', 10, { roughness: .32, metalness: .25, color: 0x8a8f99 });
const MARBLE = pbr('marble_01', 5, { roughness: .12, metalness: .1 });
const CARPET = new THREE.MeshStandardMaterial({ map: ctex(256, 1024, (g, w, h) => { g.fillStyle = '#3a1418'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c9963a'; g.lineWidth = 10; g.strokeRect(14, -10, w - 28, h + 20); for (let y = 40; y < h; y += 80) { g.fillStyle = 'rgba(201,150,58,.55)'; g.beginPath(); g.moveTo(w / 2, y - 22); g.lineTo(w / 2 + 22, y); g.lineTo(w / 2, y + 22); g.lineTo(w / 2 - 22, y); g.fill(); } }), roughness: .95 });
CARPET.map.wrapT = THREE.RepeatWrapping; CARPET.map.repeat.set(1, 6);
const WALL = pbr('painted_plaster_wall', 3, { color: 0x8c8378 });
const WOODM = pbr('wood_table_001', 2);
const OAK = pbr('oak_veneer_01', 3);
const M = {
  gold: new THREE.MeshStandardMaterial({ color: 0xF2B544, metalness: 1, roughness: .22, emissive: 0x3a2200, emissiveIntensity: .15 }),
  dark: new THREE.MeshStandardMaterial({ color: 0x151a24, roughness: .55, metalness: .3 }),
  steel: new THREE.MeshStandardMaterial({ color: 0x9aa3ad, metalness: 1, roughness: .3 }),
  glass: new THREE.MeshStandardMaterial({ color: 0x9fc4ff, transparent: true, opacity: .12, roughness: .05, metalness: .9, depthWrite: false }),
  frame: new THREE.MeshStandardMaterial({ color: 0x20242c, metalness: .8, roughness: .35 }),
  warm: new THREE.MeshBasicMaterial({ color: 0xffc977 }),
  bulb: new THREE.MeshBasicMaterial({ color: 0xffd38a }),
};

// ---------- text on canvas textures ----------
function signTex(text, w, h, o = {}) {
  return ctex(w, h, (g) => {
    g.fillStyle = o.bg || '#0d1018'; g.fillRect(0, 0, w, h);
    g.strokeStyle = o.edge || GOLD; g.lineWidth = h * .06; g.strokeRect(h * .05, h * .05, w - h * .1, h - h * .1);
    g.fillStyle = o.col || GOLD; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `${o.weight || 400} ${Math.round(h * (o.size || .5))}px "${o.font || 'Archivo Black'}"`;
    g.fillText(text, w / 2, h / 2 + h * .03);
  });
}

// ---------- world ----------
const world = new THREE.Group(); scene.add(world);
const mesh = (geo, mat, p = [0, 0, 0], r = [0, 0, 0], sh = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.rotation.set(...r); m.castShadow = sh; m.receiveShadow = true; world.add(m); return m; };
const box = (w, h, d, mat, p, r) => mesh(new THREE.BoxGeometry(w, h, d), mat, p, r);

// ground (lot)
const ground = mesh(new THREE.PlaneGeometry(80, 60), ASPHALT, [0, 0, 18], [-Math.PI / 2, 0, 0], false);
// painted parking lines
for (let row of [3.5, 18]) for (const x of [-11.2,-8.4,-5.6,-2.8,2.8,5.6,8.4,11.2]) { box(.08, .005, 4.6, new THREE.MeshStandardMaterial({ color: 0xd8d2c0, roughness: .8 }), [x, .006, row]); }

// showroom building: x -11..11, z -12..0, h 6.5
const SR = { x0: -11, x1: 11, z0: -12, z1: 0, h: 6.5 };
mesh(new THREE.PlaneGeometry(22, 12), MARBLE, [0, .01, -6], [-Math.PI / 2, 0, 0], false);
box(22, .4, 12.4, M.dark, [0, 6.7, -6]);                          // roof slab
box(.4, 6.5, 12, WALL, [-11, 3.25, -6]); box(.4, 6.5, 12, WALL, [11, 3.25, -6]);
// back wall with corridor opening (x -1.4..1.4, h 3.2)
box(9.6, 6.5, .4, WALL, [-6.2, 3.25, -12]); box(9.6, 6.5, .4, WALL, [6.2, 3.25, -12]); box(2.8, 3.3, .4, WALL, [0, 4.85, -12]);
// glass facade with door gap x -1.6..1.6
for (const [x, w] of [[-6.3, 9.4], [6.3, 9.4]]) { const g = mesh(new THREE.PlaneGeometry(w, 6.2), M.glass, [x, 3.1, 0], [0, 0, 0], false); g.receiveShadow = false; }
const gTop = mesh(new THREE.PlaneGeometry(3.2, 2.6), M.glass, [0, 5.2, 0], [0, 0, 0], false);
for (let x = -11; x <= 11; x += 2.2) if (Math.abs(x) > 1.8) box(.12, 6.5, .12, M.frame, [x, 3.25, 0]);
box(22.4, .25, .3, M.frame, [0, 6.4, .05]); box(22.4, .15, .3, M.frame, [0, 3.9, .05]);
// banner over facade
const BANNER = signTex('YEAR-END SALES EVENT', 2048, 256, { size: .46 });
const banner = mesh(new THREE.PlaneGeometry(14, 1.75), new THREE.MeshStandardMaterial({ map: BANNER, emissive: 0xffffff, emissiveMap: BANNER, emissiveIntensity: .55, roughness: .6 }), [0, 7.75, .25], [0, 0, 0], false);
box(14.3, 2, .15, M.frame, [0, 7.75, .15]);
// ceiling lights inside showroom
const ceilLights = [];
for (let x = -8; x <= 8; x += 4) for (let z = -3; z >= -10; z -= 3.5) { const b = mesh(new THREE.CylinderGeometry(.5, .5, .06, 24), M.bulb, [x, 6.42, z], [0, 0, 0], false); ceilLights.push(b); }
const srLight1 = new THREE.PointLight(0xffd7a0, 60, 26, 1.4); srLight1.position.set(-5, 5.5, -5); scene.add(srLight1);
const srLight2 = new THREE.PointLight(0xffd7a0, 60, 26, 1.4); srLight2.position.set(5, 5.5, -5); scene.add(srLight2);
// display platform + car inside showroom
const plat = mesh(new THREE.CylinderGeometry(3, 3.1, .25, 64), M.gold, [-5.5, .13, -6]);
// back corridor hint: glow at far end visible through showroom
// hallway: x -1.4..1.4, z -12..-30, h 3.2
const HW = { z0: -30, z1: -12 };
mesh(new THREE.PlaneGeometry(2.8, 18), new THREE.MeshStandardMaterial({ color: 0x1c1712, roughness: .8 }), [0, .01, -21], [-Math.PI / 2, 0, 0], false);
mesh(new THREE.PlaneGeometry(1.6, 18), CARPET, [0, .02, -21], [-Math.PI / 2, 0, 0], false);
box(.2, 3.2, 18, WALL, [-1.5, 1.6, -21]); box(.2, 3.2, 18, WALL, [1.5, 1.6, -21]);
box(3.2, .2, 18, M.dark, [0, 3.25, -21]);
for (let z = -14; z >= -28; z -= 3.5) { mesh(new THREE.BoxGeometry(.6, .05, .6), M.bulb, [0, 3.13, z], [0, 0, 0], false); }
const hwLight = new THREE.PointLight(0xffcf8a, 14, 9, 1.6); hwLight.position.set(0, 2.9, -20); scene.add(hwLight);
// framed portraits on hallway walls
const portraitTex = ctex(256, 320, (g, w, h) => { g.fillStyle = '#2a2018'; g.fillRect(0, 0, w, h); g.fillStyle = '#c9963a'; g.fillRect(10, 10, w - 20, h - 20); g.fillStyle = '#e9dfc8'; g.fillRect(24, 24, w - 48, h - 48); g.fillStyle = '#3b3a40'; g.beginPath(); g.arc(w / 2, h * .42, 46, 0, 7); g.fill(); g.fillRect(w / 2 - 70, h * .6, 140, 80); });
for (let z = -15; z >= -27; z -= 4) for (const s of [-1, 1]) mesh(new THREE.PlaneGeometry(.55, .7), new THREE.MeshStandardMaterial({ map: portraitTex, roughness: .7 }), [s * 1.39, 1.75, z], [0, -s * Math.PI / 2, 0], false);
// the door
const doorFrame = new THREE.Group(); doorFrame.position.set(0, 0, -30); world.add(doorFrame);
box(3.0, .9, .3, WALL, [0, 2.75, -30]); box(.95, 3.2, .3, WALL, [-1.05, 1.6, -30]); box(.95, 3.2, .3, WALL, [1.05, 1.6, -30]);
const doorPivot = new THREE.Group(); doorPivot.position.set(-.58, 0, -30); world.add(doorPivot);
const DOORSIGN = ctex(512, 256, (g, w, h) => { g.fillStyle = '#c89a4a'; g.fillRect(0, 0, w, h); g.fillStyle = '#1e1408'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '400 64px "Archivo Black"'; g.fillText('FINANCE', w / 2, h * .36); g.fillText('OFFICE', w / 2, h * .68); });
const doorMesh = new THREE.Mesh(new THREE.BoxGeometry(1.16, 2.3, .08), OAK); doorMesh.position.set(.58, 1.15, 0); doorMesh.castShadow = true; doorPivot.add(doorMesh);
const doorGlass = new THREE.Mesh(new THREE.PlaneGeometry(.8, .45), new THREE.MeshBasicMaterial({ map: DOORSIGN, toneMapped: false, color: 0xcfcfcf })); doorGlass.position.set(.58, 1.65, .045); doorPivot.add(doorGlass);
const knob = new THREE.Mesh(new THREE.SphereGeometry(.05, 16, 12), M.gold); knob.position.set(1.0, 1.05, .07); doorPivot.add(knob);
const underGlow = mesh(new THREE.PlaneGeometry(1.2, 1.4), new THREE.MeshBasicMaterial({ map: GLOW, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .9 }), [0, .03, -29.4], [-Math.PI / 2, 0, 0], false);
// finance office: x -4..4, z -30..-38, h 3.2
mesh(new THREE.PlaneGeometry(8, 8), pbr('laminate_floor_02', 3, { roughness: .4 }), [0, .01, -34], [-Math.PI / 2, 0, 0], false);
box(8, 3.2, .2, WALL, [0, 1.6, -38]); box(.2, 3.2, 8, WALL, [-4, 1.6, -34]); box(.2, 3.2, 8, WALL, [4, 1.6, -34]); box(8, .2, 8, M.dark, [0, 3.25, -34]);
box(3.0, .1, 3.2, WALL, [-2.5, 3.2, -30]); box(3.0, .1, 3.2, WALL, [2.5, 3.2, -30]);
box(2.4, 3.2, .3, WALL, [-2.8, 1.6, -30]); box(2.4, 3.2, .3, WALL, [2.8, 1.6, -30]);
const desk = new THREE.Group(); desk.position.set(0, 0, -35.2); world.add(desk);
{ const top = new THREE.Mesh(new RoundedBoxGeometry(3.6, .12, 1.4, 3, .03), WOODM); top.position.y = .82; top.castShadow = top.receiveShadow = true; desk.add(top);
  const front = new THREE.Mesh(new THREE.BoxGeometry(3.5, .78, .06), WOODM); front.position.set(0, .4, .62); front.castShadow = front.receiveShadow = true; desk.add(front);
  for (const x of [-1.7, 1.7]) { const s = new THREE.Mesh(new THREE.BoxGeometry(.08, .78, 1.3), WOODM); s.position.set(x, .4, 0); desk.add(s); } }
// lamp
const lamp = new THREE.Group(); lamp.position.set(-1.35, .88, -35.5); world.add(lamp);
{ const base = new THREE.Mesh(new THREE.CylinderGeometry(.12, .14, .03, 24), M.gold); lamp.add(base);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(.015, .015, .5, 8), M.gold); arm.position.y = .25; lamp.add(arm);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(.16, .18, 24, 1, true), M.gold); shade.position.set(.05, .52, 0); shade.rotation.z = -.4; lamp.add(shade);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.05, 12, 8), M.bulb); bulb.position.set(.07, .47, 0); lamp.add(bulb); }
const lampLight = new THREE.PointLight(0xffc46a, 18, 7, 1.5); lampLight.position.set(-1.2, 1.5, -35.3); lampLight.castShadow = true; lampLight.shadow.mapSize.set(512, 512); scene.add(lampLight);
const officeFill = new THREE.PointLight(0xffd39a, 0, 10, 1.4); officeFill.position.set(0, 2.8, -32.5); scene.add(officeFill);
// paper stacks + monitor on desk
for (const [x, n] of [[.9, 9], [1.3, 6]]) for (let i = 0; i < n; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(.32, .012, .42), new THREE.MeshStandardMaterial({ color: 0xe8e1d2, roughness: .9 })); p.position.set(x + (rnd() - .5) * .02, .89 + i * .014, -35.45); p.rotation.y = (rnd() - .5) * .08; p.castShadow = true; world.add(p); }
{ const mon = new THREE.Mesh(new THREE.BoxGeometry(.7, .42, .04), M.dark); mon.position.set(0, 1.2, -35.75); world.add(mon);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(.64, .36), new THREE.MeshBasicMaterial({ map: ctex(512, 288, (g, w, h) => { g.fillStyle = '#0c1424'; g.fillRect(0, 0, w, h); g.strokeStyle = '#F2B544'; g.lineWidth = 6; g.beginPath(); g.moveTo(30, 230); g.lineTo(140, 190); g.lineTo(240, 200); g.lineTo(340, 120); g.lineTo(480, 50); g.stroke(); g.fillStyle = 'rgba(242,181,68,.25)'; for (let i = 0; i < 6; i++) g.fillRect(40 + i * 75, 250 - i * 30, 40, i * 30 + 10); }) })); scr.position.set(0, 1.2, -35.725); world.add(scr);
  const st = new THREE.Mesh(new THREE.CylinderGeometry(.03, .08, .3, 12), M.dark); st.position.set(0, .98, -35.75); world.add(st); }
// window with city lights behind desk
const cityTex = ctex(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0a1530'); gr.addColorStop(1, '#1b2a4a'); g.fillStyle = gr; g.fillRect(0, 0, w, h); for (let i = 0; i < 22; i++) { const bw = 30 + rnd() * 60, bh = 120 + rnd() * 300, x = rnd() * w; g.fillStyle = '#070b16'; g.fillRect(x, h - bh, bw, bh); for (let k = 0; k < 18; k++) if (rnd() > .45) { g.fillStyle = rnd() > .3 ? '#ffcf7a' : '#9ec3ff'; g.fillRect(x + 4 + rnd() * (bw - 10), h - bh + 8 + rnd() * (bh - 16), 5, 7); } } });
mesh(new THREE.PlaneGeometry(2.6, 1.3), new THREE.MeshBasicMaterial({ map: cityTex }), [0, 1.9, -37.88], [0, 0, 0], false);
box(2.8, .1, .12, M.frame, [0, 2.6, -37.85]); box(2.8, .1, .12, M.frame, [0, 1.2, -37.85]); box(.1, 1.5, .12, M.frame, [0, 1.9, -37.85]);

// ---------- lot dressing ----------
// light poles
const poles = [];
for (const [x, z] of [[-9, 4], [9, 4], [-9, 16], [9, 16], [0, 22]]) {
  box(.16, 7, .16, M.dark, [x, 3.5, z]); box(1.2, .12, .3, M.dark, [x, 7, z]);
  mesh(new THREE.BoxGeometry(.9, .06, .25), M.bulb, [x, 6.93, z], [0, 0, 0], false);
  const L = new THREE.SpotLight(0xffd59a, 70, 18, Math.PI / 3.2, .7, 1.4); L.position.set(x, 6.9, z); L.target.position.set(x, 0, z); scene.add(L, L.target); poles.push(L);
}
// string lights + pennants across lot
const pennantMats = [M.gold, new THREE.MeshStandardMaterial({ color: 0xe9e2d2, roughness: .6 }), new THREE.MeshStandardMaterial({ color: 0xc23a2c, roughness: .6 })];
const bulbs = [];
for (const [a, b] of [[[-9, 6.6, 4], [9, 6.6, 16]], [[9, 6.6, 4], [-9, 6.6, 16]], [[-9, 6.6, 4], [9, 6.6, 4]], [[-9, 6.6, 16], [9, 6.6, 16]]]) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), n = 26;
  const pts = []; for (let i = 0; i <= n; i++) { const k = i / n; const p = A.clone().lerp(B, k); p.y -= Math.sin(k * Math.PI) * 1.2; pts.push(p); }
  const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0x222833 })); world.add(line);
  for (let i = 1; i < n; i++) { const p = pts[i];
    if (i % 2) { const s = new THREE.Mesh(new THREE.SphereGeometry(.07, 10, 8), M.bulb); s.position.copy(p).y -= .06; world.add(s); bulbs.push(s); }
    else { const tri = new THREE.Mesh(new THREE.ConeGeometry(.22, .5, 3), pennantMats[i % 3]); tri.position.copy(p).y -= .3; tri.rotation.set(Math.PI, Math.atan2(B.x - A.x, B.z - A.z), 0); world.add(tri); } }
}
// snow
const SNOW_N = 380; const snowGeo = new THREE.BufferGeometry(); const snowP = new Float32Array(SNOW_N * 3); const snowS = [];
for (let i = 0; i < SNOW_N; i++) { snowP[i * 3] = (rnd() - .5) * 40; snowP[i * 3 + 1] = rnd() * 14; snowP[i * 3 + 2] = rnd() * 30 - 2; snowS.push([snowP[i * 3], snowP[i * 3 + 1], snowP[i * 3 + 2], .5 + rnd() * .6, rnd() * 6]); }
snowGeo.setAttribute('position', new THREE.BufferAttribute(snowP, 3));
const snow = new THREE.Points(snowGeo, new THREE.PointsMaterial({ color: 0xffffff, size: .045, map: GLOW, alphaTest: .02, transparent: true, opacity: .55, depthWrite: false }));
world.add(snow);
// distant skyline
const skyTex = ctex(2048, 512, (g, w, h) => { g.clearRect(0, 0, w, h); for (let i = 0; i < 60; i++) { const bw = 40 + rnd() * 90, bh = 80 + rnd() * 360, x = rnd() * w; g.fillStyle = '#0d1526'; g.fillRect(x, h - bh, bw, bh); for (let k = 0; k < 20; k++) if (rnd() > .55) { g.fillStyle = 'rgba(255,205,120,.85)'; g.fillRect(x + 5 + rnd() * (bw - 12), h - bh + 10 + rnd() * (bh - 20), 4, 6); } } });
const sky = mesh(new THREE.PlaneGeometry(160, 40), new THREE.MeshBasicMaterial({ map: skyTex, transparent: true, fog: false }), [0, 14, -70], [0, 0, 0], false);

// ---------- models ----------
const GLL = new GLTFLoader(); const MODELS = {};
const KP = n => encodeURI(`assets/kenney/car-kit/Models/GLB format/${n}.glb`);
async function loadModels() {
  for (const n of ['suv-luxury', 'suv', 'sedan', 'sedan-sports', 'hatchback-sports', 'van']) {
    const g = await GLL.loadAsync(KP(n)); g.scene.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; if (o.material) { o.material.roughness = .25; o.material.metalness = .35; o.material.envMapIntensity = 1.8; } } });
    MODELS[n] = g.scene;
  }
}
function car(name, len, p, ry) {
  const m = MODELS[name].clone(true); const bb = new THREE.Box3().setFromObject(m); const sz = bb.getSize(new THREE.Vector3());
  const s = len / Math.max(sz.x, sz.z); m.scale.setScalar(s); m.position.set(p[0], -bb.min.y * s, p[2]); m.rotation.y = ry; world.add(m); return m;
}
function priceTag(p) { const t = ctex(256, 128, (g, w, h) => { g.fillStyle = '#efe6cf'; g.beginPath(); g.moveTo(30, 10); g.lineTo(w - 10, 10); g.lineTo(w - 10, h - 10); g.lineTo(30, h - 10); g.lineTo(6, h / 2); g.fill(); g.fillStyle = GOLD; g.beginPath(); g.arc(30, h / 2, 9, 0, 7); g.fill(); g.fillStyle = '#2a2418'; g.fillRect(70, 40, 140, 12); g.fillRect(70, 70, 100, 12); });
  const m = mesh(new THREE.PlaneGeometry(.5, .25), new THREE.MeshStandardMaterial({ map: t, side: THREE.DoubleSide, roughness: .8 }), p, [0, rnd() * .6 - .3, 0], false); return m; }
let HERO, hook, hookLine, heroBase = new THREE.Vector3(0, 0, 9);
const tags = [];
function placeCars() {
  const names = ['suv', 'sedan', 'sedan-sports', 'hatchback-sports', 'van', 'suv', 'sedan'];
  let k = 0;
  for (const row of [3.5, 18]) for (const x of [-9.8, -7.0, -4.2, 4.2, 7.0, 9.8]) {
    const c = car(names[k++ % names.length], 4.2, [x, 0, row], row < 10 ? Math.PI : 0);
    tags.push(priceTag([x + .2, 1.75, row + (row < 10 ? -1.2 : 1.2)]));
  }
  // cars inside showroom
  car('sedan-sports', 4.4, [-5.5, .25, -6], .9).position.y += .25;
  car('suv', 4.4, [5.2, 0, -7.5], -.7);
  // hero
  HERO = car('suv-luxury', 4.6, [0, 0, 9], Math.PI * .82);
  heroBase.copy(HERO.position);
  // hero spotlight
  const hs = new THREE.SpotLight(0xffe2b0, 45, 16, Math.PI / 8, .45, 1.2); hs.position.set(0, 11, 11); hs.target = HERO; hs.castShadow = true; hs.shadow.mapSize.set(1024, 1024); hs.shadow.bias = -.0005; scene.add(hs);
  // fishing hook (hidden above)
  hook = new THREE.Group(); world.add(hook);
  const curve = new THREE.CatmullRomCurve3([[0, 1.3, 0], [0, .2, 0], [0, -.55, 0], [.18, -.85, 0], [.42, -.7, 0], [.48, -.42, 0], [.4, -.3, 0]].map(a => new THREE.Vector3(...a)));
  const hk = new THREE.Mesh(new THREE.TubeGeometry(curve, 60, .07, 12), M.gold); hk.castShadow = true; hook.add(hk);
  const barb = new THREE.Mesh(new THREE.ConeGeometry(.09, .22, 12), M.gold); barb.position.set(.43, -.28, 0); barb.rotation.z = .5; hook.add(barb);
  const eye = new THREE.Mesh(new THREE.TorusGeometry(.12, .035, 10, 24), M.gold); eye.position.set(0, 1.38, 0); hook.add(eye);
  hookLine = new THREE.Mesh(new THREE.CylinderGeometry(.012, .012, 1, 6), new THREE.MeshBasicMaterial({ color: 0xd9d4c4 })); world.add(hookLine);
}

// ---------- coins ----------
const COIN_N = 220;
const coinGeo = new THREE.CylinderGeometry(.16, .16, .045, 28);
const coins = new THREE.InstancedMesh(coinGeo, M.gold, COIN_N); coins.castShadow = true; coins.frustumCulled = false; world.add(coins);
const dummy = new THREE.Object3D(); const hidden = new THREE.Matrix4().makeScale(0, 0, 0);
// Jenna's stack (20 coins = $2,000) next to hero car, then fly to showroom door -> hallway -> office pile
const STACK = new THREE.Vector3(2.8, 0, 11.8);
const flyPath = new THREE.CatmullRomCurve3([[2.8, .6, 11.8], [2.4, 3.0, 6.5], [.4, 2.2, .8], [0, 1.6, -6], [0, 1.4, -14], [0, 1.2, -24], [0, 1.0, -29.5], [.9, .95, -35]].map(a => new THREE.Vector3(...a)));
// office piles: left small (car) at x -0.8, right tall (finance office) at x 1.0 on desk
const PILE_L = new THREE.Vector3(-.05, .885, -35.0), PILE_R = new THREE.Vector3(.45, .885, -35.0);

function coinsAt(t) {
  let i = 0;
  const set = (x, y, z, rx, ry, rz, s = 1) => { if (i >= COIN_N) return; dummy.position.set(x, y, z); dummy.rotation.set(rx, ry, rz); dummy.scale.setScalar(s); dummy.updateMatrix(); coins.setMatrixAt(i++, dummy.matrix); };
  // A) stack of 20 builds at 9.6..10.4, flies 11.5..13.3
  for (let k = 0; k < 20; k++) {
    const a = 9.55 + k * .04, s = spring(t, a, .35);
    const f0 = 11.45 + k * .07, f = prog(t, f0, 1.4);
    if (s <= 0.001) continue;
    if (f <= 0) set(STACK.x + Math.sin(k * 1.7) * .015, .03 + k * .05 + (1 - Math.min(1, s)) * .8, STACK.z, 0, k * .4, 0, Math.min(1.15, s));
    else if (f < 1) { const p = flyPath.getPointAt(f * .33); set(p.x + Math.sin(k + t * 9) * .12, p.y + Math.cos(k * 2 + t * 8) * .1, p.z, t * 7 + k, k, t * 5, 1); }
  }
  // B) river through hallway 16.0..22.5 (continuous stream)
  for (let k = 0; k < 90; k++) {
    const ph = (t * .16 + k / 90) % 1, on = prog(t, 15.9, .6) * (1 - prog(t, 23.2, .8));
    if (on <= .01) continue;
    const u = .33 + ph * .62; const p = flyPath.getPointAt(Math.min(.97, u));
    const fl = clamp((u - .36) / .1); set(lerp(p.x, .55, fl) + Math.sin(k * 3.1 + t * 3) * .22, lerp(p.y, .3, fl) + Math.abs(Math.sin(k * 1.3 + t * 5)) * .18, p.z, t * 6 + k, k * .7, t * 4 + k, on * .8);
  }
  // C) office piles: right grows 4x (22.4..24.6), left small at 25.6
  const hR = Math.round(lerp(6, 24, eout(prog(t, 22.4, 2.2)))), vis = prog(t, 21.4, .4);
  if (vis > 0) {
    for (let k = 0; k < hR; k++) set(PILE_R.x + Math.sin(k * 2.3) * .012, PILE_R.y + .025 + k * .046, PILE_R.z + Math.cos(k * 1.9) * .012, 0, k * .5, 0, vis);
    const hL = 6; const sL = spring(t, 21.6, .5);
    for (let k = 0; k < hL; k++) if (sL > 0) set(PILE_L.x + Math.sin(k * 2.1) * .012, PILE_L.y + .025 + k * .046, PILE_L.z, 0, k * .5, 0, Math.min(1, sL) * vis);
  }
  for (; i < COIN_N; i++) coins.setMatrixAt(i, hidden);
  coins.instanceMatrix.needsUpdate = true;
}

// ---------- Lex billboards ----------
const LEXTEX = {};
function lexTex(n) { const p = TL.loadAsync(`assets/plates/dealer3d/${n}.png`).then(t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; LEXTEX[n] = t; }); TEXP.push(p); }
['lexa_idle0','lexa_idle1','lexa_idle2','lexa_point0','lexa_point1','lexa_finger','lexa_explain','lexa_shock','lexa_blink','jenna_key','jenna_shock','jenna_won'].forEach(lexTex);
const POSTERS = [0,1,2,3].map(i => { const p = TL.loadAsync(`assets/plates/dealer3d/poster${i}.jpg`); TEXP.push(p); return p; });
const MOUTH = window.MOUTH || [];
const mouthAt = t => MOUTH[Math.max(0, Math.min(MOUTH.length - 1, Math.round(t * 30)))] || 0;
const blinkAt = t => (t % 3.3) < .13;
function lexFrame(base, t, talk = true) { const m = talk ? mouthAt(t) : 0;
  if (base === 'point') return m ? 'lexa_point1' : 'lexa_point0';
  if (base === 'idle') return blinkAt(t) && !m ? 'lexa_blink' : 'lexa_idle' + m;
  return 'lexa_' + base; }
function lexBill(pose, h, pos) {
  const m = new THREE.MeshBasicMaterial({ transparent: true, alphaTest: .08, fog: false, toneMapped: false, color: 0xe8e2d4 });
  const geo = new THREE.PlaneGeometry(1, 1); geo.translate(0, .5, 0);
  const b = new THREE.Mesh(geo, m); b.position.set(...pos); b.userData = { h, pose }; world.add(b);
  const sh = new THREE.Mesh(new THREE.CircleGeometry(.5, 32), new THREE.MeshBasicMaterial({ color: 0, transparent: true, opacity: .4, depthWrite: false }));
  sh.rotation.x = -Math.PI / 2; sh.position.set(pos[0], pos[1] + .015, pos[2]); sh.scale.set(h * .35, h * .14, 1); world.add(sh); b.userData.sh = sh; return b;
}
function lexLive(b, t, vis, pose) {
  const tx = LEXTEX[pose || b.userData.pose]; if (tx && b.material.map !== tx) { b.material.map = tx; b.material.needsUpdate = true; }
  const ar = tx ? tx.image.width / tx.image.height : .55, h = b.userData.h, v = clamp(vis);
  const pop = v < 1 ? eback(v) : 1, br = 1 + Math.sin(t * 2.4) * .012;
  b.visible = v > .01; b.userData.sh.visible = b.visible;
  b.scale.set(h * ar * pop * (2 - br), h * pop * br, 1);
  b.rotation.set(0, Math.atan2(camera.position.x - b.position.x, camera.position.z - b.position.z), Math.sin(t * 1.2) * .015);
}
let LEX1, LEX2, JENNA;

// ---------- camera choreography (reel time) ----------
// 0-4.6  drone over lot -> hero car ; 4.6-7.4 orbit ; 7.4-13.4 coins ; 13.4-15.6 hook ; 15.6-21 fly inside -> hallway ; 21-26.4 office ; 26.4-29 end
const CP = [
  [0.0, [9, 11, 27]], [3.2, [3.8, 3.4, 17.2]], [5.6, [1.2, 2.5, 17.6]], [7.6, [-1.6, 2.7, 17.0]],
  [10.6, [4.6, 2.0, 15.4]], [12.8, [3.8, 2.6, 14.2]], [13.6, [2.0, 1.1, 15.6]], [15.6, [1.5, .9, 16.2]],
  [16.6, [2.6, 1.5, 10.0]], [17.5, [.8, 1.7, 3.4]], [18.3, [0, 1.7, 0]], [19.6, [0, 1.65, -10.0]], [21.0, [0, 1.6, -24.5]],
  [22.2, [0, 1.65, -29.0]], [23.6, [.5, 1.8, -30.8]], [25.2, [.55, 1.7, -31.3]], [26.4, [.55, 1.72, -31.1]], [29.0, [.5, 1.78, -30.6]],
];
const CT = [
  [0.0, [0, 1.0, 9]], [3.2, [0, 1.4, 9]], [5.6, [-.4, 1.3, 10]], [7.6, [0, 2.0, -2]],
  [10.6, [2.5, .8, 11.4]], [12.8, [.6, 1.8, 2.0]], [13.6, [0, 2.8, 9]], [15.6, [0, 3.4, 9]],
  [16.6, [0, 1.6, 0]], [17.5, [0, 1.6, -6]], [18.3, [0, 1.6, -9]], [19.6, [0, 1.4, -22]], [21.0, [0, 1.3, -30]],
  [22.2, [0, 1.1, -34.5]], [23.6, [.6, 1.05, -35.0]], [25.2, [.65, 1.2, -35.0]], [26.4, [.6, 1.15, -35.0]], [29.0, [.55, 1.05, -35.0]],
];


// ---------- extra detailing ----------
{
  const balMats = [M.gold, new THREE.MeshStandardMaterial({ color: 0xc23a2c, roughness: .25, metalness: .1 }), new THREE.MeshStandardMaterial({ color: 0xf1ece0, roughness: .25 })];
  for (const [bx, bz] of [[-8.5, -2.5], [8.4, -2.8], [-2.8, -10.6], [2.8, -10.6]]) {
    for (let i = 0; i < 5; i++) { const b = mesh(new THREE.SphereGeometry(.28, 20, 16), balMats[i % 3], [bx + (rnd() - .5) * .7, 2.4 + rnd() * .8, bz + (rnd() - .5) * .7]); b.scale.y = 1.15;
      const str = mesh(new THREE.CylinderGeometry(.006, .006, 2.2, 4), M.dark, [b.position.x, 1.2, b.position.z]); }
    box(.5, .06, .5, M.dark, [bx, .03, bz]);
  }
  // sales desks inside showroom
  for (const [dx, dz] of [[7.6, -9.6], [-8.2, -9.4]]) { box(1.8, .08, .8, OAK, [dx, .78, dz]); box(1.7, .74, .06, OAK, [dx, .38, dz + .37]);
    box(.5, .32, .03, M.dark, [dx, 1.0, dz - .2]); for (const cx of [-.45, .45]) { box(.45, .08, .45, M.dark, [dx + cx, .45, dz + .8]); box(.45, .5, .06, M.dark, [dx + cx, .72, dz + 1.0]); } }
  // potted plants
  const leafM = new THREE.MeshStandardMaterial({ color: 0x2e5b3a, roughness: .6 });
  const plant = (x, z, s = 1) => { box(.4 * s, .45 * s, .4 * s, M.dark, [x, .23 * s, z]); for (let i = 0; i < 7; i++) { const l = mesh(new THREE.ConeGeometry(.12 * s, .9 * s, 6), leafM, [x + (rnd() - .5) * .2 * s, .85 * s, z + (rnd() - .5) * .2 * s], [(rnd() - .5) * .9, rnd() * 6, (rnd() - .5) * .9]); } };
  plant(-10.3, -.8); plant(10.3, -.8); plant(-1.9, -11.4); plant(1.9, -11.4); plant(-3.4, -37.5, .9); plant(3.4, -31.2, .8);
  // office: chair, shelves with binders, certificates, clock
  const chair = new THREE.Group(); chair.position.set(.4, 0, -36.4); world.add(chair);
  const leather = new THREE.MeshStandardMaterial({ color: 0x2a1a14, roughness: .35, metalness: .1 });
  { const seat = new THREE.Mesh(new RoundedBoxGeometry(.7, .14, .65, 3, .05), leather); seat.position.y = .55; chair.add(seat);
    const back = new THREE.Mesh(new RoundedBoxGeometry(.7, .9, .14, 3, .06), leather); back.position.set(0, 1.05, -.3); chair.add(back);
    const post = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, .45, 8), M.steel); post.position.y = .27; chair.add(post); }
  for (const sx of [-3.2, 3.2]) { box(1.2, .05, .35, OAK, [sx, 1.3, -37.75]); box(1.2, .05, .35, OAK, [sx, 1.85, -37.75]);
    for (let i = 0; i < 9; i++) { const c = [0x1d2b45, 0x6b2a22, 0x2c3a2a, 0xb08a3e][i % 4]; box(.09, .38, .28, new THREE.MeshStandardMaterial({ color: c, roughness: .7 }), [sx - .5 + i * .115, 1.52, -37.72]);
      box(.09, .36, .28, new THREE.MeshStandardMaterial({ color: [0xb08a3e, 0x1d2b45, 0x6b2a22][i % 3], roughness: .7 }), [sx - .5 + i * .115, 2.06, -37.72]); } }
  const cert = ctex(300, 220, (g, w, h) => { g.fillStyle = '#20160c'; g.fillRect(0, 0, w, h); g.fillStyle = '#efe6cf'; g.fillRect(16, 16, w - 32, h - 32); g.fillStyle = '#b08a3e'; g.beginPath(); g.arc(w / 2, h * .66, 22, 0, 7); g.fill(); g.fillStyle = '#5b4a33'; g.fillRect(60, 50, w - 120, 10); g.fillRect(80, 76, w - 160, 6); });
  for (const [x, y] of [[-3.95, 2.1], [3.95, 2.1]]) mesh(new THREE.PlaneGeometry(.6, .44), new THREE.MeshStandardMaterial({ map: cert, roughness: .6 }), [x * .99, y, -35.2], [0, x < 0 ? Math.PI / 2 : -Math.PI / 2, 0], false);
  const clockT = ctex(256, 256, (g, w) => { g.fillStyle = '#efe6cf'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.strokeStyle = '#b08a3e'; g.lineWidth = 14; g.stroke(); g.strokeStyle = '#1e1408'; g.lineWidth = 8; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 - 52, 128 + 30); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 40); g.stroke(); });
  mesh(new THREE.CircleGeometry(.22, 32), new THREE.MeshStandardMaterial({ map: clockT, roughness: .5 }), [1.9, 2.75, -37.88], [0, 0, 0], false);
  // hallway: water cooler + clock
  box(.32, 1.1, .32, new THREE.MeshStandardMaterial({ color: 0xdedad0, roughness: .5 }), [1.2, .55, -18.5]);
  mesh(new THREE.CylinderGeometry(.15, .15, .45, 16), new THREE.MeshStandardMaterial({ color: 0x8ab8e8, transparent: true, opacity: .7, roughness: .1 }), [1.2, 1.33, -18.5]);
  mesh(new THREE.CircleGeometry(.2, 32), new THREE.MeshStandardMaterial({ map: clockT, roughness: .5 }), [-1.39, 2.55, -22], [0, Math.PI / 2, 0], false);
}

// ---------- 2D overlay ----------
const WORDS = window.WORDS;
function roundRect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
// caption groups: break on punctuation or every 4 words
const GROUPS = []; { let cur = []; WORDS.forEach((w, i) => { cur.push(w); const end = /[.,?!]$/.test(w[0]) || cur.length >= 4 || (WORDS[i + 1] && WORDS[i + 1][1] - w[2] > .45); if (end) { GROUPS.push(cur); cur = []; } }); if (cur.length) GROUPS.push(cur); }
const KEYW = /^(\$500|\$2,000|bait|four|times|real|money|room|night|most)$/i;
function captions(t) {
  const gi = GROUPS.findIndex((g, i) => t >= g[0][1] - .08 && (i === GROUPS.length - 1 ? t < g[g.length - 1][2] + .5 : t < GROUPS[i + 1][0][1] - .08));
  if (gi < 0) return; const grp = GROUPS[gi];
  ctx.save(); ctx.font = '400 66px "Archivo Black"'; ctx.textBaseline = 'middle';
  const sp = 22, ws = grp.map(w => w[0].replace(/[.,]$/, '').toUpperCase()), widths = ws.map(s => ctx.measureText(s).width);
  let total = widths.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
  const fit = Math.min(1, 920 / total); ctx.translate(W / 2, 0); ctx.scale(fit, fit); ctx.translate(-W / 2, 0);
  let x = (W - total) / 2; const y = 330; const pop = spring(t, grp[0][1] - .08, .35);
  ctx.globalAlpha = clamp(pop * 1.2);
  ws.forEach((s, k) => {
    const w = grp[k], on = t >= w[1] - .03, key = KEYW.test(s.replace(/[^\w$,]/g, ''));
    if (on && key) { ctx.fillStyle = GOLD; roundRect(ctx, x - 12, y - 42, widths[k] + 24, 84, 12); ctx.fill(); }
    ctx.lineWidth = 10; ctx.strokeStyle = 'rgba(5,8,16,.85)'; ctx.lineJoin = 'round';
    if (!(on && key)) ctx.strokeText(s, x, y + (on ? 0 : 3));
    ctx.fillStyle = on ? (key ? '#141008' : INK) : 'rgba(244,239,228,.45)';
    ctx.fillText(s, x, y + (on ? 0 : 3)); x += widths[k] + sp;
  });
  ctx.restore();
}
const v3 = new THREE.Vector3();
function proj(p) { v3.copy(p).project(camera); return [(v3.x * .5 + .5) * W, (-v3.y * .5 + .5) * H, v3.z < 1]; }
function chip(t, t0, t1, anchor, side, big, small, o = {}) {
  const a = clamp(Math.min(prog(t, t0, .35), 1 - prog(t, t1 - .3, .3))); if (a <= 0) return;
  const [ax, ay, ok] = proj(anchor); if (!ok) return;
  const bx = clamp(ax + side[0], 90, W - 150), by = clamp(ay + side[1], 470, 1440);
  ctx.save(); ctx.globalAlpha = a;
  const lk = eout(prog(t, t0, .3)); ctx.strokeStyle = GOLD; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(lerp(ax, bx, lk), lerp(ay, by, lk)); ctx.stroke();
  ctx.fillStyle = GOLD; ctx.beginPath(); ctx.arc(ax, ay, 9, 0, 7); ctx.fill();
  const s = spring(t, t0 + .15, .5); if (s > 0) {
    ctx.font = `400 ${o.bigSize || 64}px "Archivo Black"`; const w1 = ctx.measureText(big).width;
    ctx.font = '600 30px "Inter"'; const w2 = small ? ctx.measureText(small).width : 0;
    const bw = Math.max(w1, w2) + 56, bh = small ? (o.bigSize || 64) + 78 : (o.bigSize || 64) + 40;
    ctx.translate(bx, by); ctx.scale(s, s);
    ctx.fillStyle = 'rgba(10,14,24,.88)'; roundRect(ctx, -bw / 2, -bh / 2, bw, bh, 18); ctx.fill();
    ctx.strokeStyle = GOLD; ctx.lineWidth = 4; ctx.stroke();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = o.col || GOLD; ctx.font = `400 ${o.bigSize || 64}px "Archivo Black"`; ctx.fillText(big, 0, small ? -22 : 2);
    if (small) { ctx.fillStyle = INK; ctx.font = '600 30px "Inter"'; ctx.fillText(small, 0, (o.bigSize || 64) / 2 + 12); }
  }
  ctx.restore();
}
function source(t, t0, t1, txt) {
  const a = clamp(Math.min(prog(t, t0, .3), 1 - prog(t, t1 - .3, .3))); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a * .95; ctx.font = '500 26px "JetBrains Mono"'; const w = ctx.measureText(txt).width + 36;
  ctx.fillStyle = 'rgba(8,10,18,.75)'; roundRect(ctx, 60, 1420, w, 50, 10); ctx.fill();
  ctx.fillStyle = DIM; ctx.textBaseline = 'middle'; ctx.fillText(txt, 78, 1446); ctx.restore();
}
function badge(t) {    // case badge top-left early
  const a = clamp(Math.min(prog(t, .2, .4), 1 - prog(t, 4.2, .4))); if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.font = '500 28px "JetBrains Mono"'; ctx.fillStyle = 'rgba(10,14,24,.8)'; roundRect(ctx, 60, 200, 380, 56, 10); ctx.fill();
  ctx.strokeStyle = GOLD; ctx.lineWidth = 3; ctx.stroke(); ctx.fillStyle = GOLD; ctx.textBaseline = 'middle'; ctx.fillText('CASE #02 · DEALERSHIP', 82, 229); ctx.restore();
}
function endCard(t) {
  const a = prog(t, 26.5, .5); if (a <= 0) return;
  ctx.save(); ctx.fillStyle = `rgba(6,9,18,${.62 * a})`; ctx.fillRect(0, 0, W, H);
  const s = spring(t, 26.6, .6); ctx.translate(W / 2, 760); ctx.scale(s, s); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = GOLD; ctx.font = '400 92px "Archivo Black"'; ctx.fillText('THE CAR', 0, -80); ctx.fillText('IS THE BAIT.', 0, 30);
  ctx.fillStyle = INK; ctx.font = '700 40px "Inter"'; ctx.fillText('Full case on YouTube', 0, 150);
  ctx.fillStyle = DIM; ctx.font = '500 34px "JetBrains Mono"'; ctx.fillText('@thedetectivelex', 0, 210);
  ctx.restore();
}
function grade(t) {
  // vignette + film grain + letterbox-free warm top haze
  const vg = ctx.createRadialGradient(W / 2, H * .46, H * .28, W / 2, H * .5, H * .75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  const r = (Math.floor(t * 24) * 9301 + 49297) % 233280; ctx.globalAlpha = 0; if (0) ctx.drawImage(GRAIN, (r % 200) - 200, ((r >> 3) % 200) - 200); ctx.globalAlpha = 1;
}
const GRAIN = document.createElement('canvas'); GRAIN.width = W + 200; GRAIN.height = H + 200;
{ const g = GRAIN.getContext('2d'), id = g.createImageData(GRAIN.width, GRAIN.height); for (let i = 0; i < id.data.length; i += 4) { const v = rnd() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }

// ---------- frame ----------
const ENV = {};
window.render = function (t) {
  // camera
  const cp = path(t, CP), ct = path(t, CT);
  const shake = t > 13.5 && t < 14.4 ? Math.sin(t * 60) * .03 * (1 - prog(t, 13.5, .9)) : 0;
  camera.position.set(cp[0], cp[1] + shake, cp[2]); camera.lookAt(ct[0], ct[1], ct[2]);
  camera.fov = t < 15.6 ? 50 : lerp(50, 56, prog(t, 15.6, 2)); camera.updateProjectionMatrix();
  // snow falls
  for (let i = 0; i < SNOW_N; i++) { const s = snowS[i]; let y = s[1] - t * s[3]; y = ((y % 14) + 14) % 14; snowP[i * 3] = s[0] + Math.sin(t * .8 + s[4]) * .4; snowP[i * 3 + 1] = y; snowP[i * 3 + 2] = s[2]; const dx = snowP[i * 3] - cp[0], dy = y - cp[1], dz = s[2] - cp[2]; if (dx * dx + dy * dy + dz * dz < 9) snowP[i * 3 + 1] = -50; }
  snowGeo.attributes.position.needsUpdate = true; snow.visible = cp[2] > -3;
  // bulbs twinkle
  bulbs.forEach((b, i) => b.material = (Math.sin(t * 3 + i * 1.7) > -.6 ? M.bulb : M.warm));
  // hook + hero lift (13.4 .. 15.6, holds)
  const hd = eout(prog(t, 12.9, .7)), lift = eout(prog(t, 13.75, .55));
  const swing = Math.sin((t - 14.2) * 2.6) * .07 * prog(t, 14.2, .3) * (1 - prog(t, 16.5, 1.5));
  const hy = lerp(16, 3.45, hd) + lift * 2.1;
  hook.position.set(heroBase.x, hy, heroBase.z); hook.rotation.set(0, 0, swing); hook.visible = t > 12.8 && t < 17.2;
  hookLine.visible = hook.visible; hookLine.position.set(heroBase.x, (hy + 1.45 + 20) / 2, heroBase.z); hookLine.scale.y = 20 - (hy + 1.45);
  HERO.position.set(heroBase.x, lift * 2.1, heroBase.z); HERO.rotation.z = swing * .8; HERO.rotation.x = Math.sin((t - 14) * 1.9) * .03 * lift;
  // door opens 21.2..22.2
  const dopen = eio(prog(t, 21.1, 1.1)); doorPivot.rotation.y = dopen * 1.65;
  officeFill.intensity = 22 * dopen; underGlow.material.opacity = .9 * (1 - dopen * .5);
  coinsAt(t);
  // Lex
  lexLive(LEX1, t, prog(t, 4.9, .45) * (1 - prog(t, 12.4, .3)), t < 7.5 ? lexFrame('point', t) : (t < 9.0 ? lexFrame('idle', t) : lexFrame(mouthAt(t) ? 'explain' : 'idle', t)));
  lexLive(JENNA, t, prog(t, 8.9, .4) * (1 - prog(t, 13.6, .3)), t < 11.5 ? 'jenna_key' : 'jenna_shock');
  lexLive(LEX2, t, prog(t, 23.0, .45), t < 25.4 ? 'lexa_shock' : (t < 26.4 ? lexFrame(mouthAt(t) ? 'explain' : 'idle', t) : lexFrame('idle', t, false)));
  // environment intensity: outside vs inside
  const inside = prog(t, 17.6, 1.2);
  scene.environmentIntensity = lerp(.55, .35, inside);
  scene.fog.density = lerp(.009, .004, inside);
  bloom.strength = .22 + .25 * Math.max(0, Math.sin((t - 15.1) * 3)) * (t > 15 && t < 16 ? 1 : 0);
  composer.render();
  // 2D compose
  ctx.filter = 'contrast(1.12) saturate(1.12)'; ctx.drawImage(renderer.domElement, 0, 0, W, H); ctx.filter = 'none';
  grade(t);
  badge(t);
  // labels (on-screen numbers match spoken words)
  chip(t, 3.0, 7.2, new THREE.Vector3(heroBase.x, 2.0, heroBase.z), [-60, -330], 'ABOUT $500', 'dealer profit on the car');
  source(t, 3.0, 7.2, 'StoneEagle · June 2026 · $532/deal');
  chip(t, 10.05, 11.9, STACK.clone().setY(1.05), [-230, -300], '$2,000', "Jenna's discount");
  chip(t, 24.1, 26.4, PILE_R.clone().setY(3.0), [150, -170], '≈ 4×', 'finance office', { bigSize: 84 });
  chip(t, 24.9, 26.4, PILE_L.clone().setY(1.2), [20, 330], 'THE CAR', null, { bigSize: 46, col: INK });
  source(t, 24.1, 26.4, 'StoneEagle · H1 2026 · ~8 of 10 profit $');
  // BAIT flash
  const fl = Math.max(0, 1 - Math.abs(t - 15.2) / .25); if (fl > 0) { ctx.fillStyle = `rgba(255,214,140,${fl * .22})`; ctx.fillRect(0, 0, W, H); }
  captions(t);
  endCard(t);
  // fade from/to black
  const fb = 1 - prog(t, 0, .35); if (fb > 0) { ctx.fillStyle = `rgba(0,0,0,${fb})`; ctx.fillRect(0, 0, W, H); }
};

(async () => {
  const fonts = [
    ['Inter', 'node_modules/@fontsource/inter/files/inter-latin-600-normal.woff2', '600'],
    ['Inter', 'node_modules/@fontsource/inter/files/inter-latin-700-normal.woff2', '700'],
    ['Archivo Black', 'node_modules/@fontsource/archivo-black/files/archivo-black-latin-400-normal.woff2', '400'],
    ['JetBrains Mono', 'node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-500-normal.woff2', '500'],
  ];
  await Promise.all(fonts.map(async ([f, u, w]) => { const ff = new FontFace(f, `url(${u})`, { weight: w }); await ff.load(); document.fonts.add(ff); }));
  scene.traverse(o => { const m = o.material; if (m && m.map && m.map.userData && m.map.userData.draw) { const { g, cv, draw } = m.map.userData; g.clearRect(0, 0, cv.width, cv.height); draw(g, cv.width, cv.height); m.map.needsUpdate = true; } });
  BANNER.userData.g.clearRect(0, 0, 2048, 256); BANNER.userData.draw(BANNER.userData.g, 2048, 256); BANNER.needsUpdate = true;
  DOORSIGN.userData.draw(DOORSIGN.userData.g, 512, 256); DOORSIGN.needsUpdate = true;
  const rl = new RGBELoader(); const tx = await rl.loadAsync('assets/polyhaven/satara_night.hdr'); tx.mapping = THREE.EquirectangularReflectionMapping;
  scene.environment = pmrem.fromEquirectangular(tx).texture; scene.environmentIntensity = .55;
  await loadModels(); placeCars(); await Promise.all(TEXP);
  LEX1 = lexBill('lexa_point0', 2.0, [-.7, 0, 13.4]);
  LEX2 = lexBill('lexa_shock', 1.35, [.88, 0, -34.25]);
  JENNA = lexBill('jenna_key', 1.7, [2.1, 0, 10.3]);
  const pp = await Promise.all(POSTERS); pp.forEach(t => t.colorSpace = THREE.SRGBColorSpace);
  const pmat = i => new THREE.MeshStandardMaterial({ map: pp[i], emissive: 0xffffff, emissiveMap: pp[i], emissiveIntensity: .35, roughness: .5 });
  for (const [i, x, z, ry] of [[0, -10.78, -3.6, Math.PI / 2], [1, -10.78, -8.2, Math.PI / 2], [2, 10.78, -3.6, -Math.PI / 2], [3, 10.78, -8.2, -Math.PI / 2], [3, -5.4, -11.78, 0], [0, 5.4, -11.78, 0]]) {
    mesh(new THREE.PlaneGeometry(1.7, 2.55), pmat(i), [x, 3.2, z], [0, ry, 0], false); }
  for (const t of [1, 8, 14, 19, 24, 27]) window.render(t);
  window.render(0);
  window.READY = true;
})();
