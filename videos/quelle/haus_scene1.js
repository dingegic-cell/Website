const W = 1080, H = 1920;
const mainCtx = document.getElementById('c').getContext('2d');
const s1 = document.createElement('canvas'); s1.width = W; s1.height = H; const s1ctx = s1.getContext('2d');
let ctx = mainCtx;

function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const easeOut = x => 1 - Math.pow(1 - clamp(x), 3);
const easeOutBack = x => { x = clamp(x); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const lerp = (a, b, t) => a + (b - a) * t;
const fadeIn = (t, s, d) => ease((t - s) / d);
const fadeInOut = (t, s, d, e, d2) => fadeIn(t, s, d) * (1 - fadeIn(t, e, d2));

// ---------- timeline ----------
const FIRST_LAND = 2.6, EVERY = 0.72, FLY = 0.95;
const GROUND = 1360, BW = 150, BH = 80, X0 = 540 - 2 * BW;
const bricks = [];
for (let i = 0; i < 12; i++) {
  const row = Math.floor(i / 4), col = i % 4;
  bricks.push({ x: X0 + col * BW, y: GROUND - (row + 1) * BH, land: FIRST_LAND + i * EVERY });
}
const LAST_LAND = bricks[11].land;
const GROUPS = [
  { from: 0, label: '2 Rakʿāt vor Fajr' },
  { from: 2, label: '4 Rakʿāt vor Dhuhr' },
  { from: 6, label: '2 Rakʿāt nach Dhuhr' },
  { from: 8, label: '2 Rakʿāt nach Maghrib' },
  { from: 10, label: '2 Rakʿāt nach ʿIshāʾ' },
];
const DOME_T = LAST_LAND + 0.4, PALM_T = LAST_LAND + 0.9, TAG_T = LAST_LAND + 1.5;
const SCENE1_END = LAST_LAND + 3.6;
const DURATION = SCENE1_END + 12.6;

// ---------- static ----------
const R = rng(31);
const particles = Array.from({ length: 70 }, () => ({ x: R() * W, y: R() * H, r: .8 + R() * 2.4, sp: 8 + R() * 22, ph: R() * 6.28, a: .15 + R() * .5 }));
const flowers = Array.from({ length: 34 }, () => ({ x: 70 + R() * 940, y: GROUND + 20 + R() * 120, r: 3 + R() * 5, d: R() * 1.2, c: R() < .5 ? '232,199,122' : '200,255,225' }));

function progress(t) { return clamp(((t - FIRST_LAND) / (LAST_LAND - FIRST_LAND)) * .6 + easeOut((t - DOME_T) / 1.5) * .4); }
function drawBackground(t, p) {
  const g = ctx.createRadialGradient(W / 2, 1000, 60, W / 2, 1000, 1250);
  g.addColorStop(0, `rgb(${lerp(14, 24, p)},${lerp(46, 82, p)},${lerp(34, 58, p)})`);
  g.addColorStop(.55, '#06190f'); g.addColorStop(1, '#020806');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  for (const q of particles) {
    const y = (q.y - t * q.sp + H * 10) % H, tw = .5 + .5 * Math.sin(t * 1.3 + q.ph);
    ctx.fillStyle = `rgba(232,199,122,${q.a * tw * (.35 + p * .65)})`;
    ctx.beginPath(); ctx.arc(q.x + Math.sin(t * .4 + q.ph) * 12, y, q.r, 0, 6.283); ctx.fill();
  }
}
function gold(x0, y0, x1, y1) {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, '#7a5a22'); g.addColorStop(.3, '#f3d98f'); g.addColorStop(.5, '#c99a45');
  g.addColorStop(.75, '#5e4216'); g.addColorStop(1, '#b8893a');
  return g;
}
function text(str, x, y, font, color, alpha, glow) {
  if (alpha <= 0) return;
  ctx.save(); ctx.globalAlpha = alpha; ctx.font = font; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  if (glow) { ctx.shadowColor = glow; ctx.shadowBlur = 30; }
  ctx.fillStyle = color; ctx.fillText(str, x, y); ctx.restore();
}
function star8(c, x, y, r, rot) {
  c.beginPath();
  for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283 + rot; const rr = i % 2 ? r * .45 : r; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
  c.closePath();
}

