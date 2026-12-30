"""Frame-by-frame qualification of the target slot for the full final stage."""
import json


def occupancy_panel(root):
    data = json.loads((root / "results/EXP-070d/summary.json").read_text(encoding="utf-8"))
    rows = {}
    for run in data["runs"]:
        key = (run["n"], run["seed"], run["arm"])
        if key in rows:
            raise ValueError(f"Duplicate row {key}")
        before, after = run["pre"], run["post"]
        if (len(before) != 10 or len(after) != 10 or set(before + after) - {0, 1}
                or sum(after) != run["count"] or (run["arm"] == "off" and before != after)):
            raise ValueError(f"Invalid frame history {key}")
        rows[key] = [before, after]
    if len(rows) != 48:
        raise ValueError("Incomplete final-stage data")
    return {str(n): [[rows[n, j, arm] for arm in ("alt", "off")] for j in range(8, 20)]
            for n in (36, 48)}


OCCUPANCY_HTML = """
  <section class="figure" id="occupancy">
    <div class="fig-kicker">Figure 2f · The last ten rounds</div>
    <h3 style="margin-top:0">How long do both sign checks hold?</h3>
    <p class="sec-lead">Read one row across to follow a pair of runs from the same start.
      A blue or red square means equal numbers of plus and minus signs and no link between like signs.
      Both runs use the same number of steps. Only the left group can exchange networks.</p>
    <div class="controls">
      <label>Size <select id="timeN" onchange="drawTime(true)">
        <option value="36">36 dots</option><option value="48">48 dots</option>
      </select></label>
      <label>Measure <select id="timePhase" onchange="drawTime(true)">
        <option value="1">After the exchange step</option><option value="0">Before the exchange step</option>
      </select></label>
      <button type="button" id="timePlay" onclick="timing.play=!timing.play;drawTime(true)">Pause</button>
      <label>Round <input type="range" min="66" max="75" value="66" id="timeStep"
        oninput="timing.play=false; timing.at=Number(this.value)-66; drawTime(true)"></label>
      <span id="timeRound"></span>
    </div>
    <div class="fig-stage">
      <svg id="timeChart" viewBox="0 0 510 324" style="width:min(100%,560px);height:auto" role="img"
        aria-label="Twelve matched starts with ten rounds per group. Blue or red squares indicate both checks passed."></svg>
      <div class="fig-aside">
        <h3 id="timeHeading"></h3>
        <p id="timeScore"></p><p id="timePairs"></p>
        <p>Each row counts once in the final test. Compare the number of colored squares on its two sides.
          Empty outlines mark rounds that have yet to play.</p>
        <div class="source-links"><a href="notebook/077.html">Results for all 24 starts ↗</a>
          <a id="timeRead">Recorded sequences ↗</a></div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2f.</b> Only the observations after the exchange step count in the test.
      The other view shows the same slot just before that step. Gray squares mark a failed check.
      Changes between measurements can go unseen.</div>
  </section>
"""


OCCUPANCY_JS = r"""
const timing = {at: stage.calm ? 9 : 0, play: !stage.calm, frame:-1};
function drawTime(force=false) {
  const el = id => document.getElementById(id);
  const t = Math.min(9,Math.floor(timing.at));
  if (!force && t === timing.frame) return;
  timing.frame = t;
  const phase = el('timePhase').value === '0' ? 0 : 1;
  const rows = DATA.occupancy[el('timeN').value || '36'];
  el('timeStep').value = String(t+66);
  el('timeRound').textContent = (66+t)+' / 75';
  el('timePlay').textContent = timing.play?'Pause':'Play';
  el('timeHeading').textContent = 'Round '+(66+t)+' · '+(phase?'after':'before')+' exchange';
  let svg = '<g font-family="Segoe UI, sans-serif" font-size="13" fill="#534d44" text-anchor="middle">';
  svg += '<text x="24" y="21">Start</text>';
  for (let a=0;a<2;a++) {
    svg+='<text x="'+(149+240*a)+'" y="21" font-size="16" fill="'+(a?'#c83e2b':'#1b4d89')+'">'+
      (a?'Exchanges off':'Alternating exchanges')+'</text>';
    for (let r=0;r<10;r++) svg+='<text x="'+(50+22*r+240*a)+'" y="44" font-weight="'+
      (r===t?'bold':'normal')+'">'+(66+r)+'</text>';
  }
  let wins=0, losses=0;
  const current = [0,0];
  rows.forEach((pair,j)=>{
    const y = 55+22*j;
    svg+='<text x="21" y="'+(y+13)+'">'+(8+j)+'</text>';
    const counts = [0,0];
    for (let a=0;a<2;a++) {
      current[a] += pair[a][phase][t];
      pair[a][phase].forEach((value,r)=>{
        const fill = r>t?'none':value?(a?'#c83e2b':'#1b4d89'):'#d5ccc0';
        if (r<=t) counts[a]+=value;
        svg+='<rect x="'+(42+22*r+240*a)+'" y="'+y+'" width="16" height="16" fill="'+fill+
          '" stroke="'+(r===t?'#1c1a17':'#e4dbcb')+'"/>';
      });
    }
    wins += Number(counts[0]>counts[1]);
    losses += Number(counts[0]<counts[1]);
  });
  el('timeChart').innerHTML = svg+'</g>';
  el('timeScore').textContent = 'Both checks hold in '+current[0]+' of 12 runs with exchanges and '+
    current[1]+' of 12 without them in this round.';
  el('timePairs').textContent = 'Through this round, exchanges lead in '+wins+' pairs, trail in '+
    losses+' and tie in '+(12-wins-losses)+'.';
}
document.getElementById('timeRead').href = (window.location && window.location.protocol === 'file:' ? '../' : GH+'/blob/main/')+'results/EXP-070d/summary.json';
drawTime(true);
"""
