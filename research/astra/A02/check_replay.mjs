// Offline smoke test. Run with a fresh browser profile inside this folder.
import {spawn} from "node:child_process";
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
  assert.deepEqual(await run("[playing,pick.length,Number(slider.value)]"),[false,24,0]);
  const start=await run("get('play').click();get('left').toDataURL()");
  await delay(1550);
  assert(await run("Number(slider.value)>0"));
  assert.notEqual(await run("get('left').toDataURL()"),start);
  assert(await run("slider.value=14;slider.oninput();!playing"));
  for(const modeId of [1,2]){
    assert.equal(await run("mode.selectedIndex="+modeId+";change();pick.length"),48);
    assert(await run("pick.selectedIndex=47;reset();slider.value=14;slider.oninput();[0,1].every(i=>parseInt(get(i?'b':'a').textContent)===sum(data[mode.selectedIndex].reps[47].arms[i][14]))"));
  }
  if(process.argv[3])writeFileSync(process.argv[3],Buffer.from((await send("Page.captureScreenshot")).data,"base64"));
  console.log("PASS reduced motion, live clock, frame change, scrub, both follow-up panels and endpoint counters");
}finally{
  const done=once(child,"exit");
  sessionId=undefined;
  await send("Browser.close").catch(()=>child.kill());
  await done;
}
