"""Caras Galadhon. Two connected circuits on seven living, elevated terraces."""
import math,random
from .bedrock import SEED,NAMES
from .range import post,stop
from .chambers import Room

FLETS=[(1619,86,48),(1650,91,48),(1619,90,14),(1650,95,14),
       (1619,89,82),(1650,95,82),(1678,96,48)]
GOLD=['me3a:mallorn','me3a:mallorn','me3a:honey_leaf','me3a:sun_leaf']
def lorien(w):
    Q=w.put;B=w.box;r=random.Random(SEED+841)
    bark='stripped_birch_log'
    def crown(a,h,c,rad):
        # Flattened overlapping leaf sprays with two-sided, broken silhouettes.
        for u in range(-rad,rad+1):
            for v in range(-rad,rad+1):
                f=rad**2-u*u-v*v+r.uniform(-4,4)
                if f<=0:continue
                n=round(math.sqrt(f)*.55)
                tint=r.choice(GOLD)
                B(a+u,h-n,c+v,a+u,h+n,c+v,tint)
                if n>1 and r.random()<.3:Q(a+u,h+n,c+v,'me3a:sun_leaf')
    def mallorn(a,c,base,top,old):
        for s,t in [(1,0),(0,1),(-1,0),(0,-1)]:
            for j in range(1,5 if old else 3):
                B(a+s*j,base-1,c+t*j,a+s*j,base+max(0,6-j*2),c+t*j,'birch_log')
        B(a,base,c,a,top,c,bark)
        if old:
            for u,v in [(1,0),(0,1),(-1,0),(0,-1)]:
                B(a+u,base,c+v,a+u,top-r.randint(2,7),c+v,bark)
        for i in range(5 if old else 3):
            phi=2*math.pi*i/(5 if old else 3)+a*.71
            x,z=a,c
            y=top-r.randint(4,8)
            for k in range(1,7 if old else 5):
                X,Z=a+round(k*math.cos(phi)),c+round(k*math.sin(phi))
                B(x,y,z,X,y+1,Z,bark)
                x,z,y=X,Z,y+1
            crown(x,y,z,5 if old else 3)
        crown(a,top+2,c,6 if old else 4)
    count=0
    for a in range(1569,1708,10):
        for c in range(-63,166,10):
            x=a+r.randint(-3,3);z=c+r.randint(-3,3)
            if (1571<=x<=1692 and -4<=z<=100) or r.random()<.22:continue
            for y in range(87,58,-1):
                if NAMES[w.get(x,y,z)]=='minecraft:grass_block':
                    mallorn(x,z,y,y+r.randint(15,27),False);count+=1;break
    for a,c in [(1586,8),(1588,28),(1596,12),(1600,57),(1593,76),(1604,94),
                (1635,35),(1633,65),(1667,28),(1668,70),(1675,12),(1680,85)]:
        mallorn(a,c,66,r.randint(93,105),True);count+=1
    # Ground garden. The pool is spring-fed and ringed by a walk with four sitting bays.
    for u in range(-12,13):
        for v in range(-12,13):
            x,c=1602+u,29+v
            radius=math.hypot(u,v)
            if radius<7:
                B(x,63,c,x,66,c,'air')
                Q(x,63,c,'sea_lantern' if (u+v)%5==0 else 'prismarine_bricks')
                B(x,64,c,x,65,c,'water')
            elif radius<8:Q(x,66,c,'moss_block')
            elif radius<=10:Q(x,66,c,'birch_planks')
            elif radius<=12 and r.random()<.58:Q(x,67,c,r.choice(['allium','pink_tulip','azure_bluet','azalea_leaves_flowered']))
    for a in (1580,1581,1582):
        B(a,66,29,a,66,48,'grass_path')
        B(a,67,29,a,70,48,'air')
    B(1581,66,28,1593,66,30,'grass_path');B(1581,67,28,1593,71,30,'air')
    for s in (-1,1):
        for j in range(-2,3):
            Q(1602+j,67,29+s*10,'me3a:bench' if abs(j)<2 else 'me3a:planter')
        Q(1602+s*10,67,25,'me3a:flute');Q(1602+s*10,68,25,'lantern')
    for x in range(1584,1678):
        for z in range(3,97):
            if (x<1614 and z<42) or w.get(x,67,z)!=0:continue
            if r.random()<.16:Q(x,67,z,r.choice(['allium','pink_tulip','short_grass','azure_bluet']))
    # Large trunks pass through the side bays, leaving both perpendicular axes clear.
    for i,(cx,y,cz) in enumerate(FLETS):
        for s in (-1,1):
            x=cx+8*s;z=cz+(5 if i%2 else -5)
            mallorn(x,z,66,min(119,y+21+r.randrange(3)),True);count+=1
            for k in range(1,9):
                B(x-s*k,y-10+k,z,x-s*k+s,y-8+k,z,bark)
                B(x,y-10+k,z-k,x,y-8+k,z-k+1,bark)
                B(x,y-10+k,z+k-1,x,y-8+k,z+k,bark)
        def inside(u,v):return max(abs(u),abs(v))<=10 and abs(u)+abs(v)<=16
        for u in range(-10,11):
            for v in range(-10,11):
                if not inside(u,v):continue
                x,z=cx+u,cz+v
                edge=not all(inside(u+a,v+c) for a,c in ((1,0),(-1,0),(0,1),(0,-1)))
                if abs(u)==8 and v==(5 if i%2 else -5):continue
                Q(x,y-1,z,'oak_planks' if not edge else 'dark_oak_planks')
                Q(x,y,z,'cherry_planks' if edge or u*v==0 else 'birch_planks')
                if edge:
                    Q(x,y+1,z,'me3a:leaf_rail' if abs(v)==10 else 'me3a:capital')
                    if (u+v)%4==0:
                        Q(x,y+2,z,'lantern')
                        Q(x,y-2,z,'me3a:wisteria')
        if i<2:
            for a in (-5,5):
                for b in (-5,5):
                    x,z=cx+a,cz+b
                    B(x,y+1,z,x,y+5,z,bark)
                    Q(x,y+6,z,'me3a:capital')
                    for j in range(5):
                        Q(x,y+7,z-j*(1 if b>0 else -1),'me3a:greenwood')
                        Q(x-j*(1 if a>0 else -1),y+7,z,'me3a:greenwood')
                    Q(x,y+3,z,'me3a:rosette')
                    Q(cx+(3 if a>0 else -3),y+1,z,'me3a:leaf_couch')
            for j in range(-5,6):
                for s in (-5,5):
                    Q(cx+s,y+7,cz+j,'me3a:greenwood')
                    Q(cx+j,y+7,cz+s,'me3a:greenwood')
                    if j%2==0:
                        Q(cx+s,y+6,cz+j,'me3a:sconce')
                        Q(cx+j,y+6,cz+s,'me3a:wisteria')
            for a in range(-6,7):
                for b in range(-6,7):
                    f=max(abs(a),abs(b))
                    if abs(a)+abs(b)>10:continue
                    Q(cx+a,y+8+(6-f)//2,cz+b,'dark_prismarine' if a*b else 'oxidized_cut_copper')
            Q(cx,y+12,cz,'me3a:rosette')
            for a in (-6,6):
                for b in (-6,6):
                    Q(cx+a,y+1,cz+b,'me3a:herbs')
                    Q(cx+a,y+1,cz+b-1,'me3a:bench')
    def bridge(p,q):
        a,b,c=p;A,D,C=q
        assert (a==A) != (c==C)
        dx,dz=int(a!=A),int(c!=C)
        length=A-a+C-c
        # The landing is flat on both ends. Two-way treads incline toward the
        # higher landing. Wood ribs and hanging lights are below the deck.
        def height(t):return b+round((D-b)*min(1,max(0,(t-9)/(length-18))))
        for j in range(9,length-8):
            x,z=a+j*dx,c+j*dz
            y=height(j)
            up=height(j-1)<y;down=height(j+1)<y
            for u in range(-2,3):
                X,Z=x+u*dz,z+u*dx
                B(X,y+1,Z,X,y+4,Z,'air')
                Q(X,y-1,Z,'dark_oak_planks')
                if (up or down) and abs(u)<2:Q(X,y,Z,'birch_stairs',weirdo_direction=2*dz+int(down))
                else:Q(X,y,Z,'birch_planks')
                if abs(u)==2:
                    Q(X,y+1,Z,'me3a:leaf_rail' if dx else 'me3a:capital')
                    if j%4==0:
                        Q(X,y+2,Z,'lantern')
                        Q(X,y-2,Z,'me3a:sconce')
    for i,j in [(0,1),(2,0),(3,1),(0,4),(1,5),(2,3),(4,5),(1,6)]:bridge(FLETS[i],FLETS[j])
    # Twenty real risers in five flights. The ground end faces Moria.
    for j in range(31):
        x=1580+j
        def step(t):return 66+min(20,max(0,t-4)//5*4+min(max(t-4,0)%5,4))
        y=step(j)
        for u in range(-3,4):
            z=48+u
            B(x,y+1,z,x,y+5,z,'air')
            Q(x,y-1,z,'oak_planks')
            if step(j-1)<y and abs(u)<3:Q(x,y,z,'birch_stairs',weirdo_direction=0)
            else:Q(x,y,z,'birch_planks')
            if abs(u)==3:
                Q(x,y+1,z,'me3a:leaf_rail')
                if j%5==4:
                    B(x,65,z,x,y-1,z,bark)
                    Q(x,y+2,z,'lantern')
                elif y>69 and j%2:Q(x,y-2,z,'me3a:wisteria')
    post(w,1582,67,46,'Карас Галадон\n↑ +X Forest\nСад −Z\nPool −Z')
    for i in (0,1):
        x,y,z=FLETS[i]
        post(w,x-2,y+1,z-2,'Совет −Z\nHall −Z\nДома +Z\nHouses +Z' if i else 'Музыка −Z\nHarp −Z\nСовет +X\nHall +X')
    def house(index,key,name):
        a,y,c=FLETS[index]
        s=-1 if c>48 else 1
        east=index==6
        # Unrotated local plan; east lookout opens on its west side.
        def at(u,h,v):return (a-v,y+h,c+u) if east else (a+u,y+h,c+s*v)
        def p(u,h,v,b,**state):Q(*at(u,h,v),b,**state)
        def box(u,h,v,U,H,V,b):B(*at(u,h,v),*at(U,H,V),b)
        H=10 if key=='greeting' else 7
        room=Room(w,key,name,'Lothlorien',a-6,y,c-6,a+6,y+H,c+6,at(0,1,6),at(0,1,3))
        box(-6,1,-6,6,H,6,'air');box(-6,H,-6,6,H,6,'birch_planks')
        for side in (-1,1):
            for t in range(-6,7):
                for ax in range(2):
                    u,v=(side*6,t) if ax else (t,side*6)
                    box(u,1,v,u,H-1,v,'yellow_stained_glass' if t%2 else 'glass')
                    p(u,1,v,'dark_oak_planks')
                    p(u,H-1,v,'me3a:greenwood')
                    if t%4==2:
                        box(u,1,v,u,H-1,v,bark)
                        p(u,2,v,'me3a:rosette')
                        p(u,H-2,v,'me3a:capital')
                    elif t%2:p(u,H-2,v,'me3a:greenwood')
            for v in (-5,5):
                p(side*5,H-1,v,'me3a:wisteria')
            for u in (3,4,5):
                p(side*u,1,7,'me3a:planter')
            box(side*2,1,7,side*2,4,7,'me3a:flute')
            p(side*2,5,7,'me3a:capital')
            p(side,5,7,'me3a:greenwood')
            p(side,4,7,'me3a:sconce')
        p(0,6,7,'me3a:rosette')
        p(0,3,6,'me3a:star_tile')
        for h in (1,2):
            p(0,h,6,'birch_door',upper_block_bit=h==2,**{'minecraft:cardinal_direction':'east' if east else 'north' if s==1 else 'south'})
        # A second door leads straight across to the neighbouring high house.
        # Its axis is kept clear of furniture even at the dye workshop.
        if not east:
            j=1 if a==1619 else -1
            for h in (1,2):
                p(6*j,h,0,'birch_door',upper_block_bit=h==2,
                  **{'minecraft:cardinal_direction':'west' if j==1 else 'east'})
            p(6*j,3,0,'me3a:star_tile')
            w.buildings[-1]['entrances'].append(list(at(6*j,1,0)))
        # Pointed roof with recurved leaf tips and a pierced ridge.
        for u in range(-7,8):
            for v in range(-7,8):
                size=max(abs(u),abs(v))
                roof=H+1+(7-size)//2
                p(u,roof,v,'me3a:greenwood' if (u==0 or v==0 or abs(u)==abs(v)) else 'dark_prismarine')
                if size==7:
                    p(u,H,v,'cherry_planks')
                    if (u+v)%3==0:p(u,H-1,v,'me3a:wisteria')
        p(0,H+5,0,'me3a:rosette');p(0,H+6,0,'lantern')
        for u in (-3,3):
            for v in (-3,3):
                box(u,5,v,u,H-1,v,'stripped_oak_log')
                room.light(*at(u,4,v),'me3a:sconce')
        for v in range(-4,6):
            for u in (-1,0,1):p(u,1,v,'me3a:runner' if u else 'yellow_carpet')
        def item(u,h,v,b):room.place(*at(u,h,v),'me3a:'+b if b not in ('bookshelf','barrel','loom','cartography_table','birch_planks') else b)
        if key=='greeting':
            for u in (-4,-2,0,2,4):
                item(u,1,-4,'leaf_couch')
                p(u,H-3,-5,'me3a:rosette')
                box(u,3,-5,u,H-4,-5,'green_wool')
            for u in (-3,3):
                for v in (-1,1,3):
                    item(u,1,v,'velvet');item(u+(1 if u<0 else -1),1,v,'tea_table')
            item(0,1,-1,'birch_planks');item(0,2,-1,'starwheel')
        if key=='music':
            for u in (-3,0,3):item(u,1,-3,'harp')
            for u in (-4,-2,2,4):
                for v in (1,3):item(u,1,v,'leaf_couch')
                item(u,1,-5,'bookshelf');item(u,2,-5,'folio')
        if key=='rest':
            for u in (-4,4):
                for v in (-4,1):
                    room.bed(*at(u,1,v));item(u//2,1,v,'barrel');item(u//2,2,v,'herbs')
                item(u,1,4,'tea_table');item(u//2,1,4,'velvet')
        if key=='dye':
            for u in (-4,4):
                for v in (-4,-2,1,2,4):
                    item(u,1,v,'loom');item(u//2,1,v,'ottoman')
                    item(u,2,v,'pottery')
                    p(u,3,v,'green_wool' if v%4 else 'yellow_wool')
        if key=='horizon':
            for v in (-4,-2,0,2,4):
                item(-4,1,v,'cartography_table');item(-4,2,v,'folio')
                for h in range(1,4):item(4,h,v,'bookshelf')
            item(0,1,-4,'birch_planks');item(0,2,-4,'starwheel')
            for u in (-2,2):item(u,1,-2,'reading_desk')
    for args in [(2,'music','Дом арф'),(3,'greeting','Зал встречи'),(4,'rest','Покои в кронах'),
                 (5,'dye','Мастерская красильщиц'),(6,'horizon','Восточная дозорная')]:house(*args)
    stop(w,1593,67,29,'Сад у зеркального пруда','Mirror garden')
    stop(w,1619,87,48,'Карас Галадон','Caras Galadhon')
    stop(w,1650,96,22,'Зал встречи','Hall of welcome')
    w.people.append(dict(kind="me3a:goldwarden",name="Янтарь · Amber",pos=[1651,96,16]))
    w.people.extend([dict(kind='me3a:elf',name='Мелис · Melis',pos=[1619,87,51]),
                     dict(kind='me3a:elf',name='Вереск · Heath',pos=[1647,92,48])])
    return count
