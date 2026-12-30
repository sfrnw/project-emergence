"""Show the saved positions by slot, not a spatial embedding of the networks."""
import json
import numpy as np


def transport_panel(root):
    folder = root / "results/EXP-070b"
    rows = json.loads((folder / "summary.json").read_text(encoding="utf-8"))["runs"]
    series = {}
    for row in rows:
        n, j, arm = row["n"], row["seed"], row["arm"]
        with np.load(folder / f"{n}_{j}_{arm}.npz") as z:
            fields = {name: z[name] for name in ("ids", "swaps", "M", "F", "W")}
        k = fields["ids"].shape[1]
        ids = list(range(k))
        frames = []
        for r, swaps in enumerate(fields["swaps"]):
            if ids != fields["ids"][r].tolist():
                raise ValueError("Broken walker path")
            order = list(range(k))
            for par in (r % 2, 1 - r % 2):
                for i in range(par, k - 1, 2):
                    if swaps[i]:
                        order[i], order[i+1] = order[i+1], order[i]
            ids = [ids[i] for i in order]
            m, f, w = (int(fields[name][r, order[0]]) for name in ("M", "F", "W"))
            delivery = order[0] != 0 and m == f == 0 and w <= 8
            frames.append([ids, m, int(delivery)])
        if (len(frames) != 75 or m != row["final_M"]
                or any(x[2] for x in frames) != row["delivery"]):
            raise ValueError("Inconsistent replay")
        series.setdefault(f"{n}_{j}", {})[arm] = frames
    if len(series) != 16 or any(set(p) != {"on", "off"} for p in series.values()):
        raise ValueError("Incomplete pairs")
    return series


TRANSPORT_HTML = """
  <section class="figure" id="transport">
    <div class="fig-kicker">Figure 2e · A race with equal numbers of steps</div>
    <h3 style="margin-top:0">Can exchanging networks help the signs balance?</h3>
    <p class="sec-lead">Each dot carries a plus or minus sign. A perfect balance gives zero when you
      add them up. Both runs start with identical copies. Only one run lets neighboring slots trade
      networks. We score the top slot, where links between equal signs cost the most.</p>
    <div class="controls">
      <label>Size <select id="walkN" onchange="drawWalk(true)">
        <option value="36">36 dots</option><option value="48">48 dots</option></select></label>
      <label>Start <select id="walkSeed" onchange="drawWalk(true)">
        <option>0</option><option>1</option><option>2</option><option>3</option>
        <option>4</option><option>5</option><option>6</option><option>7</option>
      </select></label>
      <button type="button" id="walkPlay" onclick="walk.play=!walk.play; drawWalk(true)">Pause</button>
      <label>Round <input type="range" min="1" max="75" value="1" id="walkStep"
        oninput="walk.play=false; walk.at=Number(this.value)-1; drawWalk(true)"></label>
      <span id="walkRound"></span>
    </div>
    <div class="fig-stage">
      <svg id="walkChart" viewBox="0 0 530 290" style="width:min(100%,575px);height:auto" role="img"
        aria-label="Slot occupied after each round, with exchange enabled. Blue follows the network that started in the top slot."></svg>
      <div class="fig-aside">
        <h3>Sum of signs in the top slot</h3>
        <p id="walkOn"></p><p id="walkOff"></p>
        <p id="walkArrival"></p>
        <p>The blue line follows the copy that began at the top. With exchanges off, every copy stays
          in its starting slot. Links and signs can still change in both runs.</p>
        <div class="source-links"><a href="notebook/075.html">Results for all 16 pairs ↗</a>
          <a id="walkRead">Check the measurements ↗</a></div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2e.</b> Each line joins recorded positions after a round.
      A gold dot marks an arrival with balanced signs, no link between like signs and a sum of
      squared deviations from four links per dot of at most four. One exchange can be enough.</div>
  </section>
"""


TRANSPORT_JS = r"""
const walk = {at: 0, play: !stage.calm, frame: -1};
function drawWalk(force=false) {
  const el = id => document.getElementById(id);
  const t = Math.min(74, Math.floor(walk.at));
  if (!force && t === walk.frame) return;
  walk.frame = t;
  const pair = DATA.transport[(el('walkN').value || '36')+'_'+(el('walkSeed').value || '0')];
  const frames = pair.on.slice(0,t+1), k = frames[0][0].length;
  el('walkPlay').textContent = walk.play ? 'Pause' : 'Play';
  el('walkStep').value = String(t+1);
  el('walkRound').textContent = (t+1)+' / 75';
  for (const [arm, id, label] of [['on','walkOn','Exchange on'],['off','walkOff','Exchange off']]) {
    const m = pair[arm][t][1];
    el(id).textContent = label+'  ·  '+(m>0?'+':'')+m+(m===0?'  ·  balanced':'  ·  uneven');
  }
  el('walkArrival').textContent = 'Qualifying arrivals so far  ·  '+frames.filter(f=>f[2]).length;
  const x = r => 54+6*r, y = i => 25+220*i/(k-1);
  let svg = '<g font-family="Segoe UI, sans-serif" font-size="14" fill="#635c51">';
  for (let i=0; i<k; i++) {
    svg += '<path stroke="#dfd5c1" d="M54 '+y(i)+'h450"/><text x="42" text-anchor="end" y="'+(y(i)+5)+'">'+(i===0?'Top':i+1)+'</text>';
  }
  for (let r=0; r<=75; r+=15) svg += '<text x="'+x(r)+'" text-anchor="middle" y="277">'+(r || 'Start')+'</text>';
  for (let id=k-1; id>=0; id--) {
    const points = [x(0)+','+y(id), ...frames.map((f,r)=>x(r+1)+','+y(f[0].indexOf(id)))];
    const c = id===0 ? '#1B4D89' : '#9d9180';
    svg += '<polyline stroke="'+c+'" stroke-width="'+(id===0?2.8:1.2)+'" fill="none" points="'+points.join(' ')+'"/>';
    svg += '<circle cx="'+x(t+1)+'" cy="'+y(frames[t][0].indexOf(id))+'" r="4" fill="'+c+'"/>';
  }
  frames.forEach((f,i)=>{ if(f[2]) svg+='<circle cx="'+x(i+1)+'" cy="25" r="3" fill="#c98a1e"/>'; });
  el('walkChart').innerHTML = svg+'</g>';
}
document.getElementById('walkRead').href = (window.location && window.location.protocol === 'file:' ? '../' : GH+'/blob/main/')+'results/EXP-070b/summary.json';
drawWalk(true);
"""
