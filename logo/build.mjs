// Puts the logo into index.html. Only needed after changing logo.js or the pictures:
//   npm install --no-save esbuild @paper-design/shaders@0.0.82 && node logo/build.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { buildSync } from 'esbuild';
const at = f => new URL(f, import.meta.url), data = (f, type) => `data:image/${type};base64,` + readFileSync(at(f)).toString('base64');
const js = buildSync({ entryPoints: [at('logo.js').pathname], bundle: true, minify: true, format: 'iife', legalComments: 'none', loader: { '.png': 'dataurl' }, write: false }).outputFiles[0].text.trim().replaceAll('</script', '<\\/script');
let page = readFileSync(at('../index.html'), 'utf8');
page = page.replace(/<link rel="icon"[^>]*>/, () => `<link rel="icon" href="${data('icon.png', 'png')}">`);
page = page.replace(/(\/\* logo picture \*\/)[^\n]*/, (_, a) => `${a} .logo:not(.live) { background-image: url(${data('still.png', 'png')}); }`);
page = page.replace(/<!-- logo:[\s\S]*?<!-- end logo -->/, () => `<!-- logo: built from logo/ by logo/build.mjs. Powered by Paper Shaders, https://shaders.paper.design, Apache-2.0 -->\n<script>${js}</script>\n<!-- end logo -->`);
writeFileSync(at('../index.html'), page);
