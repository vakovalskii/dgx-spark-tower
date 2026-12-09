<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Коробка 4× DGX Spark</title>
<style>
  :root { --bg:#14161a; --panel:#1d2026; --line:#2c3038; --text:#e7e9ee; --mute:#9aa1ad; --acc:#e8a33d; --blue:#5ab0ff; }
  * { box-sizing:border-box; }
  html,body { margin:0; height:100%; background:var(--bg); color:var(--text); font:14px/1.45 -apple-system,"Segoe UI",Roboto,sans-serif; }
  #app { display:grid; grid-template-columns:320px 1fr; height:100%; }
  aside { background:var(--panel); border-right:1px solid var(--line); padding:18px 18px 24px; overflow:auto; }
  h1 { font-size:17px; margin:0 0 4px; }
  .sub { color:var(--mute); font-size:12px; margin-bottom:16px; }
  h2 { font-size:12px; text-transform:uppercase; letter-spacing:.06em; color:var(--mute); margin:20px 0 8px; font-weight:600; }
  label.row { display:flex; align-items:center; gap:10px; padding:5px 0; cursor:pointer; }
  .sw { width:12px; height:12px; border-radius:3px; flex:none; }
  input[type=range] { width:100%; accent-color:var(--acc); }
  .btns { display:flex; flex-wrap:wrap; gap:6px; }
  button { background:#262a31; color:var(--text); border:1px solid var(--line); border-radius:6px; padding:6px 10px; font:inherit; font-size:13px; cursor:pointer; }
  button:hover { border-color:var(--acc); }
  button.on { background:var(--acc); color:#111; border-color:var(--acc); }
  #info { background:#262a31; border:1px solid var(--line); border-radius:8px; padding:10px 12px; font-size:13px; min-height:64px; }
  #info b { color:var(--acc); }
  ol { padding-left:18px; margin:6px 0; } li { margin:4px 0; }
  table { width:100%; border-collapse:collapse; font-size:12.5px; }
  td { padding:4px 0; border-bottom:1px solid var(--line); vertical-align:top; } td:last-child { text-align:right; color:var(--mute); white-space:nowrap; padding-left:8px; }
  #view { position:relative; }
  canvas { display:block; }
  #hint { position:absolute; left:14px; bottom:12px; color:var(--mute); font-size:12px; pointer-events:none; }
  @media (max-width: 800px) { #app { grid-template-columns:1fr; grid-template-rows:55vh auto; } aside { order:2; border-right:0; border-top:1px solid var(--line); } }
</style>
</head>
<body>
<div id="app">
  <aside>
    <h1>Коробка 4× DGX Spark</h1>
    <div class="sub">Колонна из 4 блоков, 2 кулера 140 мм спереди. Kobra 2, PLA.</div>

    <h2>Разборка</h2>
    <input id="explode" type="range" min="0" max="1" step="0.01" value="0.35">
    <div class="btns" style="margin-top:8px">
      <button data-ex="0">Собрать</button><button data-ex="0.35">Чуть развести</button><button data-ex="1">Разобрать</button>
    </div>

    <h2>Детали</h2>
    <div id="layers"></div>

    <h2>Вид</h2>
    <div class="btns">
      <button data-v="iso">3/4</button><button data-v="front">Спереди</button><button data-v="side">Сбоку</button><button data-v="back">Сзади</button><button data-v="top">Сверху</button>
    </div>

    <h2>Что это</h2>
    <div id="info">Нажми на деталь, чтобы увидеть, что это и как крепится.</div>

    <h2>Порядок сборки</h2>
    <ol>
      <li>Задвинь Spark в блок спереди до задних упоров, порты смотрят назад.</li>
      <li>Поставь следующий блок сверху на штыри.</li>
      <li>Стяни стык 4 стяжками через ушки (по 2 с каждой стороны).</li>
      <li>Сверху крышка на штыри.</li>
      <li>Прикрути кулер к рамке 4 винтами из комплекта кулера, наклейкой к рамке, чтобы дул внутрь.</li>
      <li>Рамку прикрути к торцам двух блоков 8 винтами M3×40 (вкручиваются в пластик без гаек).</li>
      <li>Кулеры в разветвитель → блок 12 В → розетка.</li>
    </ol>

    <h2>Что печатать</h2>
    <table>
      <tr><td>Блок под Spark</td><td>4 шт · ~5 ч</td></tr>
      <tr><td>Рамка кулера</td><td>2 шт · ~2 ч</td></tr>
      <tr><td>Крышка</td><td>1 шт · ~2 ч</td></tr>
    </table>
    <h2>Что купить</h2>
    <table>
      <tr><td>Кулер 140 мм (Arctic P14 PWM PST)</td><td>2 шт</td></tr>
      <tr><td>Блок питания 12 В с регулятором</td><td>1 шт</td></tr>
      <tr><td>Винт M3×40 DIN 965</td><td>16 шт</td></tr>
      <tr><td>Стяжки до 4,8 мм</td><td>12 шт</td></tr>
      <tr><td>PLA (PETG — если без кулеров или жарко)</td><td>~0,8 кг</td></tr>
    </table>
  </aside>
  <div id="view"><div id="hint">Крутить — левая кнопка, двигать — правая, масштаб — колесо</div></div>
</div>

<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
} }
</script>
<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { STLLoader } from "three/addons/loaders/STLLoader.js";

const P = __PARAMS__;
const STL = { module: "__MODULE__", frame: "__FRAME__", cap: "__CAP__" };

const view = document.getElementById("view");
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
view.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x14161a);
const camera = new THREE.PerspectiveCamera(35, 1, 1, 5000);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
const center = new THREE.Vector3(P.W / 2, P.D / 2 - 40, 130);
controls.target.copy(center);

scene.add(new THREE.HemisphereLight(0xffffff, 0x30343c, 1.6));
const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-300, -500, 600); scene.add(sun);
const back = new THREE.DirectionalLight(0xffffff, 0.5); back.position.set(400, 400, 200); scene.add(back);
const grid = new THREE.GridHelper(600, 30, 0x2c3038, 0x22252b); grid.rotation.x = Math.PI / 2; grid.position.set(P.W / 2, P.D / 2, -0.5); scene.add(grid);

