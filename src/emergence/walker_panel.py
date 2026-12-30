"""Recorded paths of the walker that starts in slot five, under two offer orders."""
import json

import numpy as np

ARMS = ("FIX", "ALT")


def walker_panel(root):
    folder = root / "results/EXP-070h"
    runs = json.loads((folder / "summary.json").read_text(encoding="utf-8"))["runs"]
    if len(runs) != 64:
        raise ValueError("Incomplete walker study")
    out = {n: {arm: [] for arm in ARMS} for n in ("36", "48")}
    for run in sorted(runs, key=lambda r: r["seed"]):
        with np.load(folder / f'{run["n"]}_{run["seed"]}_{run["arm"]}.npz', allow_pickle=False) as z:
            ids, swaps = z["ids"][65:], z["swaps"][-1]
        last = list(ids[-1])
        # Round 75 offers odd edges first under FIX and even edges first under ALT.
        for parity in ((1, 0) if run["arm"] == "FIX" else (0, 1)):
            for i in range(parity, len(last) - 1, 2):
                if swaps[i]:
                    last[i], last[i+1] = last[i+1], last[i]
        path = [list(row).index(ids[0, 5]) for row in [*ids, last]]
        arrival = run["first"][5]
        # A visit in the middle of a round can end before the round does.
        if path[0] != 5 or (0 in path and (arrival is None or path.index(0) + 65 < arrival)):
            raise ValueError(f"Inconsistent path {run['n']} {run['seed']} {run['arm']}")
        out[str(run["n"])][run["arm"]].append(dict(path=path, arrival=arrival))
    return out


WALKER_HTML = """
  <section class="figure" id="walker">
    <div class="fig-kicker">Figure 2h · The exchange order in the full simulation</div>
    <h3 style="margin-top:0">Does the fixed order still help?</h3>
    <p class="sec-lead">Each line follows one copy of a network that began in slot five. Slot zero is the target.
      The calculation above favored a fixed order. Here the energies of the simulated networks decide whether a trade goes through,
      and each order brought the same number of copies to the target.</p>
    <div class="controls">
      <label>Size <select id="walkerN" onchange="drawWalker(true)">
        <option value="36">36 dots</option><option value="48" selected>48 dots</option></select></label>
      <button type="button" id="walkerPlay" onclick="walker.play=!walker.play;drawWalker(true)">Pause</button>
      <label>Round <input type="range" min="0" max="10" value="0" id="walkerStep"
        oninput="walker.play=false; walker.at=Number(this.value); drawWalker(true)"></label>
      <span id="walkerRound"></span>
    </div>
    <div class="fig-stage">
      <svg id="walkerChart" viewBox="0 0 510 280" style="width:min(100%,560px);height:auto" role="img"
        aria-label="Paths of sixteen copies per offer order, from slot five toward slot zero"></svg>
      <div class="fig-aside">
        <h3 id="walkerTitle"></h3>
        <p id="walkerFIX" style="color:#1C8FCB"></p>
        <p id="walkerALT" style="color:#D6338A"></p>
        <p>Over both sizes, 4 of 32 copies arrived under each order. Only about one offer in four was accepted.
          At that rate the calculation itself predicts a difference of only about one percentage point.
          Thirty-two pairs are too few to detect that, so this does not show that the orders work equally well.</p>
        <div class="source-links"><a href="notebook/081.html">Read the findings ↗</a>
          <a id="walkerRead">Recorded runs ↗</a></div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2h.</b> Bold lines have reached slot zero by the round shown. Lines are shifted slightly
      so that they stay visible where they overlap. Height shows the slot. It does not measure physical distance.</div>
  </section>
"""


WALKER_JS = r"""
const walker = {at:stage.calm?10:0,play:!stage.calm,frame:-1};
function drawWalker(force=false) {
  const el=id=>document.getElementById(id);
  const t=Math.min(10,Math.floor(walker.at));
  if (!force && t===walker.frame) return;
  walker.frame=t;
  const n=el('walkerN').value||'48', slots=n==='36'?7:8;
  el('walkerStep').value=String(t);
  el('walkerRound').textContent=t?'after round '+(65+t):'before the first trade';
  el('walkerPlay').textContent=walker.play?'Pause':'Play';
  el('walkerTitle').textContent=t?'After round '+(65+t):'All start in slot five';
  const y=s=>44+s*206/(slots-1);
  let svg='<g font-family="Segoe UI, sans-serif" font-size="13" fill="#534d44">';
  [['FIX','Fixed order','#1C8FCB'],['ALT','Changing order','#D6338A']].forEach(([arm,name,color],a)=>{
    const x=i=>40+a*244+i*20;
    svg+='<text x="'+(x(5))+'" y="18" text-anchor="middle" font-size="15" fill="'+color+'">'+name+'</text>';
    for (let s=0;s<slots;s++) {
      svg+='<path stroke="'+(s?'#dfd5c1':'#1c1a17')+'" d="M'+x(0)+' '+y(s)+'h200"/>';
      if (!a) svg+='<text x="28" y="'+(y(s)+4)+'" text-anchor="end">'+s+'</text>';
    }
    let hits=0;
    DATA.walker[n][arm].forEach((run,j)=>{
      const done=run.arrival!==null && run.arrival<=65+t;
      hits+=Number(done);
      const shift=(j-7.5)*.8, points=run.path.slice(0,t+1).map((s,i)=>x(i)+','+(y(s)+shift).toFixed(1));
      svg+='<polyline fill="none" stroke="'+color+'" stroke-width="'+(done?2.6:1)+'" opacity="'+(done?1:.45)+'" points="'+points.join(' ')+'"/>';
      svg+='<circle fill="'+color+'" r="'+(done?3.6:2)+'" cx="'+x(t)+'" cy="'+(y(run.path[t])+shift).toFixed(1)+'"/>';
    });
    el('walker'+arm).textContent=name+' · '+hits+' of 16 arrived';
  });
  el('walkerChart').innerHTML=svg+'</g>';
}
document.getElementById('walkerRead').href=(window.location && window.location.protocol==='file:'?'../':GH+'/blob/main/')+'results/EXP-070h/summary.json';
drawWalker(true);
"""
