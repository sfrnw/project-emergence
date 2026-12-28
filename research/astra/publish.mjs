// Publish the original viewers to Pages. With Chrome and FFmpeg, also film the default view.
// node research/astra/publish.mjs ["path to chrome" [ffmpeg]]
import {spawn, spawnSync} from "node:child_process";
import assert from "node:assert/strict";
import {fileURLToPath} from "node:url";
import {once} from "node:events";
import {setTimeout as delay} from "node:timers/promises";
import {mkdtempDisposableSync, writeFileSync, readFileSync, mkdirSync} from "node:fs";

const home = new URL("./", import.meta.url);
const pages = new URL("../../docs/transport/", home);
const legacy = new URL("../../docs/astra/", home);
mkdirSync(legacy, {recursive:true});
const files = {A02:"pulse.html", A03:"circuits.html", A04:"split.html"};
const names = {A02:"One bit", A03:"Circuit lengths", A04:"After the split"};
const ids = ["A02","A03","A04"];
const repo = "https://github.com/sfrnw/project-emergence/blob/main/research/astra/";
mkdirSync(pages, {recursive:true});
for (const id of ids) {
  const src = readFileSync(new URL(id+"/replay.html",home),"utf8").replaceAll("\r\n","\n");
  const links = ids.map(x=>x===id ? '<b aria-current="page">'+names[x]+'</b>' :
    '<a href="'+files[x]+'">'+names[x]+'</a>').join(" &nbsp; ")+
    ' &nbsp; <a href="../time/recovery.html">Time and reversibility</a>';
  const nav = '<nav aria-label="Replay library" style="margin-bottom:18px;padding-bottom:10px;border-bottom:2px solid #1C1A17;color:#6E685C;font:13px system-ui,sans-serif">'+
    '<a href="../" style="font-family:Georgia,serif;font-style:italic;font-weight:700;color:#1C1A17;text-decoration:none">Project <span style="color:#C83E2B;font-style:normal">Emergence</span></a> &nbsp; / &nbsp; '+links+
    ' &nbsp; / &nbsp; <a href="'+repo+id+'/REPORT.md">Read report</a></nav>';
  const page = src.replace("<main>",'<main>\n'+nav)
    .replace("</style>",`nav a{color:#1B4D89;text-underline-offset:4px}
nav b{color:#C83E2B}
@media(max-width:540px){
 main{display:flex;flex-direction:column;margin:8px auto}
 main nav{font-size:13px;margin-bottom:8px!important}
 main small{font-size:11px}
 main h1{font-size:23px}
 main p{order:2;font-size:15px}
 main section{order:1;grid-template-columns:1fr;margin:8px 0}
 main article{padding:5px 9px}
 main .row{font-size:14px;gap:6px}
 main #meta{font-size:12px;margin:6px 0}
 main select,main button{padding:5px 6px}
 main canvas{max-width:340px;margin:auto}
}
</style>`);
  assert(page.includes(nav));
  writeFileSync(new URL(files[id],pages), page);
  const target = "../transport/"+files[id];
  writeFileSync(new URL(id.toLowerCase()+".html",legacy),
    '<!doctype html><html lang="en"><meta charset="utf-8"><title>'+names[id]+'</title>\n'+
    '<meta http-equiv="refresh" content="0;url='+target+'">\n'+
    '<a href="'+target+'">'+names[id]+'</a></html>\n');
}
if (!process.argv[2]) process.exit(0);

// Capture the archived canvas pixels in a fresh headless browser, with no external assets.
using profile=mkdtempDisposableSync(fileURLToPath(new URL("chrome-",home)));
process.env.TMP=process.env.TEMP=profile.path;
const child = spawn(process.argv[2],["--headless=new","--no-first-run","--disable-sync",
  "--disable-background-networking","--disable-extensions","--window-size=1120,920",
  "--user-data-dir="+profile.path,"--remote-debugging-pipe","about:blank"],
  {stdio:["ignore","ignore","ignore","pipe","pipe"],windowsHide:true});
const pending=new Map();
let buffer="", seq=0, sessionId;
child.stdio[4].setEncoding("utf8").on("data",chunk=>{
  const parts=(buffer+chunk).split("\0");
  buffer=parts.pop();
  for(const part of parts){
    const r=JSON.parse(part);
    if(pending.has(r.id)){pending.get(r.id)(r); pending.delete(r.id)}
  }
});
async function send(method,params={},session=sessionId){
  const id=++seq;
  const r=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(new Error(method)),10000);
    pending.set(id,x=>{clearTimeout(timer);resolve(x)});
    child.stdio[3].write(JSON.stringify({id,method,params,sessionId:session})+"\0")
  });
  assert(!r.error,JSON.stringify(r.error));
  return r.result;
}
async function run(expression){
  const v=await send("Runtime.evaluate",{expression,returnByValue:true});
  assert(!v.exceptionDetails,JSON.stringify(v.exceptionDetails));
  return v.result.value;
}

