import * as THREE from "three";
import { PointerLockControls } from "three/addons/controls/PointerLockControls.js";

const wrap = document.getElementById("canvas-wrap");
const enterBtn = document.getElementById("enter-btn");
const roomChip = document.getElementById("room-chip");
const hint = document.getElementById("hint");

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(wrap.clientWidth, wrap.clientHeight);
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
wrap.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1b140c);
scene.fog = new THREE.Fog(0x1b140c, 18, 48);

const camera = new THREE.PerspectiveCamera(
  70,
  wrap.clientWidth / wrap.clientHeight,
  0.1,
  120
);
camera.position.set(0, 1.6, 14);

const controls = new PointerLockControls(camera, renderer.domElement);
scene.add(controls.getObject());

const velocity = new THREE.Vector3();
const direction = new THREE.Vector3();
const keys = {};
let prev = performance.now();

const marble = new THREE.MeshStandardMaterial({
  color: 0xf3ecdc,
  roughness: 0.28,
  metalness: 0.08,
});
const teak = new THREE.MeshStandardMaterial({
  color: 0x5a3518,
  roughness: 0.55,
  metalness: 0.05,
});
const gold = new THREE.MeshStandardMaterial({
  color: 0xc9a227,
  roughness: 0.32,
  metalness: 0.72,
});
const bronze = new THREE.MeshStandardMaterial({
  color: 0x8a5a28,
  roughness: 0.4,
  metalness: 0.65,
});
const plaster = new THREE.MeshStandardMaterial({
  color: 0xf0e4c8,
  roughness: 0.7,
});
const stone = new THREE.MeshStandardMaterial({
  color: 0xd8c7a4,
  roughness: 0.62,
});
const silk = new THREE.MeshStandardMaterial({
  color: 0x7a1f32,
  roughness: 0.6,
});
const peacock = new THREE.MeshStandardMaterial({
  color: 0x0e5c5a,
  roughness: 0.55,
});

const loader = new THREE.TextureLoader();
const tex = (file) => {
  const t = loader.load(`images/${file}`);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};

const murals = {
  living: tex("living-room-indian-krishna.png"),
  foyer: tex("foyer-krishna-entrance.png"),
  dining: tex("dining-room-krishna-niches.png"),
  pooja: tex("pooja-room-krishna-mandir.png"),
  court: tex("courtyard-krishna-fountain.png"),
  lounge: tex("family-lounge-krishna-leelas.png"),
  exterior: tex("house-exterior-3d-krishna.png"),
};

function addLight() {
  scene.add(new THREE.HemisphereLight(0xffe6b0, 0x3a2a12, 0.7));
  const sun = new THREE.DirectionalLight(0xffd9a0, 1.15);
  sun.position.set(8, 18, 10);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  scene.add(sun);
}

function box(w, h, d, mat, x, y, z) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  scene.add(mesh);
  return mesh;
}

function wall(w, h, d, x, y, z, mat = plaster) {
  return box(w, h, d, mat, x, y, z);
}

function pedestal(x, z, r = 0.55, h = 0.28) {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.1, h, 24), marble);
  mesh.position.set(x, h / 2, z);
  mesh.castShadow = true;
  scene.add(mesh);
  return h;
}

