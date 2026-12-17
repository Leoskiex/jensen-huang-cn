// 2026-12-17：產生「請我喝咖啡」QR（內容＝assets/config.js 的 DONATE_URL），輸出 assets/coffee-qr.svg。
// 用站內附的 qrcode-generator（assets/vendor/qrcode.js，MIT）。可重複執行。由 build_landing.py 末尾呼叫。
const fs = require('fs'), path = require('path'), vm = require('vm');
const H = __dirname;
const ctx = { module: { exports: {} } }; ctx.window = ctx; ctx.self = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(H, 'assets/vendor/qrcode.js'), 'utf8'), ctx);
const qrcode = ctx.qrcode || ctx.module.exports;
const cfg = fs.readFileSync(path.join(H, 'assets/config.js'), 'utf8');
const m = cfg.match(/"DONATE_URL"\s*:\s*"([^"]*)"/);
const url = m ? m[1].trim() : '';
if (!url) { console.log('coffee qr: DONATE_URL empty, skip'); process.exit(0); }
const q = qrcode(0, 'M'); q.addData(url); q.make();
const n = q.getModuleCount(), pad = 4, size = n + pad * 2;
let d = '';
for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (q.isDark(r, c)) d += `M${c + pad} ${r + pad}h1v1h-1z`;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}" shape-rendering="crispEdges" role="img" aria-label="請我喝咖啡 QR code"><rect width="${size}" height="${size}" fill="#fff"/><path d="${d}" fill="#000"/></svg>\n`;
const out = path.join(H, 'assets/coffee-qr.svg');
if (!fs.existsSync(out) || fs.readFileSync(out, 'utf8') !== svg) fs.writeFileSync(out, svg);
console.log('coffee qr ok', url, n);
