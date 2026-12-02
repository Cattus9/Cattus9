// Rebuild the banner with the bundled Geist font and compressed artwork.
// Usage: node scripts/build_hero.cjs
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const artwork = fs.readFileSync(path.join(root, 'hero-character.png')).toString('base64');
const font = fs.readFileSync(path.join(root, 'fonts/geist-variable-latin.woff2')).toString('base64');
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="2172" height="724" viewBox="0 0 2172 724" role="img" aria-labelledby="title desc">
<title id="title">Cattus9 — Building things for the web.</title>
<desc id="desc">Projects, tools, and experiments.</desc>
<defs><style>@font-face{font-family:Geist;src:url(data:font/woff2;base64,${font}) format('woff2');font-style:normal;font-weight:100 900}</style>
<linearGradient id="fade"><stop offset="0" stop-color="black"/><stop offset=".28" stop-color="white"/><stop offset=".92" stop-color="white"/><stop offset="1" stop-color="#777"/></linearGradient><mask id="character-fade" maskUnits="userSpaceOnUse" x="970" y="0" width="1202" height="724"><rect x="970" y="0" width="1202" height="724" fill="url(#fade)"/></mask><pattern id="dots" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#000" fill-opacity=".4"/></pattern></defs>
<rect width="2172" height="724" fill="#050507"/><g mask="url(#character-fade)"><image x="970" y="-112" width="1210" height="1123" href="data:image/png;base64,${artwork}"/><rect x="970" y="0" width="1202" height="724" fill="url(#dots)"/></g>

<text x="120" y="175" fill="#f2f2f2" font-family="Geist,Arial,sans-serif" font-size="34" font-weight="500" letter-spacing="4">CATTUS9</text>
<text x="120" y="326" fill="#f2f2f2" font-family="Geist,Arial,sans-serif" font-size="105" font-weight="500" letter-spacing="-3.57">Building things</text>
<text x="120" y="442" fill="#f2f2f2" font-family="Geist,Arial,sans-serif" font-size="105" font-weight="500" letter-spacing="-3.57">for the web.</text>
<text x="120" y="530" fill="#b4b4b4" font-family="Geist,Arial,sans-serif" font-size="42" font-weight="400">Projects, tools, and experiments.</text>
<g font-family="Geist,Arial,sans-serif" font-size="28" font-weight="400" fill="#b4b4b4">
<rect x="120" y="575" width="608" height="54" rx="27" fill="#121214" stroke="#353039" stroke-width="2"/>
<circle cx="148" cy="602" r="5" fill="#c87f9c"/>
<text x="168" y="612">UI/UX</text><text x="266" y="612" fill="#706b72">·</text>
<text x="290" y="612">Fullstack</text><text x="426" y="612" fill="#706b72">·</text>
<text x="450" y="612">Machine Learning</text>
</g>
</svg>`;
fs.writeFileSync(path.join(root, 'hero-haunt-dark.svg'), svg);
console.log('Built hero-haunt-dark.svg');
