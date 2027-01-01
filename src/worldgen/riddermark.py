"""Stepped timber town, horse yards and occupied longhouses."""
import nbtlib as n
from .south import pave
from .chambers import Room
from .range import post,stop

def door(w,x,y,z,kind='spruce_door',direction='north'):
    for i in range(2):
        w.put(x,y+i,z,kind,upper_block_bit=bool(i),**{'minecraft:cardinal_direction':direction})

def gear(w,x,y,z):
    item=n.Compound(Name=n.String('me3a:horse_crest'),Count=n.Byte(1),Damage=n.Short(0),Slot=n.Byte(0),WasPickedUp=n.Byte(0))
    w.entity(x,y,z,'Barrel',Items=n.List[n.Compound]([item]),Findable=n.Byte(0))

def house(w,key,title,x,y,z,a,b,style,region='Rohan',stone=False):
    """North-facing. z is threshold, b is depth. Keep the centre aisle clear."""
    Q=w.put;B=w.box
    high=style=='king';stable=style=='stable'
    H=12 if high else 7 if stable or stone else 6
    wall='stone_bricks' if stone else 'stripped_spruce_log' if style in ('smith','guard') else 'stripped_oak_log'
    beam='polished_deepslate' if stone else 'dark_oak_log'
    floor='polished_andesite' if stone else 'spruce_planks'
    pillar='me3a:iron_flute' if stone else 'me3a:sun_pillar'
    accent='me3a:khazad' if stone else 'me3a:horse_tile'
    mat='dark_prismarine' if stone else 'hay_block' if style not in ('smith','guard') else 'spruce_planks'
    B(x-a-1,y-2,z-1,x+a+1,y,z+b+1,'cobblestone')
    B(x-a,y,z,x+a,y+H,z+b,wall)
    B(x-a+1,y+1,z+1,x+a-1,y+H-1,z+b-1,'air')
    B(x-a,y,z,x+a,y,z+b,floor)
    B(x-a,y+H,z,x+a,y+H,z+b,floor)
    room=Room(w,key,title,region,x-a,y,z,x+a,y+H,z+b,(x,y+1,z),(x,y+1,z+2))
    w.buildings[-1]['type']='stable' if stable else 'longhouse' if not stone else 'garrison'
    def f(i,j,h,k):room.place(x+i,y+h,z+j,k if ':' in k or k in ('anvil','crafting_table','barrel','bookshelf','loom','cartography_table','blast_furnace','hay_block','composter','copper_block','gold_block','green_carpet','red_carpet') else 'me3a:'+k)
    def light(i,j,h=2):room.light(x+i,y+h,z+j,'me3a:bower_lamp' if not stone else 'me3a:dwarf_lamp')
    for s in (-1,1):
        for j in range(0,b+1):
            if j%4==0 or j==b:
                B(x+s*a,y+1,z+j,x+s*a,y+H,z+j,beam)
                Q(x+s*a,y+H-1,z+j,accent)
            elif j%2==0:B(x+s*a,y+2,z+j,x+s*a,y+H-2,z+j,'yellow_stained_glass')
        for side in (0,b):
            for i in range(2,a,3):
                B(x+i*s,y+1,z+side,x+i*s,y+H-1,z+side,pillar)
                Q(x+i*s,y+H-1,z+side,accent)
                if i+1<a:B(x+(i+1)*s,y+2,z+side,x+(i+1)*s,y+H-2,z+side,'yellow_stained_glass')
        for j in range(2,b-1,5):
            B(x+s*(a-1),y+H-1,z+j,x,y+H-1,z+j,beam)
            light(s*(a-2),j,H-2)
        for t in (0,b):
            B(x+s*2,y+1,z+t+(-1 if not t else 1),x+s*2,y+H-1,z+t+(-1 if not t else 1),beam)
        Q(x+2*s,y+3,z-2,'me3a:bower_lamp')
        for i in range(a+2):
            h=y+H+(a+1-i)*(1 if high else .68)
            h=int(h)
            B(x+s*i,h,z-2,x+s*i,h,z+b+2,mat)
            if not stone and i and i%3==0:
                B(x+s*i,h,z-2,x+s*i,h,z+b+2,'yellow_terracotta')
            for j in (-2,b+2):
                B(x+s*i,y+H,z+(0 if j<0 else b),x+s*i,h,z+(0 if j<0 else b),wall)
                Q(x+s*i,h,z+j,beam)
                Q(x+s*i,h,z+j+(1 if j<0 else -1),'stripped_birch_log')
                if i%3==0:Q(x+s*i,h-1,z+j,accent)
    crest=y+H+int((a+1)*(1 if high else .68))
    B(x,crest,z-3,x,crest,z+b+3,beam)
    for j in (-2,b+2):
        Q(x,crest+1,z+j,accent)
        if not stone:
            t=1 if j>0 else -1
            for k in range(3):B(x,crest+k+1,z+j+t*k,x,crest+k+2,z+j+t*(k+1),'stripped_oak_log')
            Q(x,crest+3,z+j+t*3,'me3a:horse_tile')
    if high:
        for i in range(-4,5):
            for h in range(-4,5):
                if i*i+h*h<=17:Q(x+i,y+H+2+h,z-1,'green_wool' if i*i+h*h<11 else 'yellow_terracotta')
        for h in range(4):Q(x,y+H+h,z-2,'me3a:horse_tile')
    B(x-1,y+1,z,x+1,y+4,z,'air')
    if not stable:
        for i in (-1,1):B(x+i,y+1,z,x+i,y+4,z,beam)
        door(w,x,y+1,z,'dark_oak_door' if stone else 'spruce_door')
        Q(x,y+3,z,accent);Q(x,y+4,z,wall)
    if high:
        for s in (-1,1):
            for j in (4,10,16,22,28):
                B(x+8*s,y+1,z+j,x+8*s,y+H-1,z+j,pillar)
                for h in (1,9,10):Q(x+s*8,y+h,z+j,accent)
                for k in range(1,5):Q(x+s*(8-k),y+7+k,z+j,beam)
                light(s*7,j,4)
                for k in range(3):
                    B(x+10*s,y+5+k%2,z+j+k,x+10*s,y+10,z+j+k,'green_wool')
                    Q(x+10*s,y+7,z+j+k,accent)
            for j in range(5,21):
                f(5*s,j,1,'tea_table' if j%3 else 'pie_table')
                if j%2:f(6*s,j,1,'bench');f(4*s,j,1,'ottoman')
            for j in (22,24,26,28):
                f(s*10,j,1,'tool_rack' if j<26 else 'barrel')
                f(s*9,j,1,'anvil' if j==22 else 'gem_crate')
            for j in (3,12,21,28):light(3*s,j,3)
            for k in range(3):
                B(x+s*(k+1),y+1,z+27,x+s*(k+1),y+5-k,z+27,beam)
                f(s*(k+1),27,6-k,'horse_tile')
        for j in range(2,25):
            for i in (-1,0,1):f(i,j,1,'green_carpet' if not i else 'runner')
        f(0,26,1,'velvet');f(0,27,1,'velvet')
        B(x,y+2,z+27,x,y+6,z+27,'green_wool')
        f(0,27,7,'horse_tile')
        B(x-4,y+1,z+29,x+4,y+4,z+29,'stone_bricks')
        for i in range(-2,3):f(i,28,2,'hearth')
        for i in (-9,9):
            for j in (5,10,15):f(i,j,1,'tool_rack')
    elif stable:
        for s in (-1,1):
            for j in (2,7,12):
                B(x+s*3,y+1,z+j,x+s*(a-1),y+2,z+j,beam)
                f(4*s,j+1,1,'hay_block');f(5*s,j+2,1,'composter');f(5*s,j+3,1,'hay_block')
                light(3*s,j,3)
        f(0,b-1,1,'barrel');f(-1,b-1,1,'tool_rack');f(1,b-1,1,'larder')
    elif style=='smith':
        for i in range(-2,3):
            f(i,b-1,1,'blast_furnace' if i%2 else 'hearth')
            f(i,b-1,2,'hearth')
        for s in (-1,1):
            for j,k in enumerate(['barrel','tool_rack','crafting_table','anvil','gem_crate','copper_block']):
                f(s*(a-2),2+j,1,k)
            light(s*2,b-3)
    else:
        layout={'loom':0,'farm':1,'guard':2,'guest':3,'barracks':4,'store':5,'mess':6}[style]
        # L-shaped alcove, two sleeping bays or an open table with a spindle rack.
        if layout==0:
            B(x-a+1,y+1,z+6,x-2,y+4,z+6,wall)
            B(x-2,y+1,z+6,x-2,y+3,z+8,pillar)
        if layout in (2,4):
            for s in (-1,1):B(x+s*3,y+1,z+5,x+s*(a-1),y+3,z+5,wall)
        for s in (-1,1):
            if layout in (4,5):
                for j in range(2,b-1,4):
                    if layout==4:room.bed(x+s*2,y+1,z+j)
                    else:
                        for k in (3,4):
                            f(s*k,j,1,'barrel');f(s*k,j,2,'gem_crate')
            for j in (2,3,4):
                f(s*(a-1),j,1,['loom','larder','tool_rack','bookshelf','tool_rack','larder','pie_table'][layout])
            if layout not in (4,5,6):
                room.bed(x+s*(a-2),y+1,z+b-3)
            f(s*(a-1),b-1,1,'barrel')
            light(s*(a-1),b-1,2)
            for j in range(6,b-2,2):
                if layout in (0,4):continue
                f(s,j,1,'tea_table' if j%4 else 'pie_table');f(s*2,j,1,'bench')
        if style=='guard':gear(w,x+a-1,y+1,z+b-1)
        if layout!=5:
            f(0,b-1,1,'hearth');f(1,b-1,1,'pottery');f(-1,b-1,1,'herbs')
    return room

