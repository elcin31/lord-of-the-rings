import { travel } from "./travel.js";
import { world, system, ItemStack, EquipmentSlot } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { stops, residents } from "./route.js";

/** @param {number[]} coords */
const point = coords => ({x:coords[0]+0.5,y:coords[1],z:coords[2]+0.5});
const message = key => ({translate:"me3a."+key});
const inMap = () => world.getDynamicProperty("me3a:shire") === true;
const delay = new Map(), rings = new Map();

function ready(player, key, ticks) {
  const timers = delay.get(player.id) ?? {};
  if ((timers[key] ?? 0) > system.currentTick) {
    player.onScreenDisplay.setActionBar(message("wait"));
    return false;
  }
  timers[key] = system.currentTick + ticks;
  delay.set(player.id, timers);
  return true;
}

async function atlas(player) {
  if (!inMap()) return player.sendMessage(message("only"));
  if (!ready(player,"map",20)) return;
  const form = new ActionFormData().title({translate:"item.me3a:atlas.name"})
    .body({translate:"me3a.route",with:["\n"]});
  stops.forEach(([x,y,z],i) => form.button({rawtext:[message("stop"+i),{text:"\n"+[x,y,z].join("  ")}]}));
  try {
    const {canceled,selection} = await form.show(player);
    if (canceled || selection === undefined || !player.isValid || !ready(player,"travel",100)) return;
    if (!await travel(player,selection) && player.isValid) player.sendMessage(message("blocked"));
  } catch (e) {console.warn("ME3A atlas: "+e);if(player.isValid) player.sendMessage(message("blocked"));}
}

function activate({source:p,itemStack}) {
  const k=itemStack?.typeId.split(":")[1];
  if (k==="atlas") { system.run(()=>atlas(p)); return; }
  if (!k || !ready(p,k,k==="ring"?320:600)) return;
  if (k==="ring") rings.set(p.id,system.currentTick+240);
  if (k==="light") p.addEffect("night_vision",500,{showParticles:false});
  if (k==="staff") p.addEffect("resistance",300,{amplifier:1,showParticles:false});
  p.onScreenDisplay.setActionBar(message(k));
  p.playSound("random.orb",{volume:0.4,pitch:k==="ring"?0.6:1.3});
  p.dimension.spawnParticle("minecraft:basic_flame_particle",p.getHeadLocation());
}
system.beforeEvents.startup.subscribe(({itemComponentRegistry})=>{
  itemComponentRegistry.registerCustomComponent("me3a:activate",{onUse:activate});
});
system.runInterval(()=>{
  if (!rings.size) return;
  for (const p of world.getPlayers()) {
    const until = rings.get(p.id);
    if (until===undefined) continue;
    if (until<=system.currentTick || p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId!=="me3a:ring") {
      rings.delete(p.id);
    } else p.addEffect("invisibility",12,{showParticles:false});
  }
}, 8);
world.afterEvents.playerLeave.subscribe(({playerId})=>{rings.delete(playerId);delay.delete(playerId);lastGuide.delete(playerId);});
world.afterEvents.entityDie.subscribe(({deadEntity})=>{rings.delete(deadEntity.id);});
world.beforeEvents.playerInteractWithEntity.subscribe(({player,target})=>{
  if (!target.typeId.startsWith("me3a:") || ["me3a:goose","me3a:hare","me3a:pony","me3a:geode","me3a:spindle","me3a:lamp_beetle"].includes(target.typeId)) return;
  const index=residents.findIndex(r=>r.kind===target.typeId && r.name===target.nameTag);
  const line=inMap() && index>=42 && index<=57 ? "local"+index : target.typeId.slice(5);
  const text={rawtext:[{text:(target.nameTag||"")+"  "},message(line)]};
  system.run(()=>{if(player.isValid && ready(player,"talk",20)) {
    player.sendMessage(text);
    if (target.typeId==="me3a:rowanheart" && target.isValid) {
      player.addEffect("night_vision",600,{showParticles:false});
      target.dimension.spawnParticle("minecraft:basic_flame_particle",target.getHeadLocation());
    }
  }});
});

function welcome(p) {
  if (p.getDynamicProperty("me3a:welcome")) return;
  const bag=p.getComponent("minecraft:inventory")?.container;
  if (!bag || bag.emptySlotsCount<7) return;
  for (const k of ["atlas","light","ring","staff","sword","knife"]) bag.addItem(new ItemStack("me3a:"+k));
  bag.addItem(new ItemStack("minecraft:oak_boat"));
  p.setDynamicProperty("me3a:welcome",true);
  p.sendMessage(message("welcome"));
}
function town() {
  const d=world.getDimension("overworld");
  if (!inMap()) {
    if (!d.isChunkLoaded({x:0,y:62,z:6}) ||
        d.getBlock({x:0,y:62,z:6})?.typeId!=="minecraft:gold_block" ||
        d.getBlock({x:0,y:61,z:6})?.typeId!=="minecraft:lapis_block") return;
    world.setDynamicProperty("me3a:shire",true);
  }
  for(const p of world.getPlayers()) welcome(p);
  residents.forEach(({kind,name,pos},i)=>{
    const anchor=point(pos);
    if (!d.isChunkLoaded(anchor)) return;
    const key="me3a:resident_"+i;
    const saved=world.getDynamicProperty(key);
    if (typeof saved==="string") {
      // Unloaded actors must never trigger a second spawn.
      const e=world.getEntity(saved);
      if (e && kind!=="me3a:pony" && kind.startsWith("me3a:") && Math.hypot(e.location.x-anchor.x,e.location.z-anchor.z)>9)
        e.tryTeleport(anchor,{checkForBlocks:true});
      return;
    }
    const mount=kind==="minecraft:horse" && anchor.z>950;
    const e=d.spawnEntity(kind,anchor,mount?{spawnEvent:"minecraft:spawn_tame_adult",initialPersistence:true}:undefined);
    e.nameTag=name;
    world.setDynamicProperty(key,e.id);
    // Only on first placement. Never replace equipment a player has taken off.
    if (mount) e.runCommand("replaceitem entity @s slot.saddle 0 minecraft:saddle 1");
  });
}
system.runInterval(town,40);

