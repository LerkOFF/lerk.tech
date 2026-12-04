// Рендерит знак сайта из tools/brand/logo.svg в PNG 1024: icon.png (скруглённый, прозрачные углы)
// и icon-flat.png (на весь квадрат, для apple-touch-icon). Дальше размеры режет tools/build_images.py.
// Запуск: node tools/build_brand.mjs
import { chromium } from 'playwright-core';
import { fileURLToPath } from 'node:url';
import { readFileSync } from 'node:fs';

const dir = fileURLToPath(new URL('./brand/', import.meta.url));
const b = await chromium.launch({ channel: 'chrome' });
for (const [src, out] of [['logo.svg', 'icon.png'], ['logo-flat.svg', 'icon-flat.png']]) {
  const p = await b.newPage({ viewport: { width: 1024, height: 1024 } });
  const svg = readFileSync(dir + src, 'utf8');
  await p.setContent(`<style>html,body{margin:0;background:transparent}svg{display:block;width:1024px;height:1024px}</style>${svg}`);
  await p.screenshot({ path: dir + out, omitBackground: true });
  await p.close();
  console.log('готово:', out);
}
await b.close();
