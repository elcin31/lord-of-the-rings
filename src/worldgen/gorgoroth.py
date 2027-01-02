"""The ash basin forms a loop with the pass. All coordinates here are floor heights."""
import math
import numpy as np
from .mordor import (expand,ground,ramp,yard,road,spill,room,turret,post,stop,Room,INK,
                     IRON,ASH,JADE,STAMP,LAMP,RED,SEED)
from .towers import straight

EAST=[[2448,1104,2624,1392],[2432,1392,2592,1568],[2400,1536,2432,1568],
      [2608,960,2704,1104],[2624,1104,2912,1392]]
FEN='me3a:fen_light';SEAL='me3a:fen_tile'

def basin(x,z,n,q):
    # Oblique basalt teeth, a low ravine down the central road and a broken ring of slag.
    flank=np.maximum(0,39-abs(x-2500-18*np.cos(z/35))*.87)
    shelf=ramp((x-2848)/50)*29+ramp((1140-z)/38)*ramp((x-2660)/55)*22
    scree=np.maximum(0,22-abs(np.hypot((x-2700)*.86,z-1290)-67)*.94)
    h=67+3*n+q*5+(1+.11*n)*np.maximum.reduce([flank,shelf,scree])
    h+=(78-h)*ramp((60-abs(x-2500))/35)*ramp((z-1405)/51)
    h+=(66-h)*ramp((28-abs(x-2592))/20)*ramp((1380-z)/42)
    h+=(66-h)*ramp((24-abs(z-1180))/17)*ramp((x-2545)/40)
    return h,(x<2453)&(z>1422)

def archive(w,r,x,y,z):
    for dx in (-3,3):
        for j in (-4,1,5):
            for h in range(1,6):r.place(x+dx,y+h,z+j,'bookshelf')
            r.place(x+dx,y+1,z+j+1,'me3a:ledger')
    for j in (-3,3):
        r.place(x-1,y+1,z+j,'me3a:reading_desk')
        r.place(x+1,y+1,z+j,'me3a:bench')
    r.place(x,y+1,z-6,'me3a:starwheel')