function krishna({ x, z, height = 1.7, metal = false, pose = "flute" }) {
  const g = new THREE.Group();
  const mat = metal ? bronze : marble;
  const bodyH = height * 0.55;
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.16 * height, bodyH, 6, 12), mat);
  torso.position.y = height * 0.55;
  if (pose === "dance") torso.rotation.z = 0.18;
  if (pose === "flute") torso.rotation.z = 0.08;
  g.add(torso);

  const head = new THREE.Mesh(new THREE.SphereGeometry(0.13 * height, 16, 16), mat);
  head.position.y = height * 0.95;
  g.add(head);

  const crown = new THREE.Mesh(new THREE.ConeGeometry(0.1 * height, 0.18 * height, 8), gold);
  crown.position.y = height * 1.08;
  g.add(crown);

  const feather = new THREE.Mesh(new THREE.SphereGeometry(0.05 * height, 10, 10), peacock);
  feather.position.set(0.02 * height, height * 1.16, 0);
  g.add(feather);

  const armGeo = new THREE.CapsuleGeometry(0.045 * height, 0.32 * height, 4, 8);
  const left = new THREE.Mesh(armGeo, mat);
  const right = new THREE.Mesh(armGeo, mat);
  if (pose === "flute") {
    left.position.set(-0.22 * height, height * 0.72, 0.12 * height);
    left.rotation.set(0.9, 0, 0.5);
    right.position.set(0.2 * height, height * 0.72, 0.12 * height);
    right.rotation.set(0.9, 0, -0.4);
    const flute = new THREE.Mesh(
      new THREE.CylinderGeometry(0.018 * height, 0.018 * height, 0.55 * height, 10),
      gold
    );
    flute.rotation.z = Math.PI / 2;
    flute.position.set(0, height * 0.78, 0.22 * height);
    g.add(flute);
  } else if (pose === "dance") {
    left.position.set(-0.28 * height, height * 0.9, 0);
    left.rotation.z = 1.1;
    right.position.set(0.26 * height, height * 0.55, 0.05 * height);
    right.rotation.z = -0.6;
  } else if (pose === "govardhan") {
    left.position.set(-0.12 * height, height * 1.05, 0);
    left.rotation.z = 0.2;
    right.position.set(0.22 * height, height * 0.7, 0);
    const hill = new THREE.Mesh(new THREE.ConeGeometry(0.45 * height, 0.35 * height, 7), stone);
    hill.position.y = height * 1.28;
    g.add(hill);
  } else {
    left.position.set(-0.22 * height, height * 0.62, 0);
    right.position.set(0.22 * height, height * 0.62, 0);
  }
  g.add(left, right);

  const dhoti = new THREE.Mesh(
    new THREE.ConeGeometry(0.22 * height, height * 0.55, 10),
    pose === "dance" ? silk : gold
  );
  dhoti.position.y = height * 0.28;
  g.add(dhoti);

  g.position.set(x, 0.28, z);
  g.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });
  scene.add(g);
  return g;
}

function muralWall(texture, w, h, x, y, z, rotY = 0) {
  const mat = new THREE.MeshStandardMaterial({ map: texture, roughness: 0.45 });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  mesh.position.set(x, y, z);
  mesh.rotation.y = rotY;
  scene.add(mesh);
}

function furniture() {
  // living sofas
  box(2.4, 0.55, 0.9, teak, -8.2, 0.35, 3.2);
  box(2.4, 0.12, 0.9, silk, -8.2, 0.66, 3.2);
  box(1.2, 0.45, 1.2, teak, -6.4, 0.28, 1.6);
  box(1.2, 0.08, 1.2, peacock, -6.4, 0.54, 1.6);

  // dining table
  box(3.2, 0.08, 1.2, teak, 8.4, 0.78, 3.4);
  box(0.12, 0.74, 0.12, teak, 7.1, 0.37, 2.95);
  box(0.12, 0.74, 0.12, teak, 9.7, 0.37, 2.95);
  box(0.12, 0.74, 0.12, teak, 7.1, 0.37, 3.85);
  box(0.12, 0.74, 0.12, teak, 9.7, 0.37, 3.85);

  // pooja mandir
  box(2.6, 2.4, 0.5, teak, -8.5, 1.4, -7.35);
  box(2.2, 0.12, 0.42, gold, -8.5, 2.55, -7.2);

  // lounge seating
  box(2.6, 0.4, 1.1, teak, 8.2, 0.28, -3.4);
  box(2.6, 0.1, 1.1, peacock, 8.2, 0.52, -3.4);
}

