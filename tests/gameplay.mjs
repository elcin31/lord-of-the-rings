// Test the shipped handlers against isolated player doubles. No engine simulation.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";
import { stops, residents } from "../packs/behavior_pack/scripts/route.js";
const source=readFileSync("packs/behavior_pack/scripts/main.js","utf8").replace(/^import .*;$/gm,"");
let use, chosen=6, startup, leave, death, talk;
const events={}, saved=new Map(), people=[];
const d={
  getBlock({x,y,z}) {
    return {typeId:y===62?"minecraft:gold_block":y===61?"minecraft:lapis_block":"minecraft:air", isAir:y>64 && !stops.some(([X,Y,Z])=>Math.floor(x)===X && Math.floor(z)===Z && y===Y-1)};
  },
  isChunkLoaded:()=>true,
  spawnEntity(kind,location) {const entity={id:String(people.length),location,typeId:kind}; people.push(entity);return entity;},
  spawnParticle(){},
};
const world={
  getDimension:()=>d, getDynamicProperty:k=>saved.get(k), setDynamicProperty:(k,v)=>saved.set(k,v),
  getEntity:id=>people[Number(id)],getPlayers:()=>[a,b],
  afterEvents:{playerLeave:{subscribe:f=>leave=f},entityDie:{subscribe:f=>death=f}},
  beforeEvents:{playerInteractWithEntity:{subscribe:f=>talk=f}},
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
  const p={id,inventory,effects,teleports,messages,dimension:d,isValid:true,
    getDynamicProperty:k=>props.get(k),setDynamicProperty:(k,v)=>props.set(k,v),
    getComponent:()=>({container:{emptySlotsCount:20,addItem:i=>inventory.push(i)},getEquipment:()=>p.held}),
    playSound(){},getHeadLocation(){},onScreenDisplay:{setActionBar(){}},addEffect:(...args)=>effects.push(args),
    teleport:v=>teleports.push(v),sendMessage:m=>messages.push(m)};
  return p;
};
const a=player("one"),b=player("two");
vm.runInNewContext(source,{world,system,stops,residents,ItemStack,EquipmentSlot:{Mainhand:0},ActionFormData,console});
startup({itemComponentRegistry:{registerCustomComponent:(id,c)=>{assert.equal(id,"me3a:activate");use=c.onUse;}}});
events[40]();events[40]();
assert.equal(people.length,residents.length);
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
