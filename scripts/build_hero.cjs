// Rebuild the banner with the bundled Geist font and compressed artwork.
// Usage: node scripts/build_hero.cjs
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const artwork = fs.readFileSync(path.join(root, 'hero.webp')).toString('base64');
const font = fs.readFileSync(path.join(root, 'fonts/geist-variable-latin.woff2')).toString('base64');
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="2172" height="724" viewBox="0 0 2172 724" role="img" aria-labelledby="title desc">
<title id="title">Cattus9 — Building things for the web.</title>
<desc id="desc">Projects, tools, and experiments.</desc>
<defs><style>@font-face{font-family:Geist;src:url(data:font/woff2;base64,${font}) format('woff2');font-style:normal;font-weight:100 900}</style>
<linearGradient id="blend"><stop offset="0" stop-color="#070709"/><stop offset=".85" stop-color="#070709"/><stop offset="1" stop-color="#070709" stop-opacity="0"/></linearGradient></defs>
<image width="2172" height="724" href="data:image/webp;base64,${artwork}"/>
<rect x="80" y="128" width="950" height="437" fill="url(#blend)"/>
<text x="120" y="195" fill="#f2f2f2" font-family="Geist,Arial,sans-serif" font-size="39" font-weight="500" letter-spacing="4">CATTUS9</text>
<text x="120" y="326" fill="#f2f2f2" font-family="Geist,Arial,sans-serif" font-size="105" font-weight="500" letter-spacing="-3.57">Building things</text>
<text x="120" y="442" fill="#f2f2f2" font-family="Geist,Arial,sans-serif" font-size="105" font-weight="500" letter-spacing="-3.57">for the web.</text>
<text x="120" y="530" fill="#b4b4b4" font-family="Geist,Arial,sans-serif" font-size="42" font-weight="400">Projects, tools, and experiments.</text>
</svg>`;
fs.writeFileSync(path.join(root, 'hero-geist.svg'), svg);
console.log('Built hero-geist.svg');
