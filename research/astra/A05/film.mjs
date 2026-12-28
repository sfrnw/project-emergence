// Offline smoke test. Run with a fresh browser profile inside this folder.
import {spawn,spawnSync} from "node:child_process";
import assert from "node:assert/strict";
import {fileURLToPath} from "node:url";
import {once} from "node:events";
import {setTimeout as delay} from "node:timers/promises";
import {mkdtempDisposableSync, writeFileSync} from "node:fs";

const home = new URL("./",import.meta.url);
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
try{
  const {targetId}=await send("Target.createTarget",{url:"about:blank"});
  sessionId=(await send("Target.attachToTarget",{targetId,flatten:true})).sessionId;
  await send("Emulation.setEmulatedMedia",{features:[{name:"prefers-reduced-motion",value:"reduce"}]});
  await send("Page.navigate",{url:new URL("replay.html",home).href});
  for(let i=0;i<60&&!await run("typeof paint==='function'");i++)await delay(100);
  assert.deepEqual(await run("[playing,graphs.length,graphs.selectedIndex,Number(slider.value)]"),[false,15,8,0]);
  const start=await run("get('play').click();canvas.toDataURL()");
  await delay(1400);
  assert(await run("Number(slider.value)>0"));
  assert.notEqual(await run("canvas.toDataURL()"),start);
  assert(await run("slider.value=24;slider.oninput();!playing"));
  const frames=[];
  for(let i=0;i<50;i++){
    const png=await run("yaw=.22+"+i+"*.025;slider.value="+Math.floor(i/2)+";paint();"+
      "var tmp=document.createElement('canvas');tmp.width=900;tmp.height=630;"+
      "tmp.getContext('2d').drawImage(canvas,0,0,900,630);tmp.toDataURL().split(',')[1]");
    frames.push(Buffer.from(png,"base64"));
  }
  assert(await run("graphs.selectedIndex=0;get('map').value='R';get('start').value='S';"+
      "get('h').value='6';reset();+slider.value===0 && get('out').textContent.includes('3 vs 3')"));
  const result=spawnSync("ffmpeg",["-v","error","-f","image2pipe","-framerate","5",
    "-i","pipe:0","-filter_complex_threads","1","-filter_complex",
    "split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=none",
    "-loop","0","-final_delay","140","-f","gif","pipe:1"],
    {input:Buffer.concat(frames),maxBuffer:12*1024*1024,windowsHide:true});
  assert.equal(result.status,0,result.stderr?.toString());
  assert.equal(result.stdout.subarray(0,6).toString(),"GIF89a");
  writeFileSync(new URL("preview.gif",home),result.stdout);
  console.log("PASS default case, motion, counters, controls and 50 captured frames");
}finally{
  const done=once(child,"exit");
  sessionId=undefined;
  await send("Browser.close").catch(()=>child.kill());
  await done;
}
