// Interactive figures for the notebook and the front page. Flat inks, no libraries.
// Tiles: every recorded square is shared by its four dots and takes their colors.
// Drawing: the same links as a line drawing.
const Ink = {
  paper: '#FBF9F3', ink: '#1B1A18',
  red: ['#A92A1C', '#D8402B', '#EE7A5E'], blue: ['#143B78', '#1F56A5', '#5F92CF'],
  yellow: ['#D9A41E', '#F3C63F', '#F9DC83'], teal: ['#1F6F66', '#2F8F83', '#7FBDB3'],
  pink: '#D6338A', cyan: '#1C8FCB', hair: '#CFC8B8',
};
const Net = (() => {
  const squares = new WeakMap();
  function find(n, l) {
    if (squares.has(l)) return squares.get(l);
    const adj = Array.from({length: n}, () => new Set());
    for (let e = 0; e < l.length; e += 3) { adj[l[e]].add(l[e+1]); adj[l[e+1]].add(l[e]); }
    const out = [];
    for (let u = 0; u < n && out.length < 900; u++) {
      const near = [...adj[u]].filter(v => v > u);
      for (let i = 0; i < near.length; i++) for (let j = i+1; j < near.length; j++) {
        const a = near[i], c = near[j];
        if (adj[a].has(c)) continue;
        for (const w of adj[a]) if (w > u && adj[c].has(w) && !adj[u].has(w)) out.push([u, a, w, c]);
      }
    }
    // Dense tangles hold thousands of crossing squares. They are drawn as links only.
    const kept = out.length > 420 ? [] : out;
    squares.set(l, kept);
    return kept;
  }
  // Lets the smoke test run without a real canvas.
  const mid = (a, b) => [(a[0]+b[0])/2, (a[1]+b[1])/2, (a[2]+b[2])/2];
  function draw(c, W, H, s) {
    const n = s.p.length, R = Math.min(W, H)*(s.scale || .43), k = W/330;
    const cy = Math.cos(s.yaw), sy = Math.sin(s.yaw), cp = Math.cos(s.pitch), sp = Math.sin(s.pitch);
    const cam = s.p.map(([x, y, z]) => {
      const u = x*cy - y*sy, v = x*sy + y*cy;
      return [u, v*sp + z*cp, v*cp - z*sp];
    });
    const lens = q => { const f = 3.6/(3.6 + q[2]); return [W/2 + R*q[0]*f, H*(s.level || .5) - R*q[1]*f]; };
    const at = cam.map(lens), quads = find(n, s.l), tiles = s.view !== 'drawing';
    const hot = new Set(s.h || []), marked = new Set(s.m || []);
    c.clearRect(0, 0, W, H);
    if (s.ground) {
      c.fillStyle = Ink.yellow[1]; c.fillRect(0, 0, W, H);
      c.fillStyle = Ink.teal[1]; c.fillRect(0, H*.67, W, H);
      c.fillStyle = Ink.teal[0]; c.beginPath(); c.ellipse(W/2, H*.79, R*.92, R*.2, 0, 0, 7); c.fill();
    }
    const tone = i => hot.has(i) ? Ink.yellow : !s.g ? Ink.teal : s.kind === 'piece'
      ? [Ink.red, Ink.blue, Ink.yellow, Ink.teal][s.g[i]] : s.g[i] ? Ink.blue : Ink.red;
    const items = [], covered = new Set(), used = new Set();
    for (const q of quads) {
      const e = q.map(i => cam[i]);
      const u = [e[2][0]-e[0][0], e[2][1]-e[0][1], e[2][2]-e[0][2]], v = [e[3][0]-e[1][0], e[3][1]-e[1][1], e[3][2]-e[1][2]];
      const m = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]], z = Math.hypot(...m) || 1;
      const light = Math.abs((-.35*m[0] + .6*m[1] - .72*m[2])/z), shade = light < .4 ? 0 : light < .78 ? 1 : 2;
      const heart = mid(mid(e[0], e[2]), mid(e[1], e[3]));
      for (let i = 0; i < 4; i++) {
        covered.add(q[i]);
        used.add(Math.min(q[i], q[(i+1)%4])*1000 + Math.max(q[i], q[(i+1)%4]));
        const a = mid(e[i], e[(i+1)%4]), b = mid(e[i], e[(i+3)%4]);
        items.push([(e[i][2]+heart[2])/2, 0, [e[i], a, heart, b].map(lens), q[i], shade]);
      }
    }
    for (let e = 0; e < s.l.length; e += 3) {
      const [i, j, kind] = [s.l[e], s.l[e+1], s.l[e+2]];
      const inside = used.has(Math.min(i, j)*1000 + Math.max(i, j));
      if (tiles && inside && kind !== 2) continue;
      items.push([(cam[i][2]+cam[j][2])/2 - (inside ? .09 : 0), 1, i, j, kind]);
    }
    for (let i = 0; i < n; i++) {
      if (marked.has(i)) items.push([cam[i][2] - .16, 3, i]);
      else if (!tiles || !covered.has(i) || s.pick === i) items.push([cam[i][2] - .13, 2, i]);
    }
    items.sort((a, b) => b[0] - a[0]);
    c.lineJoin = c.lineCap = 'round';
    const far = Math.max(...cam.map(q => q[2])), span = Math.max(.01, far - Math.min(...cam.map(q => q[2])));
    if (tiles) {
      // One dark pass underneath leaves an outline around the whole shape.
      c.fillStyle = c.strokeStyle = Ink.ink; c.lineWidth = 3.6*k;
      for (const it of items) if (it[1] === 0) {
        const [a, b, d, e] = it[2];
        c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.lineTo(...d); c.lineTo(...e); c.closePath(); c.stroke();
      }
    }
    for (const it of items) {
      const front = (far - it[0])/span;
      if (it[1] === 0) {
        const [a, b, d, e] = it[2], fill = tiles ? tone(it[3])[it[4]] : Ink.paper;
        c.globalAlpha = tiles ? 1 : .86;
        c.fillStyle = c.strokeStyle = fill; c.lineWidth = .6*k;
        c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.lineTo(...d); c.lineTo(...e); c.closePath(); c.fill(); c.stroke();
        c.globalAlpha = 1;
        if (tiles) {
          c.strokeStyle = Ink.ink; c.lineWidth = 1.05*k;
          c.beginPath(); c.moveTo(...b); c.lineTo(...d); c.lineTo(...e); c.stroke();
        }
      } else if (it[1] === 1) {
        const kind = it[4];
        c.globalAlpha = kind === 2 ? 1 : tiles ? .45 + .55*front : .22 + .78*front;
        c.strokeStyle = kind === 2 ? Ink.yellow[1] : !tiles && !kind ? Ink.pink : Ink.ink;
        if (kind === 2) { c.strokeStyle = Ink.ink; c.lineWidth = 4.4*k; line(c, at[it[2]], at[it[3]]); c.strokeStyle = Ink.yellow[1]; }
        c.lineWidth = (kind === 2 ? 2.6 : (tiles ? .8 : 1) + front)*k;
        line(c, at[it[2]], at[it[3]]);
        c.globalAlpha = 1;
      } else {
        const i = it[2], own = it[1] === 3, r = (own ? 6.4 : (tiles ? 3.4 : 2.5) + 1.1*front + (hot.has(i) || s.pick === i ? 1.6 : 0))*k;
        c.fillStyle = own ? Ink.ink : !s.g && !hot.has(i) && !tiles ? Ink.ink : tone(i)[1];
        c.strokeStyle = own ? Ink.paper : Ink.ink; c.lineWidth = (own ? 2 : .9)*k;
        c.beginPath(); c.arc(at[i][0], at[i][1], r, 0, 7); c.fill(); c.stroke();
      }
    }
    return at;
  }
  function line(c, a, b) { c.beginPath(); c.moveTo(...a); c.lineTo(...b); c.stroke(); }
  return {draw, find};
})();
const Calm = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

