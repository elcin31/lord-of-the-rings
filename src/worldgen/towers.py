"""Westfold. Two linked citadels with open stairs, landings, sentry walks and a buried water gallery."""
import math,random
from .south import pave
from .riddermark import house
from .chambers import Room
from .range import post,stop

def straight(w,x,y,z,length,sign,width=3):
    """High side of each riser faces the next landing. No solid slab above a returning flight."""
    for k in range(length):
        for i in range(-width//2+1,width//2+1):
            w.put(x+i,y+k+1,z+k*sign,'stone_brick_stairs',weirdo_direction=2 if sign>0 else 3)

def tower(w,x,z,base,iron):
    B=w.box;Q=w.put
    region='Isengard' if iron else 'Helm'
    levels=[('keys','Зал ключей'),('tools','Часовая мастерская'),('books','Библиотека Ортханка'),
            ('study','Кабинет наблюдателя'),('orrery','Звёздная палата')] if iron else [('arrows','Оружейная башни'),('signal','Сигнальная палата')]
    cap=base+10*len(levels)
    stone='blackstone' if iron else 'stone_bricks'
    edge='deepslate_bricks' if iron else 'polished_andesite'
    trim='polished_deepslate' if iron else 'polished_diorite'
    tile='me3a:khazad' if iron else 'me3a:horse_tile'
    B(x-10,base,z-10,x+13,cap,z+10,stone)
    B(x+8,base+1,z-9,x+12,cap,z+9,'air')
    for s in (-1,1):
        for a in range(-9,13,4):
            if abs(a)<3:continue
            B(x+a,base,z+s*11,x+a+1,cap+1,z+s*11,trim)
        for t in range(-8,9,4):
            u=x-11 if s==-1 else x+14
            B(u,base,z+t,u,cap,z+t+1,edge)
        # Recessed, stepped spear points rather than a solid flat cap.
        for u in (x-10,x+13):
            v=z+10*s
            for k in range(-1,10 if iron else 5):
                d=2 if k<=1 else 1 if k<7 else 0
                B(u-d,cap+k,v-d,u+d,cap+k,v+d,stone if k%4 else trim)
                if k in (3,7):Q(u,cap+k,v+s*d,'glowstone')
            B(u-1,base,v-1,u+1,cap-1,v+1,edge)
    if iron:
        # Flaring diagonal piers with copper seams, split fins and corbelled shoulders.
        for dx in (-1,1):
            u=x+(-10 if dx<0 else 13)
            for dz in (-1,1):
                v=z+dz*10
                for n in range(1,7):
                    a,b=u+dx*n,v+dz*n
                    h=cap-2*n if n<4 else base+6*(7-n)
                    B(a-1,base,b-1,a+1,h,b+1,stone)
                    B(a+dx,base,b+dz,a+dx,h,b+dz,edge)
                    Q(a,h+1,b,'copper_block')
                    if n<=3:
                        B(a+dx,base+5,b+dz,a+dx,h-4,b+dz,trim)
                        for j in range(base+8,h-4,9):Q(a+dx,j,b+dz,'me3a:hearth')
                for k in range(5):
                    a=u+dx*(2+k//2);b=v+dz*(2+k//2)
                    B(a-1,cap-9+k*3,b-1,a+1,cap-5+k*3,b+1,stone)
                    Q(a+dx,cap-7+k*3,b+dz,'glowstone')
        for s in (-1,1):
            v=z+s*11
            for j in range(-4,5):
                h=base+12-abs(j)
                B(x+j,h,v,x+j,h+1,v+s,edge)
                Q(x+j,h+1,v+s,'copper_block' if abs(j)%2 else 'me3a:khazad')
            for k in range(4):
                B(x-6+k,cap-6+k,v,x+6-k,cap-6+k,v,edge)
            for j in (-3,3):
                B(x+j,base,v,x+j,base+7,v+s,trim)
                Q(x+j,base+4,v+2*s,'me3a:dwarf_lamp')
    for i,(key,title) in enumerate(levels):
        y=base+i*10;sign=-1 if i%2==0 else 1
        B(x-9,y+1,z-9,x+6,y+9,z+9,'air')
        B(x-9,y,z-9,x+6,y,z+9,edge)
        B(x+8,y,z-9,x+12,y,z-6,trim)
        B(x+8,y,z+6,x+12,y,z+9,trim)
        if i==0:
            B(x+8,y,z-5,x+12,y,z+5,trim)
            B(x-1,y+1,z+10,x+1,y+5,z+11,'air')
        landing=z-sign*7
        B(x+7,y+1,landing-1,x+7,y+5,landing+1,'air')
        # Adjacent flights need separate lanes, otherwise the first return
        # riser leaves no headroom over the previous flight's last step.
        start=x+(8 if sign<0 else 11)
        straight(w,start,y,z-sign*5,10,sign,2)
        B(x+8,y,landing-1,x+12,y,landing+1,edge)
        B(x+8,y,z-sign*5,x+12,y,z-sign*5,edge)
        B(x+10,y,z-4,x+10,y+9,z+4,stone)
        for h in range(10):
            v=z-sign*5+h*sign
            if h%3==1:Q(x+10,y+h+3,v,'sea_lantern')
        for h in range(10):
            v=z-sign*5+h*sign
            if h%3==0:Q(x+13,y+h+3,v,'sea_lantern')
            if h%4==0:Q(x+7,y+h+2,v,'me3a:dwarf_lamp')
        r=Room(w,key,title,region,x-10,y,z-10,x+7,y+10,z+10,
               (x,y+1,z+10) if not i else (x+7,y+1,landing),(x,y+1,z+4))
        w.buildings[-1]['type']='tower'
        def place(a,h,b,kind):r.place(x+a,y+h,z+b,kind)
        for s in (-1,1):
            for a in (-7,-3,3,6):
                B(x+a,y+3,z+s*10,x+a,y+7,z+s*10,'orange_stained_glass' if iron else 'glass')
                Q(x+a,y+8,z+s*10,tile)
            for b in (-7,-2,3,7):
                B(x-10,y+3,z+b,x-10,y+6,z+b,'glass')
            for a in (-7,5):
                B(x+a,y+1,z+5*s,x+a,y+9,z+5*s,'me3a:iron_flute')
                Q(x+a,y+8,z+5*s,'me3a:iron_crown')
                r.light(x+a,y+3,z+4*s)
            B(x-9,y+9,z+5*s,x+6,y+9,z+5*s,trim)
            B(x+2*s,y,z-7,x+2*s,y,z+8,'me3a:khazad')
            for j in (-8,0,8):r.light(x+3*s,y+3,z+j,'me3a:sconce')
            for j in range(-3,4):
                if key=='books':
                    for h in range(1,7):place(-7 if s<0 else 5,h,j,'bookshelf')
                if key in ('keys','signal'):
                    place(s*4,1,j,'me3a:tea_table' if j%2 else 'me3a:pie_table')
                    if j%2:place(s*5,1,j,'me3a:bench')
            for j in (-6,0,6):
                if key in ('tools','arrows'):
                    for k,kind in enumerate(['me3a:tool_rack','anvil','barrel','me3a:gem_crate']):
                        place(s*4,1,j+k-1,kind)
                    place(s*4,2,j+1,'me3a:ledger')
                if key=='study':
                    place(s*4,1,j,'me3a:reading_desk');place(s*4,1,j+1,'me3a:velvet')
                    place(s*5,1,j,'me3a:folio')
                if key=='orrery':
                    place(s*4,1,j,'quartz_pillar');place(s*4,2,j,'me3a:starwheel')
        for a in range(-5,5):
            if key in ('books','study','signal'):
                for h in range(1,5):place(a,h,-9,'bookshelf')
            else:
                B(x+a,y+3,z-9,x+a,y+7-abs(a)//2,z-9,'red_wool' if iron else 'green_wool')
                Q(x+a,y+5-abs(a)//2,z-9,tile)
        for j in (-5,0):
            place(-1,1,j,'cartography_table' if key in ('signal','study','orrery') else 'me3a:reading_desk')
            place(-2,1,j,'me3a:ledger')
            place(-1,1,j+1,'me3a:ottoman')
        if key in ('tools','arrows'):place(0,1,-7,'blast_furnace')
        if key=='keys':place(0,1,-7,'me3a:velvet')
        if key=='orrery':
            for j in range(-3,4):
                for h in range(1,8):
                    if 7<j*j+(h-4)**2<13:Q(x+j,y+h,z-3,'copper_block')
            Q(x,y+4,z-3,'sea_lantern')
    for side in (-10,10):
        for i in range(-9,13):B(x+i,cap+1,z+side,x+i,cap+1+(i%3==0),z+side,trim)
    for a in (-10,13):
        for j in range(-9,10):B(x+a,cap+1,z+j,x+a,cap+1+(j%3==0),z+j,edge)
    B(x+7,cap+1,z-4,x+7,cap+1,z+4,trim)
    B(x+8,cap,z-sign*5,x+12,cap,z-sign*9,trim)
    B(x+10,cap,z-4,x+10,cap+1,z+4,edge)
    B(x+(11 if sign<0 else 8),cap,z-4,x+(12 if sign<0 else 9),cap,z+4,edge)
    B(x+8,cap,z+sign*5,x+12,cap,z+sign*9,trim)
    Q(x,cap,z,'sea_lantern')
    stop(w,x,cap+1,z,'Венец Ортханка' if iron else 'Дозор Рога','Orthanc crown' if iron else 'Horn watch')

def caves(w):
    Q=w.put;B=w.box;rng=random.Random(471)
    # Back of the gorge. Scalloped roof, short vents and a concealed side treasury.
    for u in range(1210,1351):
        for v in range(1186,1263):
            h=round(96+6*math.sin(u/7)+7*math.sin(v/8)+rng.random()*4-abs(u-1280)*.06)
            B(u,53,v,u,h,v,'stone')
            if h>106:Q(u,h,v,'snow')
    for c in range(1180,1201):
        y=max(56,72-(c-1180))
        B(1277,y,c,1283,y+7,c,'air')
        B(1278,y-1,c,1282,y-1,c,'stone_bricks')
        if y==56:B(1278,y,c,1282,y,c,'stone_bricks')
        for u in (1277,1283):
            B(u,y,c,u,y+1,c,'polished_andesite')
            if c%4==0:Q(u,y+2,c,'me3a:dwarf_lamp')
    straight(w,1280,56,1195,16,-1,5)
    for u in (1276,1284):
        B(u,66,1185,u,78,1185,'me3a:iron_flute');Q(u,78,1185,'me3a:iron_crown')
    B(1276,79,1185,1284,79,1186,'deepslate_bricks')
    for a,b,wid,deep,H,key,title in [(1280,1200,17,34,81,'spark','Агларонд · Зеркальная заводь'),(1243,1212,9,16,67,'hoard','Скрытая кладовая')]:
        B(a-wid,56,b,a+wid,H,b+deep,'tuff')
        B(a-wid+1,57,b+1,a+wid-1,H-1,b+deep-1,'air')
        B(a-wid+1,56,b+1,a+wid-1,56,b+deep-1,'polished_deepslate')
        portal=(1280,57,1200) if key=='spark' else (1252,57,1220)
        room=Room(w,key,title,'Helm',a-wid,56,b,a+wid,H,b+deep,portal,(a,57,b+4))
        w.buildings[-1]['type']='vault'
        for i in range(-wid+1,wid):
            for j in range(1,deep):
                along=min(wid-abs(i),j,deep-j)
                u,v=a+i,b+j
                rise=max(0,6-along)+rng.randrange(3)
                B(u,H-rise,v,u,H,v,'stone' if i%3 else 'calcite')
                if rng.random()<.07:
                    n=H-rise-rng.randrange(1,6)
                    if n>=61:
                        B(u,n,v,u,H-rise,v,'calcite');Q(u,n,v,'sea_lantern')
                if key=='spark' and abs(i)>4 and abs(i)<14 and 6<j<28 and abs(j-17)>2:
                    Q(u,56,v,'water')
                    if (i+j)%7==1:Q(u,55,v,'sea_lantern')
        for s in (-1,1):
            if key=='spark':
                for j in (3,10,17,24,31):
                    for i in (3,13):room.light(a+i*s,58,b+j)
                    u,v=a+10*s,b+j
                    for k in range(10):
                        dx,dz=rng.randint(-2,2),rng.randint(-2,2)
                        h=rng.randint(2,12)
                        B(u+dx,56,v+dz,u+dx,56+h,v+dz,'calcite' if k%2 else 'prismarine_bricks')
                        Q(u+dx,57+h,v+dz,'sea_lantern')
                for j in (5,11,26,30):
                    room.place(a+2*s,57,b+j,'me3a:bench' if j%2 else 'me3a:gem_crate')
            else:
                for j in (2,7,12):
                    room.light(a+s*4,59,b+j)
                    for k,kind in enumerate(['barrel','me3a:gem_crate','gold_block','me3a:ledger']):
                        room.place(a+s*5,57,b+j+k,kind)
        if key=='spark':
            for j in range(1,7):room.place(a-3+j,57,b+deep-2,'me3a:vein')
    B(1278,57,1200,1282,62,1200,'air')
    B(1278,56,1200,1282,56,1200,'stone_bricks')
    B(1252,57,1219,1264,60,1221,'air');B(1252,56,1219,1264,56,1221,'stone_bricks')
    for u in (1255,1260):Q(u,59,1219,'me3a:dwarf_lamp')
    stop(w,1280,57,1216,'Агларонд','Glittering Caves')

def helm(w):
    Q=w.put;B=w.box
    B(1215,60,1074,1345,72,1187,'stone')
    B(1215,73,1074,1345,125,1187,'air')
    B(1215,72,1074,1345,72,1187,'grass_block')
    for s in (-1,1):
        for v in range(1070,1193):
            u=1280+s*(63+round(4*math.sin(v*.12)))
            h=round(96+6*math.cos(v*.21))
            for k in range(8):
                B(u+s*k,62,v,u+s*k,h+k,v,'stone' if (v+k)%4 else 'andesite')
    pave(w,'court',[(1280,1074,72),(1280,1179,72)],lit=False)
    for v in (1121,1150):
        pave(w,'ward'+str(v),[(1241,v,72),(1319,v,72)],0,lit=False)
    for u,v,kind,title,a,b in [(1248,1126,'barracks','Казармы стены',8,17),(1312,1126,'mess','Трапезная гарнизона',7,15),
                                 (1248,1155,'smith','Кузница теснины',6,11),(1312,1155,'store','Провиантские склады',8,17)]:
        B(u-1,72,v-5,u+1,72,v,'stone_bricks')
        house(w,'fort_'+kind,title,u,72,v,a,b,kind,'Helm',True)
    # Deeping wall, corbelled gate and two independent wall stairs.
    B(1210,72,1100,1350,84,1106,'stone_bricks')
    for u in range(1214,1347):
        for v in (1100,1106):
            B(u,85,v,u,85+(u%4<2),v,'polished_andesite')
            if u%8==0:Q(u,87,v,'me3a:dwarf_lamp')
        if u%9==0:
            B(u-1,72,1098,u+1,84,1099,'polished_andesite')
            B(u,72,1097,u,81,1097,'stone_bricks')
            Q(u,82,1097,'me3a:horse_tile')
        for h in (74,82):Q(u,h,1100,'polished_andesite')
    for s in (-1,1):
        u=1280+8*s
        B(u-3,72,1095,u+3,90,1101,'stone_bricks')
        for t in (u-3,u+3):
            B(t,72,1094,t,92,1094,'polished_andesite');Q(t,93,1094,'sea_lantern')
        for i in range(-2,3):
            B(u+i,90,1095,u+i,91+(i%2),1095,'polished_diorite')
            B(u+i,80+abs(i),1094,u+i,88,1094,'green_wool')
            Q(u+i,84-abs(i),1094,'me3a:horse_tile')
        u=1280+s*26
        for k in range(12):
            v=1118-k
            B(u-3,72,v,u+3,72+k,v,'stone_bricks')
            for j in (-3,3):
                B(u+j,73+k,v,u+j,74+k,v,'polished_andesite')
                if k%4==0:Q(u+j,75+k,v,'me3a:dwarf_lamp')
        straight(w,u,72,1118,12,-1,5)
        B(u-2,85,1106,u+2,88,1106,'air')
        B(u-2,72,1119,u+2,72,1121,'stone_bricks')
        for v in range(1125,1179,9):
            t=1280+4*s
            B(t,73,v,t,75,v,'me3a:iron_flute');Q(t,76,v,'me3a:bower_lamp')
        for a in range(4):
            u=1280+(4-a)*s
            B(u,73,1095,u,78+a,1106,'air')
            B(u,79+a,1098,u,80+a,1099,'polished_diorite')
        Q(1280+s*4,76,1101,'me3a:dwarf_lamp')
        Q(1280+s*4,76,1105,'me3a:dwarf_lamp')
    B(1280,73,1095,1280,82,1106,'air')
    B(1277,72,1095,1283,72,1106,'stone_bricks')
    B(1277,83,1098,1283,83,1099,'polished_diorite')
    Q(1280,84,1098,'me3a:horse_tile')
    B(1220,72,1078,1245,84,1099,'stone_bricks')
    B(1229,85,1100,1233,87,1100,'air')
    # Stone scarps and bands break up the western tower plinth.
    for u in range(1220,1246):
        for h in (74,81,84):Q(u,h,1077,'polished_andesite')
        if u%5==1:
            B(u,73,1076,u,83,1077,'polished_andesite')
            Q(u,82,1075,'me3a:horse_tile')
        if u%5==3:
            B(u,75,1077,u,79,1077,'dark_prismarine')
            Q(u,79,1077,'me3a:dwarf_lamp')
    stop(w,1280,73,1140,'Хельмова Падь',"Helm's Deep")
    tower(w,1231,1089,84,False)
    caves(w)
    post(w,1277,73,1124,'Стена ±X\nWall ±X\nПещеры +Z\nCaves +Z')
    post(w,1251,85,1102,'Башня −X\nHorn −X')
    post(w,1283,73,1174,'Агларонд +Z\nCaves +Z')
    w.people.extend([dict(kind='me3a:watch',name='Кремень · Flint',pos=[1283,73,1114]),
        dict(kind='me3a:smith',name='Клин · Wedge',pos=[1249,73,1158]),
        dict(kind='me3a:rider',name='Грач · Rook',pos=[1264,85,1103])])

def ring(w):
    from .land import tree
    Q=w.put;B=w.box;g=random.Random(631)
    for u in range(1165,1316):
        for v in range(805,956):
            d=math.hypot(u-1240,v-880)
            if d>75:continue
            B(u,67,v,u,125,v,'air');B(u,60,v,u,65,v,'stone')
            floor='grass_block' if u<1240 else 'gravel'
            if 49<=d<=54 or 20<d<25 or min(abs(u-1240),abs(v-880))<4:floor='polished_deepslate'
            if abs(d-49)<.55 or abs(d-25)<.55:floor='me3a:khazad'
            Q(u,66,v,floor)
            if 66<=d<=72 and not (v>900 and abs(u-1240)<=4):
                B(u,67,v,u,76,v,'blackstone')
                if d>=70.5 or d<67.5:B(u,77,v,u,77+((u+v)%4<2),v,'deepslate_bricks')
                if d>71 and (u+v)%9==0:Q(u,75,v,'glowstone')
    for i in range(24):
        angle=i*math.tau/24
        u,v=1240+round(69*math.sin(angle)),880-round(69*math.cos(angle))
        if i==12:continue
        B(u-2,65,v-2,u+2,76,v+2,'deepslate_bricks')
        Q(u,76,v,'sea_lantern')
        for radius in (25,51):
            t=1240+round(radius*math.sin(angle));s=880-round(radius*math.cos(angle))
            if min(abs(t-1240),abs(s-880))>5:
                B(t,67,s,t,68,s,'blackstone');Q(t,69,s,'me3a:dwarf_lamp')
    pave(w,'ring',[(1240,892,66),(1240,996,66)],lit=False)
    B(1233,74,946,1247,76,952,'polished_deepslate')
    for s in (-1,1):
        t=1240+6*s
        B(t-1,66,945,t+1,82,953,'deepslate_bricks')
        B(t,68,954,t,82,954,'blackstone')
        for j in (71,76,81):Q(t,j,954,'me3a:hearth')
        for v in range(901,940,8):
            Q(1240+s*4,67,v,'blackstone');Q(1240+s*4,68,v,'me3a:dwarf_lamp')
        # Inward ramps to the ring walk.
        u=1240+s*16
        B(u-2,67,931,u+2,80,944,'air')
        for k in range(10):B(u-2,66,932+k,u+2,66+k,932+k,'deepslate_bricks')
        straight(w,u,66,932,10,1,5)
        B(u-2,76,942,u+2,76,947,'blackstone')
        B(u-2,77,942,u+2,79,947,'air')
    for i in range(-4,5):Q(1240+i,75,953,'me3a:khazad' if i%2 else 'orange_stained_glass')
    for u,v in [(1199,896),(1208,905),(1222,917),(1188,874),(1206,846),(1200,859),(1220,854),(1212,839)]:
        tree(w,u,66,v,g)
    for i in range(-11,12):
        for j in range(-8,9):
            d=i*i+2*j*j
            if d<=115:Q(1204+i,66,863+j,'water' if d<94 else 'moss_block')
            if 115<d<157 and g.random()<.54:Q(1204+i,67,863+j,g.choice(['azure_bluet','oxeye_daisy','allium']))
    for u,v in [(1270,863),(1282,852),(1293,870),(1260,838)]:
        for i in range(13):
            r=2 if i<5 else 1
            B(u-r,67+i,v-r,u+r,67+i,v+r,'brick_block' if i%4 else 'blackstone')
        for h in (68,69,70):Q(u,h,v+3,'me3a:hearth')
        Q(u,80,v,'campfire');w.entity(u,80,v,'Campfire')
        for i in range(-2,3):Q(u+i,67,v+5,'copper_block' if i%2 else 'me3a:gem_crate')
    B(1263,66,883,1283,66,900,'stone_bricks')
    B(1263,67,883,1283,86,900,'air')
    house(w,'smelt','Литейная кольца',1273,66,885,7,12,'smith','Isengard',True)
    stop(w,1240,67,907,'Изенгард','Isengard')
    tower(w,1240,880,66,True)
    stop(w,1240,97,884,'Кабинет Ортханка','Orthanc study')
    post(w,1237,67,922,'Ортханк −Z\nOrthanc −Z\nСад −X\nGarden −X')
    post(w,1243,67,898,'Литейная +X\nFoundry +X')
    w.people.extend([dict(kind='me3a:orc',name='Сажа · Cinder',pos=[1273,67,888]),
        dict(kind='me3a:mage',name='Смотритель · Keeper',pos=[1241,97,882])])

def fortresses(w):
    pave(w,'west',[(1240,996,66),(1315,996,66),(1363,1014,66),(1400,1014,66),(1453,996,66),(1462,996,66)],0,lit=False)
    pave(w,'coomb',[(1280,996,66),(1280,1030,66),(1280,1064,72),(1280,1074,72)],lit=False)
    for u,y,v in w.paths['west']+w.paths['coomb']:
        if (u+v)%14==3:
            t=u if v<1017 and u!=1280 else u+3
            j=v+3 if t==u else v
            w.put(t,y-1,j,'cobblestone')
            w.put(t,y,j,'cobblestone');w.put(t,y+1,j,'me3a:bower_lamp')
    stop(w,1280,67,996,'Развилка Вестфолда','Westfold fork')
    helm(w)
    ring(w)
    for u,v,msg in [(1455,993,'Падь −X\nDeep −X\nЭдорас +X\nEdoras +X'),(1283,999,'Изенгард −X\nIsengard −X\nПадь +Z\nDeep +Z'),
                    (1243,993,'Изенгард −Z\nIsengard −Z\nРохан +X\nRohan +X')]:post(w,u,67,v,msg)