const loader = new STLLoader();
function geo(b64) { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const g = loader.parse(bin.buffer); g.computeVertexNormals(); return g; }
const G = { module: geo(STL.module), frame: geo(STL.frame), cap: geo(STL.cap) };

const LAYERS = {
  module: { name: "Блоки под Spark", color: 0xe8a33d, on: true },
  spark:  { name: "DGX Spark", color: 0x8a9099, on: true },
  frame:  { name: "Рамки кулеров", color: 0xd9773a, on: true },
  fan:    { name: "Кулеры 140 мм", color: 0x3a3f48, on: true },
  cap:    { name: "Крышка", color: 0xf0c060, on: true },
  tie:    { name: "Стяжки", color: 0xffffff, on: true },
  air:    { name: "Поток воздуха", color: 0x5ab0ff, on: true },
};
const groups = {}; for (const k in LAYERS) { groups[k] = new THREE.Group(); scene.add(groups[k]); }
const items = []; // {obj, base:Vector3, dir:Vector3, info}

function mat(c, opts = {}) { return new THREE.MeshStandardMaterial({ color: c, roughness: .55, metalness: .05, ...opts }); }
function add(layer, obj, base, dir, info) { obj.position.copy(base); obj.userData.info = info; groups[layer].add(obj); items.push({ obj, base: base.clone(), dir, info }); return obj; }

const INFO = {
  module: i => `<b>Блок ${i + 1} под Spark</b><br>169×155×74 мм (с ушками 183). Spark лежит на двух рельсах, сзади упоры. Сверху штыри, снизу гнёзда, по бокам ушки под стяжки, в торцах стенок отверстия под винты рамки.`,
  spark: i => `<b>DGX Spark ${i + 1}</b><br>150×150×50,5 мм. Воздух забирает спереди, выдувает назад. Порты и питание сзади.`,
  frame: i => `<b>Рамка кулера ${i + 1}</b><br>Закрывает блоки ${2 * i + 1} и ${2 * i + 2}. Кулер крепится снаружи на переднюю пластину 4 саморезами из своего комплекта (шаг 124,5 мм). Рамка к торцам блоков: 8 винтов M3×40 с потайной головкой спереди. Отступ 25 мм, чтобы поток расходился на оба Spark.`,
  fan: i => `<b>Кулер ${i + 1}, 140×140×25</b><br>Ставится снаружи на рамку и дует внутрь, на решётки двух Spark. Наклейкой к рамке, стрелка потока внутрь.`,
  cap: () => `<b>Крышка</b><br>169×155×6 мм, садится на штыри верхнего блока, с прорезями.`,
  tie: i => `<b>Стяжка</b><br>Проходит вертикально через ушко верхнего края нижнего блока и ушко нижнего края верхнего, затягивается вокруг обоих. 4 на стык.`,
};