// All three camera angles at a tick show exactly the same recorded state.
function capture(id,frame){
  const t=Math.floor(frame/3);
  playing=false;
  slider.value=t;
  yaw=.35+frame*.032;
  pitch=.20;
  paint();
  const canvas=document.createElement("canvas");
  canvas.width=900;
  canvas.height=510;
  const c=canvas.getContext("2d");
  const text=(x,y,label,color,font,align="left")=>{
    c.fillStyle=color;c.font=font;c.textAlign=align;c.fillText(label,x,y);
  };
  c.fillStyle="#FAF7F0";c.fillRect(0,0,900,510);
  c.strokeStyle="#DCD4C2";c.lineWidth=2;c.strokeRect(1,1,898,508);
  text(24,33,"PROJECT EMERGENCE   /   "+id+"    +    48 VERTICES    +    RUN 0",
       "#C83E2B","bold 14px monospace");
  text(24,72,document.querySelector("h1").textContent,"#1C1A17","bold 31px Georgia");
  text(876,69,"Rewind   "+String(t).padStart(2,"0")+" / 14","#1C1A17","bold 18px monospace","right");
  for(let i=0;i<15;i++){
    c.fillStyle=i<=t?"#1B4D89":"#E4DCCB";
    c.fillRect(24+57*i,89,53,4);
  }
  const counts=[];
  for(const i of [0,1]){
    const x=18+i*438;
    c.fillStyle="#F5F1E6";c.fillRect(x,109,426,352);
    c.strokeStyle="#DCD4C2";c.lineWidth=1;c.strokeRect(x,109,426,352);
    c.fillStyle=i?"#C83E2B":"#1B4D89";c.fillRect(x,109,426,3);
    const label=document.querySelectorAll("h2")[i].textContent;
    text(x+16,141,label,i?"#C83E2B":"#1B4D89","bold 20px Georgia");
    const count=get(i?"b":"a").textContent;
    if(parseInt(count)!==sum(data[0].reps[0].arms[i][t]))throw Error("Frame mismatch");
    counts.push(parseInt(count));
    text(x+408,141,count,"#1C1A17","bold 19px monospace","right");
    c.drawImage(get(i?"right":"left"),x+9,149,408,306);
  }
  text(24,492,"Colored dots mark differing vertices. Numbers count changed bits at each vertex.",
       "#6E685C","15px Segoe UI");
  return {counts,png:canvas.toDataURL().split(",")[1]};
}

try{
  for(const id of ids){
    const {targetId}=await send("Target.createTarget",{url:"about:blank"});
    sessionId=(await send("Target.attachToTarget",{targetId,flatten:true})).sessionId;
    await send("Emulation.setEmulatedMedia",{features:[{name:"prefers-reduced-motion",value:"reduce"}]});
    await send("Page.navigate",{url:new URL(files[id],pages).href});
    for(let i=0;i<80&&!await run("typeof paint==='function'");i++)await delay(100);
    assert(await run("!playing && pick.selectedIndex===0 && mode.selectedIndex===0"));
    assert.equal(await run("document.querySelector('[aria-current]').textContent"),names[id]);
    const frames=[];
    for(let k=0;k<45;k++){
      const {counts,png}=await run("("+capture.toString()+")('"+id+"',"+k+")");
      frames.push(Buffer.from(png,"base64"));
      if(k===44)console.log(id,counts);
    }
    const result=spawnSync(process.argv[3]||"ffmpeg",["-v","error","-y","-f","image2pipe",
      "-framerate","5","-i","pipe:0","-filter_complex_threads","1","-filter_complex",
      "split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none",
      "-loop","0","-final_delay","150","-f","gif","pipe:1"],
      {input:Buffer.concat(frames),maxBuffer:12*1024*1024,windowsHide:true});
    assert.equal(result.status,0,result.error?.message||result.stderr?.toString());
    assert.equal(result.stdout.subarray(0,6).toString(),"GIF89a");
    writeFileSync(new URL(id+"/preview.gif",home),result.stdout);
    sessionId=undefined;
    await send("Target.closeTarget",{targetId});
  }
}finally{
  const done=once(child,"exit");
  sessionId=undefined;
  await send("Browser.close").catch(()=>child.kill());
  await done;
}
