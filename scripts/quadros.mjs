// Tira vários quadros do episódio com um só empacotamento (o `remotion still` refaz tudo a cada quadro).
// Uso interno de conferir.py: node quadros.mjs <projeto>  (lista [{quadro, arquivo}] na entrada padrão)
import {createRequire} from 'node:module';
import {readFileSync, rmSync} from 'node:fs';
const proj = process.argv[2];
process.chdir(proj);
const req = createRequire(proj + '/package.json');
const {bundle} = req('@remotion/bundler');
const {openBrowser, renderStill, selectComposition} = req('@remotion/renderer');
const pedidos = JSON.parse(readFileSync(0, 'utf8'));
const serveUrl = await bundle({entryPoint: proj + '/src/index.ts'});
const puppeteerInstance = await openBrowser('chrome');
try {
  const composition = await selectComposition({serveUrl, id: 'Episodio', puppeteerInstance});
  const fila = [...pedidos];
  const trabalhador = async () => {
    for (let p = fila.shift(); p; p = fila.shift()) {
      await renderStill({serveUrl, composition, puppeteerInstance, frame: p.quadro, output: p.arquivo, imageFormat: 'jpeg', scale: 1 / 3, overwrite: true});
    }
  };
  await Promise.all([1, 2, 3, 4].map(trabalhador));
} finally {
  await puppeteerInstance.close({silent: true});
  rmSync(serveUrl, {recursive: true, force: true});
}