const FD = P.FD, W = P.W, D = P.D, H = P.H;
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(G.module, mat(LAYERS.module.color)); m.userData.kind = ["module", i];
  add("module", m, new THREE.Vector3(0, 0, i * H), new THREE.Vector3(0, 0, i * 80), INFO.module(i));
  const s = new THREE.Mesh(new THREE.BoxGeometry(P.SPW, P.SPD, P.SPH), mat(LAYERS.spark.color, { metalness: .5, roughness: .35 }));
  add("spark", s, new THREE.Vector3(P.T + P.CLR + P.SPW / 2, 1 + P.SPD / 2, i * H + P.FLOOR + P.RAIL + P.SPH / 2), new THREE.Vector3(0, -230, i * 80 + 10), INFO.spark(i));
  // решётка Spark спереди
  const grill = new THREE.Mesh(new THREE.PlaneGeometry(P.SPW - 8, P.SPH - 8), mat(0x50555d, { roughness: .9 }));
  grill.rotation.x = Math.PI / 2; grill.position.set(0, -P.SPD / 2 - 0.2, 0); s.add(grill);
}
for (let i = 0; i < 2; i++) {
  const f = new THREE.Mesh(G.frame, mat(LAYERS.frame.color));
  add("frame", f, new THREE.Vector3(0, -FD, i * 2 * H), new THREE.Vector3(0, -110, i * 160), INFO.frame(i));
  // кулер
  const fan = new THREE.Group();
  const shape = new THREE.Shape(); const s = P.FAN / 2, r = 6;
  shape.moveTo(-s + r, -s); shape.lineTo(s - r, -s); shape.quadraticCurveTo(s, -s, s, -s + r); shape.lineTo(s, s - r); shape.quadraticCurveTo(s, s, s - r, s);
  shape.lineTo(-s + r, s); shape.quadraticCurveTo(-s, s, -s, s - r); shape.lineTo(-s, -s + r); shape.quadraticCurveTo(-s, -s, -s + r, -s);
  const hole = new THREE.Path(); hole.absarc(0, 0, P.FANHOLE / 2, 0, Math.PI * 2, true); shape.holes.push(hole);
  for (const dx of [-1, 1]) for (const dz of [-1, 1]) { const h = new THREE.Path(); h.absarc(dx * P.PITCH / 2, dz * P.PITCH / 2, 2.2, 0, Math.PI * 2, true); shape.holes.push(h); }
  const body = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: 25, bevelEnabled: false, curveSegments: 40 }), mat(LAYERS.fan.color));
  body.rotation.x = -Math.PI / 2; fan.add(body);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(19, 19, 18, 32), mat(0x22252b)); hub.position.y = 12.5; fan.add(hub);
  for (let b = 0; b < 7; b++) {
    const bl = new THREE.Mesh(new THREE.BoxGeometry(36, 2, 16), mat(0x2a2e35)); const a = b / 7 * Math.PI * 2;
    bl.position.set(Math.cos(a) * 37, 12.5, Math.sin(a) * 37); bl.rotation.set(0.5, -a, 0); fan.add(bl);
  }
  for (const dx of [-1, 1]) for (const dz of [-1, 1]) { const sc = new THREE.Mesh(new THREE.CylinderGeometry(3.5, 3.5, 3, 16), mat(0xc0c4cc, { metalness: .8 })); sc.position.set(dx * P.PITCH / 2, -1.5, dz * P.PITCH / 2); fan.add(sc); }
  fan.userData.info = INFO.fan(i);
  add("fan", fan, new THREE.Vector3(W / 2, -FD - 0.1, i * 2 * H + H), new THREE.Vector3(0, -190, i * 160), INFO.fan(i));
  fan.children.forEach(c => c.userData.info = INFO.fan(i));
}
{
  const c = new THREE.Mesh(G.cap, mat(LAYERS.cap.color));
  add("cap", c, new THREE.Vector3(0, 0, 4 * H + P.PINH - P.HOLEH + 1), new THREE.Vector3(0, 0, 4 * 80 + 40), INFO.cap());
}
// стяжки на стыках 1-2, 2-3, 3-4
for (let j = 1; j < 4; j++) for (const side of [0, 1]) for (const ly of P.LUGY) {
  const x = side === 0 ? -P.LUGOUT / 2 : W + P.LUGOUT / 2;
  const t = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 6, 24), mat(0xf4f4f4, { roughness: .4 }));
  t.scale.set(P.LUGOUT * 0.75, 1, P.LUGH * 1.05); t.rotation.x = Math.PI / 2; t.scale.set(P.LUGOUT * 0.8, P.LUGH * 1.05, 1);
  t.rotation.set(Math.PI / 2, 0, 0);
  const g = new THREE.Group(); g.add(t); t.rotation.set(0, 0, 0);
  t.geometry = new THREE.TorusGeometry(1, 0.08, 6, 28); t.scale.set(P.LUGOUT * 0.8, 1, P.LUGH * 1.05); t.rotation.x = 0;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.09, 6, 28), mat(0xf4f4f4)); ring.rotation.x = Math.PI / 2; ring.scale.set(P.LUGOUT * 0.8, P.LUGH * 1.0, 1);
  g.clear(); g.add(ring); ring.userData.info = INFO.tie();
  add("tie", g, new THREE.Vector3(x, ly, j * H), new THREE.Vector3(0, 0, j * 80 - 40), INFO.tie());
}
// стрелки потока
for (let i = 0; i < 4; i++) {
  const a = new THREE.ArrowHelper(new THREE.Vector3(0, 1, 0), new THREE.Vector3(W / 2, -FD - 90, i * H + 30), D + FD + 140, 0x5ab0ff, 22, 12);
  groups.air.add(a); items.push({ obj: a, base: a.position.clone(), dir: new THREE.Vector3(0, -230, i * 80 + 10) });
}

