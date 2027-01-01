"""White Mountains, stepped citadel and the drowned crossing. All heights denote floor blocks."""
import math,random
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
import nbtlib as n
from .bedrock import World,SEED,block
from .south import curve,pave
from .range import post,stop
from .chambers import Room
from .riddermark import door
from .towers import straight

WHITE='quartz_block';STONE='polished_diorite';TRIM='quartz_pillar'
BLUE='dark_prismarine';TREE='me3a:silver_bough';LAMP='me3a:beacon_lamp'
BANDS=[[1664,928,1888,1136],[1744,1136,1968,1296],[1808,1296,2096,1392],
       [2096,1312,2224,1392],[1904,1392,2400,1616]]
def extend(old):
    w=World((old.x0,old.z0,2400,1616))
    for k in ('actors','people','buildings','paths','sites'):setattr(w,k,getattr(old,k))
    w.regions=old.regions+BANDS
    a,b=old.blocks.shape[:2]
    w.blocks[:a,:b]=old.blocks;w.biomes[:a//16,:b//16]=old.biomes
    count=terrain(w)
    roads(w)
    city(w)
    crossing(w)
    return w,count

def terrain(w):
    from .land import tree
    x,z=np.mgrid[1664:2400,928:1616]
    rng=np.random.default_rng(SEED+501)
    inside=np.zeros_like(x,bool)
    for a,b,c,d in BANDS:inside|=(x>=a)&(x<c)&(z>=b)&(z<d)
    dist=distance_transform_edt(np.pad(inside,1))[1:-1,1:-1]-1
    def ramp(v):
        f=np.clip(v,0,1)
        return f*f*(3-2*f)
    def noise(s):
        p=gaussian_filter(rng.normal(size=x.shape),s)
        return p/p.std()
    hills=noise(14);crags=noise(5)
    h=68+5*hills+2*crags
    belt=abs(x-1726-.57*(z-1100))
    h+=np.maximum(0,39-belt*.87)*ramp((z-1050)/99)*ramp((1370-z)/45)
    h+=ramp((z-1502)/65)*ramp((170-abs(x-2020))/52)*(48+3*crags)
    h+=(66-h)*ramp((1.1-np.maximum(abs(x-2020)/113,abs(z-1462)/96))*6)
    river=abs(x-2240-8*np.sin((z-1510)/31))
    h+=(66+1.6*crags-h)*ramp((86-river)/38)
    h=64+(h-64)*ramp(dist/14)
    cut=ramp((24-river)/9)*ramp((dist-1)/14)
    h=np.rint(np.clip(h+cut*(58+np.minimum(4,river*.24)-h),54,121)).astype(int)
    wet=(h<63)&(cut>.1)
    leaf=(x>2290)
    tile=np.select([wet,h>108,h>85,leaf&(hills<-.4)],[block('gravel'),block('snow'),block('stone'),block('moss_block')],default=block('grass_block'))
    part=w.blocks[1664-w.x0:,928-w.z0:]
    part[:,:,0]=block('bedrock');part[:,:,1:114]=block('stone')
    for Y in range(50,122):
        part[:,:,Y+64]=np.select([h==Y,h>Y+3,h>Y,wet&(Y<=63)],[tile,block('stone'),block('dirt'),block('water')],default=0)
    w.biomes[(1664-w.x0)//16:,(928-w.z0)//16:]=np.select([river<20,h>85,leaf],[7,3,4],default=1)[8::16,8::16]
    r=random.Random(30185);count=0
    natural=(dist>8)&(h<83)&~wet&(river>20)&~((abs(x-2020)<98)&(z>1395))
    for i,j in np.argwhere(natural&(rng.random(h.shape)<.16)):
        w.put(int(x[i,j]),int(h[i,j]+1),int(z[i,j]),r.choice(['short_grass']*13+['poppy','oxeye_daisy','allium']))
    for i,j in np.argwhere(natural&(rng.random(h.shape)<np.where(leaf,.021,.0029))):
        u,v=int(x[i,j]),int(z[i,j])
        if u>2160 and abs(v-1510)<43:continue
        tree(w,u,int(h[i,j]),v,r);count+=1
    return count

def roads(w):
    B=w.box;Q=w.put
    def way(key,line,axis=1):
        for x,z,h in curve(line):
            if axis:B(x-4,h+1,z,x+4,125,z,'air')
            else:B(x,h+1,z-3,x,125,z+3,'air')
        pave(w,key,line,axis,3,lit=False)
        for i,(x,y,z) in enumerate(w.paths[key]):
            if i%13!=6 or min(abs(x-2020)+abs(z-1370),abs(x-1800)+abs(z-996))<7:continue
            u,v=(x-3,z) if axis else (x,z+3)
            Q(u,y-1,v,'stone_bricks');Q(u,y,v,'cobblestone');Q(u,y+1,v,LAMP)
    way('beacons',[(1558,996,66),(1613,996,66),(1638,996,74),(1649,996,74),(1663,996,64),
                   (1696,996,66),(1742,977,66),(1800,996,66)],0)
    way('anorian',[(1800,996,66),(1800,1022,66),(1800,1054,74),(1839,1112,74),(1839,1160,67),
         (1884,1228,67),(1884,1266,72),(1934,1330,72),(1934,1360,66),(1934,1370,66)])
    way('pelennor',[(1934,1370,66),(2158,1370,66)],0)
    way('causeway',[(2158,1370,66),(2158,1510,66)])
    # Rest stations along the long descent. Covered benches, watch fires and sightlines.
    for x,z,h in [(1810,1016,66),(1849,1115,74),(1894,1233,68),(1944,1332,72)]:
        B(x-6,58,z-5,x+5,h,z+5,'stone_bricks');B(x-6,h+1,z-5,x+5,126,z+5,'air')
        for s in (-1,1):
            for t in (-1,1):B(x+4*s,h+1,z+4*t,x+4*s,h+5,z+4*t,'stripped_spruce_log')
            B(x-3,h+1,z+3*s,x+2,h+1,z+3*s,'me3a:bench')
            Q(x-4,h+3,z+3*s,LAMP)
        for i in range(3):B(x-5+i,h+6+i,z-5+i,x+5-i,h+6+i,z+5-i,BLUE)
        B(x+3,h+1,z-1,x+5,h+2,z+1,'stone_bricks')
        Q(x+4,h+3,z,'campfire');w.entity(x+4,h+3,z,'Campfire')
    post(w,1559,67,993,'Гондор +X\nGondor +X\nРохан −X\nRohan −X')
    post(w,1803,67,999,'Гондор +Z\nGondor +Z\nРохан −X\nRohan −X')
    post(w,1937,67,1367,'Город +X\nCity +X')
    post(w,2017,67,1367,'Город +Z\nCity +Z\nАндуин +X\nRiver +X')
    post(w,2155,67,1373,'Осгилиат +Z\nOsgiliath +Z')
    stop(w,1800,67,1016,'Сигнальные огни','Beacon road')
    stop(w,2020,67,1370,'Пеленнор','Pelennor')

def residence(w,key,name,x,y,z,a,b,style,region='Gondor'):
    """Pale vaulted town house. Reference point is the lower door."""
    B=w.box;Q=w.put;H=y+7
    B(x-a-1,y,z-1,x+a+1,y,z+b+1,STONE)
    B(x-a,y+1,z,x+a,H,z+b,WHITE)
    B(x-a+1,y+1,z+1,x+a-1,H-1,z+b-1,'air')
    B(x-a+1,y,z+1,x+a-1,y,z+b-1,'birch_planks')
    room=Room(w,key,name,region,x-a,y,z,x+a,H,z+b,(x,y+1,z),(x,y+1,z+2))
    w.buildings[-1]['type']='house'
    for s in (-1,1):
        for j in range(0,b+1,3):
            u=x+s*a
            B(u,y+1,z+j,u,H,z+j,TRIM)
            if j+1<b:B(u,y+2,z+j+1,u,y+4,z+j+1,'glass')
        for i in range(2,a,3):
            u=x+s*i
            for v in (z,z+b):
                B(u,y+1,v,u,H,v,TRIM)
                if i+1<a:B(u+s,y+2,v,u+s,y+5,v,'white_stained_glass')
        Q(x+2*s,y+3,z-1,LAMP)
        for j in (2,b-2):room.light(x+s*(a-2),y+4,z+j,LAMP)
        for j in (1,b-1):B(x+s*(a-1),y+6,z+j,x,y+6,z+j,'stripped_birch_log')
        for i in range(a+2):
            h=H+int((a+1-i)*.54)
            B(x+s*i,H,z,x+s*i,h,z+b,STONE)
            B(x+s*i,h,z-1,x+s*i,h,z+b+1,BLUE if style not in ('loom','cook') else 'oxidized_cut_copper')
            Q(x+s*i,h,z-1,TRIM)
    door(w,x,y+1,z,'dark_oak_door')
    Q(x,y+4,z,TREE)
    def f(i,j,k,h=1):room.place(x+i,y+h,z+j,k)
    if style=='guard':
        for s in (-1,1):
            for j in (2,6):room.bed(x+3*s,y+1,z+j)
            for j in range(2,b-1,2):f(s*(a-1),j,'me3a:tool_rack')
        f(-1,b-1,'anvil');f(1,b-1,'barrel');f(0,b-1,'me3a:ledger')
        item=n.Compound(Name=n.String('me3a:swan_crown'),Count=n.Byte(1),Damage=n.Short(0),Slot=n.Byte(0),WasPickedUp=n.Byte(0))
        w.entity(x+1,y+1,z+b-1,'Barrel',Items=n.List[n.Compound]([item]),Findable=n.Byte(0))
    elif style=='smith':
        for i in range(-2,3):
            f(i,b-1,'blast_furnace' if i%2 else 'me3a:hearth');f(i,b-1,'me3a:hearth',2)
        for j in (2,4,6):
            f(3,j,'anvil');f(-3,j,'me3a:tool_rack');f(-4,j+1,'barrel')
    elif style=='council':
        for j in range(3,b-2):
            for s in (-1,1):
                f(s,j,'cartography_table' if j%3 else 'me3a:reading_desk')
                if j%2:f(2*s,j,'me3a:velvet')
        for i in range(-4,5):f(i,b-1,'bookshelf');f(i,b-1,'bookshelf',2)
    else:
        side=-1 if style in ('loom','cook','inn') else 1
        B(x+side*2,y+1,z+5,x+side*(a-1),y+4,z+5,'stripped_birch_log')
        room.bed(x+side*(a-2),y+1,z+b-3)
        f(2*side,b-1,'me3a:reading_desk');f(2*side,b-2,'me3a:ottoman')
        goods={'loom':['loom','blue_wool','white_wool','me3a:pottery'],
            'cook':['me3a:larder','me3a:hearth','me3a:pie_table','me3a:herbs'],
            'scribe':['bookshelf','me3a:reading_desk','me3a:folio','cartography_table'],
            'inn':['barrel','me3a:tea_table','me3a:bench','me3a:pie_table'],
            'refuge':['me3a:tool_rack','me3a:herbs','barrel','me3a:ledger']}[style]
        for j,k in enumerate(goods):
            f(-side*(a-1),j+2,k);f(-side*(a-1),b-1-j,goods[3-j])
        for j in (2,3,4):f(side*3,j,goods[j-2])
        f(-side*2,6,'me3a:tea_table');f(-side*2,7,'me3a:bench')
    return room

def white_tower(w):
    B=w.box;Q=w.put;x=2020
    B(2011,96,1524,2034,116,1546,WHITE)
    B(2028,97,1525,2033,116,1545,'air')
    for i,(key,title) in enumerate([('throne','Тронный зал'),('archives','Архив Белой башни')]):
        y=96+10*i;s=1-2*i
        B(2012,y+1,1525,2026,y+9,1545,'air')
        B(2012,y,1525,2026,y,1545,STONE)
        B(2028,y,1525,2033,y,1530,STONE);B(2028,y,1540,2033,y,1545,STONE)
        B(2030,y+1,1531,2031,y+9,1539,TRIM)
        straight(w,2028+4*i,y,1535-5*s,10,s,2)
        landing=1535-7*s
        B(2027,y+1,landing-1,2027,y+4,landing+1,'air')
        if not i:B(2018,97,1524,2022,102,1524,'air')
        r=Room(w,key,title,'Gondor',2011,y,1524,2027,y+10,1546,(2027,107,1542) if i else (2020,97,1524),(2020,y+1,1531))
        w.buildings[-1]['type']='tower'
        for t in (-1,1):
            for j in (1527,1533,1539,1544):
                u=2019+t*5
                B(u,y+1,j,u,y+8,j,TRIM)
                Q(u,y+8,j,'me3a:capital')
                r.light(u-t,y+3,j,LAMP)
                B(2019+t*8,y+3,j,2019+t*8,y+7,j,'yellow_stained_glass')
                Q(2030,y+4,j,'sea_lantern')
            for j in (1527,1532,1537,1542):
                B(2034,y+2,j,2034,y+7,j,'glass')
                Q(2034,y+4,j,'sea_lantern')
            B(2020+t*2,y,1525,2020+t*2,y,1541,BLUE)
            for j in range(1527,1543,2):
                r.place(2019+t*3,y+1,j,'me3a:bench' if not i else 'me3a:reading_desk')
                if i:
                    for h in range(1,6):r.place(2019+t*7,y+h,j,'bookshelf')
            for a in (2014,2025,2032):
                v=1524 if t<0 else 1546
                B(a,y+2,v,a,y+7,v,'white_stained_glass')
                Q(a,y+8,v,TREE)
        for j in range(1526,1542):Q(2020,y+1,j,'blue_carpet')
        for a in range(2016,2025):
            B(a,y+2,1545,a,y+8-abs(a-2020)//2,1545,'blue_wool')
            Q(a,y+6-abs(a-2020)//2,1545,TRIM)
        Q(2020,y+4,1545,TREE)
        r.place(2020,y+1,1543,'me3a:starwheel' if i else 'me3a:velvet')
        for a in (2018,2022):r.light(a,y+2,1543,LAMP)
    B(2028,116,1525,2033,116,1530,STONE);B(2028,116,1540,2033,116,1545,STONE)
    B(2028,116,1531,2031,116,1539,STONE)
    for u in (2011,2034):
        for v in (1524,1546):
            B(u-1,97,v-1,u+1,119,v+1,TRIM)
            B(u-1,119,v-1,u+1,120,v+1,BLUE)
            B(u,121,v,u,125,v,WHITE);Q(u,126,v,'sea_lantern')
    for u in range(2012,2034):
        for v in (1524,1546):B(u,117,v,u,117+int(u%2==0),v,STONE)
    for v in range(1525,1546):
        for u in (2011,2034):Q(u,117,v,TRIM)
        if 1531<=v<=1539:Q(2031,117,v,TRIM)
    for a in (2013,2025):
        for v in (1527,1543):B(a,117,v,a,122,v,TRIM)
    for h in range(4):B(2012+h,123+h,1526+h,2026-h,123+h,1544-h,BLUE if h<3 else WHITE)
    stop(w,2020,117,1530,'Белая башня','White Tower')

def city(w):
    B=w.box;Q=w.put
    # Four receding, bowed curtain walls. A continuous road passes underneath each gate.
    terraces=[(1410,66,92),(1434,76,73),(1458,86,57),(1480,96,44)]
    for i,(front,y,radius) in enumerate(terraces):
        for dx in range(-radius,radius+1):
            u=2020+dx;v=front+dx*dx//370
            B(u,60,v,u,y,1554,STONE)
            B(u,y+1,v,u,126,1554,'air')
            B(u,y,v,u,y,1554,WHITE)
            for x in (u,):
                if abs(dx)>=5:
                    B(x,y+1,v,x,y+5,v+2,WHITE)
                    B(x,y+5,v,x,y+5+(dx%3!=0),v,STONE)
                    if dx%7==0:
                        B(x,y-(9 if i else 1),v-1,x,y+5,v-1,TRIM)
                        Q(x,y+3,v-1,TREE);Q(x,y+6,v-1,LAMP)
                else:
                    B(x,y+9-abs(dx)//2,v,x,y+10,v+2,WHITE)
                    Q(x,y+9-abs(dx)//2,v-1,STONE)
            if dx%8==0:Q(u,y, v+4,'sea_lantern')
        for s in (-1,1):
            x=2020+s*radius
            for v in range(front+radius**2//370,1555):
                B(x,y+1,v,x,y+4+(v%3==0),v,WHITE)
                if v%12==0:Q(x,y+5,v,LAMP)
            x=2020+7*s
            B(x-2,y+1,front-1,x+2,y+12,front+3,STONE)
            for j in (-2,2):B(x+j,y,front-2,x+j,y+13,front-2,TRIM)
            B(x-1,y+4,front-2,x+1,y+10,front-2,'blue_wool')
            Q(x,y+7,front-2,TREE)
            Q(x,y+13,front,LAMP)
        Q(2020,y+10,front-1,TREE)
    # Lay the main climb last, without clearing the vaulted lintels above it.
    grade=[(2020,1370,66),(2020,1422,66),(2020,1432,76),(2020,1446,76),
           (2020,1456,86),(2020,1468,86),(2020,1478,96),(2020,1523,96)]
    B(2016,67,1371,2024,125,1409,'air')
    pave(w,'rath',grade,lit=False)
    for i,(z,y,r) in enumerate([(1417,66,44),(1441,76,42),(1465,86,36),(1488,96,36)]):
        pave(w,'ring'+str(i+1),[(2020-r,z,y),(2020+r,z,y)],0,2,lit=False)
        for t in (-1,1):
            for dx in range(10,r,8):
                x=2020+dx*t
                Q(x,y+1,z+2,TRIM);Q(x,y+2,z+2,LAMP)
        if i<3:
            for v in range(z+3,z+14):
                level=next(y-1 for x,y,c in w.paths['rath'] if c==v)
                for t in (-4,4):
                    Q(2020+t,level+1,v,TRIM)
                    if v%4==0:Q(2020+t,level+2,v,LAMP)
    lots=[('spindle','Дом ткача',-20,66,1421,6,10,'loom'),('bread','Пекарня у ворот',19,66,1421,6,10,'cook'),
        ('bough','Караульная Серебряной ветви',-21,76,1445,7,10,'guard'),('arms','Кузница латников',21,76,1445,6,10,'smith'),
        ('quill','Дом переписчика',-23,86,1469,6,10,'scribe'),('assembly','Зал совета',21,86,1469,8,10,'council'),
        ('hospitality','Гостевые покои',24,96,1492,7,12,'inn')]
    for key,title,t,y,z,a,b,kind in lots:
        B(2019+t,y,z-4,2021+t,y,z,STONE)
        residence(w,key,title,2020+t,y,z,a,b,kind)
    # Covered produce counters and a smiths' exercise yard.
    for side in (-1,1):
        for i in range(3):
            u=2020+side*(34+7*i);v=1423+(i*2)
            B(u-2,66,1417,u+2,66,v+5,STONE)
            for k in (-2,2):
                for j in (0,4):B(u+k,67,v+j,u+k,70,v+j,'stripped_spruce_log')
            for k in range(-2,3):
                B(u+k,71,v-1,u+k,71,v+5,'white_wool' if k%2 else ('red_wool' if side<0 else 'blue_wool'))
                if abs(k)<2:Q(u+k,67,v,['me3a:larder','me3a:pie_table','me3a:pottery'][i])
            Q(u,70,v+2,LAMP)
        for i in range(4):
            u=2020+side*(34+5*i)
            Q(u,77,1451,'me3a:tool_rack');Q(u,77,1452,'anvil')
        for v in range(1493,1548,8):
            x=2020+37*side
            B(x,97,v,x,102,v,TRIM);Q(x,103,v,LAMP)
            for j in (-1,1):Q(x+j,97,v,'me3a:planter')
        for v in range(1496,1522,5):
            for t in (6,):Q(2020+t*side,97,v,'me3a:bench')
            Q(2020+side*4,97,v,LAMP)
    # White Tree, star-shaped basin and shaded seats.
    for i in range(-9,10):
        for j in range(-9,10):
            d=i*i+j*j
            if d<58:Q(2005+i,96,1510+j,'water' if 16<d<43 else STONE)
            if 49<=d<55:Q(2005+i,97,1510+j,'me3a:baluster')
    B(2004,97,1509,2006,104,1511,TRIM)
    for k in range(10):
        ang=k*math.pi/5
        a,b=2005,1510
        for j in range(1,8):
            u,v=2005+round(math.cos(ang)*j),1510+round(math.sin(ang)*j)
            h=101+j+k%4
            B(a,h,b,u,h+1,v,WHITE)
            a,b=u,v
            if j in (4,7):
                B(u-1,h+1,v-1,u+1,h+2,v+1,'white_stained_glass')
                Q(u,h+3,v,'sea_lantern');Q(u,h+2,v,'calcite')
    stop(w,2020,67,1417,'Минас-Тирит · рынок','Minas Tirith market')
    stop(w,2020,77,1441,'Круг стражи','Guard terrace')
    stop(w,2020,87,1465,'Площадь совета','Council square')
    stop(w,2020,97,1510,'Белое дерево','White Tree')
    white_tower(w)
    w.people.extend([dict(kind='me3a:warden',name='Страж · Argent',pos=[2000,77,1448]),
       dict(kind='me3a:illuminator',name='Переписчица · Vellum',pos=[1997,87,1472]),
       dict(kind='me3a:gondor',name='Знаменосец · Banner',pos=[2022,97,1530]),
       dict(kind='me3a:merchant',name='Пряности · Pepper',pos=[2054,67,1421])])

def crossing(w):
    from .land import tree
    Q=w.put;B=w.box;r=random.Random(831)
    # Water runs through the two broken halves of the old capital.
    for a,b in [(2150,2215),(2266,2320)]:
        B(a,60,1468,b,66,1553,'stone_bricks')
        B(a,67,1468,b,125,1553,'air')
        for x in range(a,b+1):
            for z in range(1468,1554):
                if r.random()<.24:Q(x,66,z,r.choice(['mossy_stone_bricks','cracked_stone_bricks','grass_block']))
        for u in range(a+10,b-6,18):
            for v in (1474,1493,1519,1536):
                for i in range(-6,7):
                    for j in range(12):
                        if (abs(i)!=6 and j not in (0,11)) or abs(i)<2:continue
                        h=round(2.6+2.8*math.cos((i+j+v+u)*.5)+r.random()*2)
                        if h>0:B(u+i,67,v+j,u+i,66+h,v+j,r.choice([STONE,'mossy_stone_bricks','cracked_stone_bricks']))
                        if h>=4:Q(u+i,h+67,v+j,'moss_block')
                for i in (-4,4):
                    B(u+i,67,v+2,u+i,71+r.randrange(5),v+2,TRIM)
                    Q(u+i,67,v+5,'me3a:ledger')
                Q(u,66,v+4,'sea_lantern')
    # Keep the north-south approach open through the collapsed west quarter.
    B(2155,67,1468,2161,94,1510,'air')
    B(2155,66,1468,2161,66,1510,STONE)
    B(2320,60,1490,2379,66,1533,'grass_block')
    B(2320,67,1490,2379,120,1533,'air')
    pave(w,'osgiliath',[(2158,1510,66),(2362,1510,66)],0,4,[(2214,2268)],lit=False)
    for u in range(2214,2269):
        B(u,65,1506,u,66,1514,STONE)
        for v in (1506,1514):
            Q(u,67,v,WHITE)
            if (u-2214)%13==0:
                B(u-1,56,v,u+1,68,v,'stone_bricks')
                Q(u,69,v,LAMP)
            for k in range(3):
                if min((u-2214)%13,13-(u-2214)%13)<=k+1:Q(u,62+k,v,WHITE)
    for u in (2209,2272):
        for s in (-1,1):
            B(u-1,66,1510+s*5,u+1,76,1510+s*5,TRIM)
            for j in range(4):B(u-1,75+j,1510+s*(5-j),u+1,77+j,1510+s*(5-j),WHITE)
            Q(u,72,1510+s*4,LAMP)
        B(u-1,79,1508,u+1,80,1512,STONE)
    # Rebuilt mooring platform, concealed ranger lodge among the trees.
    B(2209,66,1472,2224,66,1478,'spruce_planks')
    B(2209,67,1472,2224,76,1478,'air')
    for u in (2216,2223):
        for v in (1472,1478):B(u,56,v,u,67,v,'spruce_log');Q(u,68,v,LAMP)
    for i in range(4):Q(2213+i,67,1473,'me3a:gem_crate')
    B(2359,66,1510,2364,66,1515,'spruce_planks')
    residence(w,'rangers','Укрытие Итилиэна',2362,66,1515,7,12,'refuge','Ithilien')
    for u in (2331,2342,2351,2374):
        for v in (1495,1502,1520,1528):tree(w,u,66,v,r)
    post(w,2161,67,1507,'Андуин +X\nAnduin +X\nГород −Z\nCity −Z')
    stop(w,2200,67,1510,'Осгилиат','Osgiliath')
    stop(w,2240,67,1510,'Мост Андуина','Anduin bridge')
    stop(w,2362,67,1512,'Итилиэн','Ithilien')
    w.people.append(dict(kind='me3a:warden',name='Следопыт · Reed',pos=[2362,67,1518]))