function unpack(panel) {
  // Fixed networks store their geometry once. Fill it in for the later frames.
  let x, l, g;
  for (const f of panel.f) {
    if (f.x) { x = []; for (let i = 0; i < f.x.length; i += 3) x.push([f.x[i]/100, f.x[i+1]/100, f.x[i+2]/100]); }
    if (f.l) l = f.l;
    if (f.g) g = f.g;
    f.p = x; f.l = l; f.g = g;
  }
}

class Film {
  constructor(box, data) {
    this.box = box; this.data = data; this.at = Calm ? data.labels.length - 1 : 0;
    this.play = !Calm; this.shown = false; this.view = box.dataset.view || 'tiles'; this.hold = 0;
    this.speed = Number(box.dataset.speed) || (data.labels.length > 30 ? 9 : data.labels.length > 12 ? 1.6 : .8);
    const grid = data.panels[0].kind === 'grid';
    box.innerHTML = '<div class="film-panels" data-count="' + data.panels.length + '"></div>' +
      '<div class="film-bar"><button type="button" class="film-play"></button>' +
      '<input type="range" min="0" step="0.01" aria-label="Moment in the recorded run"><output></output>' +
      (grid ? '' : '<span class="film-view" role="group" aria-label="Style"><button type="button" data-view="tiles">Tiles</button>' +
        '<button type="button" data-view="drawing">Drawing</button></span>') + '</div><p class="film-read" aria-live="off"></p>';
    [this.button, this.range, this.label] = ['.film-play', 'input', 'output'].map(q => box.querySelector(q));
    this.read = box.querySelector('.film-read');
    this.range.max = data.labels.length - 1;
    this.panels = data.panels.map(d => this.panel(d));
    this.hint = grid ? 'Black cells are alive. Pink cells differ from the undisturbed copy.' : 'Drag to turn. Point at a dot to read it.';
    this.read.textContent = this.hint;
    this.button.onclick = () => { if (!this.play && this.at >= data.labels.length - 1) this.at = 0; this.play = !this.play; this.paint(); };
    this.range.oninput = () => { this.play = false; this.at = Number(this.range.value); this.paint(); };
    box.querySelectorAll('[data-view]').forEach(b => { b.onclick = () => { this.view = b.dataset.view; this.paint(); }; });
    new IntersectionObserver(q => { this.shown = q[0].isIntersecting; }, {threshold: .05}).observe(box);
    new ResizeObserver(() => this.paint()).observe(box);
    this.paint();
  }
  panel(d) {
    const el = document.createElement('div');
    el.className = 'film-panel';
    el.innerHTML = '<strong></strong><canvas tabindex="0" role="img"></canvas><span></span>';
    this.box.firstChild.append(el);
    el.firstChild.textContent = d.title;
    const p = {d, el, canvas: el.children[1], note: el.lastChild, yaw: .6, pitch: Number(this.box.dataset.pitch) || .62, drag: null, pick: null};
    p.canvas.setAttribute('aria-label', d.title + '. ' + d.f.length + ' recorded moments.');
    if (d.kind === 'grid') { p.cells = d.f.map(f => [f.a, f.d].map(v => Uint8Array.from(atob(v), q => q.charCodeAt(0)))); return p; }
    unpack(d);
    const c = p.canvas;
    c.onpointerdown = e => { p.drag = [e.clientX, e.clientY, p.yaw, p.pitch]; c.setPointerCapture(e.pointerId); };
    c.onpointermove = e => {
      if (p.drag) {
        p.yaw = p.drag[2] - (e.clientX - p.drag[0])/110;
        p.pitch = Math.max(-1.5, Math.min(1.5, p.drag[3] + (e.clientY - p.drag[1])/140));
      } else if (p.at) {
        const r = c.getBoundingClientRect(), x = (e.clientX - r.left)*c.width/r.width, y = (e.clientY - r.top)*c.height/r.height;
        let best = null, dist = (c.width/18)**2;
        p.at.forEach((q, i) => { const v = (q[0]-x)**2 + (q[1]-y)**2; if (v < dist) { dist = v; best = i; } });
        p.pick = best;
        this.tell(p);
      }
      this.paint();
    };
    c.onpointerup = c.onpointercancel = () => { p.drag = null; };
    c.onpointerleave = () => { p.pick = null; this.read.textContent = this.hint; };
    c.onkeydown = e => {
      const step = {ArrowLeft: [-.15, 0], ArrowRight: [.15, 0], ArrowUp: [0, -.12], ArrowDown: [0, .12]}[e.key];
      if (!step) return;
      e.preventDefault(); p.yaw += step[0]; p.pitch += step[1]; this.paint();
    };
    return p;
  }
  tell(p) {
    if (p.pick === null) { this.read.textContent = this.hint; return; }
    const f = p.d.f[Math.min(p.d.f.length - 1, Math.floor(this.at + 1e-6))], i = p.pick;
    let links = 0;
    for (let e = 0; e < f.l.length; e += 3) links += Number(f.l[e] === i || f.l[e+1] === i);
    const inside = Net.find(p.d.n, f.l).filter(q => q.includes(i)).length;
    const bits = ['Dot ' + (i+1)];
    if (p.d.kind === 'sign') bits.push('sign ' + (f.g[i] ? '+1' : '−1'));
    bits.push(links + ' link' + (links === 1 ? '' : 's') + (f.s.includes('drawn') ? ' drawn' : ''), inside + ' square' + (inside === 1 ? '' : 's'));
    if ((f.m || []).includes(i)) bits.push('holds a particle');
    if ((f.h || []).includes(i)) bits.push(f.m ? 'positive curvature' : 'differs from the undisturbed copy');
    this.read.textContent = bits.join(' · ');
  }
  paint() {
    const last = this.data.labels.length - 1, at = Math.min(last, this.at), k = Math.floor(at + 1e-6);
    this.button.textContent = this.play ? 'Pause' : 'Play';
    this.range.value = at;
    this.label.textContent = this.data.labels[k];
    this.box.querySelectorAll('[data-view]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === this.view)));
    for (const p of this.panels) {
      const css = p.canvas.clientWidth || 300, dpr = Math.min(2, window.devicePixelRatio || 1), W = Math.round(css*dpr);
      if (p.canvas.width !== W) { p.canvas.width = W; p.canvas.height = Math.round(W*(p.d.kind === 'grid' ? 1 : .86)); }
      const c = p.canvas.getContext('2d'), i = Math.min(p.d.f.length - 1, k), f = p.d.f[i], next = p.d.f[Math.min(p.d.f.length - 1, i+1)];
      p.note.textContent = f.s;
      if (p.d.kind === 'grid') { this.cells(c, p, i); continue; }
      // Dots glide to the next recorded layout. Links and colors change only at a recorded moment.
      const glide = Math.max(0, Math.min(1, (at - k - .45)/.55)), t = glide*glide*(3 - 2*glide);
      const pts = t && next.p !== f.p ? f.p.map((q, j) => q.map((v, a) => v + t*(next.p[j][a] - v))) : f.p;
      p.at = Net.draw(c, p.canvas.width, p.canvas.height, {...f, p: pts, kind: p.d.kind, yaw: p.yaw, pitch: p.pitch,
        view: this.view, pick: p.pick, ground: this.box.dataset.ground === '1', level: this.box.dataset.ground === '1' ? .47 : .5,
        scale: this.box.dataset.ground === '1' ? .42 : .48});
    }
  }
  cells(c, p, i) {
    const n = p.d.side, W = p.canvas.width, u = W/n, [live, diff] = p.cells[i], on = (a, q) => (a[q >> 3] >> (7 - (q & 7))) & 1;
    c.fillStyle = Ink.paper; c.fillRect(0, 0, W, W);
    for (const [bits, color] of [[live, Ink.ink], [diff, Ink.pink]]) {
      c.fillStyle = color;
      for (let q = 0; q < n*n; q++) if (on(bits, q)) c.fillRect((q % n)*u, Math.floor(q/n)*u, Math.ceil(u), Math.ceil(u));
    }
    c.strokeStyle = Ink.ink; c.lineWidth = 2; c.strokeRect(1, 1, W-2, W-2);
  }
  tick(dt) {
    if (!this.shown || Calm && !this.play) return;
    const busy = this.panels.some(p => p.drag);
    if (this.play && !busy) {
      const last = this.data.labels.length - 1;
      if (this.at >= last) { this.hold += dt; if (this.hold > 3.2) { this.at = 0; this.hold = 0; } }
      else this.at = Math.min(last, this.at + dt*this.speed);
    }
    if (!Calm) for (const p of this.panels) if (!p.drag && p.pick === null) p.yaw += .28*dt;
    this.paint();
  }
}
const films = [];
function openFilms(root = document) {
  if (!('IntersectionObserver' in window)) return;
  const watch = new IntersectionObserver(q => {
    for (const {target, isIntersecting} of q) if (isIntersecting) {
      watch.unobserve(target);
      const name = target.dataset.film, start = () => films.push(new Film(target, window.FILMS[name]));
      if (window.FILMS && window.FILMS[name]) { start(); continue; }
      const s = document.createElement('script');
      s.src = target.dataset.src;
      s.onload = start;
      s.onerror = () => { target.textContent = 'The recorded data did not load. Use the source link below.'; };
      document.head.append(s);
    }
  }, {rootMargin: '500px'});
  root.querySelectorAll('.film[data-film]').forEach(el => watch.observe(el));
  let last = 0;
  const loop = now => {
    // Thirty pictures a second are enough and keep phones cool.
    if (now - last > 32) { const dt = Math.min(.1, (now - last)/1000 || 0); last = now; films.forEach(f => f.tick(dt)); }
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
