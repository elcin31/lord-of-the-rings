// Test the shipped handlers against isolated player doubles. No engine simulation.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import { stops, residents } from "../packs/behavior_pack/scripts/route.js";
const source=["travel","main"].map(name=>readFileSync("packs/behavior_pack/scripts/"+name+".js","utf8").replace(/^import .*;$/gm,"").replace("export async","async")).join("\n");
let use, chosen=6, startup, leave, talk, click;const deathHandlers=[];const death=e=>deathHandlers.forEach(f=>f(e));
const events={}, saved=new Map(), people=[];
const d={
  getBlock({x,y,z}) {
    return {typeId:y===62?"minecraft:gold_block":y===61?"minecraft:lapis_block":"minecraft:air", isAir:!stops.some(([X,Y,Z])=>Math.floor(x)===X && Math.floor(z)===Z && y===Y-1)};
  },
  isChunkLoaded:()=>true,
  spawnEntity(kind,location,opts) {const entity={opts,runCommand(s){this.cmd=s;},id:String(people.length),location,typeId:kind,isValid:true,remove(){this.isValid=false;}}; people.push(entity);return entity;},
  spawnParticle(){},
};
const world={
  getDimension:()=>d, getDynamicProperty:k=>saved.get(k), setDynamicProperty:(k,v)=>saved.set(k,v),
  getEntity:id=>people[Number(id)],getPlayers:()=>[a,b],
  afterEvents:{playerLeave:{subscribe:f=>leave=f},entityDie:{subscribe:f=>deathHandlers.push(f)}},
  beforeEvents:{playerInteractWithBlock:{subscribe:f=>click=f},playerInteractWithEntity:{subscribe:f=>talk=f}},
};
const system={
  currentTick:1, run:f=>f(), runInterval:(f,t)=>events[t]=f,
  beforeEvents:{startup:{subscribe:f=>startup=f}}
};
class ActionFormData {
  buttons=[];
  title(){return this;} body(){return this;} button(b){this.buttons.push(b);return this;}
  async show(){assert.equal(this.buttons.length,stops.length);return {canceled:false,selection:chosen};}
}
class ItemStack {constructor(typeId){this.typeId=typeId;}}
const player=id=>{
  const props=new Map(),inventory=[],effects=[],teleports=[],messages=[];
  const tags=new Set();const p={id,location:{x:1406,y:35,z:74},hasTag:k=>tags.has(k),addTag:k=>tags.add(k),removeTag:k=>tags.delete(k),inventory,effects,teleports,messages,dimension:d,isValid:true,
    getDynamicProperty:k=>props.get(k),setDynamicProperty:(k,v)=>props.set(k,v),
    getComponent:()=>({container:{emptySlotsCount:20,addItem:i=>inventory.push(i)},getEquipment:()=>p.held}),
    playSound(){},getHeadLocation(){},onScreenDisplay:{setActionBar(){}},addEffect:(...args)=>effects.push(args),
    tryTeleport:(v,opt)=>{p.yaw=opt.rotation.y;teleports.push(v);return true;},sendMessage:m=>messages.push(m)};
  return p;
};
const a=player("one"),b=player("two");
vm.runInNewContext(source,{world,system,stops,residents,ItemStack,EquipmentSlot:{Mainhand:0},ActionFormData,console});
startup({itemComponentRegistry:{registerCustomComponent:(id,c)=>{assert.equal(id,"me3a:activate");use=c.onUse;}}});
events[40]();events[40]();
assert.equal(people.length,residents.length);
assert.equal(people.filter(p=>p.opts?.spawnEvent==="minecraft:spawn_tame_adult" && p.cmd.endsWith("minecraft:saddle 1")).length,2);
assert.equal(a.inventory.length,7);assert.equal(b.inventory.length,7);
function activate(source,k){source.held=new ItemStack("me3a:"+k);use({source,itemStack:source.held});}
activate(a,"light");activate(a,"light");activate(b,"staff");activate(a,"ring");events[8]();
assert.deepEqual(a.effects.map(e=>e[0]),["night_vision","invisibility"]);
assert.deepEqual(b.effects.map(e=>e[0]),["resistance"]);
activate(a,"atlas");events[8]();
await new Promise(setImmediate);
assert.equal(a.effects.length,2);
assert.equal(a.teleports[0].x,stops[chosen][0]+.5);
assert.equal(b.teleports.length,0);
system.currentTick+=25;activate(a,"atlas");await new Promise(setImmediate);
assert.equal(a.teleports.length,1);
talk({player:a,target:people[0]});assert.equal(a.messages.length,2);
activate(b,"ring");death({deadEntity:b});events[8]();assert.equal(b.effects.length,1);
system.currentTick+=200;chosen=10;activate(b,"atlas");await new Promise(setImmediate);
assert.deepEqual([b.teleports[0].x,b.teleports[0].y,b.teleports[0].z],[1008.5,80,.5]);
leave({playerId:a.id});
console.log("PASS doubles: once-only kit, spawn deduplication, separate effects, cooldowns, ring switch/death, dialogue and atlas.");

