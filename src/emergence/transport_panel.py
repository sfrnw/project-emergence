"""Show the saved positions by slot, not a spatial embedding of the networks."""
import json
import numpy as np


def transport_panel(root, study="070b"):
    follow = study == "070c"
    arms = {"alt", "fix", "off"} if follow else {"on", "off"}
    folder = root / f"results/EXP-{study}"
    rows = json.loads((folder / "summary.json").read_text(encoding="utf-8"))["runs"]
    series = {}
    for row in rows:
        n, j, arm = row["n"], row["seed"], row["arm"]
        with np.load(folder / f"{n}_{j}_{arm}.npz") as z:
            fields = {name: z[name] for name in ("ids", "swaps", "M", "F", "W")}
        k = fields["ids"].shape[1]
        ids = list(range(k))
        frames = []
        seen_cold, returning = {0}, set()
        trips = 0
        for r, swaps in enumerate(fields["swaps"]):
            if ids != fields["ids"][r].tolist():
                raise ValueError("Broken walker path")
            order = list(range(k))
            first = 0 if arm == "fix" else r % 2
            for par in (first, 1 - first):
                for i in range(par, k - 1, 2):
                    if swaps[i]:
                        order[i], order[i+1] = order[i+1], order[i]
            ids = [ids[i] for i in order]
            if ids[-1] in seen_cold:
                returning.add(ids[-1])
            if ids[0] in returning:
                trips += 1
                returning.remove(ids[0])
            seen_cold.add(ids[0])
            m, f, w = (int(fields[name][r, order[0]]) for name in ("M", "F", "W"))
            delivery = order[0] != 0 and m == f == 0 and w <= 8
            if follow:
                incoming = order[0] != 0 and m == f == 0
                repair = incoming and (fields["M"][r, 0] != 0 or fields["F"][r, 0] != 0)
                frames.append([ids, m, int(incoming), f, int(repair), trips])
            else:
                frames.append([ids, m, int(delivery)])
        if (len(frames) != 75 or m != row["final_M"]
                or trips != row["trips"]
                or (follow and (sum(x[2] for x in frames) != row["arrivals"]
                                or sum(x[4] for x in frames) != row["repairs"]
                                or f != row["final_F"]))
                or (not follow and any(x[2] for x in frames) != row["delivery"])):
            raise ValueError("Inconsistent replay")
        series.setdefault(f"{n}_{j}", {})[arm] = frames
    if len(series) != 16 or any(set(p) != arms for p in series.values()):
        raise ValueError("Incomplete pairs")
    return series


TRANSPORT_HTML = """
  <section class="figure" id="transport">
    <div class="fig-kicker" id="orders" style="scroll-margin-top:100px">Figure 2e · A race with equal numbers of steps</div>
    <h3 style="margin-top:0">Can exchanging networks help the signs balance?</h3>
    <p class="sec-lead">Each dot carries a plus or minus sign. A perfect balance gives zero when you
      add them up. Each comparison starts with identical copies. We score the top slot, where links
      between like signs cost the most. The follow-up changes the order in which neighbors can trade.
      The fixed rule starts each round with the top pair. The alternating rule starts one slot
      lower every other round.</p>
    <div class="controls">
      <label>Show <select id="walkArm" onchange="drawWalk(true)">
        <option value="on">First study · exchange</option>
        <option value="alt">Follow-up · alternating order</option>
        <option value="fix">Follow-up · fixed order</option></select></label>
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
        aria-label="Slot occupied after each round, with exchange enabled. Cyan follows the network that started in the top slot."></svg>
      <div class="fig-aside">
        <h3>Sum of signs in the top slot</h3>
        <p id="walkOn"></p><p id="walkOther" hidden></p><p id="walkOff"></p>
        <p id="walkArrival"></p>
        <p id="walkKey"></p>
        <div class="source-links"><a id="walkStory" href="notebook/075.html">Results for all starts ↗</a>
          <a id="walkRead">Check the measurements ↗</a></div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2e.</b> Each line joins recorded positions after a round.
      Cyan follows the copy that started at the top. With exchanges disabled, copies stay put
      while signs and links can change. Start numbers refer to different networks across studies.</div>
  </section>
"""