// ---------- garden ----------
function drawGround(t, p, a) {
  ctx.save(); ctx.globalAlpha = a;
  // soft hill
  const g = ctx.createLinearGradient(0, GROUND - 40, 0, H);
  g.addColorStop(0, `rgba(${lerp(30, 60, p)},${lerp(90, 150, p)},${lerp(60, 95, p)},1)`); g.addColorStop(.25, '#0c3a26'); g.addColorStop(1, '#03120b');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(0, GROUND + 50); ctx.quadraticCurveTo(540, GROUND - 40, W, GROUND + 50); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();
  // rim light
  ctx.strokeStyle = `rgba(170,240,200,${.15 + p * .35})`; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(0, GROUND + 50); ctx.quadraticCurveTo(540, GROUND - 40, W, GROUND + 50); ctx.stroke();
  ctx.restore();
}
function drawFlowers(t) {
  for (const f of flowers) {
    const k = easeOutBack((t - PALM_T - f.d) / .6); if (k <= 0) continue;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const tw = .7 + .3 * Math.sin(t * 2 + f.x);
    const g = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r * 4 * k);
    g.addColorStop(0, `rgba(${f.c},${.9 * tw})`); g.addColorStop(1, `rgba(${f.c},0)`);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(f.x, f.y, f.r * 4 * k, 0, 6.283); ctx.fill();
    ctx.restore();
  }
}
function palm(x, baseY, h, k, flip, t) {
  if (k <= 0) return;
  ctx.save(); ctx.translate(x, baseY); ctx.scale(flip * k, k);
  const sway = Math.sin(t * .9 + x) * .03;
  ctx.rotate(sway);
  // trunk
  ctx.strokeStyle = '#6b4a22'; ctx.lineWidth = 22; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(30, -h * .5, 10, -h); ctx.stroke();
  ctx.strokeStyle = 'rgba(232,199,122,.35)'; ctx.lineWidth = 3;
  for (let i = 1; i < 9; i++) { const yy = -h * i / 9; const xx = 30 * 2 * (i / 9) * (1 - i / 9) * 2 + 10 * (i / 9) ** 2; ctx.beginPath(); ctx.moveTo(xx - 10, yy); ctx.lineTo(xx + 10, yy + 4); ctx.stroke(); }
  // fronds
  ctx.translate(10, -h);
  for (let i = 0; i < 7; i++) {
    const a = -Math.PI / 2 + (i - 3) * .48 + Math.sin(t * 1.1 + i) * .03;
    const L = 150 + (i % 2) * 30;
    const g = ctx.createLinearGradient(0, 0, Math.cos(a) * L, Math.sin(a) * L);
    g.addColorStop(0, '#2fa36e'); g.addColorStop(1, '#a8ecc6');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(0, 0);
    const ex = Math.cos(a) * L, ey = Math.sin(a) * L + L * .35;
    const nx = -Math.sin(a) * 22, ny = Math.cos(a) * 22;
    ctx.quadraticCurveTo(ex * .5 + nx, ey * .5 + ny - 30, ex, ey);
    ctx.quadraticCurveTo(ex * .5 - nx * .3, ey * .5 - ny * .3 - 20, 0, 0);
    ctx.fill();
  }
  ctx.fillStyle = '#E8C77A'; for (const [dx, dy] of [[-8, 10], [8, 12], [0, 18]]) { ctx.beginPath(); ctx.arc(dx, dy, 7, 0, 6.283); ctx.fill(); }
  ctx.restore();
}

