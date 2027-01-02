import { world, system } from "@minecraft/server";
import { stops } from "./route.js";

let serial=0;
// A temporary area keeps both sides of a chunk boundary available through landing.
// The caller retains its position on capacity exhaustion, stale entities or blocked pads.
export async function travel(entity,selection) {
  const [x,y,z]=stops[selection], point={x:x+.5,y,z:z+.5};
  const d=world.getDimension("overworld");
  const manager=world.tickingAreaManager;
  const name="me3a_travel_"+system.currentTick+"_"+(++serial);
  let held=false;
  try {
    if (!d.isChunkLoaded(point)) {
      const area={dimension:d,from:{x:x-2,y:y-1,z:z-2},to:{x:x+2,y:y+2,z:z+2}};
      if (!manager.hasCapacity(area)) return false;
      await manager.createTickingArea(name,area);
      held=true;
    }
    if (!entity.isValid || !d.isChunkLoaded(point)) return false;
    const floor=d.getBlock({x,y:y-1,z});
    if (!floor || floor.isAir || floor.isLiquid ||
        ![0,1].every(dy=>d.getBlock({x,y:y+dy,z})?.isAir)) return false;
    const yaw=[1,2,7,9,11,21,34,36,43,49,50,51].includes(selection)?180:[12,13,14,15,16,17,20,24,44,45,52].includes(selection)?-90:0;
    return entity.tryTeleport(point,{dimension:d,checkForBlocks:true,keepVelocity:false,rotation:{x:0,y:yaw}});
  } finally {
    if (held) system.runTimeout(()=>{
      if (manager.hasTickingArea(name)) manager.removeTickingArea(name);
    },40);
  }
}