TRANSPORT_JS = r"""
const walk = {at: 0, play: !stage.calm, frame: -1};
function drawWalk(force=false) {
  const el = id => document.getElementById(id);
  const t = Math.min(74, Math.floor(walk.at));
  if (!force && t === walk.frame) return;
  walk.frame = t;
  const arm = el('walkArm').value || 'on', follow = arm !== 'on';
  const pair = (follow ? DATA.orders : DATA.transport)[(el('walkN').value || '36')+'_'+(el('walkSeed').value || '0')];
  const frames = pair[arm].slice(0,t+1), k = frames[0][0].length;
  el('walkPlay').textContent = walk.play ? 'Pause' : 'Play';
  el('walkStep').value = String(t+1);
  el('walkRound').textContent = (t+1)+' / 75';
  el('walkOther').hidden = !follow;
  const labels = {on:'Exchange', alt:'Alternating', fix:'Fixed', off:'Disabled'};
  const compare = [[arm,'walkOn'],['off','walkOff']];
  if (follow) compare.push([arm==='alt'?'fix':'alt','walkOther']);
  for (const [name,id] of compare) {
    const [,m,,f,,trips] = pair[name][t];
    el(id).textContent = labels[name]+' · '+(m>0?'+':'')+m+(follow ?
      ' · '+f+' like-sign link'+(f===1?'':'s')+' · '+trips+' full trip'+(trips===1?'':'s') : m===0?' · balanced':' · uneven');
  }
  el('walkArrival').textContent = 'Qualifying arrivals so far · '+frames.filter(f=>f[2]).length+
    (follow?' · Repairs · '+frames.filter(f=>f[4]).length:'');
  el('walkKey').textContent = follow ?
    'Gold marks a balanced arrival with no like-sign links. Pink marks one that fixed a failed check. A full trip goes from top to bottom and back.' :
    'Gold marks an arrival with balanced signs, no like-sign links and a sum of squared deviations from four links per dot of at most four.';
  el('walkStory').href = follow ? 'notebook/076.html' : 'notebook/075.html';
  el('walkRead').href = (window.location && window.location.protocol === 'file:' ? '../' : GH+'/blob/main/')+
    'results/EXP-070'+(follow?'c':'b')+'/summary.json';
  const x = r => 54+6*r, y = i => 25+220*i/(k-1);
  let svg = '<g font-family="Segoe UI, sans-serif" font-size="14" fill="#635c51">';
  for (let i=0; i<k; i++) {
    svg += '<path stroke="#dfd5c1" d="M54 '+y(i)+'h450"/><text x="42" text-anchor="end" y="'+(y(i)+5)+'">'+(i===0?'Top':i+1)+'</text>';
  }
  for (let r=0; r<=75; r+=15) svg += '<text x="'+x(r)+'" text-anchor="middle" y="277">'+(r || 'Start')+'</text>';
  for (let id=k-1; id>=0; id--) {
    const points = [x(0)+','+y(id), ...frames.map((f,r)=>x(r+1)+','+y(f[0].indexOf(id)))];
    const c = id===0 ? '#1C8FCB' : '#9d9180';
    svg += '<polyline stroke="'+c+'" stroke-width="'+(id===0?2.8:1.2)+'" fill="none" points="'+points.join(' ')+'"/>';
    svg += '<circle cx="'+x(t+1)+'" cy="'+y(frames[t][0].indexOf(id))+'" r="4" fill="'+c+'"/>';
  }
  frames.forEach((f,i)=>{ if(f[2]) svg+='<circle cx="'+x(i+1)+'" cy="25" r="3" fill="'+(f[4]?'#D6338A':'#c98a1e')+'"/>'; });
  el('walkChart').innerHTML = svg+'</g>';
}
function chooseWalk() {
  const arm = document.getElementById('walkArm');
  if (window.location && window.location.hash === '#orders') arm.value = 'fix';
  if (window.location && window.location.hash === '#transport') arm.value = 'on';
  drawWalk(true);
}
if (window.addEventListener) window.addEventListener('hashchange', chooseWalk);
chooseWalk();
"""
