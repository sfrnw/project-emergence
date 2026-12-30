"""First visits from an exact, energy-free scheduling control."""
from fractions import Fraction
import json


def passage_panel(root):
    data = json.loads((root / "results/EXP-070g/summary.json").read_text(encoding="utf-8"))
    grid = {}
    for row in data["rows"]:
        key = f'{row["k"]}:{row["p"]}:{row["order"]}:{row["start"]}'
        values = list(map(Fraction, row["cdf"]))
        if (key in grid or len(values) != 10 or values != sorted(values)
                or values[0] < 0 or values[-1] > 1):
            raise ValueError(f"Bad first-visit record {key}")
        grid[key] = [float(v) for v in values]
    if len(grid) != 130:
        raise ValueError("Incomplete first-visit table")
    return grid


PASSAGE_HTML = """
  <section class="figure" id="passage">
    <div class="fig-kicker">Figure 2g · The exchange order on its own</div>
    <h3 style="margin-top:0">Can more trades make it harder to arrive?</h3>
    <p class="sec-lead">Follow a single label in a line of slots. It succeeds as soon as it reaches
      slot zero. Every neighboring pair gets one chance to trade per round, with the same probability
      for everyone. Here the order of offers is the only difference between the two rules.</p>
    <div class="controls">
      <label>Slots <select id="passN" onchange="drawPass(true)">
        <option>7</option><option>8</option></select></label>
      <label>Start <select id="passStart" onchange="drawPass(true)">
        <option>1</option><option>2</option><option>3</option><option>4</option>
        <option selected>5</option><option>6</option><option id="passLast" disabled>7</option>
      </select></label>
      <label>Chance per trade <select id="passP" onchange="drawPass(true)">
        <option value="0">0%</option><option value="1/5">20%</option><option value="1/2">50%</option>
        <option value="4/5" selected>80%</option><option value="1">100%</option>
      </select></label>
      <button type="button" id="passPlay" onclick="passage.play=!passage.play;drawPass(true)">Pause</button>
      <label>Round <input type="range" min="1" max="10" value="1" id="passStep"
        oninput="passage.play=false; passage.at=Number(this.value)-1; drawPass(true)"></label>
      <span id="passRound"></span>
    </div>
    <div class="fig-stage">
      <svg id="passChart" viewBox="0 0 510 280" style="width:min(100%,560px);height:auto" role="img"
        aria-label="Chance of having reached slot zero by each round for fixed and alternating orders"></svg>
      <div class="fig-aside">
        <h3 id="passTitle"></h3>
        <p id="passFixed" style="color:#1B4D89"></p>
        <p id="passAlt" style="color:#C83E2B"></p>
        <p>Both rules begin by offering trades to slots 1 and 2, then to 0 and 1.
          The fixed order repeats that pattern. The alternating order reverses it every other round.</p>
        <div class="source-links"><a href="notebook/080.html">Read the findings ↗</a>
          <a id="passRead">Exact fractions ↗</a></div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2g.</b> Dots give calculated probabilities by round.
      A visit counts even if the label later leaves. This control leaves out networks, energies and signs.
      The moving chart reveals the exact table one round at a time.</div>
  </section>
"""


PASSAGE_JS = r"""
const passage = {at:stage.calm?9:0,play:!stage.calm,frame:-1};
function drawPass(force=false) {
  const el=id=>document.getElementById(id);
  const t=Math.min(9,Math.floor(passage.at));
  if (!force && t===passage.frame) return;
  passage.frame=t;
  const n=Number(el('passN').value||7), p=el('passP').value||'4/5';
  const start=Math.min(n-1,Number(el('passStart').value||5));
  el('passLast').disabled=n===7;
  el('passStart').value=String(start);
  el('passStep').value=String(t+1);
  el('passRound').textContent=(t+1)+' / 10';
  el('passPlay').textContent=passage.play?'Pause':'Play';
  el('passTitle').textContent='Chance of arrival by round '+(t+1);
  const x=i=>58+46*i, y=v=>234-210*v;
  let svg='<g font-family="Segoe UI, sans-serif" font-size="13" fill="#534d44">';
  for (const v of [0,.25,.5,.75,1]) {
    svg+='<path stroke="#dfd5c1" d="M56 '+y(v)+'h420"/><text text-anchor="end" x="46" y="'+(y(v)+4)+'">'+(v*100)+'%</text>';
  }
  for (let r=0;r<10;r++) svg+='<text x="'+x(r)+'" text-anchor="middle" y="259">'+(r+1)+'</text>';
  for (const [mode,color,name,id] of [['FIX','#1B4D89','Fixed','passFixed'],['ALT','#C83E2B','Alternating','passAlt']]) {
    const values=DATA.passage[[n,p,mode,start].join(':')].slice(0,t+1);
    el(id).textContent=name+' order · '+(100*values[t]).toFixed(2)+'%';
    svg+='<polyline stroke="'+color+'" stroke-width="2.4" points="'+values.map((v,i)=>x(i)+','+y(v)).join(' ')+'" fill="none"/>';
    values.forEach((v,i)=>{svg+='<circle fill="'+color+'" cx="'+x(i)+'" cy="'+y(v)+'" r="'+(mode==='FIX'?5:3)+'"/>';});
  }
  el('passChart').innerHTML=svg+'</g>';
}
document.getElementById('passRead').href=(window.location && window.location.protocol==='file:'?'../':GH+'/blob/main/')+'results/EXP-070g/summary.json';
drawPass(true);
"""
