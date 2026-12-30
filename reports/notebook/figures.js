// Interactive figures for the notebook and the front page. Flat inks, no libraries.
// Tiles: every recorded square is shared by its four dots and takes their colors. A tangle
// stays transparent, and the tiles turn solid as the links close into a sheet.
// Drawing: the same links as a line drawing.
const Ink = {
  paper: '#FBF9F3', ink: '#1B1A18',
  red: ['#A92A1C', '#D8402B', '#EE7A5E'], blue: ['#143B78', '#1F56A5', '#5F92CF'],
  yellow: ['#D9A41E', '#F3C63F', '#F9DC83'], teal: ['#1F6F66', '#2F8F83', '#7FBDB3'],
  pink: '#D6338A', cyan: '#1C8FCB', hair: '#CFC8B8',
};
const Net = (() => {
  const known = new WeakMap(), code = (a, b) => a < b ? a*1000 + b : b*1000 + a;
  // Squares without diagonals, and how close the wiring is to a closed sheet.
  function study(n, l) {
    if (known.has(l)) return known.get(l);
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
    const q = out.length > 420 ? [] : out, count = new Map();
    for (const s of q) for (let i = 0; i < 4; i++) { const k = code(s[i], s[(i+1)%4]); count.set(k, (count.get(k) || 0) + 1); }
    let two = 0;
    const links = new Map();
    for (let e = 0; e < l.length; e += 3) {
      two += Number(count.get(code(l[e], l[e+1])) === 2);
      links.set(code(l[e], l[e+1]), l[e+2]);
    }
    const share = two/Math.max(1, l.length/3), ramp = Math.max(0, Math.min(1, (share - .62)/.3));
    const it = {q, links, keys: new Set(q.map(s => s.join())), closed: ramp*ramp*(3 - 2*ramp)};
    known.set(l, it);
    return it;
  }
  // The graphics card turns, blends, lights and thickens everything. A scene is uploaded once.
  const shared = `precision highp float;
    uniform mat3 turn; uniform vec4 fit; uniform float t, solid, px, tiles; uniform vec2 size; uniform vec3 paper;
    vec4 see(vec3 p){ vec3 q = turn*p; float f = 3.6/(3.6 + q.z);
      return vec4(q.x*f*fit.x, q.y*f*fit.y + fit.z, clamp((q.z + 1.15)/2.3, 0., 1.), 1.); }
    vec4 put(vec4 q, float lift){ return vec4(q.xy, 2.*(q.z - lift) - 1., 1.); }
    const vec3 ink = vec3(.106, .102, .094);
    // What leaves is gone before what arrives shows up, so the two moments never pile on top of each other.
    float stay(float a, float b){ return a*b + a*(1. - b)*clamp(1. - 2.4*t, 0., 1.) + b*(1. - a)*clamp(2.4*t - 1.4, 0., 1.); }
    vec3 dark(float f){ return f < .5 ? vec3(.663,.165,.110) : f < 1.5 ? vec3(.078,.231,.471) : f < 2.5 ? vec3(.851,.643,.118) : vec3(.122,.435,.400); }
    vec3 base(float f){ return f < .5 ? vec3(.847,.251,.169) : f < 1.5 ? vec3(.122,.337,.647) : f < 2.5 ? vec3(.953,.776,.247) : vec3(.184,.561,.514); }
    vec3 pale(float f){ return f < .5 ? vec3(.933,.478,.369) : f < 1.5 ? vec3(.373,.573,.812) : f < 2.5 ? vec3(.976,.863,.514) : vec3(.498,.741,.702); }`;
  const paint = 'precision highp float; varying vec4 v; void main(){ gl_FragColor = vec4(v.rgb*v.a, v.a); }';
  const sources = {
    // Tiles: both positions, both normals, and family, weight before, weight after.
    tile: [shared + `attribute vec3 a, b, m, n, w; uniform float mode; varying vec4 v; void main(){
      float alpha = stay(w.y, w.z)*(.2 + .8*solid); bool full = alpha > .985;
      if (mode > 1.5 ? full || stay(w.y, w.z) < .7 : full != (mode > .5) || alpha < .005) { gl_Position = vec4(2., 2., 2., 1.); v = vec4(0.); return; }
      vec3 z = turn*mix(m, n, t); float light = abs(dot(z, vec3(-.35, .6, -.72)))/max(length(z), 1e-6);
      v = vec4(light < .5 ? mix(dark(w.x), base(w.x), light*2.) : mix(base(w.x), pale(w.x), light*1.7 - .85), alpha);
      gl_Position = put(see(mix(a, b, t)), 0.); }`, paint],
    // Lines: this end and the other end, then side, type, weight before, weight after, and link kinds.
    line: [shared + `attribute vec3 a, b, m, n; attribute vec4 w; attribute vec2 k; uniform float mode; varying vec4 v; void main(){
      vec4 p = see(mix(a, b, t)), q = see(mix(m, n, t)); float weight = stay(w.z, w.w), wide, lift, alpha = 1.; vec3 c = ink;
      if (w.y < .5) { float curved = 1. - min(1., t < .5 ? k.x : k.y);
        c = mix(mix(ink, vec3(.839,.200,.541), curved*(1. - tiles)), paper, .1 + .62*p.z);
        wide = (2.1 - .9*p.z)*weight*(1. - .75*solid); lift = .003; if (solid > .97) wide = 0.; }
      else if (w.y < 1.5) { wide = 1.6; lift = .006; alpha = weight*solid*tiles; }
      else if (w.y < 2.5) { wide = 4.8*weight; lift = .03; }
      else { wide = 2.9*weight; lift = .034; c = base(2.); }
      vec2 d = (q.xy - p.xy)*size; float z = length(d); d = z > 1e-4 ? d/z : vec2(1., 0.);
      p.xy += vec2(-d.y, d.x)*w.x*wide*px/size;
      if (wide <= 0. || alpha < .02 || (alpha > .985) != (mode > .5)) p = vec4(2., 2., 2., 1.);
      v = vec4(c, alpha); gl_Position = put(p, lift); }`, paint],
    // Dots: both positions, corner, and family, changed, particle, number.
    dot: [shared + `attribute vec3 a, b; attribute vec2 k; attribute vec4 w; uniform float pick, ground; varying vec4 v; varying vec3 e; void main(){
      vec4 p = see(mix(a, b, t)); float near = 1. - p.z, own = w.z, r = (3.1 + 1.9*near)*(1. - .45*solid) + 1.6*w.y + (abs(w.w - pick) < .5 ? 3. : 0.);
      float rim = 1.2; vec3 c = mix(base(w.x), paper, .42*p.z*(1. - solid));
      if (own > .5) { r = 7.8; rim = 2.; c = ink; }
      r = (r + rim)*px; v = vec4(c, own); e = vec3(k*(r + 1.), r); e.z = r;
      p.xy += k*(r + 1.)*2./size; gl_Position = put(p, own > .5 ? .05 : .014); }`,
      `precision highp float; varying vec4 v; varying vec3 e; uniform float px; uniform vec3 paper; void main(){
      float d = length(e.xy), a = clamp(e.z - d + .5, 0., 1.), rim = (v.a > .5 ? 2. : 1.2)*px; if (a < .35) discard;
      vec3 c = mix(v.rgb, v.a > .5 ? paper : vec3(.106, .102, .094), clamp(d - e.z + rim + .5, 0., 1.)); gl_FragColor = vec4(c*a, a); }`],
  };
  const shape = {tile: [['a', 3], ['b', 3], ['m', 3], ['n', 3], ['w', 3]], line: [['a', 3], ['b', 3], ['m', 3], ['n', 3], ['w', 4], ['k', 2]],
    dot: [['a', 3], ['b', 3], ['k', 2], ['w', 4]]};
  let gl = null, screen = null, failed = false, kit = {}, age = 0;
  const loaded = new Set();
  function open() {
    if (gl || failed) return gl;
    try { return createGL(); }
    catch (error) {
      console.warn('Using canvas drawing for the recorded network.', error);
      failed = true; gl = null; kit = {};
      return null;
    }
  }
  function createGL() {
    screen = document.createElement('canvas');
    gl = screen.getContext && screen.getContext('webgl', {antialias: true, alpha: true, premultipliedAlpha: true});
    if (!gl) { failed = true; return null; }
    screen.addEventListener('webglcontextlost', e => { e.preventDefault(); gl = null; kit = {}; loaded.forEach(s => { s.gpu = null; }); loaded.clear(); });
    for (const [name, [vert, frag]] of Object.entries(sources)) {
      const p = gl.createProgram();
      for (const [type, text] of [[gl.VERTEX_SHADER, vert], [gl.FRAGMENT_SHADER, frag]]) {
        const s = gl.createShader(type);
        gl.shaderSource(s, text); gl.compileShader(s);
        if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(name + ': ' + gl.getShaderInfoLog(s));
        gl.attachShader(p, s);
      }
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(name + ': ' + gl.getProgramInfoLog(p));
      const u = {};
      for (const q of ['turn', 'fit', 't', 'solid', 'px', 'tiles', 'size', 'paper', 'mode', 'pick']) u[q] = gl.getUniformLocation(p, q);
      kit[name] = {p, u, at: shape[name].map(([q, n]) => [gl.getAttribLocation(p, q), n]), step: 4*shape[name].reduce((v, q) => v + q[1], 0)};
    }
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthFunc(gl.LEQUAL);
    return gl;
  }
  // now, next: {p, l, g, h, m}. Signs, changed dots and particles belong to the recorded moment "now".
  function scene(now, next, kind) {
    return {now, next: next || now, kind, n: now.p.length, gpu: null};
  }
  function upload(s) {
    const {now, next, n, kind} = s, P = now.p, Q = next.p, A = study(n, now.l), B = study(n, next.l);
    const hot = new Set(now.h || []), own = new Set(now.m || []);
    const family = i => hot.has(i) ? 2 : !now.g ? 3 : kind === 'piece' ? now.g[i] : now.g[i] ? 1 : 0;
    // Written straight into typed arrays. This runs while the picture is moving.
    const most = 4*(A.q.length + (B === A ? 0 : B.q.length)), wires = A.links.size + (B === A ? 0 : B.links.size);
    const tile = {v: new Float32Array(most*90), n: 0}, line = {v: new Float32Array((most + wires)*108), n: 0};
    const kept = {v: new Float32Array(2*wires*108), n: 0}, dot = {v: new Float32Array(n*72), n: 0}, mark = {v: new Float32Array(own.size*72), n: 0};
    const three = (o, x) => { const v = o.v, i = o.n; v[i] = x[0]; v[i+1] = x[1]; v[i+2] = x[2]; o.n = i + 3; };
    const half = (x, y) => [(x[0]+y[0])/2, (x[1]+y[1])/2, (x[2]+y[2])/2];
    const cross = (x, q) => {
      const o = x[q[0]], r = x[q[1]], u = x[q[2]], w = x[q[3]], a = u[0]-o[0], b = u[1]-o[1], c = u[2]-o[2], d = w[0]-r[0], e = w[1]-r[1], f = w[2]-r[2];
      return [b*f - c*e, c*d - a*f, a*e - b*d];
    };
    const ends = [0, 0, 1, 0, 1, 1], sides = [1, -1, 1, -1, -1, 1];
    function ribbon(o, a, b, c, d, type, wa, wb, ka, kb) {
      for (let i = 0; i < 6; i++) {
        const far = ends[i];
        three(o, far ? c : a); three(o, far ? d : b); three(o, far ? a : c); three(o, far ? b : d);
        // Seen from the far end the left side is the right side.
        const v = o.v, k = o.n;
        v[k] = far ? -sides[i] : sides[i]; v[k+1] = type; v[k+2] = wa; v[k+3] = wb; v[k+4] = ka; v[k+5] = kb;
        o.n = k + 6;
      }
    }
    const faces = (set, other, before) => { for (const q of set.q) {
      const both = other === set || other.keys.has(q.join());
      if (!before && both) continue;
      const wa = before ? 1 : 0, wb = before ? Number(both) : 1, na = cross(P, q), nb = cross(Q, q);
      const ha = half(half(P[q[0]], P[q[2]]), half(P[q[1]], P[q[3]])), hb = half(half(Q[q[0]], Q[q[2]]), half(Q[q[1]], Q[q[3]]));
      const ea = [0, 1, 2, 3].map(i => half(P[q[i]], P[q[(i+1)%4]])), eb = [0, 1, 2, 3].map(i => half(Q[q[i]], Q[q[(i+1)%4]]));
      for (let i = 0; i < 4; i++) {
        const f = family(q[i]), j = (i+3)%4, xs = [P[q[i]], ea[i], ha, P[q[i]], ha, ea[j]], ys = [Q[q[i]], eb[i], hb, Q[q[i]], hb, eb[j]];
        for (let k = 0; k < 6; k++) {
          three(tile, xs[k]); three(tile, ys[k]); three(tile, na); three(tile, nb);
          const v = tile.v, m = tile.n;
          v[m] = f; v[m+1] = wa; v[m+2] = wb; tile.n = m + 3;
        }
        ribbon(line, ea[i], eb[i], ha, hb, 1, wa, wb, 1, 1);
      }
    } };
    faces(A, B, true);
    if (B !== A) faces(B, A, false);
    const wire = (id, wa, wb, ka, kb) => {
      const i = Math.floor(id/1000), j = id%1000;
      if (ka === 2) { ribbon(kept, P[i], Q[i], P[j], Q[j], 2, wa, wb, 1, 1); ribbon(kept, P[i], Q[i], P[j], Q[j], 3, wa, wb, 1, 1); }
      else ribbon(line, P[i], Q[i], P[j], Q[j], 0, wa, wb, ka, kb);
    };
    A.links.forEach((k, id) => { const later = B.links.get(id); wire(id, 1, later === undefined ? 0 : 1, k, later === undefined ? k : later); });
    if (B !== A) B.links.forEach((k, id) => { if (!A.links.has(id)) wire(id, 0, 1, k, k); });
    const corner = [-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1];
    for (let i = 0; i < n; i++) {
      const o = own.has(i) ? mark : dot, f = family(i), h = Number(hot.has(i)), e = Number(own.has(i));
      for (let k = 0; k < 6; k++) {
        three(o, P[i]); three(o, Q[i]);
        const v = o.v, m = o.n;
        v[m] = corner[2*k]; v[m+1] = corner[2*k+1]; v[m+2] = f; v[m+3] = h; v[m+4] = e; v[m+5] = i; o.n = m + 6;
      }
    }
    const send = list => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, list.v.subarray(0, list.n), gl.STATIC_DRAW); return b; };
    s.gpu = {a: A.closed, b: B.closed, marked: own.size > 0};
    for (const [name, type, list] of [['tile', 'tile', tile], ['line', 'line', line], ['kept', 'line', kept], ['dot', 'dot', dot], ['mark', 'dot', mark]])
      s.gpu[name] = {type, n: 4*list.n/kit[type].step, b: list.n ? send(list) : null};
    loaded.add(s);
    if (loaded.size > 160) {
      const old = [...loaded].sort((x, y) => x.used - y.used).slice(0, 30);
      for (const q of old) if (q !== s) { for (const v of ['tile', 'line', 'kept', 'dot', 'mark']) if (q.gpu[v].b) gl.deleteBuffer(q.gpu[v].b); q.gpu = null; loaded.delete(q); }
    }
  }
  function turnOf(yaw, pitch) {
    const c = Math.cos(yaw), s = Math.sin(yaw), a = Math.cos(pitch), b = Math.sin(pitch);
    return [[c, -s, 0], [s*b, c*b, a], [s*a, c*a, -b]];
  }
  // A browser may disable WebGL or reject the shaders. Use the same positions and
  // recorded signs in a simpler projection. Never substitute a different run.
  function canvasFrame(c, W, H, s, o) {
    const points = where(W, H, s, o), {now, kind, n} = s;
    const hot = new Set(now.h || []), own = new Set(now.m || []);
    const color = i => hot.has(i) ? Ink.yellow[1] : !now.g ? Ink.teal[1] :
      kind === 'piece' ? [Ink.red[1], Ink.blue[1], Ink.yellow[1], Ink.teal[1]][now.g[i]] :
      now.g[i] ? Ink.blue[1] : Ink.red[1];
    const px = Math.max(.7, Math.min(W, H)/360);
    c.save();
    if (o.view !== 'drawing') {
      const tiles = study(n, now.l);
      c.globalAlpha = .14 + .5*tiles.closed;
      for (const q of tiles.q) {
        const center = [0, 1].map(k => q.reduce((a, i) => a + points[i][k], 0)/4);
        const mid = q.map((i, j) => points[i].map((v, k) => (v + points[q[(j+1)%4]][k])/2));
        for (let j = 0; j < 4; j++) {
          c.fillStyle = color(q[j]); c.beginPath(); c.moveTo(...points[q[j]]);
          c.lineTo(...mid[j]); c.lineTo(...center); c.lineTo(...mid[(j+3)%4]); c.fill();
        }
      }
    }
    for (const kept of [false, true]) {
      c.beginPath();
      for (let j = 0; j < now.l.length; j += 3) {
        if ((now.l[j+2] === 2) !== kept) continue;
        c.moveTo(...points[now.l[j]]); c.lineTo(...points[now.l[j+1]]);
      }
      c.lineWidth = (kept ? 3 : 1)*px; c.globalAlpha = kept ? 1 : .55;
      c.strokeStyle = kept ? Ink.yellow[1] : Ink.ink; c.stroke();
    }
    c.globalAlpha = 1; c.lineWidth = px; c.strokeStyle = Ink.ink;
    for (const i of [...points.keys()].filter(i => !own.has(i)).concat([...own])) {
      const radius = own.has(i) ? 7 : i === o.pick || hot.has(i) ? 5 : 3.5;
      c.fillStyle = own.has(i) ? Ink.ink : color(i);
      c.beginPath(); c.arc(...points[i], radius*px, 0, Math.PI*2); c.fill(); c.stroke();
    }
    c.restore();
  }
  function draw(c, W, H, s, o) {
    const R = Math.min(W, H)*(o.scale || .46), level = o.level || .5, t = o.t || 0;
    c.clearRect(0, 0, W, H);
    if (o.ground) {
      c.fillStyle = Ink.yellow[1]; c.fillRect(0, 0, W, H);
      c.fillStyle = Ink.teal[1]; c.fillRect(0, H*.67, W, H);
      c.fillStyle = Ink.teal[0]; c.beginPath(); c.ellipse(W/2, H*.79, R*.92, R*.2, 0, 0, 7); c.fill();
    }
    if (!open()) return canvasFrame(c, W, H, s, o);
    if (!s.gpu) upload(s);
    s.used = ++age;
    if (screen.width < W || screen.height < H) { screen.width = Math.max(screen.width, W); screen.height = Math.max(screen.height, H); }
    const m = turnOf(o.yaw, o.pitch), G = s.gpu, tiles = o.view === 'drawing' ? 0 : 1, solid = tiles && !G.marked ? G.a*(1 - t) + G.b*t : 0;
    gl.viewport(0, 0, W, H);
    gl.clearColor(0, 0, 0, 0); gl.depthMask(true); gl.enable(gl.DEPTH_TEST);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const used = {};
    function go(part, mode) {
      if (!part.n) return;
      const k = kit[part.type], u = k.u;
      gl.useProgram(k.p);
      if (!used[part.type]) {
        used[part.type] = true;
        gl.uniformMatrix3fv(u.turn, false, [m[0][0], m[1][0], m[2][0], m[0][1], m[1][1], m[2][1], m[0][2], m[1][2], m[2][2]]);
        gl.uniform4f(u.fit, 2*R/W, 2*R/H, 1 - 2*level, 0);
        gl.uniform1f(u.t, t); gl.uniform1f(u.solid, solid); gl.uniform1f(u.px, Math.max(.8, W/420)); gl.uniform1f(u.tiles, tiles);
        gl.uniform2f(u.size, W, H); gl.uniform3f(u.paper, ...(o.ground ? [.976, .863, .514] : [.984, .976, .953]));
        gl.uniform1f(u.pick, o.pick === null || o.pick === undefined ? -9 : o.pick);
      }
      if (u.mode) gl.uniform1f(u.mode, mode);
      gl.bindBuffer(gl.ARRAY_BUFFER, part.b);
      let at = 0;
      for (const [q, n] of k.at) { gl.enableVertexAttribArray(q); gl.vertexAttribPointer(q, n, gl.FLOAT, false, k.step, at); at += 4*n; }
      gl.drawArrays(gl.TRIANGLES, 0, part.n);
      for (const [q] of k.at) gl.disableVertexAttribArray(q);
    }
    if (tiles) go(G.tile, 1);
    go(G.line, 1); go(G.dot, 1);
    if (!G.marked) go(G.kept, 1);
    // Once a sheet is nearly closed only its near side should show, still a little transparent.
    if (solid > .3) { gl.colorMask(false, false, false, false); go(G.tile, 2); gl.colorMask(true, true, true, true); }
    gl.depthMask(false);
    if (tiles) { go(G.tile, 0); go(G.line, 0); }
    gl.disable(gl.DEPTH_TEST);
    if (G.marked) go(G.kept, 1);
    go(G.mark, 1);
    c.drawImage(screen, 0, screen.height - H, W, H, 0, 0, W, H);
  }
  // Places on the canvas, needed only to tell which dot a reader points at.
  function where(W, H, s, o) {
    const m = turnOf(o.yaw, o.pitch), R = Math.min(W, H)*(o.scale || .46), t = o.t || 0;
    return s.now.p.map((p, i) => {
      const x = p.map((v, k) => v + t*(s.next.p[i][k] - v)), q = m.map(r => r[0]*x[0] + r[1]*x[1] + r[2]*x[2]), f = 3.6/(3.6 + q[2]);
      return [W/2 + R*q[0]*f, H*(o.level || .5) - R*q[1]*f];
    });
  }
  function ready(s) { if (open() && !s.gpu) { upload(s); s.used = ++age; } }
  return {draw, scene, where, ready, find: (n, l) => study(n, l).q, closed: (n, l) => study(n, l).closed};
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
    new ResizeObserver(() => this.fit()).observe(box);
    this.fit();
  }
  panel(d) {
    const el = document.createElement('div');
    el.className = 'film-panel';
    el.innerHTML = '<strong></strong><canvas tabindex="0" role="img"></canvas><span></span>';
    this.box.firstChild.append(el);
    el.firstChild.textContent = d.title;
    const p = {d, el, canvas: el.children[1], note: el.lastChild, yaw: .6, pitch: Number(this.box.dataset.pitch) || .62, drag: null, pick: null};
    p.canvas.setAttribute('aria-label', d.title + '. ' + d.f.length + ' recorded moments.');
    if (d.kind === 'grid') { p.cells = []; return p; }
    unpack(d);
    p.scenes = [];
    const c = p.canvas;
    c.onpointerdown = e => { p.drag = [e.clientX, e.clientY, p.yaw, p.pitch]; c.setPointerCapture(e.pointerId); };
    c.onpointermove = e => {
      if (p.drag) {
        p.yaw = p.drag[2] - (e.clientX - p.drag[0])/110;
        p.pitch = Math.max(-1.5, Math.min(1.5, p.drag[3] + (e.clientY - p.drag[1])/140));
      } else {
        const r = c.getBoundingClientRect(), x = (e.clientX - r.left)*c.width/r.width, y = (e.clientY - r.top)*c.height/r.height;
        let best = null, dist = (c.width/18)**2;
        Net.where(c.width, c.height, this.scene(p, Math.floor(this.at + 1e-6)), this.pose(p)).forEach((q, i) => { const v = (q[0]-x)**2 + (q[1]-y)**2; if (v < dist) { dist = v; best = i; } });
        p.pick = best;
        this.tell(p);
      }
      this.paint();
    };
    c.onpointerup = c.onpointercancel = () => { p.drag = null; };
    c.onpointerleave = () => { p.pick = null; this.read.textContent = this.hint; if (!this.play) this.paint(); };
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
  scene(p, k) {
    const i = Math.min(p.d.f.length - 1, k);
    return p.scenes[i] || (p.scenes[i] = Net.scene(p.d.f[i], p.d.f[Math.min(p.d.f.length - 1, i+1)], p.d.kind));
  }
  pose(p) {
    // Between two recorded moments the dots glide and links fade in or out. Signs change at the moment itself.
    const at = Math.min(this.data.labels.length - 1, this.at), k = Math.floor(at + 1e-6), glide = Math.max(0, Math.min(1, (at - k - .25)/.75));
    const cover = this.box.dataset.ground === '1';
    return {yaw: p.yaw, pitch: p.pitch, t: glide*glide*(3 - 2*glide), view: this.view, pick: p.pick, ground: cover, level: cover ? .47 : .5, scale: cover ? .42 : .47};
  }
  fit() {
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    for (const p of this.panels) {
      const W = Math.round((p.canvas.clientWidth || 300)*dpr);
      if (p.canvas.width !== W) { p.canvas.width = W; p.canvas.height = Math.round(W*(p.d.kind === 'grid' ? 1 : .86)); p.shown = -1; }
    }
    this.paint();
  }
  paint() {
    const last = this.data.labels.length - 1, at = Math.min(last, this.at), k = Math.floor(at + 1e-6);
    const words = this.play + '|' + k + '|' + this.view;
    if (this.words !== words) {
      // Text and buttons are touched only when they change. That keeps the page out of the way of the picture.
      this.words = words;
      this.button.textContent = this.play ? 'Pause' : 'Play';
      this.label.textContent = this.data.labels[k];
      this.box.querySelectorAll('[data-view]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === this.view)));
      for (const p of this.panels) p.note.textContent = p.d.f[Math.min(p.d.f.length - 1, k)].s;
    }
    if (Math.abs(this.range.value - at) > last/250) this.range.value = at;
    for (const p of this.panels) {
      const c = p.ink || (p.ink = p.canvas.getContext('2d'));
      if (p.d.kind === 'grid') this.cells(c, p, Math.min(p.d.f.length - 1, k));
      else Net.draw(c, p.canvas.width, p.canvas.height, this.scene(p, k), this.pose(p));
    }
  }
  cells(c, p, i) {
    if (p.shown === i) return;
    p.shown = i;
    const n = p.d.side, W = p.canvas.width;
    if (!p.cells[i]) {
      const small = document.createElement('canvas');
      small.width = small.height = n;
      const pen = small.getContext('2d'), im = pen.createImageData(n, n), [live, diff] = [p.d.f[i].a, p.d.f[i].d].map(v => atob(v));
      for (let q = 0; q < n*n; q++) {
        const bit = a => (a.charCodeAt(q >> 3) >> (7 - (q & 7))) & 1, v = bit(diff) ? [214, 51, 138] : bit(live) ? [27, 26, 24] : [251, 249, 243];
        im.data.set([...v, 255], 4*q);
      }
      pen.putImageData(im, 0, 0);
      p.cells[i] = small;
    }
    c.imageSmoothingEnabled = false;
    c.drawImage(p.cells[i], 0, 0, W, W);
    c.strokeStyle = Ink.ink; c.lineWidth = 2; c.strokeRect(1, 1, W-2, W-2);
  }
  // Bound idle uploads. Loading an entire long film can evict its own next frame.
  prepare() {
    const current = Math.floor(this.at + 1e-6);
    if (this.busy || this.prepared === current || !this.play) return;
    this.busy = true;
    const wait = window.requestIdleCallback || (f => setTimeout(() => f({timeRemaining: () => 6}), 60));
    const step = spare => {
      if (!this.shown || !this.play) { this.busy = false; return; }
      const k = Math.floor(this.at + 1e-6), last = this.data.labels.length;
      do {
        let next = null;
        for (let d = 0; d < Math.min(4, last) && !next; d++) next = this.panels.map(p => p.scenes && this.scene(p, (k + d)%last)).find(q => q && !q.gpu);
        if (!next) { this.prepared = k; this.busy = false; return; }
        Net.ready(next);
        if (!next.gpu) { this.prepared = k; this.busy = false; return; }
      } while (spare.timeRemaining() > 9);
      wait(step);
    };
    wait(step);
  }
  tick(dt) {
    if (!this.shown || !this.play) return;
    const busy = this.panels.some(p => p.drag);
    if (this.play && !busy) {
      const last = this.data.labels.length - 1;
      if (this.at >= last) { this.hold += dt; if (this.hold > 3.2) { this.at = 0; this.hold = 0; } }
      else this.at = Math.min(last, this.at + dt*this.speed);
    }
    if (!Calm) for (const p of this.panels) if (!p.drag && p.pick === null) p.yaw += .2*dt;
    this.paint();
    if (this.panels[0].scenes) this.prepare();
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
    const dt = Math.min(.05, (now - last)/1000 || 0);
    last = now;
    films.forEach(f => f.tick(dt));
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
