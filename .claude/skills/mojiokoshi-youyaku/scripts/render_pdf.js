// HTML を A4 の PDF に変換する。
// 使い方: node render_pdf.js 入力.html 出力.pdf [Noto Sans JP の CSS があるフォルダ]
// フォルダを渡すと Noto Sans JP で描画する（文字が Type 3 の粗い形式にならない）。
const { chromium } = require('playwright');
(async () => {
  const [input, output, fontDir] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + input);
  if (fontDir) {
    for (const w of ['400', '700']) await p.addStyleTag({ url: 'file://' + fontDir + '/' + w + '.css' });
    await p.addStyleTag({ content: 'body{font-family:"Noto Sans JP",sans-serif !important}' });
    await p.evaluate(() => document.fonts.ready);
  }
  await p.pdf({ path: output, format: 'A4', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
