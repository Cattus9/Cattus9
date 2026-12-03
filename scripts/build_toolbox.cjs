const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const labels = ['TypeScript','Next.js','React','Python','Svelte','Docker','Codex','OMP','9router','OpenBot','Hermes','shadcn/ui','GSAP','Motion','Obsidian'];
const dest = path.join(root, 'toolbox-night');
fs.mkdirSync(dest, { recursive: true });
for (const [theme, text, border, background] of [['dark','#e1d2da','#472035','#090909'], ['light','#52243a','#b88c9f','#f7eef2']]) {
  for (const label of labels) {
    const width = Math.round(label.length * 8.4 + 32);
    const safe = label.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/-$/,'');
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="34" viewBox="0 0 ${width} 34" role="img" aria-label="${label}"><rect x=".5" y=".5" width="${width-1}" height="33" rx="16.5" fill="${background}" stroke="${border}"/><text x="${width/2}" y="22" text-anchor="middle" fill="${text}" font-family="Arial,sans-serif" font-size="14" font-weight="500">${label}</text></svg>`;
    fs.writeFileSync(path.join(dest, `${safe}-${theme}.svg`), svg);
  }
}
console.log('Built responsive toolbox badges');
