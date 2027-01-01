"""Public spaces, agriculture and wayfinding details, on the same height survey."""
import random, math
from .bedrock import block,sign,SEED

def landmarks(w,h):
    r=random.Random(SEED+22)
    put=w.put
    box=w.box
    def ground(x,z):return int(h[x-w.x0,z-w.z0])
    def board(x,z,text,y=64):
        put(x,y+1,z,'standing_sign')
        w.entity(x,y+1,z,'Sign',**sign(text))
    def lamp(x,z,y=64):
        put(x,y+1,z,'stone_bricks')
        box(x,y+2,z,x,y+3,z,'spruce_fence')
        put(x,y+4,z,'lantern')
    for center,span in ((104,12),(239,18)):
        for x in range(center-span,center+span+1):
            box(x,64,-3,x,64,3,'spruce_planks' if x%4 else block('oak_log',pillar_axis='z'))
            box(x,65,-3,x,67,3,'air')
            for z in (-3,3):
                if (x-center)%6==0:
                    box(x,59,z,x,65,z,'stone_bricks')
                    put(x,66,z,'lantern')
                    box(x,61,-2,x,63,2,'mossy_stone_bricks')
                else:put(x,65,z,'spruce_fence')
    # A low landing, accessible from the west bank of the Brandywine.
    box(220,65,6,234,67,10,'air')
    box(220,64,7,225,64,9,'oak_planks')
    box(226,63,7,234,63,9,'spruce_planks')
    box(226,64,7,234,64,9,'air')
    for u in (226,230,234):
        for v in (7,9):
            box(u,59,v,u,64,v,'oak_log')
            put(u,65,v,'lantern')
    board(222,6,'Пристань\nBoats\nBrandywine')
    # Field walks around irrigation furrows.
    for x1,z1,x2,z2 in [(-86,-92,-48,-65),(-85,62,-41,90),(44,67,81,91),(1,-92,25,-67)]:
        for x in range(x1,x2+1):
            for z in range(z1,z2+1):
                put(x,65,z,'air')
                if x in (x1,x2) or z in (z1,z2):
                    if (x-x1)%15!=5:put(x,65,z,'oak_fence')
                elif (x-x1)%8==0:put(x,64,z,'water')
                else:
                    put(x,64,z,'farmland')
                    put(x,65,z,'wheat',growth=r.choice([5,6,7,7,7]))
    def paddock(x1,z1,x2,z2):
        box(x1,65,z1,x2,67,z2,'air')
        for z in (z1,z2):box(x1,65,z,x2,65,z,'oak_fence')
        for x in (x1,x2):box(x,65,z1,x,65,z2,'oak_fence')
        box(x1+1,65,z1+1,x1+3,65,z1+2,'hay_block')
        put(x2-2,65,z2-2,'composter')
    paddock(33,-89,54,-66)
    paddock(379,41,401,52)
    paddock(-74,38,-55,52)
    box(-73,66,39,-70,66,41,'spruce_slab')
    # Riverside mill with sails and a separate paddle wheel.
    box(74,76,-78,76,80,-77,'stripped_oak_log')
    box(75,77,-78,75,77,-66,'oak_log')
    for t in range(1,11):
        for dx,dy in [(t,0),(0,t),(-t,0),(0,-t)]:
            put(75+dx,77+dy,-66,'spruce_planks')
            if t>2:
                for q in (1,2):put(75+dx+q*dy//t,77+dy-q*dx//t,-66,'white_wool' if t%4 else 'yellow_wool')
    put(75,77,-65,'me3a:star_tile')
    box(85,67,-78,92,67,-78,block('oak_log',pillar_axis='x'))
    for t in range(-5,6):
        for v in range(-5,6):
            if 19<t*t+v*v<31 or t==0 or v==0:
                box(90,67+t,-78+v,92,67+t,-78+v,'dark_oak_planks' if (t+v)%2 else 'spruce_planks')
    # Bree has a continuous hedge with a covered arch on the west road.
    for x in (365,495):
        for z in range(-96,97):
            if abs(z)<5:continue
            base=ground(x,z)
            box(x,base,z,x,base+r.choice([3,4]),z,'oak_leaves')
            if z%8==0:box(x,base,z,x,base+5,z,'dark_oak_log')
        for s in (-1,1):
            box(x-1,64,s*5,x+1,72,s*6,'stone_bricks')
            box(x-1,69,s*4,x+1,71,s*4,'spruce_log')
            put(x-2,69,s*5,'me3a:star_tile')
            put(x-2,70,s*5,'lantern')
        box(x-1,71,-5,x+1,72,5,'dark_oak_planks')
        for dx in range(-3,4):box(x+dx,75-abs(dx),-7,x+dx,75-abs(dx),7,'dark_oak_planks')
        put(x-2,72,0,'me3a:star_tile')
    # Masonry well with a crossbeam and water one block below the coping.
    for x,z in [(437,6),(-10,6)]:
        box(x-2,63,z-2,x+2,65,z+2,'mossy_stone_bricks')
        box(x-1,64,z-1,x+1,64,z+1,'water')
        box(x-1,65,z-1,x+1,65,z+1,'air')
        for a in (-2,2):box(x+a,66,z,x+a,69,z,'oak_log')
        box(x-2,69,z,x+2,69,z,'spruce_log')
        put(x,68,z,'lantern',hanging=True)
        for t in range(-2,3):box(x-3,72-abs(t),z+t,x+3,72-abs(t),z+t,'spruce_planks')
    for x,z,col in [(-12,-7,'yellow'),(12,-7,'green'),(27,8,'red'),(421,7,'blue'),(440,-7,'cyan'),(459,-6,'green')]:
        box(x-3,65,z-2,x+3,68,z+2,'air')
        for u in (-3,3):
            for v in (-1,1):box(x+u,65,z+v,x+u,67,z+v,'spruce_fence')
        for u in range(-3,4):
            box(x+u,68,z-2,x+u,68,z+2,'white_wool' if u%2 else col+'_wool')
            if abs(u)<3:put(x+u,65,z,r.choice(['me3a:pie_table','me3a:tea_table','pumpkin','melon_block','me3a:herbs']))
    # Lantern tree, party benches and orchard.
    from .land import tree
    tree(w,0,64,47,r,True)
    for dx in (-9,-6,6,9):
        for dz in range(44,51):
            put(dx,65,dz,'me3a:pie_table' if abs(dx)==6 else 'me3a:ottoman')
        lamp(dx,52)
    for x in (-49,-40,-30,32,41,50,59,68,77):
        tree(w,x,64,47,r)
    for x,z in [(-18,10),(18,10),(-23,-10),(24,-11),(53,7),(54,-7),(-53,7),(-54,-8)]:
        tree(w,x,64,z,r)
    for x,z in [(373,11),(372,-15),(406,-9),(411,12),(445,-12),(477,10),(481,-12),
                (416,46),(439,45),(466,43),(434,-48),(462,-45),(388,-48)]:
        tree(w,x,64,z,r)
    for x in [-86,-59,-27,8,31,59,83,382,404,446,475]:
        for z in (-4,4):lamp(x,z)
    for x,z in [(137,14),(164,26),(193,16),(265,-8),(307,-18),(339,-10),(515,3)]:lamp(x,z,ground(x,z))
    for x,z,msg in [(4,4,'Шир · Shire\nБэг-Энд +Z\nBag End  ↑\nБри / Bree +X'),(78,-5,'Мельница −Z\nMill 75 −70\nБри +X →'),
                   (215,4,'Брендивайн\nBrandywine\nБри → 214'),(348,3,'Бри →\nBree\nПони / Pony\n429 −17'),
                   (434,-5,'Гарцующий\nпони −Z\nPrancing Pony'),(488,4,'Заверть →\nWeathertop\n← Shire')]:
        board(x,z,msg,ground(x,z))
    for x,z in [(342,101),(373,119),(361,92)]:
        for dx,dz in [(-4,-5),(4,-5),(-4,5),(4,5)]:
            y=ground(x+dx,z+dz)
            box(x+dx,y,z+dz,x+dx,y+4,z+dz,'cracked_stone_bricks')
            put(x+dx,y+5,z+dz,'mossy_cobblestone')
    for x,z,ru,en in [(0,6,'Бэг-Энд','Bag End'),(0,-12,'Зелёный дракон','Green Dragon'),(75,-59,'Мельница','Water Mill'),
         (104,0,'Мост у Воды','Water Bridge'),(239,0,'Брендивайн','Brandywine'),(365,0,'Западные ворота','West Gate'),
         (430,0,'Площадь Бри','Bree Square'),(429,-10,'Гарцующий пони','Prancing Pony')]:
        put(x,65,z,'air')
        w.sites.append(dict(ru=ru,en=en,pos=[x,65,z]))
    for job,x,z,name in [('gardener',4,10,'Ива · Ivy'),('baker',-11,-4,'Тим · Tim'),('miller',73,-64,'Рут · Ruth'),
      ('host',2,-15,'Рябин · Rowan'),('watch',368,2,'Олден · Alden'),('smith',393,-8,'Терн · Thorn'),
      ('merchant',422,4,'Лина · Lina'),('host',427,-11,'Ясен · Ash'),
      ('pony',8,2,'Корица · Cinnamon'),('hare',-21,24,'Лист · Leaf'),('goose',91,7,'Иней · Frost'),
      ('minecraft:sheep',44,-72,'Мята · Mint'),('minecraft:chicken',-60,44,'Пух · Down'),
      ('minecraft:horse',392,46,'Каштан · Chestnut'),('minecraft:horse',48,-80,'Овёс · Oats'),
      ('hobbit',6,11,'Морошка · Cloudberry'),('gondor',434,-9,'Орвен · Orwen'),
      ('dwarf',397,-7,'Брун · Brun')]:
        box(x,65,z,x,67,z,'air')
        w.people.append(dict(kind=job if ':' in job else 'me3a:'+job,pos=[x,65,z],name=name))