function buildHouse() {
  // ground and garden
  box(60, 0.08, 60, new THREE.MeshStandardMaterial({ color: 0x2f4a28, roughness: 0.9 }), 0, -0.04, 0);
  box(24, 0.1, 20, marble, 0, 0.02, 0);
  box(10, 0.06, 8, stone, 0, 0.04, 12);

  // exterior shell
  wall(24, 4.2, 0.28, 0, 2.1, 8.15, stone);
  wall(24, 4.2, 0.28, 0, 2.1, -8.15, stone);
  wall(0.28, 4.2, 16.6, -12, 2.1, 0, stone);
  wall(0.28, 4.2, 16.6, 12, 2.1, 0, stone);
  box(24, 0.28, 16.6, teak, 0, 4.25, 0);

  // front door opening
  wall(8.6, 4.2, 0.3, -7.4, 2.1, 8.15, stone);
  wall(8.6, 4.2, 0.3, 7.4, 2.1, 8.15, stone);
  wall(6.8, 1.1, 0.3, 0, 3.65, 8.15, stone);
  box(0.18, 3.1, 1.4, teak, -1.55, 1.55, 8.2);
  box(0.18, 3.1, 1.4, teak, 1.55, 1.55, 8.2);
  const doorMedallion = new THREE.Mesh(new THREE.CircleGeometry(0.42, 24), gold);
  doorMedallion.position.set(0, 1.8, 8.36);
  scene.add(doorMedallion);

  // interior partitions with door gaps (y 0-4)
  // living | foyer at x=-4
  wall(0.22, 4.1, 5.2, -4, 2.05, 5.4);
  wall(0.22, 4.1, 5.2, -4, 2.05, 0.6);
  wall(0.22, 1.2, 1.8, -4, 3.5, 3);
  // foyer | dining at x=4
  wall(0.22, 4.1, 5.2, 4, 2.05, 5.4);
  wall(0.22, 4.1, 5.2, 4, 2.05, 0.6);
  wall(0.22, 1.2, 1.8, 4, 3.5, 3);
  // living | pooja at z=0, x negative
  wall(5.2, 4.1, 0.22, -9.3, 2.05, 0);
  wall(1.4, 1.2, 0.22, -5.1, 3.5, 0);
  // dining | lounge
  wall(5.2, 4.1, 0.22, 9.3, 2.05, 0);
  wall(1.4, 1.2, 0.22, 5.1, 3.5, 0);
  // foyer | courtyard (open colonnade)
  for (const x of [-2.4, 0, 2.4]) {
    box(0.28, 3.4, 0.28, marble, x, 1.7, 0);
  }
  box(6.2, 0.22, 0.4, teak, 0, 3.5, 0);

  // pooja | courtyard
  wall(0.22, 4.1, 5.4, -4, 2.05, -5.3);
  wall(0.22, 1.2, 2, -4, 3.5, -1.6);
  // lounge | courtyard
  wall(0.22, 4.1, 5.4, 4, 2.05, -5.3);
  wall(0.22, 1.2, 2, 4, 3.5, -1.6);

  // courtyard opening in roof
  box(9, 0.3, 5.2, teak, -7.5, 4.25, -4);
  box(9, 0.3, 5.2, teak, 7.5, 4.25, -4);
  box(6.2, 0.3, 4.2, teak, 0, 4.25, 4);

  // murals
  muralWall(murals.living, 3.6, 2.2, -11.7, 2.1, 4.2, Math.PI / 2);
  muralWall(murals.dining, 3.6, 2.2, 11.7, 2.1, 4.2, -Math.PI / 2);
  muralWall(murals.pooja, 3.2, 2.4, -8.5, 2.15, -7.95);
  muralWall(murals.lounge, 3.4, 2.1, 11.7, 2.1, -3.8, -Math.PI / 2);
  muralWall(murals.court, 3.8, 2.2, 0, 2.2, -7.95);
  muralWall(murals.exterior, 4.4, 2.4, 0, 2.3, 14.2, Math.PI);

  // warm lamps
  const lamp = (x, y, z, intensity = 8, color = 0xffc56a) => {
    const light = new THREE.PointLight(color, intensity, 10, 2);
    light.position.set(x, y, z);
    scene.add(light);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 12), gold);
    bulb.position.copy(light.position);
    scene.add(bulb);
  };
  lamp(-8, 3.1, 4, 10);
  lamp(8.4, 3.1, 3.6, 9);
  lamp(-8.4, 2.8, -4.5, 12, 0xffb24a);
  lamp(8.2, 3, -3.6, 8);
  lamp(0, 3.4, 4.2, 11);
  lamp(0, 2.6, -3.4, 9, 0xffd08a);

  furniture();

  // Krishna placements
  krishna({ x: 0, z: 12.4, height: 2.0, pose: "flute" });
  krishna({ x: -3.2, z: 11.6, height: 1.15, metal: true, pose: "dance" });
  krishna({ x: 0, z: 4.6, height: 2.15, pose: "flute" });
  krishna({ x: -8.6, z: 5.6, height: 1.9, pose: "flute" });
  krishna({ x: -6.2, z: 2.2, height: 1.05, metal: true, pose: "dance" });
  krishna({ x: 9.8, z: 5.8, height: 1.2, metal: true, pose: "flute" });
  krishna({ x: 6.8, z: 1.8, height: 1.05, pose: "dance" });
  krishna({ x: -8.5, z: -6.4, height: 1.55, pose: "flute" });
  krishna({ x: -6.4, z: -4.2, height: 1.1, metal: true, pose: "dance" });
  krishna({ x: 0, z: -3.5, height: 1.85, pose: "govardhan" });
  krishna({ x: 1.8, z: -1.6, height: 1.15, pose: "flute" });
  krishna({ x: 8.6, z: -5.5, height: 1.25, pose: "flute" });
  krishna({ x: 6.4, z: -2.2, height: 0.95, metal: true, pose: "dance" });

  pedestal(0, 12.4, 0.7, 0.22);
}

