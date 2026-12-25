// The night both scenes share: the ball that was dough and is now the moon, and the flour that is now stars.
import * as THREE from 'three';
import { ease, ramp, random } from './stage.js';

const width = window.studio?.width ?? innerWidth;
const height = window.studio?.height ?? innerHeight;
export const tall = height > width;

// Where the last picture of the Blender scene has the ball, as shares of the frame's height.
const radius = (tall ? 0.1406 : 0.2014) * height;
const goes = tall ? { x: 0, y: -0.17 * height } : { x: -0.2 * width, y: 0 };

export async function night(film) {
  film.innerHTML = '<img class="last"><canvas></canvas><div class="ball"><img></div>';
  const [last, ballPicture] = film.querySelectorAll('img');
  const ball = film.querySelector('.ball');
  const canvas = film.querySelector('canvas');
  for (const img of [last, ballPicture]) {
    img.src = `../../../../assets/images/dough-end-${tall ? 'tall' : 'wide'}.png`;
    Object.assign(img.style, { position: 'absolute', width: `${width}px`, height: `${height}px` });
    await img.decode();
  }
  Object.assign(canvas.style, { position: 'absolute', inset: 0 });
  Object.assign(ball.style, { position: 'absolute', left: `${width / 2 - radius}px`, top: `${height / 2 - radius}px`,
    width: `${radius * 2}px`, height: `${radius * 2}px`, borderRadius: '50%', overflow: 'hidden' });
  Object.assign(ballPicture.style, { left: `${radius - width / 2}px`, top: `${radius - height / 2}px` });

  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(width, height, false);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, width / height, 0.1, 100);
  const rand = random(11);
  const stars = Array.from({ length: 520 }, () => ({
    x: (rand() - 0.5) * 24, y: (rand() - 0.5) * 24, z: -rand() * 14, size: 0.006 + rand() ** 5 * 0.026, turn: rand() * 6.28, speed: 1 + rand() * 2,
  }));
  const mesh = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), new THREE.MeshBasicMaterial({ transparent: true }), stars.length);
  scene.add(mesh);
  const at = new THREE.Matrix4();
  const colour = new THREE.Color();

  // t is counted from the start of the night, in seconds; beat is the length of one beat.
  return (t, beat) => {
    const moved = ramp(t, 0, beat * 3, { ease: ease.inOut });
    const turned = ramp(t, 0, beat * 2.5, { ease: ease.inOut });
    const x = goes.x * moved;
    const y = goes.y * moved;
    last.style.opacity = 1 - ramp(t, 0, beat * 1.5, { ease: ease.inOut });
    last.style.transform = `translate(${x * 0.5}px, ${y * 0.5 - t * height * 0.02}px)`;
    ball.style.transform = `translate(${x}px, ${y}px)`;
    ball.style.filter = `saturate(${1 - 0.75 * turned}) brightness(${1 + 0.35 * turned})`;
    mesh.material.opacity = ramp(t, 0, beat * 2, { ease: ease.inOut });
    camera.position.set(-x / height * 5, y / height * 5 - t * 0.1, 8);
    stars.forEach((s, i) => {
      const glow = 0.65 + 0.35 * Math.sin(s.turn + t * s.speed);
      at.makeScale(s.size, s.size, s.size).setPosition(s.x, s.y, s.z);
      mesh.setMatrixAt(i, at);
      mesh.setColorAt(i, colour.setRGB(glow, glow * 0.95, glow * 0.86));
    });
    mesh.instanceMatrix.needsUpdate = mesh.instanceColor.needsUpdate = true;
    renderer.render(scene, camera);
    return { x: width / 2 + x, y: height / 2 + y, radius, ball };
  };
}
