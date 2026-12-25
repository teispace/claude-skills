# three.js scenes

Written for three 0.188 on 2026-12-25. The tests render the example below with that version.

## Contents

- [Set up](#set-up)
- [A scene](#a-scene)
- [Look](#look)
- [Many things at once](#many-things-at-once)
- [Shaders](#shaders)
- [Words in 3D](#words-in-3d)
- [Models](#models)
- [Limits](#limits)

## Set up

Keep the library in the project. The renderer serves the project folder, so modules load.

```bash
mkdir -p assets/lib work/get
(cd work/get && npm pack three@0.188.0 && tar xzf three-0.188.0.tgz)
cp work/get/package/build/three.module.js work/get/package/build/three.core.js assets/lib/
```

Add-ons (loaders, post-processing, environments) are in `package/examples/jsm/`. Copy those you use, keeping their folders.

## A scene

```html
<!doctype html>
<style>* { margin: 0 } html, body { height: 100%; overflow: hidden; background: #101216 } canvas { display: block }</style>
<script type="importmap">{"imports": {"three": "../../../../assets/lib/three.module.js"}}</script>
<script type="module">
  import * as THREE from 'three';
  import { stage, ease, random } from '../_lib/stage.js';

  const width = window.studio?.width ?? innerWidth;
  const height = window.studio?.height ?? innerHeight;
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(width, height);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  document.body.append(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(width > height ? 30 : 45, width / height, 0.1, 100);
  const key = new THREE.DirectionalLight('#ffe2c0', 4);
  key.position.set(4, 6, 2);
  key.castShadow = true;
  scene.add(key, new THREE.HemisphereLight('#90a8d0', '#302820', 0.6));

  const rand = random(7);
  const count = 400;
  const dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.06, 16, 12), new THREE.MeshStandardMaterial({ color: '#d98b4a', roughness: 0.4 }), count);
  dots.castShadow = dots.receiveShadow = true;
  scene.add(dots);
  // Each dot has a scattered place and a place in the ring.
  const places = Array.from({ length: count }, (_, i) => {
    const a = (i / count) * Math.PI * 2;
    const from = new THREE.Vector3((rand() - 0.5) * 8, (rand() - 0.5) * 5, (rand() - 0.5) * 6);
    const to = new THREE.Vector3(Math.cos(a) * 1.4 + (rand() - 0.5) * 0.25, Math.sin(a) * 1.4 + (rand() - 0.5) * 0.25, (rand() - 0.5) * 0.3);
    return { from, to, wait: rand() * 0.4 };
  });
  const matrix = new THREE.Matrix4();
  const point = new THREE.Vector3();

  stage(({ t, beats, ramp }) => {
    places.forEach(({ from, to, wait }, i) => {
      point.lerpVectors(from, to, ramp(wait, beats(4), { ease: ease.inOut }));
      dots.setMatrixAt(i, matrix.makeTranslation(point.x, point.y, point.z));
    });
    dots.instanceMatrix.needsUpdate = true;
    camera.position.set(Math.sin(t * 0.15) * 2, 0.6, 7);
    camera.lookAt(0, 0, 0);
    renderer.render(scene, camera);
  });
</script>
```

- The scene draws from `stage`, never from `setAnimationLoop`.
- `preserveDrawingBuffer: true`, or some frames may come out empty.
- Load models and textures before setting `window.ready` as done: `window.ready = loader.loadAsync(...)`.
- An `AnimationMixer` is set with `mixer.setTime(t)`, not `update(delta)`.

## Look

- Standard or Physical materials with an environment map. Without something to reflect, metal is black. `RoomEnvironment` from the add-ons with `PMREMGenerator` needs no file.
- One light with shadows. Fit its shadow camera tightly around the subject and use a 2048 map.
- `ACESFilmicToneMapping` or `AgXToneMapping` for photographs; `NoToneMapping` for exact brand colours.
- Depth: fog in the background's colour, blur far things, or build in layers.
- Bloom only on things that glow. It is the first sign of a tutorial.

## Many things at once

Use `InstancedMesh` for thousands of copies, and points with a shader for hundreds of thousands. Work out positions from a seed and the time. Do not add to them frame by frame, since frames are drawn in any order.

## Shaders

Pass the time as a uniform from `stage`. Test on the rendered frame, not only in the browser window: the renderer may use another graphics driver, and precision differs. Avoid noise that depends on `gl_FragCoord` when several sizes are needed.

## Words in 3D

For words to be read, lay an HTML element over the canvas and move it with `vector.project(camera)`. It is sharper and shapes every script correctly. Use text geometry only when the letters themselves are objects.

## Models

glTF (`.glb`) with `GLTFLoader`. Check size, count of polygons and licence. Compressed files also need the Draco or Meshopt decoder in the project.

## Limits

Soft shadows, light bouncing between things, and true glass are weak compared with Cycles. On a server without a graphics card, WebGL runs on the processor and is slow. When a shot depends on light, use Blender.
