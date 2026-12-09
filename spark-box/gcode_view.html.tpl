<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root { --bg:#121417; --panel:#1b1e23; --line:#2b2f37; --text:#e6e8ec; --mute:#98a0ab; --acc:#e8a33d; }
  html,body { margin:0; height:100%; background:var(--bg); color:var(--text); font:14px/1.4 -apple-system,"Segoe UI",Roboto,sans-serif; }
  #app { display:grid; grid-template-columns:270px 1fr; height:100%; }
  aside { background:var(--panel); border-right:1px solid var(--line); padding:16px; overflow:auto; }
  h1 { font-size:16px; margin:0 0 4px; } .sub { color:var(--mute); font-size:12px; margin-bottom:14px; }
  h2 { font-size:11px; letter-spacing:.06em; text-transform:uppercase; color:var(--mute); margin:18px 0 8px; }
  label.row { display:flex; align-items:center; gap:8px; padding:3px 0; cursor:pointer; font-size:13px; }
  .sw { width:12px; height:12px; border-radius:3px; flex:none; }
  input[type=range] { width:100%; accent-color:var(--acc); }
  .big { font-size:22px; font-weight:600; } .mute { color:var(--mute); font-size:12px; }
  button { background:#262a31; color:var(--text); border:1px solid var(--line); border-radius:6px; padding:5px 9px; font:inherit; font-size:12.5px; cursor:pointer; }
  button:hover { border-color:var(--acc); }
  .btns { display:flex; gap:6px; flex-wrap:wrap; }
  #view { position:relative; } canvas { display:block; }
  #hint { position:absolute; left:12px; bottom:10px; color:var(--mute); font-size:12px; pointer-events:none; }
  @media (max-width:800px){ #app{grid-template-columns:1fr;grid-template-rows:60vh auto;} aside{order:2;} }
</style>
</head>
<body>
<div id="app">
  <aside>
    <h1>__TITLE__</h1>
    <div class="sub">3D-просмотр G-code для Kobra 2</div>
    <h2>Слой</h2>
    <div class="big" id="lnum">—</div>
    <div class="mute" id="lz"></div>
    <input id="layer" type="range" min="1" value="1">
    <div class="btns" style="margin-top:8px">
      <button id="prev">−1</button><button id="next">+1</button><button id="first">Первый</button><button id="all">Всё</button><button id="play">▶ Анимация</button>
    </div>
    <label class="row" style="margin-top:10px"><input type="checkbox" id="only"> только текущий слой</label>
    <h2>Типы линий</h2>
    <div id="types"></div>
    <h2>Вид</h2>
    <div class="btns"><button data-v="iso">3/4</button><button data-v="top">Сверху</button><button data-v="front">Спереди</button></div>
  </aside>
  <div id="view"><div id="hint">Крутить — левая кнопка, двигать — правая, масштаб — колесо</div></div>
</div>
<script type="importmap">
{ "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
               "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/" } }
</script>
<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
const META = __META__;
const b2u = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const seg = new Int16Array(b2u("__SEG__").buffer);
const typ = b2u("__TYP__");
const N = typ.length, L = META.layers.length;
const COL = [0x777777, 0xff8a3d, 0xffc04d, 0xb04dff, 0x8a5cff, 0xff4d6d, 0x4dc3ff, 0x38d39f, 0xffffff, 0x3d7bff];

const pos = new Float32Array(N * 6), colArr = new Float32Array(N * 6);
const c = new THREE.Color();
for (let i = 0; i < N * 6; i++) pos[i] = seg[i] / 50;
const visibleType = COL.map(() => true);
function paint() {
  for (let i = 0; i < N; i++) {
    c.setHex(COL[typ[i]] ?? 0x777777);
    const k = visibleType[typ[i]] ? 1 : 0;
    for (let v = 0; v < 2; v++) { const o = i * 6 + v * 3; colArr[o] = c.r * k; colArr[o + 1] = c.g * k; colArr[o + 2] = c.b * k; }
  }
  g.attributes.color.needsUpdate = true;
}
const g = new THREE.BufferGeometry();
g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
g.setAttribute("color", new THREE.BufferAttribute(colArr, 3));
paint();

const view = document.getElementById("view");
const renderer = new THREE.WebGLRenderer({ antialias: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); view.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x121417);
const camera = new THREE.PerspectiveCamera(35, 1, 1, 5000); camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, renderer.domElement); controls.enableDamping = true;
const mat = new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 1 });
const lines = new THREE.LineSegments(g, mat); scene.add(lines);
// стол 220×220
const bed = new THREE.Mesh(new THREE.PlaneGeometry(220, 220), new THREE.MeshBasicMaterial({ color: 0x1e2228 })); bed.position.set(110, 110, -0.05); scene.add(bed);
const grid = new THREE.GridHelper(220, 22, 0x343a44, 0x2a2f37); grid.rotation.x = Math.PI / 2; grid.position.set(110, 110, 0); scene.add(grid);
g.computeBoundingBox(); const bb = g.boundingBox; const ctr = new THREE.Vector3(); bb.getCenter(ctr);
controls.target.copy(ctr);
const VIEWS = { iso: [ctr.x - 260, ctr.y - 300, ctr.z + 260], top: [ctr.x, ctr.y - 1, ctr.z + 520], front: [ctr.x, ctr.y - 480, ctr.z + 40] };
camera.position.set(...VIEWS.iso);
document.querySelectorAll("[data-v]").forEach(b => b.onclick = () => { camera.position.set(...VIEWS[b.dataset.v]); controls.target.copy(ctr); });