// панель слоёв
const lay = document.getElementById("layers");
for (const k in LAYERS) {
  const L = LAYERS[k]; const row = document.createElement("label"); row.className = "row";
  row.innerHTML = `<input type="checkbox" ${L.on ? "checked" : ""}><span class="sw" style="background:#${L.color.toString(16).padStart(6, "0")}"></span>${L.name}`;
  row.querySelector("input").onchange = e => { groups[k].visible = e.target.checked; };
  lay.appendChild(row);
}

// разборка
const ex = document.getElementById("explode");
let exT = +ex.value, exV = exT;
ex.oninput = () => exT = +ex.value;
document.querySelectorAll("[data-ex]").forEach(b => b.onclick = () => { exT = +b.dataset.ex; ex.value = exT; });
function applyExplode(v) { for (const it of items) it.obj.position.copy(it.base).addScaledVector(it.dir, v); }

// виды
const VIEWS = { iso: [-420, -560, 420], front: [W / 2, -900, 140], side: [-850, D / 2 - 40, 160], back: [W / 2 + 200, 900, 300], top: [W / 2, D / 2 - 39, 1100] };
let camT = null;
function setView(k) { const [x, y, z] = VIEWS[k]; camT = new THREE.Vector3(x, y, z); }
document.querySelectorAll("[data-v]").forEach(b => b.onclick = () => setView(b.dataset.v));
camera.position.set(...VIEWS.iso);
// адрес вида #iso&ex=0 — для скриншотов и ссылок: вид и степень разборки
{ const h = new URLSearchParams(location.hash.slice(1).replace(/^([a-z]+)(?=&|$)/, "v=$1"));
  if (VIEWS[h.get("v")]) camera.position.set(...VIEWS[h.get("v")]);
  if (h.has("ex")) { exT = exV = +h.get("ex"); ex.value = exT; } }

// выбор детали
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(); let picked = null, down = null;
renderer.domElement.addEventListener("pointerdown", e => down = [e.clientX, e.clientY]);
renderer.domElement.addEventListener("pointerup", e => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 4) return;
  const r = renderer.domElement.getBoundingClientRect();
  mouse.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const vis = []; for (const k in groups) if (groups[k].visible && k !== "air") groups[k].traverse(o => o.isMesh && vis.push(o));
  const hit = ray.intersectObjects(vis, false)[0];
  if (picked) picked.traverse(o => o.isMesh && o.material.emissive.setHex(0));
  picked = null;
  if (hit) {
    let o = hit.object; while (o.parent && !o.userData.info) o = o.parent;
    let root = o; while (root.parent && !Object.values(groups).includes(root.parent)) root = root.parent;
    picked = root; root.traverse(m => m.isMesh && m.material.emissive.setHex(0x553300));
    document.getElementById("info").innerHTML = o.userData.info || root.userData.info || "";
  }
});

function resize() { const w = view.clientWidth, h = view.clientHeight; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
addEventListener("resize", resize); resize();
(function loop() {
  exV += (exT - exV) * 0.12; applyExplode(exV);
  if (camT) { camera.position.lerp(camT, 0.12); if (camera.position.distanceTo(camT) < 2) camT = null; }
  controls.update(); renderer.render(scene, camera); requestAnimationFrame(loop);
})();
</script>
</body>
</html>
