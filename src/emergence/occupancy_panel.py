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


def crossed_panel(root):
    data = json.loads((root / "results/EXP-070e/summary.json").read_text(encoding="utf-8"))
    rows = {}
    for run in data["runs"]:
        key = (run["n"], run["seed"], run["arm"])
        post = run["post"]
        if (key in rows or len(post) != 10 or set(post) - {0, 1}
                or sum(post) != run["count"]):
            raise ValueError(f"Bad factorial row {key}")
        rows[key] = post
    if len(rows) != 96:
        raise ValueError("Incomplete factorial data")
    return {str(n): [{arm: rows[n, j, arm] for arm in ("AA", "AO", "OA", "OO")}
                     for j in range(20, 32)] for n in (36, 48)}


def marked_panel(root):
    data = json.loads((root / "results/EXP-070f/summary.json").read_text(encoding="utf-8"))
    rows = {(r["n"], r["seed"], r["arm"]): r for r in data["runs"]}
    if len(rows) != len(data["runs"]) or len(rows) != 64:
        raise ValueError("Incomplete marked histories")
    result = {}
    for n in (36, 48):
        group = []
        for j in range(32, 48):
            a, b = rows[n,j,"OA"], rows[n,j,"OO"]
            if a["eligible"] != b["eligible"] or a["marked"] != b["marked"]:
                raise ValueError("Mismatched pre-offer selection")
            if any(len(r["post"]) != 10 or sum(r["post"]) != r["count"] for r in (a, b)):
                raise ValueError("Bad status history")
            trace = [int(i in a["marked"]) for i in a["occupants"]]
            if sum(v*t for v,t in zip(a["post"],trace)) != a["marked_count"]:
                raise ValueError("Bad marked occupancy")
            group.append(dict(eligible=a["eligible"], trace=trace, OA=a["post"], OO=b["post"]))
        result[str(n)] = group
    return result