const rooms = [
  { name: "Garden & facade — Venugopala at the gate", minX: -12, maxX: 12, minZ: 8.3, maxZ: 16 },
  { name: "Foyer — Krishna under the kadamba tree", minX: -4, maxX: 4, minZ: 0.2, maxZ: 8 },
  { name: "Living room — tribhanga Venugopala & Natavar", minX: -12, maxX: -4, minZ: 0.2, maxZ: 8 },
  { name: "Dining — Makhan Chor niches", minX: 4, maxX: 12, minZ: 0.2, maxZ: 8 },
  { name: "Courtyard — Govardhan fountain", minX: -4, maxX: 4, minZ: -8, maxZ: 0.2 },
  { name: "Pooja mandir — many Krishna leelas", minX: -12, maxX: -4, minZ: -8, maxZ: 0.2 },
  { name: "Family lounge — Krishna leela gallery", minX: 4, maxX: 12, minZ: -8, maxZ: 0.2 },
];

function currentRoom() {
  const p = controls.getObject().position;
  const room = rooms.find((r) => p.x >= r.minX && p.x <= r.maxX && p.z >= r.minZ && p.z <= r.maxZ);
  return room ? room.name : "Garden path";
}

const blockers = [
  { minX: -12.3, maxX: 12.3, minZ: 8.0, maxZ: 8.4, openX: [-1.5, 1.5] },
  { minX: -12.3, maxX: 12.3, minZ: -8.4, maxZ: -8.0 },
  { minX: -12.3, maxX: -11.7, minZ: -8.3, maxZ: 8.3 },
  { minX: 11.7, maxX: 12.3, minZ: -8.3, maxZ: 8.3 },
  { minX: -4.2, maxX: -3.8, minZ: 3.9, maxZ: 8.1 },
  { minX: -4.2, maxX: -3.8, minZ: 0.0, maxZ: 2.1 },
  { minX: 3.8, maxX: 4.2, minZ: 3.9, maxZ: 8.1 },
  { minX: 3.8, maxX: 4.2, minZ: 0.0, maxZ: 2.1 },
  { minX: -12, maxX: -5.8, minZ: -0.2, maxZ: 0.2 },
  { minX: 5.8, maxX: 12, minZ: -0.2, maxZ: 0.2 },
  { minX: -4.2, maxX: -3.8, minZ: -8.1, maxZ: -2.6 },
  { minX: 3.8, maxX: 4.2, minZ: -8.1, maxZ: -2.6 },
];

function collide(next) {
  if (next.y < 1.6) next.y = 1.6;
  if (next.y > 1.7) next.y = 1.6;
  for (const b of blockers) {
    if (b.openX && next.x >= b.openX[0] && next.x <= b.openX[1]) continue;
    if (next.x > b.minX && next.x < b.maxX && next.z > b.minZ && next.z < b.maxZ) {
      return true;
    }
  }
  if (next.x < -11.4 || next.x > 11.4 || next.z < -7.6 || next.z > 15.5) return true;
  return false;
}

addLight();
buildHouse();

enterBtn.addEventListener("click", () => {
  controls.lock();
});
controls.addEventListener("lock", () => {
  enterBtn.classList.add("hidden");
  hint.textContent = "WASD move · mouse look · Esc exit";
});
controls.addEventListener("unlock", () => {
  enterBtn.classList.remove("hidden");
  hint.textContent = "Click Enter house to walk through";
});

document.addEventListener("keydown", (e) => {
  keys[e.code] = true;
});
document.addEventListener("keyup", (e) => {
  keys[e.code] = false;
});

function animate(now) {
  requestAnimationFrame(animate);
  const dt = Math.min(0.05, (now - prev) / 1000);
  prev = now;

  if (controls.isLocked) {
    velocity.x -= velocity.x * 8.0 * dt;
    velocity.z -= velocity.z * 8.0 * dt;
    direction.z = Number(keys.KeyW) - Number(keys.KeyS);
    direction.x = Number(keys.KeyD) - Number(keys.KeyA);
    direction.normalize();
    const speed = keys.ShiftLeft || keys.ShiftRight ? 18 : 9;
    if (keys.KeyW || keys.KeyS) velocity.z -= direction.z * speed * dt;
    if (keys.KeyA || keys.KeyD) velocity.x -= direction.x * speed * dt;

    const before = controls.getObject().position.clone();
    controls.moveRight(-velocity.x * dt);
    controls.moveForward(-velocity.z * dt);
    if (collide(controls.getObject().position)) {
      controls.getObject().position.copy(before);
    }
    roomChip.textContent = currentRoom();
  }
  renderer.render(scene, camera);
}

window.addEventListener("resize", () => {
  camera.aspect = wrap.clientWidth / wrap.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(wrap.clientWidth, wrap.clientHeight);
});

requestAnimationFrame(animate);
