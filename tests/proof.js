import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
system.runInterval(() => {
  const d = world.getDimension("overworld");
  if (world.getDynamicProperty("me3a:proof")) return;
  if (d.getBlock({x:0,y:62,z:6})?.typeId !== "minecraft:gold_block") return;
  const npc = d.spawnEntity("minecraft:villager_v2", {x:2.5,y:65,z:0.5});
  npc.nameTag = "Aster";
  world.setDynamicProperty("me3a:proof", true);
  console.warn("Proof: " + npc.nameTag + " / " + typeof ActionFormData);
}, 40);