OCCUPANCY_HTML = """
  <section class="figure" id="occupancy">
    <div class="fig-kicker" id="crossed" style="scroll-margin-top:100px">Figure 2f · The last ten rounds</div>
    <h3 style="margin-top:0">How long do both sign checks hold?</h3>
    <p class="sec-lead">Read one row across to follow a pair of runs from the same start.
      A blue or red square means equal numbers of plus and minus signs and no link between like signs.
      Both runs use the same number of steps. In the follow-up we switch exchanges on or off
      separately during the first 65 rounds and the last ten.</p>
    <div class="controls" id="marked" style="scroll-margin-top:220px">
      <label>Compare <select id="timeStudy" onchange="drawTime(true)">
        <option value="first">Original · all rounds or none</option>
        <option value="marked">Track marked copies</option>
        <option value="AA-AO">Late effect · started on</option>
        <option value="OA-OO">Late effect · started off</option>
        <option value="AA-OA">Early effect · finished on</option>
        <option value="AO-OO">Early effect · finished off</option>
      </select></label>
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
        <p id="timeGuide">Compare the number of colored squares on each side. The follow-up test combines both comparisons for each stage.
          Empty outlines mark rounds that have yet to play.</p>
        <div class="source-links"><a id="timeStory" href="notebook/077.html">Results for all 24 starts ↗</a>
          <a id="timeRead">Recorded sequences ↗</a></div>
      </div>
    </div>
    <div class="fig-cap"><b>Fig. 2f.</b> Only the observations after the exchange step count in the test.
      The original study also shows the same slot before that step. Gray squares mark a failed check.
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
  const view = el('timeStudy').value || 'first';
  const follow = view !== 'first', n = el('timeN').value || '36';
  el('timePhase').disabled = follow;
  if (follow) el('timePhase').value = '1';
  const phase = el('timePhase').value === '0' ? 0 : 1;
  const marked = view === 'marked';
  const arms = marked ? ['OA','OO'] : view.split('-');
  const names = {AA:'On throughout', AO:'Early only', OA:'Late only', OO:'Off throughout'};
  const labels = follow ? arms.map(k=>names[k]) : ['Exchanges on','Exchanges off'];
  const series = marked ? DATA.marked[n] : DATA.crossed[n];
  const rows = follow ? series.map(row=>arms.map(k=>[null,row[k]])) : DATA.occupancy[n];
  el('timeChart').setAttribute?.('viewBox',marked?'0 0 510 412':'0 0 510 324');
  el('timeChart').setAttribute?.('aria-label',(marked?'Sixteen':'Twelve')+' matched starts. Colored squares mark passing rounds.');
  el('timeGuide').textContent = marked ?
    'Stars show the pairs selected before the first exchange. Only these enter the counts. Gold dots identify copies that passed both checks at the start of round 66 after local updates. Gray with a dot means the copy no longer passes.' :
    'Compare the number of colored squares on each side. The follow-up test combines both comparisons for each stage. Empty outlines mark rounds that have yet to play.';
  el('timeStory').textContent = marked?'Results for all 32 starts ↗':'Results for all 24 starts ↗';
  el('timeStory').href = marked?'notebook/079.html':follow?'notebook/078.html':'notebook/077.html';
  el('timeRead').href = (window.location && window.location.protocol === 'file:' ? '../' : GH+'/blob/main/')+'results/EXP-070'+(marked?'f':follow?'e':'d')+'/summary.json';
  el('timeStep').value = String(t+66);
  el('timeRound').textContent = (66+t)+' / 75';
  el('timePlay').textContent = timing.play?'Pause':'Play';
  el('timeHeading').textContent = 'Round '+(66+t)+' · '+(phase?'after':'before')+' exchange';
  let svg = '<g font-family="Segoe UI, sans-serif" font-size="13" fill="#534d44" text-anchor="middle">';
  svg += '<text x="24" y="21">Start</text>';
  for (let a=0;a<2;a++) {
    svg+='<text x="'+(149+240*a)+'" y="21" font-size="16" fill="'+(a?'#c83e2b':'#1b4d89')+'">'+
      labels[a]+'</text>';
    for (let r=0;r<10;r++) svg+='<text x="'+(50+22*r+240*a)+'" y="44" font-weight="'+
      (r===t?'bold':'normal')+'">'+(66+r)+'</text>';
  }
  let wins=0, losses=0, total=0;
  const current = [0,0];
  rows.forEach((pair,j)=>{
    const y = 55+22*j;
    const included = !marked || series[j].eligible;
    total += Number(included);
    svg+='<text x="21" y="'+(y+13)+'">'+((marked?32:follow?20:8)+j)+(marked && included?'*':'')+'</text>';
    const counts = [0,0];
    for (let a=0;a<2;a++) {
      if (included) current[a] += pair[a][phase][t];
      pair[a][phase].forEach((value,r)=>{
        const fill = r>t?'none':value?(a?'#c83e2b':'#1b4d89'):'#d5ccc0';
        if (r<=t) counts[a]+=value;
        svg+='<rect x="'+(42+22*r+240*a)+'" y="'+y+'" width="16" height="16" fill="'+fill+
          '" stroke="'+(r===t?'#1c1a17':'#e4dbcb')+'"/>';
        if (marked && a===0 && r<=t && series[j].trace[r]) {
          svg+='<circle cx="'+(50+22*r)+'" cy="'+(y+8)+'" r="3.6" fill="#ecaf35" stroke="#67461b" stroke-width=".7"/>';
        }
      });
    }
    if (!included) return;
    wins += Number(counts[0]>counts[1]);
    losses += Number(counts[0]<counts[1]);
  });
  el('timeChart').innerHTML = svg+'</g>';
  el('timeScore').textContent = 'Both checks hold in '+current[0]+' of '+total+' runs on the left and '+
    current[1]+' of '+total+' on the right in this round.';
  el('timePairs').textContent = 'Through this round, the runs on the left lead in '+wins+' pairs, trail in '+
    losses+' and tie in '+(total-wins-losses)+'.';
}
function chooseTime() {
  const view = document.getElementById('timeStudy');
  if (window.location && window.location.hash === '#marked') view.value = 'marked';
  if (window.location && window.location.hash === '#crossed') view.value = 'AA-AO';
  if (window.location && window.location.hash === '#occupancy') view.value = 'first';
  drawTime(true);
}
if (window.addEventListener) window.addEventListener('hashchange', chooseTime);
chooseTime();
"""