for(chosen of [15,20,21]){
  system.currentTick+=200;activate(b,"atlas");await new Promise(setImmediate);
  const {x,y,z}=b.teleports.at(-1);
  assert.deepEqual([x-.5,y,z-.5],stops[chosen]);
}
const tap=(player,x=1403)=>click({player,block:{typeId:"me3a:rosette",x,y:35,z:75},isFirstEvent:true});
tap(a,1402);events[20]();assert.equal(people.length,residents.length);
tap(a);tap(b);assert(a.hasTag("me3a_trial")&&!b.hasTag("me3a_trial"));
assert.equal(people.at(-1).typeId,"me3a:geode");
system.currentTick+=20;tap(a);assert(!people.at(-1).isValid&&!a.hasTag("me3a_trial"));
tap(b);b.location.z=48;events[20]();assert(!people.at(-1).isValid&&!b.hasTag("me3a_trial"));
system.currentTick+=20;tap(a);system.currentTick+=1800;events[20]();assert(!people.at(-1).isValid&&!a.hasTag("me3a_trial"));
console.log("PASS doubles: upper and underground stops, opt-in, cancellation, exit, timeout.");

const hints=[];
a.onScreenDisplay.setActionBar=t=>hints.push(t.translate);
a.location={x:1406.5,y:35,z:48.5};
a.held=new ItemStack("me3a:atlas");
events[20]();events[20]();
a.location.x=1412.5;events[20]();
a.location={x:1619.5,y:67,z:48.5};events[20]();
a.location.y=87;events[20]();
a.held=undefined;a.location={x:1650.5,y:92,z:48.5};events[20]();
assert.deepEqual(hints,["me3a.guide.mine","me3a.guide.bypass","me3a.guide.harp"]);
console.log("PASS doubles: atlas hints follow junction, height and held slot without repeating.");

let loaded=false,capacity=true,removed=0,blocked=false;
const original=d.getBlock;
d.isChunkLoaded=()=>loaded;
d.getBlock=v=>{assert(loaded);return blocked?{isAir:false}:original(v);};
system.runTimeout=f=>f();
world.tickingAreaManager={hasCapacity:()=>capacity,createTickingArea:async()=>{await Promise.resolve();loaded=true;},
  hasTickingArea:()=>loaded, removeTickingArea:()=>{loaded=false;removed++;}};
async function jump(stop){
  chosen=stop;system.currentTick+=200;activate(a,"atlas");await new Promise(setImmediate);
}
for (const [stop,yaw] of [[20,-90],[28,0],[34,180],[33,0],[35,0],[36,180]]) {
  await jump(stop);assert.equal(a.yaw,yaw);
  const {x,y,z}=a.teleports.at(-1);assert.deepEqual([x-.5,y,z-.5],stops[stop]);
}
const count=a.teleports.length;
blocked=true;await jump(28);
capacity=false;await jump(20);
assert.equal(a.teleports.length,count);assert.equal(removed,7);
console.log("PASS doubles: delayed load, clearance, failed capacity, yaw, temporary area cleanup.");

const elder=people.find(e=>e.typeId==="me3a:rowanheart");
elder.dimension=d;
elder.getHeadLocation=()=>elder.location;
const prior=a.effects.length,other=b.effects.length;
system.currentTick+=21;
talk({player:a,target:elder});talk({player:a,target:elder});
assert.equal(a.effects.length,prior+1);
assert.deepEqual(a.effects.at(-1).slice(0,2),["night_vision",600]);
assert.equal(b.effects.length,other);
assert.equal(a.messages.at(-1).rawtext[1].translate,"me3a.rowanheart");
console.log("PASS doubles: Burl dialogue, night vision, cooldown, independent player.");
const webTap=p=>click({player:p,block:{typeId:"me3a:rosette",x:2502,y:55,z:1522},isFirstEvent:true});
a.location={x:2500,y:55,z:1522};b.location={...a.location};
system.currentTick+=21;
const pre=people.length;
tap(a);events[20]();assert.equal(people.length,pre);
webTap(a);webTap(b);
assert.equal(people.at(-1).typeId,"me3a:spindle");
assert(a.hasTag("me3a_web")&&!a.hasTag("me3a_trial")&&!b.hasTag("me3a_web"));
a.location.z=1515;events[20]();assert(!people.at(-1).isValid&&!a.hasTag("me3a_web"));
system.currentTick+=21;
webTap(b);system.currentTick+=21;webTap(b);assert(!b.hasTag("me3a_web")&&!people.at(-1).isValid);
b.addTag("me3a_web");events[20]();assert(!b.hasTag("me3a_web"));
console.log("PASS doubles: cave opt-in only, separate target tags, exclusion, exit, toggle and stale tag cleanup.");
for(let i=42;i<58;++i) {
  system.currentTick+=21;
  talk({player:a,target:{typeId:residents[i].kind,nameTag:residents[i].name,isValid:true}});
  assert.equal(a.messages.at(-1).rawtext[1].translate,"me3a.local"+i);
}
console.log("PASS doubles: distinct dialogue keys for all 16 eastern residents.");