def build(w):
    Q=w.put;B=w.box
    for z in range(1084,1238):
        h=next((y-1 for x,y,c in w.paths['south'] if c==z),84)
        for x in (1452,1568):
            B(x,61,z,x,h+5,z,'spruce_log')
            if z%3==0:Q(x,h+6,z,'stripped_oak_log')
            if z%12==0:Q(x,h+7,z,'lantern')
    for z,y in [(1084,66),(1237,84)]:
        for x in range(1452,1569):
            if z==1084 and abs(x-1510)<4:continue
            B(x,61,z,x,y+5,z,'spruce_log');Q(x,y+6+(x%2),z,'stripped_oak_log')
            if x%9==0:Q(x,y+7,z,'lantern')
    for s in (-1,1):
        u=1510+s*6
        B(u-2,66,1081,u+2,76,1087,'dark_oak_log')
        for k in range(4):B(u-3+k,77+k,1080+k,u+3-k,77+k,1088-k,'hay_block')
        Q(u,81,1084,'me3a:horse_tile')
        for dx in (-2,2):B(u+dx,67,1080,u+dx,75,1080,'me3a:sun_pillar')
    B(1506,73,1083,1514,75,1085,'spruce_log')
    for x in range(1506,1515):Q(x,74,1082,'me3a:horse_tile')
    for z,y in [(996,66),(1091,66),(1121,70),(1150,76),(1190,84)]:
        pave(w,'lane'+str(z),[(1462,z,y),(1558,z,y)],0,2,lit=False)
    lots=[('stead','Хутор у брода',1478,66,1001,7,12,'farm'),('hayloft','Конный двор равнин',1543,66,1001,7,18,'stable'),
        ('gatehouse','Дозор всадников',1488,66,1095,6,11,'guard'),('stalls','Стойла Медусельда',1537,66,1095,7,18,'stable'),
        ('weave','Дом пряхи',1475,70,1126,6,13,'loom'),('saddle','Дом седельника',1494,70,1126,5,11,'farm'),
        ('horseshoe','Кузница подков',1541,70,1126,7,13,'smith'),('guest','Гостевой очаг',1484,76,1155,8,14,'guest'),
        ('mead','Медовый дом',1535,76,1155,6,13,'mess'),('gold','Медусельд',1510,84,1199,11,30,'king')]
    # Cut level yards into the hillside. Retaining walls keep terraces usable on the flanks.
    for key,title,x,y,z,a,b,style in lots:
        B(x-a-2,60,z-4,x+a+2,y,z+b+2,'grass_block')
        B(x-a-2,y+1,z-4,x+a+2,125,z+b+2,'air')
        B(x-1,y,z-4,x+1,y,z,'stone_bricks')
        house(w,key,title,x,y,z,a,b,style)
    # Deep carved porch and two open hearth courts frame the hilltop.
    for s in (-1,1):
        for v in (1194,1197):
            a=1510+s*4
            B(a,85,v,a,92,v,'me3a:sun_pillar')
            for h in (85,91):Q(a,h,v,'me3a:horse_tile')
            Q(a,88,v-1,'me3a:bower_lamp')
        for k in range(6):
            a=1510+s*k
            B(a,97-k,1193,a,97-k,1199,'hay_block')
            Q(a,97-k,1193,'stripped_spruce_log')
            B(a,96-k,1194,a,96-k,1194,'dark_oak_log')
            if k%2==0:Q(a,96-k,1193,'me3a:horse_tile')
        for k in range(12):
            u,v=1510+(7+k)*s,1194
            B(u,84,v-1,u,84,v+2,'stone_bricks')
            Q(u,85,v,'me3a:bench' if k%4 else 'me3a:planter')
            if k in (3,10):
                B(u,85,v+1,u,91,v+1,'stripped_spruce_log')
                Q(u,92,v+1,'me3a:horse_tile')
                B(u+s,88,v+1,u+2*s,91,v+1,'green_wool')
                Q(u+s,90,v+1,'me3a:horse_tile')
        for v in range(1201,1229,4):
            u=1510+s*13
            B(u,84,v,u,85,v,'cobblestone')
            B(u,86,v,u,92,v,'spruce_log')
            Q(u,88,v-s,'me3a:bower_lamp')
            B(u-s,93,v,u,94,v,'stripped_spruce_log')
            B(u-s,95,v,u-s,96,v,'me3a:horse_tile')
        for v in (1205,1218):
            u=1510+s*20
            for i in range(-4,5):
                for j in range(-4,5):
                    if i*i+j*j>18:continue
                    Q(u+i,84,v+j,'coarse_dirt' if i*i+j*j<12 else 'moss_block')
                    if 11<i*i+j*j<16:Q(u+i,85,v+j,'me3a:bench' if i%2 else 'oxeye_daisy')
            B(u-1,85,v-1,u+1,85,v+1,'stone_bricks')
            Q(u,86,v,'campfire');w.entity(u,86,v,'Campfire')
    for a,c in [(1465,967),(1534,969),(1551,970),(1465,1042)]:
        for i in range(15):
            for j in range(17):
                x,z=a+i,c+j
                B(x,60,z,x,66,z,'dirt');B(x,67,z,x,85,z,'air')
                if not i or i==14 or not j or j==16:Q(x,66,z,'stripped_oak_log')
                elif i in (4,11):Q(x,66,z,'water')
                else:Q(x,66,z,'farmland');Q(x,67,z,'wheat')
    for x,z in [(1492,1004),(1553,1096)]:
        back=996 if z==1004 else 1091
        B(x+4,62,back,x+6,66,z,"stone_bricks")
        B(x+4,67,back,x+6,71,z,"air")
        B(x,65,z,x+10,66,z+13,'grass_block');B(x,67,z,x+10,89,z+13,'air')
        for u in range(11):
            for v in range(14):
                if u in (0,10) or (v==13 or v==0 and abs(u-5)>1):Q(x+u,67,z+v,'spruce_log')
        Q(x+2,67,z+3,'hay_block');Q(x+8,67,z+3,'hay_block')
    post(w,1507,67,992,'Фермы ±X\nFarms ±X\nЭдорас +Z\nEdoras +Z')
    post(w,1513,67,1090,'Стойла +X\nStalls +X\nШлем −X\nHelm −X')
    post(w,1507,85,1187,'Медусельд\nMeduseld +Z')
    for x,y,z,ru,en in [(1510,67,996,'Степи Рохана','Rohan plains'),(1510,67,1079,'Ворота Эдораса','Edoras gate'),
        (1510,85,1190,'Эдорас','Edoras'),(1537,67,1101,'Конюшни','Royal stables')]:stop(w,x,y,z,ru,en)
    for kind,name,x,y,z in [('horse','Заря · Dawn',1497,67,1010),('pony','Чабрец · Thyme',1539,67,1101),
        ('rider','Остролист · Holly',1488,67,1099),('weaver','Лён · Flax',1476,71,1130),
        ('rider','Буря · Gale',1512,85,1222),('horse','Сокол · Hawk',1558,67,1103)]:
        w.people.append(dict(kind=('minecraft:' if kind=='horse' else 'me3a:')+kind,name=name,pos=[x,y,z]))