// Trial arenas never change the difficulty or game mode. Only one active challenge per world.
const tags=["me3a_trial","me3a_web"];
let trial;
function finishTrial() {
  if (!trial) return;
  const {player,beetle,tag}=trial;
  trial=undefined;
  if (beetle.isValid) beetle.remove();
  if (player.isValid) {
    player.removeTag(tag);
    player.sendMessage(message("rest"));
  }
}
function inCourt(player,web) {
  const {x,y,z}=player.location;
  return player.dimension.id===world.getDimension("overworld").id &&
    (web ? x>=2488 && x<2513 && y>=55 && y<69 && z>=1519 && z<1544 :
      x>=1391 && x<1414 && y>=35 && y<50 && z>=70 && z<95);
}
world.beforeEvents.playerInteractWithBlock.subscribe(({player,block,isFirstEvent})=>{
  if (!isFirstEvent || block.typeId!=="me3a:rosette") return;
  const web=block.x===2502 && block.y===55 && block.z===1522;
  if (!web && (block.x!==1403 || block.y!==35 || block.z!==75)) return;
  const tag=tags[Number(web)];
  system.run(()=>{
    if (!inMap() || !player.isValid || !inCourt(player,web) || !ready(player,"trial",10)) return;
    if (trial) {
      if (trial.player.id===player.id) finishTrial();
      else player.sendMessage(message("wait"));
      return;
    }
    const beetle=web ? player.dimension.spawnEntity("me3a:spindle",{x:2500.5,y:55,z:1534.5}) :
        player.dimension.spawnEntity("me3a:geode",{x:1402.5,y:35,z:84.5});
    trial={player,beetle,web,tag,end:system.currentTick+1800};
    player.addTag(tag);
    player.sendMessage(message("trial"));
  });
});
// Each hint is local to the holder. Put the atlas away for a quiet walk.
const lastGuide=new Map();
/** @type {[number,number,number,string][] } */
const junctions=[
  [2362,67,1512,"beyond"],[2408,67,1480,"blackgate"],[2400,71,927,"gatehouse"],
  [2530,67,1030,"visor"],[2592,67,1180,"ash"],[2700,67,1180,"doom"],[2500,79,1480,"den"],
  [1558,67,996,"gondor"],[2020,67,1370,"fork_e"],[2020,97,1510,"tree"],
  [1280,67,996,"fork"],[1280,73,1121,"fort"],[1240,67,907,"ringwall"],
  [1576,67,58,"south"],[1552,71,692,"ruin"],[1536,71,780,"trees"],
  [1510,67,996,"mark"],[1510,67,1091,"horse"],[1510,85,1190,"court"],
  [1049,80,2,"pass"],[1244,71,48,"lake"],[1328,47,48,"forge"],[1368,47,48,"records"],
  [1406,35,48,"mine"],[1412,35,48,"bypass"],[1457,35,48,"bypass"],[1510,67,48,"east"],
  [1581,67,48,"pool"],[1619,87,48,"harp"],[1650,92,48,"hall"]
];
function directions(p) {
  if (!inMap() || p.dimension.id!==world.getDimension("overworld").id ||
      p.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId!=="me3a:atlas") {
    lastGuide.delete(p.id);
    return;
  }
  const {x,y,z}=p.location;
  let nearest=Infinity, key="";
  for (const [a,b,c,hint] of junctions) {
    const dist=Math.hypot(x-a-.5,z-c-.5);
    if (dist<=5 && Math.abs(y-b)<3 && dist<nearest) {
      nearest=dist;
      key=hint;
    }
  }
  if (key && key!==lastGuide.get(p.id)) p.onScreenDisplay.setActionBar(message("guide."+key));
  lastGuide.set(p.id,key);
}
system.runInterval(()=>{
  if (trial && (!trial.player.isValid || !trial.beetle.isValid ||
      !inCourt(trial.player,trial.web) || system.currentTick>=trial.end)) finishTrial();
  // Remove any stale opt-in after reconnect or a saved game restart.
  for (const p of world.getPlayers()) {
    directions(p);
    for (const tag of tags) if ((p.id!==trial?.player.id || tag!==trial.tag) && p.hasTag(tag)) p.removeTag(tag);
  }
},20);
world.afterEvents.entityDie.subscribe(({deadEntity})=>{
  if (trial && (deadEntity.id===trial.player.id || deadEntity.id===trial.beetle.id)) system.run(finishTrial);
});