// ---------- house ----------
function brickAt(b, t) {
  const start = b.land - FLY;
  if (t < start) return null;
  if (t >= b.land) return { x: b.x, y: b.y, s: 1, rot: 0, a: 1 };
  const k = (t - start) / FLY, m = ease(k);
  const sx = 540 - BW / 2, sy = 520;
  const x = lerp(sx, b.x, m), y = lerp(sy, b.y, m) - Math.sin(m * Math.PI) * 120;
  return { x, y, s: lerp(.35, 1, m), rot: (1 - m) * (b.x < 540 ? -.5 : .5), a: easeOut(k / .2) };
}
function drawBrick(x, y, s, rot, a, glow) {
  ctx.save(); ctx.globalAlpha = a;
  ctx.translate(x + BW / 2, y + BH / 2); ctx.rotate(rot); ctx.scale(s, s);
  if (glow > 0) { ctx.shadowColor = `rgba(240,214,140,${glow})`; ctx.shadowBlur = 40 * glow; }
  const g = ctx.createLinearGradient(-BW / 2, -BH / 2, BW / 2, BH / 2);
  g.addColorStop(0, '#f6e3b0'); g.addColorStop(.45, '#d9b468'); g.addColorStop(1, '#9c7432');
  ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(-BW / 2 + 3, -BH / 2 + 3, BW - 6, BH - 6, 8); ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.strokeStyle = 'rgba(255,248,220,.6)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(-BW / 2 + 9, -BH / 2 + 9, BW - 18, BH - 18, 5); ctx.stroke();
  ctx.fillStyle = 'rgba(120,85,30,.55)'; star8(ctx, 0, 0, 16, 0); ctx.fill();
  ctx.restore();
}
function domePath(cx, base, w, h) {
  ctx.beginPath();
  ctx.moveTo(cx - w / 2, base);
  ctx.bezierCurveTo(cx - w / 2 - 20, base - h * .55, cx - w * .2, base - h * .8, cx, base - h);
  ctx.bezierCurveTo(cx + w * .2, base - h * .8, cx + w / 2 + 20, base - h * .55, cx + w / 2, base);
  ctx.closePath();
}
function drawHouse(t, p) {
  // light beam behind once complete
  const done = fadeIn(t, DOME_T, 1.4);
  if (done > 0) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createRadialGradient(540, 1150, 0, 540, 1150, 620);
    g.addColorStop(0, `rgba(240,214,140,${.28 * done})`); g.addColorStop(1, 'rgba(240,214,140,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 400, W, 1300);
    for (let i = 0; i < 16; i++) {
      const a = i / 16 * 6.283 + t * .06;
      const gr = ctx.createLinearGradient(540, 1100, 540 + Math.cos(a) * 600, 1100 + Math.sin(a) * 600);
      gr.addColorStop(0, `rgba(240,214,140,${.08 * done})`); gr.addColorStop(1, 'rgba(240,214,140,0)');
      ctx.fillStyle = gr; ctx.beginPath(); ctx.moveTo(540, 1100); ctx.arc(540, 1100, 600, a - .05, a + .05); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }
  // foundation outline (ghost) so viewers see the plan
  const ghost = fadeIn(t, .6, 1) * (1 - done);
  if (ghost > 0) {
    ctx.save(); ctx.globalAlpha = ghost * .5; ctx.strokeStyle = 'rgba(232,199,122,.6)'; ctx.setLineDash([10, 10]); ctx.lineWidth = 2;
    ctx.strokeRect(X0, GROUND - 3 * BH, 4 * BW, 3 * BH);
    domePath(540, GROUND - 3 * BH, 300, 230); ctx.stroke();
    ctx.restore();
  }
  // dome
  const dk = easeOutBack((t - DOME_T) / 1.1);
  if (dk > 0) {
    const base = GROUND - 3 * BH;
    ctx.save(); ctx.translate(540, base); ctx.scale(1, dk); ctx.translate(-540, -base);
    ctx.shadowColor = 'rgba(240,214,140,.7)'; ctx.shadowBlur = 50;
    domePath(540, base, 300, 230); ctx.fillStyle = gold(390, 0, 690, 0); ctx.fill();
    ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(255,248,220,.35)'; ctx.lineWidth = 2;
    for (const dx of [-80, -30, 30, 80]) { ctx.beginPath(); ctx.moveTo(540 + dx, base); ctx.quadraticCurveTo(540 + dx * .5, base - 170, 540, base - 228); ctx.stroke(); }
    // drum band
    ctx.fillStyle = gold(0, base - 18, 0, base); ctx.fillRect(390, base - 16, 300, 16);
    // finial with crescent
    ctx.fillStyle = gold(530, 0, 550, 0); ctx.fillRect(536, base - 290, 8, 64);
    ctx.save(); ctx.beginPath(); ctx.arc(540, base - 312, 24, 0, 6.283); ctx.clip();
    ctx.beginPath(); ctx.arc(540, base - 312, 24, 0, 6.283); ctx.arc(551, base - 320, 20, 0, 6.283, true); ctx.fillStyle = '#F3D98F'; ctx.fill('evenodd');
    ctx.restore();
    ctx.restore();
  }
  // bricks
  for (const b of bricks) {
    const st = brickAt(b, t); if (!st) continue;
    const since = t - b.land; const glow = since >= 0 ? Math.exp(-since * 3) : 0;
    drawBrick(st.x, st.y, st.s, st.rot, st.a, glow + done * .5);
    if (since >= 0 && since < .6) { // dust / sparkle
      const k = since / .6, r = rng(Math.floor(b.land * 100));
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      for (let j = 0; j < 10; j++) {
        const a = Math.PI + r() * Math.PI, v = 80 + r() * 140;
        ctx.fillStyle = `rgba(243,217,143,${1 - k})`;
        ctx.beginPath(); ctx.arc(b.x + BW / 2 + Math.cos(a) * v * k * 1.3, b.y + BH + Math.sin(a) * v * k * .5, 3 * (1 - k) + 1, 0, 6.283); ctx.fill();
      }
      ctx.restore();
    }
  }
  // door + windows glow (after dome)
  const dg = fadeIn(t, DOME_T + .5, 1.0);
  if (dg > 0) {
    ctx.save(); ctx.globalAlpha = dg;
    const doorPath = () => { ctx.beginPath(); ctx.moveTo(495, GROUND); ctx.lineTo(495, GROUND - 105); ctx.quadraticCurveTo(495, GROUND - 160, 540, GROUND - 175); ctx.quadraticCurveTo(585, GROUND - 160, 585, GROUND - 105); ctx.lineTo(585, GROUND); ctx.closePath(); };
    ctx.shadowColor = 'rgba(255,240,190,1)'; ctx.shadowBlur = 50;
    const g = ctx.createLinearGradient(0, GROUND - 175, 0, GROUND);
    g.addColorStop(0, '#fffbe8'); g.addColorStop(1, '#f3d98f');
    ctx.fillStyle = g; doorPath(); ctx.fill();
    ctx.shadowBlur = 0; ctx.strokeStyle = gold(495, 0, 585, 0); ctx.lineWidth = 5; doorPath(); ctx.stroke();
    for (const wx of [330, 750]) {
      ctx.shadowColor = 'rgba(255,240,190,1)'; ctx.shadowBlur = 30; ctx.fillStyle = '#fff4cf';
      ctx.beginPath(); ctx.moveTo(wx - 22, GROUND - 175); ctx.lineTo(wx - 22, GROUND - 205); ctx.quadraticCurveTo(wx, GROUND - 235, wx + 22, GROUND - 205); ctx.lineTo(wx + 22, GROUND - 175); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
  }
}

function drawScene1(t) {
  const p = progress(t);
  drawBackground(t, p);
  text('S E E L E N P R O V I A N T', W / 2, 105, '600 28px "Cormorant Garamond"', 'rgba(232,199,122,.7)', fadeIn(t, .2, 1) * .9);
  const a1 = fadeIn(t, .3, 1);
  ctx.save(); ctx.translate(0, (1 - a1) * 18);
  text('بَيْتٌ فِي الْجَنَّةِ', W / 2, 270, '700 120px Amiri', '#E8C77A', a1, 'rgba(232,199,122,.55)');
  text('Ein Haus in der Jannah', W / 2, 400, '600 64px "Cormorant Garamond"', '#F5EFE3', fadeIn(t, .7, 1));
  text('mit nur 12 Rakʿāt am Tag', W / 2, 462, 'italic 500 42px "Cormorant Garamond"', 'rgba(245,239,227,.75)', fadeIn(t, 1.0, 1));
  ctx.restore();

  const ga = fadeIn(t, .2, 1);
  drawGround(t, p, ga);
  palm(150, GROUND + 70, 330, easeOutBack((t - PALM_T) / 1.2), 1, t);
  palm(930, GROUND + 70, 300, easeOutBack((t - PALM_T - .25) / 1.2), -1, t);
  drawHouse(t, p);
  drawFlowers(t);

  // group labels
  for (let g = 0; g < GROUPS.length; g++) {
    const st = bricks[GROUPS[g].from].land - FLY;
    const en = g + 1 < GROUPS.length ? bricks[GROUPS[g + 1].from].land - FLY : DOME_T;
    const a = fadeInOut(t, st, .35, en - .3, .3);
    const dots = '●'.repeat(GROUPS[g + 1] ? GROUPS[g + 1].from - GROUPS[g].from : 12 - GROUPS[g].from);
    text(GROUPS[g].label, W / 2, 1560, '600 54px "Cormorant Garamond"', '#E8C77A', a, 'rgba(232,199,122,.4)');
    text(dots.split('').join(' '), W / 2, 1625, '28px "DejaVu Sans"', 'rgba(200,255,225,.8)', a);
  }
  // tagline
  text('12 Rakʿāt. Ein Haus. Für immer.', W / 2, 1580, '600 56px "Cormorant Garamond"', '#F5EFE3', fadeIn(t, TAG_T, 1), 'rgba(232,199,122,.45)');

  const v = ctx.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.55)');
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
}