def council(w,r,x,y,z):
    for dx in (-2,2):
        for j in range(-4,5):r.place(x+dx,y+1,z+j,'dark_oak_planks' if j else 'cartography_table')
        for j in (-3,0,3):
            r.place(x+dx,y+2,z+j,'me3a:ledger' if j else 'me3a:gem_crate')
            r.place(x+dx*3//2,y+1,z+j,'me3a:bench')
        r.place(x+dx,y+1,z+6,'me3a:tool_rack')
    r.place(x,y+1,z+5,'me3a:velvet')
    for j in range(5):w.put(x,y+2+j,z+6,STAMP if j%2 else RED)

def dispatch(w,r,x,y,z):
    # Sorting wall, courier stools and route tables.
    for i in (-4,-3,-2,2,3,4):
        for j in (1,2,3):r.place(x+i,y+j,z-7,'barrel' if (i+j)%3 else 'bookshelf')
    for s in (-1,1):
        for j in (-3,2):
            r.place(x+3*s,y+1,z+j,'cartography_table')
            r.place(x+3*s,y+2,z+j,'me3a:folio')
            r.place(x+2*s,y+1,z+j,'me3a:bench')
        r.place(x+s,y+1,z-6,'me3a:reading_desk')

def gallery(w,r,x,y,z):
    # Break the floor into inset miniature roads between map tables.
    for i in range(-4,5):
        w.put(x+i,y,z,IRON);w.put(x,y,z+i,IRON)
    for s in (-1,1):
        for j in (-4,2):
            for i in range(2,5):
                r.place(x+s*i,y+1,z+j,'cartography_table')
                r.place(x+s*i,y+2,z+j,'me3a:ledger' if i%2 else 'me3a:folio')
            for i in (2,3):r.place(x+s*i,y+1,z+j+1,'me3a:bench')
        r.place(x+s*2,y+1,z+6,'me3a:reading_desk')
    for i in range(-3,4):
        w.box(x+i,y+2,z+7,x+i,y+4+(i+3)%3,z+7,'basalt')
        w.put(x+i,y+5+(i+3)%3,z+7,STAMP if i%2 else 'magma')

def mess(w,r,x,y,z):
    for i in (-2,2):
        for j in range(-4,5):
            r.place(x+i,y+1,z+j,'dark_oak_planks')
            r.place(x+i,y+2,z+j,'me3a:pottery' if j%2 else 'me3a:pie_table')
            if j%2:r.place(x+i*3//2,y+1,z+j,'me3a:bench')
        r.place(x+i,y+1,z+6,'me3a:larder')
    for i in (-1,0,1):r.place(x+i,y+1,z+7,'me3a:hearth')

def south_gate(w,key,x,y,z,tint,light):
    # Face the approach as well as the flanking north walk.
    b=next(b for b in w.buildings if b['id']==key+'0')
    v=z+8
    b['entrances'].append([x,y+1,v])
    w.box(x-1,y+1,v,x+1,y+4,v,'air')
    for s in (-1,1):
        w.box(x+2*s,y+1,v,x+2*s,y+6,v,tint)
        w.put(x+2*s,y+4,v+1,light)
    w.box(x-1,y+5,v,x+1,y+5,v,tint)
    for a in range(v+1,1477):w.put(x,y,a,tint)
    post(w,x+2,y+1,v+3,'Вход −Z\nDoor −Z\nЛестница +X\nStairs +X')

def waters(w,r,x,y,z):
    for s in (-1,1):
        for j in (-4,-1,2):
            r.place(x+3*s,y+1,z+j,'me3a:herbs')
            r.place(x+3*s,y+1,z+j+1,'me3a:pottery')
        r.place(x+3*s,y+1,z+5,'me3a:reading_desk')
        r.place(x+s,y+1,z+6,'me3a:ledger')
        w.box(x+s*2,y+1,z-4,x+s*2,y+1,z+3,'prismarine_bricks')
        w.box(x+s*2,y+2,z-4,x+s*2,y+2,z+3,'cyan_carpet')
    r.place(x,y+1,z-6,'me3a:starwheel')

def beacon(w,r,x,y,z):
    for s in (-1,1):
        for j in (-4,4):
            w.box(x+3*s,y+1,z+j,x+3*s,y+4,z+j,'obsidian')
            r.place(x+3*s,y+5,z+j,'me3a:starwheel')
            r.place(x+2*s,y+1,z+j,'me3a:ledger')
        r.place(x+3*s,y+1,z,'cartography_table')
        r.place(x+3*s,y+2,z,'me3a:folio')
    for i in range(-2,3):r.place(x+i,y+1,z-6,'me3a:bench' if i else 'me3a:reading_desk')

def morgul(w):
    Q=w.put;B=w.box
    # Open west gate and a stepped water garden, with an icy light well at each end.
    turret(w,'fen',2426,66,1446,[('Аптекарская палата',waters),('Архив перевала',archive),
             ('Зал сигнальных зеркал',beacon)],JADE,FEN)
    south_gate(w,'fen',2426,66,1446,JADE,FEN)
    # A ribbed crown with a silver-green web spanning the two larger spires.
    for j in range(-5,6):
        w.put(2426+j,99+abs(j),1456,SEAL)
        w.put(2426+j,99+abs(j),1436,SEAL)
    for i in (0,1,2):
        for s in (-1,1):
            u=2426+(6+i)*s
            w.box(u,96,1455,u,108-i*3,1455,JADE)
            w.put(u,109-i*3,1455,FEN)
    for x in (2416,2422,2430,2438,2446):
        B(x,67,1422,x,81,1424,JADE)
        B(x,79,1422,x,83,1423,'prismarine_bricks')
        Q(x,84,1422,FEN)
    for u in (2415,2447):
        B(u,66,1421,u,75,1473,JADE)
        for v in range(1421,1475,5):
            B(u-1,66,v,u+1,79,v,'prismarine_bricks')
            Q(u,80,v,FEN)
        for v in (1432,1461):
            B(u,67,v-2,u,72,v+2,'air')
    for s in (-1,1):
        x=2426+s*6
        B(x-1,67,1470,x+1,82,1472,JADE)
        for j in range(5):
            B(x-s*j,76+j,1470,x-s*j,78+j,1472,'prismarine_bricks')
            Q(x-s*j,76+j,1473,FEN)
        for a in range(3):B(x,80+2*a,1471,x,82+2*a,1471,SEAL if a==1 else JADE)
    B(2424,81,1470,2428,82,1472,SEAL)
    for u,v in [(2421,1464),(2434,1464),(2438,1430)]:
        for i in range(-4,5):
            for j in range(-3,4):
                if abs(i)+abs(j)>5:continue
                Q(u+i,66,v+j,'prismarine_bricks' if abs(i)+abs(j)==5 or abs(j)==3 or abs(i)==4 else 'water')
        B(u,66,v,u,68,v,JADE);Q(u,69,v,FEN);Q(u,70,v,SEAL)
    # Approach from the south and wrap round the western flank to the north entrance.
    for z in range(1431,1478):
        if z%8==0:Q(2419,67,z,FEN)
    for x in (2421,2426,2431,2436):Q(x,67,1427,FEN)
    for x in (2424,2428):
        B(x,66,1458,x,66,1479,JADE)
        for z in (1458,1469,1476):Q(x,67,z,FEN)
    for x in (2420,2432,2441):
        for z in (1437,1455):
            B(x,91,z,x,101,z,JADE);B(x,100,z,x,105,z,SEAL);Q(x,106,z,FEN)
    for x in (2423,2429):
        for z in (1437,1455):
            B(x,67,z,x,94,z,JADE)
            for i in range(5):Q(x,72+i*5,z,SEAL)
    stop(w,2426,67,1480,'Минас-Моргул','Minas Morgul')
    w.people.append(dict(kind='me3a:reedguard',name='Страж ключа · Rill',pos=[2426,67,1446]))

def cleft(w):
    Q=w.put;B=w.box
    turret(w,'pass',2500,78,1452,[('Застава Кирит-Унгола','watch'),('Караул обрыва','bunks'),('Склад провианта','stores')])
    south_gate(w,'pass',2500,78,1452,RED,LAMP)
    # Double hooked buttresses against the narrow face of the cleft.
    for s in (-1,1):
        for i in range(5):
            u=2500+(5+i)*s
            w.box(u,79,1462+i,u,102-3*i,1463+i,INK)
            w.box(u,98-3*i,1464+i,u,101-3*i,1464+i,RED)
            w.put(u,102-3*i,1464+i,LAMP)
    # Serrated bastion. An open stair descends from the *side* of the road.
    for v in (1430,1472):
        for u in range(2482,2529):
            if abs(u-2500)<4 or abs(u-2490)<3:continue
            B(u,78,v,u,86+(u%3==0),v+1,IRON)
            if u%6==0:B(u,79,v-1,u,91,v,'basalt');Q(u,92,v,LAMP)
    for x in (2483,2527):
        for z in range(1430,1472):
            B(x,78,z,x,85+int(z%3==1),z,INK)
            if z%6==0:Q(x,87,z,LAMP)
    for z in (1436,1447,1458,1469):
        Q(2487,79,z,LAMP);Q(2521,79,z,LAMP)
    post(w,2498,79,1482,'Логово +Z\nDen +Z\nДозор −Z\nGuard −Z')
    stop(w,2500,79,1480,'Кирит-Унгол','Cirith Ungol')
    w.people.append(dict(kind='me3a:orc',name='Караульный · Flake',pos=[2500,79,1452]))
    # Buried cavern with layered rock, dripstone-like basalt teeth and silk drapes.
    for x in range(2473,2528):
        for z in range(1493,1558):
            d=math.hypot((x-2500)*1.12,z-1526)
            h=round(80+max(0,26-d*.94)+3*math.sin(x*.71+z*.35))
            B(x,47,z,x,h,z,INK);B(x,h+1,z,x,126,z,'air')
    for z in range(1483,1519):
        h=78-min(24,max(0,z-1489))
        B(2497,h-1,z,2503,h,z,ASH)
        B(2497,h+1,z,2503,h+7,z,'air')
        if 1489<=z<1513:straight(w,2500,h-1,z,1,-1,5)
        for x in (2497,2503):
            B(x,h+1,z,x,h+5,z,IRON)
            if z%6==1:Q(x,h+3,z,LAMP)
    B(2487,54,1518,2513,70,1544,INK)
    for i in range(-12,13):
        for j in range(-12,13):
            d=math.hypot(i,j)
            if d>13:continue
            x,z=2500+i,1531+j
            h=round(68-d*.41+1.5*math.sin(x*.6+z*.9))
            Q(x,54,z,ASH if 6<d<8 else IRON)
            B(x,55,z,x,h,z,'air')
            if d>10 and abs(i)>3 and (i+3*j)%4==0:
                B(x,h-3-(i*j)%5,z,x,h,z,'calcite' if i%2 else 'basalt')
                B(x,55,z,x,56+(i+j)%3,z,'basalt')
            if d>10 and (i-j)%6==0:Q(x,h-2,z,'me3a:vein')
    # Join through the lip after carving the dome.
    B(2498,55,1517,2502,60,1521,'air')
    for i in range(8):
        a=i*math.pi/4
        x=2500+round(9*math.sin(a));z=1531+round(9*math.cos(a))
        if i!=4:
            B(x,55,z,x,56,z,'basalt');Q(x,57,z,'me3a:vein')
        Q(x,54,z,'sea_lantern')
    for x in (2497,2503):
        Q(x,55,1518,LAMP)
        for z in (1524,1539):
            B(x,55,z,x,56,z,'white_wool');Q(x,57,z,'me3a:ledger')
    Q(2500,54,1531,'sea_lantern')
    post(w,2499,55,1521,'★ Бой вкл/выкл\n★ Fight on/off\nВыход −Z\nExit −Z')
    Q(2502,55,1522,'me3a:rosette')
    post(w,2503,79,1485,'По желанию\nOptional\n★ Вызов\n★ Challenge')

def extend(old):
    w=expand(old,EAST)
    count=ground(w,EAST,basin,SEED+603)
    yard(w,2414,66,1420,2450,1487,ASH)
    yard(w,2478,78,1427,2532,1491)
    road(w,'morgul',[(2408,1480,66),(2456,1480,66),(2476,1480,78),(2534,1480,78),(2546,1480,70),(2550,1480,70)],0)
    road(w,'shadow pass',[(2550,1420,70),(2550,1480,70)])
    morgul(w);cleft(w);ash_roads(w)
    return w,count

def fire(w):
    # The rim is cut into a stratified cone, not a hollow pile. The melt pool
    # sits below a solid lip. Glowing radial seams are solid magma, not sources.
    B=w.box;Q=w.put
    for i in range(-73,74):
        for j in range(-72,73):
            r=math.hypot(i,j)
            a=math.atan2(j,i)
            rho=r*(1+.07*math.sin(5*a)+.038*math.cos(15*a)+.025*math.sin(j/3))
            if rho>68:continue
            u,v=2700+i,1290+j
            h=round(114-max(0,rho-14)**.94*1.12+3.1*math.sin(a*7)+2*math.cos(a*4+r/6))
            h=min(121,max(64,h))
            if r<12:h=94
            elif r<15:h=96+int((r-12)*4)
            B(u,h+1,v,u,126,v,'air')
            B(u,55,v,u,h-3,v,INK)
            B(u,h-2,v,u,h,v,'basalt' if math.sin(a*19+r/12)>.52 else INK)
            if r<12:Q(u,94,v,'lava')
            elif 13<r<66 and abs(math.sin(a*6+.28*math.sin(r/4)))<.17:
                Q(u,h,v,'magma')
                if (i+j)%3==1:Q(u,h-1,v,'magma')
            elif (i*i+j*13)%11==1:Q(u,h,v,'netherrack')
    for u,v in [(2633,1297),(2764,1321),(2736,1352),(2666,1351)]:
        spill(w,u,v,67,16,5,u)
    # Elevated approach with two flat landings and dark safety kerbs on both sides.
    road(w,'cinder stair',[(2700,1180,66),(2700,1218,66),(2700,1232,80),(2700,1237,80),
        (2700,1255,98),(2700,1259,98),(2700,1271,110),(2700,1276,110)])
    for x,y,z in w.paths['cinder stair']:
        if not 1210<=z<=1271:continue
        for s in (-3,3):
            B(x+s,y-2,z,x+s,y,z,INK)
            if z%6==0:Q(x+s,y+1,z,LAMP)
    for x in range(2689,2712):
        B(x,111,1272,x,126,1277,'air')
        B(x,109,1272,x,110,1277,IRON)
        B(x,111,1277,x,111,1277,INK)
        if abs(x-2700)>2:Q(x,111,1272,INK)
        if x%5==1:Q(x,112,1277,LAMP)
    for x in (2689,2711):B(x,111,1272,x,111,1277,INK)
    stop(w,2700,111,1275,'Роковая гора · кромка','Mount Doom rim')
    post(w,2702,67,1182,'Кратер +Z\nCrater +Z\nБарад-дур +X\nTower +X')

def spire(w):
    Q=w.put;B=w.box
    yard(w,2804,64,1145,2882,1245,ASH)
    # Moat and long spine bridge. There is a second covered entrance hall in the south court.
    spill(w,2785,1180,59,50,12,1)
    road(w,'gorgoroth',[(2592,1180,66),(2745,1180,66),(2765,1180,64),(2840,1180,64)],0)
    for x in range(2764,2806):
        B(x,62,1176,x,64,1184,IRON)
        for z in (1176,1184):
            Q(x,65,z,INK)
            if (x-2764)%8==0:
                B(x,57,z,x,67,z,'basalt');Q(x,68,z,LAMP)
        if 2770<=x<=2800:
            # Remove the temporary roadbed below the span. Keep the two stone abutments.
            B(x,60,1177,x,61,1183,'air')
            if x%9==0:B(x,56,1177,x,62,1183,INK)
    for i in range(3):
        for v in (1176,1184):
            B(2802+i*2,64,v,2803+i*2,79-i*2,v,INK)
            Q(2802+i*2,72-i,v,LAMP)
    for s in (-1,1):
        for i in range(5):B(2802,75+i,1180+s*(4-i),2804,77+i,1180+s*(4-i),RED)
    for s in (-1,1):
        for t in range(-38,39):
            x=2843+t;z=1195+46*s
            h=74+int(t%3==0)
            B(x,64,z,x,h,z+s*2,IRON)
            if t%6==0:B(x,64,z+s*3,x,79,z+s*2,INK);Q(x,80,z+s*3,LAMP)
        x=2843+s*38
        for z in range(1149,1242):
            if s<0 and abs(z-1180)<5:continue
            B(x,64,z,x,74+int(z%3==1),z,IRON)
            if z%6==0:B(x,64,z,x+s*2,80,z,'basalt');Q(x,81,z,LAMP)
    # Lower girdle, two secondary houses and the ring of staggered pinnacles.
    for x,name,title,style in [(2821,'rations','Тёмная палата припасов','stores'),(2868,'dispatch','Палата гонцов',dispatch)]:
        room(w,name,title,x,64,1165,style,1)
        for i in range(7):
            B(x-6+i,74,1157,x+6-i,74+i,1173,INK)
        for u in (-6,6):
            B(x+u,64,1157,x+u,88,1157,'basalt')
            B(x+u,64,1173,x+u,88,1173,'basalt');Q(x+u,89,1173,LAMP)
    room(w,'ashcourt','Трапезная южного двора',2840,64,1228,mess)
    for s in (-1,1):
        B(2840+6*s,64,1219,2840+6*s,85,1237,INK)
        for i in range(7):B(2840+(6-i)*s,74,1219,2840+(6-i)*s,75+i,1237,RED if i%2 else INK)
    turret(w,'dur',2840,64,1200,[('Картографическая палата',gallery),('Оружейная','watch'),
        ('Архив цепей',archive),('Зал совета',council),('Высокий дозор',beacon)])
    # Three tiers of flying stone ribs taper into the central keep. Solid fins,
    # split crown and hanging copper sigils. No sealed floors behind windows.
    for s in (-1,1):
        for x,hand in ((2833,-1),(2856,1)):
            for step in range(11):
                u=x+step*hand;v=1200+s*(8+step//3)
                h=114-step*3
                B(u,64,v-1,u,h,v+1,INK)
                B(u,72,v+2*s,u,h-3,v+2*s,'basalt')
                for i in range(72,h-3,8):
                    Q(u,i,v+2*s,STAMP if step%2 else LAMP)
                if step in (0,1,4,8):
                    B(u,h,v,u,min(126,h+10),v,'obsidian')
                    Q(u,h+8,v+s,LAMP)
            for i in range(6):
                B(x+hand*i,64,1200+s*2,x+hand*i,110-i*5,1200+s*3,IRON)
                for j in range(71,108-i*5,9):Q(x+hand*i,j,1200+s*4,LAMP)
        for i in range(-5,6):
            h=117+abs(i)+int(abs(i)==5)*4
            B(2840+i,115,1200+9*s,2840+i,h,1200+9*s,INK)
            Q(2840+i,h-1,1200+10*s,RED if i%2 else LAMP)
    for x in (2815,2875):
        for z in (1186,1197,1208,1219,1230):
            B(x,65,z,x,70,z,INK);Q(x,71,z,LAMP)
            for i in (-1,1):Q(x+i,65,z,'me3a:gem_crate')
    for z in range(1186,1236,7):
        for x in (2820,2870):Q(x,65,z,LAMP)
    for x in range(2820,2871,7):
        for z in (1185,1217):Q(x,65,z,LAMP)
    stop(w,2840,65,1180,'Барад-дур · двор','Barad-dur court')
    stop(w,2840,115,1200,'Верхний дозор','Crown walk')
    w.people.extend([dict(kind='me3a:smelter',name='Ключник · Lock',pos=[2840,75,1200]),
        dict(kind='me3a:orc',name='Гонец · Sable',pos=[2868,65,1165]),
        dict(kind='me3a:reedguard',name='Летописец · Silt',pos=[2840,85,1200])])

def ash_roads(w):
    for u,v in [(2483,1220),(2539,1158),(2551,1307),(2634,1139),(2680,1119),(2750,1140),(2877,1295)]:
        spill(w,u,v,65,24,4,v)
    road(w,'east of Udun',[(2530,1030,66),(2592,1030,66)],0)
    road(w,'ash road',[(2592,1030,66),(2592,1230,66),(2573,1260,66),(2573,1284,70),
        (2573,1310,70),(2592,1345,70),(2550,1419,70),(2550,1420,70)])
    for x,y,z,t in [(2590,67,1032,'Юг +Z\nSouth +Z\nУдун −X\nUdun −X'),
        (2590,67,1182,'Башня +X\nTower +X\nПеревал +Z\nPass +Z'),
        (2548,71,1478,'Унгол −X\nUngol −X\nУдун −Z\nUdun −Z'),
        (2410,67,1482,'Моргул +X\nMorgul +X\nВрата −Z\nGate −Z')]:post(w,x,y,z,t)
    stop(w,2592,67,1180,'Горгорот','Gorgoroth')
    spire(w);fire(w)
