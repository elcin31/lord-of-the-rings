// Instrumented copies only. Never imported by the shipped scripts.
import {world,system} from "@minecraft/server";
import {travel} from "./travel.js";
import {stops,residents} from "./route.js";
import {cold,batches} from "./survey.js";
const pause=n=>new Promise(resolve=>system.runTimeout(resolve,n));
const confirmed=new Set();
system.afterEvents.scriptEventReceive.subscribe(e=>{
  if(e.id==="me3a:band_ready")confirmed.add(e.message.trim());
});
async function survey(){
  const d=world.getDimension('overworld'), tm=world.tickingAreaManager;
  const load=(name,x,z,X,Z)=>tm.createTickingArea(name,{dimension:d,from:{x,y:30,z},to:{x:X,y:121,z:Z}});
  const report=t=>console.warn("DTEST "+t);
  if(cold){
    await load("origin",-8,-8,8,8);
    const stand=d.spawnEntity("minecraft:armor_stand",{x:.5,y:65,z:6.5});
    for(const i of [20,28,34,33,37,38,39,40,41,42,43,44,45,46,...stops.map((_,i)=>i).slice(47)]){
      const [x,y,z]=stops[i], loaded=d.isChunkLoaded({x,y,z});
      const ok=await travel(stand,i), v=stand.location, yaw=stand.getRotation().y;
      report("LAND index="+i+" initial="+loaded+" ok="+ok+" xyz="+[v.x,v.y,v.z]+" yaw="+yaw);
      if(loaded || !ok || Math.hypot(v.x-x-.5,v.y-y,v.z-z-.5)>.05 || Math.abs(([34,43,49,50,51].includes(i)?Math.abs(yaw):yaw)-([20,44,45,52].includes(i)?-90:[34,43,49,50,51].includes(i)?180:0))>.01)
        throw Error('cold landing');
      await pause(2);
    }
    stand.remove();
    await pause(45);
    tm.removeTickingArea("origin");
    report("cleanup="+tm.chunkCount);
    if(tm.chunkCount)throw Error('leaked area');
  } else {
    const errors=[],light={},moves={};
    let checked=0,treads=0,stopsChecked=0,ids=0;
    for (const [k,b] of batches.entries()){
      const [x,z,X,Z]=b.extent;
      const name="band"+k;
      report("NEED "+k);
      // Adjacent bands overlap. Old chunks can still be loaded before the harness
      // adds this band. Wait for the command and require two stable block reads.
      while(!confirmed.has(name))await pause(1);
      const ready=([x,y,z])=>d.isChunkLoaded({x,y,z}) && [-1,0,1].every(dy=>d.getBlock({x,y:y+dy,z})!==undefined);
      let stable=0;
      for(let j=0;j<120 && stable<2;j++){
        // A console area may be accepted while a handful of its chunks are unloading.
        // Re-add the exact same rectangle. Never skip a sample or treat a timeout as success.
        if(j===28 || j===72){
          report("RETRY "+name+" missing="+JSON.stringify(b.samples.find(p=>!ready(p))?.slice(0,3)));
          d.runCommand("tickingarea remove "+name);
          await pause(12);
          d.runCommand("tickingarea add "+x+" 60 "+z+" "+X+" 110 "+Z+" "+name+" true");
          stable=0;
        }
        await pause(5);
        stable=b.samples.every(ready) && b.sites.every(i=>ready(stops[i])) && b.actors.every(i=>ready(residents[i].pos)) ? stable+1:0;
      }
      if(stable!==2)throw Error("unloaded "+name+" "+JSON.stringify(b.samples.find(p=>!ready(p))));
      if (x===1616 && z===944) {
        const stand=d.spawnEntity("minecraft:armor_stand",{x:1664.5,y:65,z:996.5});
        for (const sign of [1,-1]){
          let steps=0;
          for(let j=0;j<29;j++){
            const u=sign>0?1650+j:1678-j;
            const y=b.samples.find(([a,h,c])=>a===u&&c===996)[1];
            if(stand.tryTeleport({x:u+.5,y,z:996.5},{checkForBlocks:true}) && Math.abs(stand.location.x-u-.5)<.05)steps++;
          }
          report("EAST direction="+sign+" checked="+steps);
          if(steps!==29)errors.push(["east",steps]);
        }
        stand.remove();
      }
      if(x===2480 && z===1424){
        // No real players on the server. Confirm in-engine target selection, pursuit and damage.
        const prey=d.spawnEntity("minecraft:cow",{x:2500.5,y:55,z:1531.5});
        const hunter=d.spawnEntity("me3a:spindle",{x:2500.5,y:55,z:1535.5});
        prey.addEffect("slowness",500,{amplifier:10});
        prey.addTag("me3a_trial");
        const health=()=>prey.getComponent("minecraft:health").currentValue;
        const initial=health(), start=hunter.location;
        await pause(60);
        const quiet=health();
        prey.removeTag("me3a_trial");prey.addTag("me3a_web");
        for(let i=0;i<80 && health()===quiet;i++)await pause(3);
        const end=health(),delta=Math.hypot(hunter.location.x-start.x,hunter.location.z-start.z);
        report("SPINDLE initial="+initial+" otherTrial="+quiet+" tagged="+end+" moved="+delta.toFixed(2));
        if(initial!==quiet || end!==quiet-4)errors.push(["spindle",initial,quiet,end]);
        prey.remove();hunter.remove();
      }
      if(x===2480 && z===944){
        report("visor="+d.getBlock({x:2531,y:67,z:1007}).getComponent("minecraft:inventory").container.getItem(0)?.typeId);
      }
      if(x===2384 && z===1424){
        const stand=d.spawnEntity("minecraft:armor_stand",{x:2400.5,y:67,z:1510.5});
        for (const sign of [1,-1]){
          let steps=0;
          for(let j=0;j<21;j++){
            const u=sign>0?2388+j:2408-j;
            if(stand.tryTeleport({x:u+.5,y:67,z:1510.5},{checkForBlocks:true}) && Math.abs(stand.location.x-u-.5)<.05)steps++;
          }
          report("PASS direction="+sign+" checked="+steps);
          if(steps!==21)errors.push(["pass",steps]);
        }
        stand.remove();
      }
      if(x===1904 && z===1424){
        report("tower="+d.getBlock({x:2000,y:77,z:1454}).getComponent("minecraft:inventory").container.getItem(0)?.typeId);
      }
      if(z===176 && x===1520){
        const stand=d.spawnEntity("minecraft:armor_stand",{x:1576.5,y:65,z:226.5});
        for(const sign of [1,-1]){
          let steps=0;
          for(let i=0;i<29;i++){
            const z=sign>0?226+i:254-i;
            const y=b.samples.find(([u,h,v])=>u===1576 && v===z)[1];
            const pos={x:1576.5,y,z:z+.5};
            if(stand.tryTeleport(pos,{checkForBlocks:true}) && Math.abs(stand.location.z-pos.z)<.05)steps++;
          }
          report("SEAM direction="+sign+" checked="+steps);
          if(steps!==29)errors.push(["seam",steps]);
        }
        stand.remove();
      }
      for(const [x,y,z,floor,body,head,kind,direction,top] of b.samples){
        checked++;
        const get=dy=>d.getBlock({x,y:y+dy,z});
        if(get(-1).typeId!==floor || get(0).typeId!==body || get(1).typeId!==head)errors.push([x,y,z,get(-1).typeId,get(0).typeId,get(1).typeId]);
        if(body.endsWith("_door") && (!get(1).permutation.getState("upper_block_bit") || get(0).permutation.getState("upper_block_bit")))errors.push(["door",x,y,z]);
        if(top && (!get(2).isAir||!get(3).isAir))errors.push(["ride",x,y,z]);
        if(direction!==null){
          treads++;
          if(get(-1).permutation.getState("weirdo_direction")!==direction)errors.push(["stairs",x,y,z]);
        }
        if(kind){
          const l=get(0).getLightLevel();
          const a=light[kind]??={min:16,n:0,dark:0};
          a.n++;a.min=Math.min(a.min,l);
          if(!l){errors.push(["dark",kind,x,y,z]);a.dark++;a.example??=[x,y,z];}
        }
      }
      for(const i of b.sites){
        const [x,y,z]=stops[i];
        if(!d.getBlock({x,y,z}).isAir || !d.getBlock({x,y:y+1,z}).isAir || d.getBlock({x,y:y-1,z}).isAir)errors.push(["pad",i]);
        stopsChecked++;
      }
      if(b.actors.length){
        for(const i of b.actors){
          const id=world.getDynamicProperty("me3a:resident_"+i);
          const actor=typeof id==="string"?world.getEntity(id):undefined;
          if(!actor || actor.typeId!==residents[i].kind || actor.nameTag!==residents[i].name)errors.push(["actor",i,id]);
          else {
            ids++;
            if(actor.typeId==="minecraft:horse"){
              const components=["is_tamed","is_saddled","rideable","can_power_jump"];
              const flags=components.map(k=>actor.hasComponent("minecraft:"+k));
              const ride=actor.getComponent("minecraft:rideable");
              report("MOUNT "+actor.nameTag+" "+components.join(",")+"="+JSON.stringify(flags)+" seats="+ride?.seatCount);
              if(flags.includes(false)||ride?.seatCount!==1)errors.push(["mount",i,flags]);
            }
            if(actor.typeId==="me3a:rowanheart"){
              const start=actor.location;
              for(let j=0;j<60;j++){
                await pause(5);
                const delta=Math.hypot(actor.location.x-start.x,actor.location.z-start.z);
                if(delta>.3){moves.elder=delta.toFixed(2);break;}
              }
            }
          }
        }
      }
      if(x<=1493&&1493<=X&&z<=1105&&1105<=Z){
        const helm=d.getBlock({x:1493,y:67,z:1105}).getComponent("minecraft:inventory").container.getItem(0);
        report("barrel="+helm?.typeId);
      }
      report("DONE "+k);
    }
    report("LIGHT "+JSON.stringify(light));
    report("SOUTH samples="+checked+" stairStates="+treads+" pads="+stopsChecked+" stored="+ids+" movement="+JSON.stringify(moves)+" errors="+errors.length+" "+JSON.stringify(errors.slice(0,8)));
    if(errors.length)throw Error('reload mismatch');
  }
  report("OK");
}
system.runTimeout(()=>survey().catch(e=>console.warn("DTEST FAIL "+e+" "+e.stack)),20);