const slider = document.getElementById("layer"); slider.max = L; slider.value = L;
const only = document.getElementById("only");
function show(n) {
  n = Math.max(1, Math.min(L, n)); slider.value = n;
  const end = META.ends[n - 1], start = only.checked && n > 1 ? META.ends[n - 2] : 0;
  g.setDrawRange(start * 2, (end - start) * 2);
  document.getElementById("lnum").textContent = `${n} / ${L}`;
  document.getElementById("lz").textContent = `высота ${META.layers[n - 1].toFixed(2)} мм`;
}
slider.oninput = () => show(+slider.value);
only.onchange = () => show(+slider.value);
document.getElementById("prev").onclick = () => show(+slider.value - 1);
document.getElementById("next").onclick = () => show(+slider.value + 1);
document.getElementById("first").onclick = () => show(1);
document.getElementById("all").onclick = () => { only.checked = false; show(L); };
let playing = null;
document.getElementById("play").onclick = e => {
  if (playing) { clearInterval(playing); playing = null; e.target.textContent = "▶ Анимация"; return; }
  if (+slider.value >= L) show(1);
  e.target.textContent = "■ Стоп";
  playing = setInterval(() => { if (+slider.value >= L) { clearInterval(playing); playing = null; e.target.textContent = "▶ Анимация"; return; } show(+slider.value + 1); }, 60);
};
addEventListener("keydown", e => { if (e.key === "ArrowUp") show(+slider.value + 1); if (e.key === "ArrowDown") show(+slider.value - 1); });

const present = new Set(typ);
const tdiv = document.getElementById("types");
META.types.forEach((name, i) => {
  if (!present.has(i)) return;
  const r = document.createElement("label"); r.className = "row";
  r.innerHTML = `<input type="checkbox" checked><span class="sw" style="background:#${COL[i].toString(16).padStart(6, "0")}"></span>${name}`;
  r.querySelector("input").onchange = ev => { visibleType[i] = ev.target.checked; paint(); };
  tdiv.appendChild(r);
});
show(L);
function resize() { const w = view.clientWidth, h = view.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
addEventListener("resize", resize); resize();
(function loop() { controls.update(); renderer.render(scene, camera); requestAnimationFrame(loop); })();
</script>
</body>
</html>
