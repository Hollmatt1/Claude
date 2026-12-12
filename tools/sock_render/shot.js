const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 1 });
  p.on('console', m => console.log('console:', m.text())); p.on('pageerror', e => console.log('err:', e.message));
  for (const [l, v] of [['a','hero'],['a','top'],['b','hero'],['b','top']]) {
    await p.goto(`http://localhost:8765/index.html?layout=${l}&view=${v}`);
    await p.waitForFunction('window.DONE === true', null, { timeout: 120000 });
    await p.locator('canvas').screenshot({ path: `${process.argv[2]}/modular_${l}_${v}.png` });
  }
  await b.close();
})();
