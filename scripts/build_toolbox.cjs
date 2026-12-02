const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const font = fs.readFileSync(path.join(root, 'fonts/geist-variable-latin.woff2')).toString('base64');
const rows = [['TypeScript','JavaScript','Next.js','React','Python'], ['Svelte','Docker','Codex','OMP'], ['9router','OpenBot','Hermes','shadcn/ui']];
for (const [theme, color, border, background] of [['dark','#b4b4b4','#303030','#181818'],['light','#585858','#dedede','#fafafa']]) {
  let chips = '';
  rows.forEach((row, index) => {
    const widths = row.map(label => Math.round(label.length * 8.4 + 32));
    let x = (880 - widths.reduce((a,b) => a+b,0) - (row.length - 1) * 8) / 2;
    row.forEach((label,i) => { const w = widths[i], y = 4 + index * 47; chips += `<rect x="${x}" y="${y}" width="${w}" height="34" rx="17" fill="${background}" stroke="${border}"/><text x="${x+w/2}" y="${y+22}" text-anchor="middle" fill="${color}" font-family="Geist,Arial,sans-serif" font-size="14" font-weight="500">${label}</text>`; x += w + 8; });
  });
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="880" height="140" viewBox="0 0 880 140" role="img" aria-label="Toolbox"><style>@font-face{font-family:Geist;src:url(data:font/woff2;base64,${font}) format('woff2');font-weight:100 900}</style>${chips}</svg>`;
  fs.writeFileSync(path.join(root, `toolbox-${theme}.svg`), svg);
}
console.log('Built toolbox images');
