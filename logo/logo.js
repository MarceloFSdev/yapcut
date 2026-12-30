// The YAPCUT letters (Anton) filled with Paper Shaders' "Liquid Metal". Bundled into index.html.
import { ShaderMount, liquidMetalFragmentShader, getShaderColorFromString, ShaderFitOptions } from '@paper-design/shaders';
import MASK from './mask.png';

const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const video = document.querySelector('video');
const img = new Image();
img.onload = () => document.querySelectorAll('.logo').forEach(el => {
  const small = el.id === 'mark'; // calmer metal, so the letters stay readable in the header
  try {
    const mount = new ShaderMount(el, liquidMetalFragmentShader, {
      u_colorBack: getShaderColorFromString('#00000000'), u_colorTint: getShaderColorFromString('#ffffff'),
      u_image: img, u_isImage: true, u_shape: 0,
      u_repetition: small ? 1.2 : 2.2, u_softness: small ? .4 : .15, u_shiftRed: small ? .15 : .3, u_shiftBlue: small ? .15 : .3, u_distortion: .08, u_contour: small ? .2 : .45, u_angle: 70,
      u_fit: ShaderFitOptions.contain, u_scale: 1, u_rotation: 0, u_offsetX: 0, u_offsetY: 0, u_originX: .5, u_originY: .5, u_worldWidth: 0, u_worldHeight: 0,
    }, { alpha: true, premultipliedAlpha: true }, still ? 0 : .5, 2600, 2);
    el.classList.add('live');
    // Hold still while the video plays, so nothing competes with it.
    if (!still) { video.addEventListener('play', () => mount.setSpeed(0)); video.addEventListener('pause', () => mount.setSpeed(.5)); }
  } catch { /* no WebGL: the still picture stays */ }
});
img.src = MASK;
