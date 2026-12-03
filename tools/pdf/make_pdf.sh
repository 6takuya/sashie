#!/usr/bin/env bash
# 使い方: tools/pdf/make_pdf.sh 入力.html 出力.pdf
# HTMLでは font-family: DocJP を指定する（太字は font-weight:700）。
set -euo pipefail
IN=$(realpath "$1"); OUT=$(realpath -m "$2"); HERE=$(dirname "$(realpath "$0")")
W=$(mktemp -d); cd "$W"
# 1) Noto Sans CJK を取得（apt のパッケージから取り出す）
apt-get download fonts-noto-cjk >/dev/null 2>&1 || { apt-get update -qq >/dev/null 2>&1; apt-get download fonts-noto-cjk >/dev/null 2>&1; }
dpkg-deb -x fonts-noto-cjk_*.deb x
python3 -c "import fontTools" 2>/dev/null || pip install -q fonttools >/dev/null 2>&1
# 2) 使う文字だけに絞り、TrueType形式に変換（Type3化を防ぎ、くっきり表示させる）
python3 "$HERE/conv_font.py" "$IN" x/usr/share/fonts/opentype/noto "$W"
# 3) Chromium でPDF化
cp "$IN" "$W/doc.html"
node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://$W/doc.html');await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'$OUT',format:'A4',printBackground:true,preferCSSPageSize:true});await b.close();})()"
pdffonts "$OUT"; echo "作成: $OUT"
