// Instrumented third boot only. This file is never included in the add-on.
import {world,system} from "@minecraft/server";
import {stops, residents} from "./route.js";
import {walk, rooms} from "./positions.js";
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
    const all=[...walk,...rooms,...stops];
    if (!all.every(([x,y,z])=>d.isChunkLoaded({x,y,z})))return;
    if(!firstTick)firstTick=system.currentTick;
    if(system.currentTick-firstTick<20)return;
    checked=true;
    const errors=[];
    for (const [x,y,z,floor,body,head] of [...walk,...rooms]) {
        const col=[-1,0,1].map(offset=>d.getBlock({x,y:y+offset,z}).typeId);
        if (col[0]!==floor||col[1]!==body||col[2]!==head)errors.push([x,y,z,col,[floor,body,head]]);
    }
    for (const [x,y,z] of stops) {
        if (![0,1].every(dy=>d.getBlock({x,y:y+dy,z}).isAir))errors.push(["site",x,y,z]);
    }
    const kit=d.getBlock({x:13,y:65,z:18}).getComponent("minecraft:inventory").container;
    const items=Array.from({length:7},(_,i)=>kit.getItem(i+9)?.typeId);
    console.warn("PROBE BARREL "+items.join(" "));
    console.warn("PROBE ROUTE positions="+walk.length+" rooms="+rooms.length+" stops="+stops.length+
        " storedResidents="+residents.filter((_,i)=>world.getDynamicProperty("me3a:resident_"+i)).length+
        " tick="+system.currentTick+" elapsedMs="+(Date.now()-start)+" differences="+errors.length+" "+JSON.stringify(errors.slice(0,4)));
},5);
