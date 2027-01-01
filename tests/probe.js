// Instrumented third boot only. This file is never included in the add-on.
import {world,system} from "@minecraft/server";
import {stops as allStops, residents as allResidents} from "./route.js";
const stops=allStops.slice(0,22),residents=allResidents.slice(0,30);
import {walk, rooms, extra, interior, treads} from "./positions.js";
let initial={}, checked=false, firstTick=0, moved=false;
const start=Date.now();
system.runInterval(()=>{
    const d=world.getDimension("overworld");
    for (const type of ["me3a:dwarf","me3a:elf"]) {
        for(const actor of d.getEntities({type})) {
            const v=actor.location;
            initial[actor.id]??=v;
            const a=initial[actor.id], delta=Math.hypot(a.x-v.x,a.z-v.z);
            if(!moved && delta>.35 && delta<8) {
                moved=true;
                console.warn("PROBE WALK "+type+" "+actor.nameTag+" dxz="+delta.toFixed(2));
            }
        }
    }
    if(checked)return;
    const all=[...walk,...rooms,...extra,...interior,...treads,...stops];
    if (!all.every(([x,y,z])=>d.isChunkLoaded({x,y,z})))return;
    if(!firstTick)firstTick=system.currentTick;
    if(system.currentTick-firstTick<60)return;
    checked=true;
    const errors=[];
    for (const [x,y,z,floor,body,head] of [...walk,...rooms,...extra,...interior]) {
        const col=[-1,0,1].map(offset=>d.getBlock({x,y:y+offset,z}).typeId);
        if (col[0]!==floor||col[1]!==body||col[2]!==head)errors.push([x,y,z,col,[floor,body,head]]);
    }
    for (const [x,y,z,expected] of treads) {
        const f=d.getBlock({x,y,z}).permutation.getState("weirdo_direction");
        if (f!==expected)errors.push(["stairs",x,y,z,expected,f]);
    }
    for (const [x,y,z] of stops) {
        if (![0,1].every(dy=>d.getBlock({x,y:y+dy,z}).isAir))errors.push(["site",x,y,z]);
    }
    for (const [region,samples] of [
        ["Moria",walk.filter(([x])=>x>=1268 && x<=1501)],
        ["branches",interior.filter(([x])=>x>=1268 && x<=1501)],
        ["newRooms",rooms.filter(([x])=>x>1100)],
        ["bypass",extra.filter(([x,y,z])=>x>=1407 && x<1460)],
        ["canopy",extra.filter(([x])=>x>=1600)]]) {
        const readings=samples.map(([x,y,z])=>[d.getBlock({x,y,z}).getLightLevel(),x,y,z]);
        const dark=readings.filter(([l])=>l===0);
        console.warn("PROBE LIGHT "+region+" n="+samples.length+" min="+Math.min(...readings.map(([l])=>l))+
          " zero="+dark.length+" "+JSON.stringify(dark.slice(0,8)));
    }
    const kit=d.getBlock({x:13,y:65,z:18}).getComponent("minecraft:inventory").container;
    const items=Array.from({length:7},(_,i)=>kit.getItem(i+9)?.typeId);
    console.warn("PROBE BARREL "+items.join(" "));
    console.warn("PROBE ROUTE positions="+walk.length+" rooms="+rooms.length+" stops="+stops.length+
        " storedResidents="+residents.filter((_,i)=>world.getDynamicProperty("me3a:resident_"+i)).length+
        " stepsChecked="+treads.length+" approaches="+interior.length+" extra="+extra.length+" tick="+system.currentTick+" elapsedMs="+(Date.now()-start)+" differences="+errors.length+" "+JSON.stringify(errors.slice(0,4)));
    // Only the disposable test copy receives this live combat stimulus.
    const target=d.spawnEntity("minecraft:cow",{x:1402.5,y:35,z:80.5});
    d.spawnEntity("me3a:geode",{x:1402.5,y:35,z:84.5});
    target.addEffect("slowness",500,{amplifier:10});
    system.runTimeout(()=>{
        console.warn("PROBE PASSIVE health="+target.getComponent("minecraft:health").currentValue);
        target.addTag("me3a_trial");
    },60);
},5);
world.afterEvents.entityHurt.subscribe(({hurtEntity,damageSource,damage})=>{
    if(damageSource.damagingEntity?.typeId==="me3a:geode")
        console.warn("PROBE HIT "+hurtEntity.typeId+" optIn="+hurtEntity.hasTag("me3a_trial")+" damage="+damage);
});
