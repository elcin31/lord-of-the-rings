"""Rooms cut into the same overworld. Furniture and lights are recorded at placement."""
import math
import nbtlib as n
from .bedrock import NAMES,sign
from .range import post,stop,stairs

class Room:
    def __init__(self,w,key,title,region,x,y,z,X,H,Z,door,target):
        self.w=w
        self.room=dict(use=title,bounds=[x+1,y+1,z+1,X-1,H-1,Z-1],target=list(target),furniture=[],lights=[])
        w.buildings.append(dict(id=key,region=region,name=title,type='chamber' if region=='Moria' else 'flet',
            bounds=[x,y,z,X,H,Z],entrances=[list(door)],rooms=[self.room],status='built; see validation report',
            frame='checks/'+key+'.png'))
    def place(self,x,y,z,b,light=False,**states):
        w=self.w;w.put(x,y,z,b,**states)
        if b=='barrel':w.entity(x,y,z,'Barrel',Items=n.List[n.Compound]([]),Findable=n.Byte(0))
        if b=='bed':w.entity(x,y,z,'Bed',color=n.Byte(12))
        if b=='blast_furnace':w.entity(x,y,z,'BlastFurnace',Items=n.List[n.Compound]([]))
        self.room['lights' if light else 'furniture'].append([x,y,z,NAMES[w.get(x,y,z)]])
    def light(self,x,y,z,kind='me3a:dwarf_lamp'):self.place(x,y,z,kind,True)
    def bed(self,x,y,z):
        for j in (0,1):self.place(x,y,z+j,'bed',direction=0,head_piece_bit=j==0)

def moria(w):
    Q=w.put;B=w.box
    dark='polished_deepslate';wall='deepslate_bricks';tile='me3a:khazad'
    lamp='me3a:dwarf_lamp'
    def arch(x,y,c,half=4,rise=5):
        for s in (-1,1):
            t=c+half*s
            B(x,y+1,t,x,y+rise,t,'me3a:iron_flute')
            Q(x,y+rise,t,'me3a:iron_crown')
            for j in range(half+1):
                q=t-s*j
                B(x,y+rise+j+1,q,x,y+rise+j+2,q,dark)
                Q(x,y+rise+j+1,q,tile if j%2==0 else wall)
            Q(x,y+rise-1,t,'me3a:star_gate')
    def vault(x,X,y,z,Z,H):
        B(x,y,z,X,H,Z,wall)
        B(x+1,y+1,z+1,X-1,H-1,Z-1,'air')
        B(x+1,y,z+1,X-1,y,Z-1,dark)
        for t in (z+2,Z-2):
            B(x+1,y,t,X-1,y,t,'polished_andesite')
            for a in range(x+2,X-1,4):Q(a,y,t,tile)
        for c in (z,Z):
            for a in range(x+2,X,5):
                B(a,y+1,c,a,H-1,c,'me3a:iron_flute')
                Q(a,H-1,c,'me3a:iron_crown')
            for a in range(x+1,X,3):Q(a,y+4,c,tile)
    # A silver inlaid lintel emerges from a battered buttressed cliff.
    for a in range(1260,1264):
        for t in range(-13,14):
            B(a,60,48+t,a,70,48+t,'stone_bricks')
            B(a,71,48+t,a,121,48+t,'air')
    for s in (-1,1):
        for i in range(4):
            q=48+s*(6+i*2)
            B(1261+i,70,q-1,1265,88-i*3,q+1,wall)
            B(1260+i,70,q,1260+i,87-i*3,q,'me3a:iron_flute')
            Q(1260+i,88-i*3,q,lamp)
            for y in range(73,87-i*3,4):Q(1260+i,y,q,tile)
        for i in (0,1,2):
            B(1257+i*2,70,48+s*5,1257+i*2,71+i,48+s*5,dark)
            Q(1257+i*2,72+i,48+s*5,lamp)
    # Descend 24 blocks in six flights, then a short approach to the great hall.
    for a in range(1264,1317):
        def height(x):
            k=max(0,min(36,x-1274))
            return 70-4*(k//6)-min(4,k%6)
        y=height(a)
        B(a,y-1,42,a,y+11,54,wall)
        B(a,y+1,43,a,y+10,53,'air')
        B(a,y,43,a,y,53,dark)
        for s in (-1,1):
            Q(a,y,48+s*3,tile)
            if a%6==0:
                Q(a,y+1,48+s*5,'me3a:iron_crown');Q(a,y+2,48+s*5,lamp)
        if height(a+1)<y:
            for c in range(45,52):stairs(w,a,y,c,-1)
        if a in (1272,1284,1296,1308):arch(a,y,48,5,4)
    for t in range(-5,6):
        B(1263,71,48+t,1267,82-abs(t),48+t,'air')
        B(1263,83-abs(t),48+t,1264,86-abs(t),48+t,wall)
        Q(1263,83-abs(t),48+t,'me3a:star_gate')
        Q(1263,85-abs(t),48+t,tile)
    for c in (43,53):B(1263,71,c,1263,79,c,'me3a:star_gate')
    for c in (44,52):B(1264,71,c,1264,76,c,'me3a:iron_flute')
    Q(1263,87,48,'me3a:star_gate')
    # Twenty monumental columns, flared capitals and coffered stone ribs.
    vault(1316,1380,46,29,67,72)
    hall=Room(w,'pillars','Чертог двадцати опор','Moria',1316,46,29,1380,72,67,(1316,47,48),(1348,47,48))
    B(1316,47,44,1316,55,52,'air')
    for q in (45,51):
        B(1316,46,q,1380,46,q,'polished_andesite')
        for a in range(1318,1380,6):Q(a,46,q,tile)
    for a in (1322,1335,1348,1361,1374):
        for t in (34,42,54,62):
            B(a-2,47,t-2,a+2,48,t+2,dark)
            B(a-1,49,t-1,a+1,67,t+1,wall)
            for i in (-1,1):
                for j in (-1,1):
                    B(a+i,49,t+j,a+i,66,t+j,'me3a:iron_flute')
                    Q(a+i,66,t+j,'me3a:iron_crown')
            for y in (49,52,63,66):B(a-1,y,t-1,a+1,y,t+1,tile)
            for level in range(3):B(a-2-level,67+level,t-2,a+2+level,67+level,t+2,wall if level!=1 else dark)
            for i in (-2,2):hall.light(a+i,49,t)
            hall.place(a,49,t+2,'me3a:ledger')
        B(a-1,70,30,a+1,71,66,dark)
        for k in (-1,1):
            for j in range(5):B(a-1,65+j,48+k*(5-j),a+1,66+j,48+k*(5-j),tile if j%2==0 else wall)
        B(a,65,48,a,69,48,'polished_andesite')
        hall.light(a,64,48,'me3a:pendant')
    for a in (1319,1329,1342,1354,1367,1377):
        for c in (31,39,45,51,57,65):
            hall.light(a,46,c,'sea_lantern')
    for a in (1324,1372):
        for c in (37,59):
            hall.place(a,47,c,'me3a:bench')
            hall.place(a+1,47,c,'me3a:gem_crate')
    # Four side districts connected to the main level through bevelled doorways.
    for cx,s,key,title in [(1328,-1,'deep_forge','Кузница медных жил'),(1368,-1,'records','Палата Мазарбул'),
                            (1328,1,'quarters','Жильё горняков'),(1368,1,'stores','Грузовой двор')]:
        cz=48+s*36
        vault(cx-11,cx+11,46,cz-10,cz+10,58)
        door=cz-s*10
        room=Room(w,key,title,'Moria',cx-11,46,cz-10,cx+11,58,cz+10,(cx,47,door),(cx,47,cz-5*s))
        for j in range(-2,3):
            B(cx+j,47,door,cx+j,53-abs(j),48+s*19,'air')
            B(cx+j,46,door,cx+j,46,48+s*19,'stone_bricks')
        for a in (-3,3):
            for t in range(19,27):
                Q(cx+a,49,48+s*t,tile)
                if t%3==0:Q(cx+a,48,48+s*t,'me3a:star_gate')
        for u in (-8,0,8):
            for v in (-7,0,7):
                room.light(cx+u,46,cz+v,'sea_lantern')
        for u in (-6,6):
            for v in (-5,5):
                B(cx+u,47,cz+v,cx+u,56,cz+v,'me3a:iron_flute')
                Q(cx+u,57,cz+v,'me3a:iron_crown')
                room.light(cx+u,49,cz+v)
        def put(u,h,v,b):room.place(cx+u,46+h,cz+v,b)
        if key=='deep_forge':
            for j in range(-4,5):
                tower=abs(j) in (2,4)
                B(cx+j,47,cz-9,cx+j,57 if tower else 54,cz-8,wall if tower else dark)
                put(j,2,-7,tile if tower else 'me3a:hearth')
                if not tower:put(j,1,-7,'blast_furnace')
            for i in (-1,1):
                for v in (-4,0,4):
                    put(4*i,1,v,'anvil');put(5*i,1,v,'crafting_table');put(5*i,2,v,'me3a:tool_rack')
                    put(9*i,1,v,'me3a:gem_crate');put(9*i,1,v+1,'copper_block')
                for t in range(-4,4):Q(cx+2*i,46,cz+t,'polished_granite')
        if key=='records':
            for i in (-1,1):
                for v in range(-8,8,2):
                    for y in range(1,6):put(9*i,y,v,'bookshelf' if y!=3 else 'me3a:ledger')
                    put(8*i,1,v,'me3a:reading_desk')
                for t in (-4,0,4):
                    put(i*4,1,t,'me3a:velvet')
                    put(i*3,1,t,'me3a:reading_desk')
            B(cx-1,47,cz-3,cx+1,48,cz+1,'polished_diorite')
            put(0,3,-1,'me3a:ledger');put(0,3,0,'me3a:folio')
            for t in (-5,-3,3,5):put(t,1,-8,'cracked_stone_bricks');put(t,2,-8,'cobblestone_slab')
        if key=='quarters':
            for i in (-1,1):
                for v in (-7,-2,4):
                    room.bed(cx+8*i,47,cz+v);put(7*i,1,v,'barrel');put(7*i,2,v,'me3a:folio')
                    put(i*4,1,v,'me3a:tea_table');put(i*4,1,v+1,'me3a:bench')
                    for j in range(3,8):Q(cx+i*j,46,cz+v+2,'spruce_planks')
            put(0,1,8,'me3a:hearth');put(2,1,8,'me3a:larder');put(-2,1,8,'me3a:larder')
        if key=='stores':
            for i in (-1,1):
                for u in (3,5,8):
                    for v in (-7,-3,1,5):
                        put(u*i,1,v,'barrel');put(u*i,1,v+1,'barrel')
                        put(u*i,2,v,'me3a:gem_crate' if v%3 else 'me3a:larder')
                        put(u*i,2,v+1,'me3a:tool_rack' if u==5 else 'copper_block')
            for v in range(-8,9):
                if v%7:Q(cx,46,cz+v,'spruce_planks')
    # Lower landing and a second flight down to the deep-level crossing.
    def lower(x):
        return 46-sum(1 for j in range(1384,min(x,1402)) if j%3!=0)
    for x in range(1380,1414):
        y=lower(x)
        B(x,y,42,x,y+11,54,wall)
        B(x,y+1,43,x,y+10,53,'air')
        for z in range(44,53):
            if lower(x+1)<y:stairs(w,x,y,z,-1)
            else:Q(x,y,z,dark)
        if x%6==0:
            arch(x,y,48,5,4)
            for z in (44,52):Q(x,y+1,z,lamp)
    # Vertical shaft, shored stopes and two service galleries. The rail is
    # a continuous waist-high sill, with a second channel below the walk.
    vault(1388,1412,34,-8,29,54)
    mine=Room(w,'lode','Копи синих жил','Moria',1388,34,-8,1412,54,29,(1406,35,29),(1406,35,22))
    B(1404,34,29,1408,42,43,wall);B(1404,35,29,1408,41,43,'air')
    for z in (31,37,42):
        for x in (1404,1408):Q(x,35,z,lamp)
    B(1394,1,1,1401,33,16,'air')
    B(1394,0,1,1401,0,16,'water')
    for y in range(3,34,5):
        for a in (1394,1401):
            B(a,y,1,a,y,16,'stripped_spruce_log')
            for z in (2,8,14):Q(a,y+1,z,'me3a:vein')
    # Keep crossover grilles and a complete raised rim around the working pit.
    for x in range(1393,1403):
        for z in range(0,18):
            if x in (1393,1402) or z in (0,17):Q(x,35,z,wall)
            elif z not in (7,8):Q(x,34,z,'air')
    w.buildings[-1]['rooms'][0]['void']=[1394,1,1401,16]
    for x in (1391,1398,1406,1410):
        for z in (-5,0,9,17,25):
            if x==1398 and z==9:continue
            if (1393<=x<=1402 and 0<=z<=17):mine.light(x,36,z)
            else:mine.light(x,34,z,'sea_lantern')
    for z in (-4,4,12,20,26):
        for a in (1390,1410):
            B(a,35,z,a,50,z,'stripped_spruce_log')
            mine.place(a,36,z,'me3a:vein')
            mine.place(a,35,z+1,'me3a:gem_crate')
        B(1390,51,z,1410,52,z,'stripped_spruce_log')
        for x in (1391,1409):Q(x,50,z,'me3a:iron_crown')
    for z in range(-4,27):
        for a in (1404,1408):Q(a,34,z,'oak_log' if z%3 else 'polished_andesite')
        if z%6==0:mine.place(1409,35,z,'me3a:tool_rack')
    for t in range(7):
        B(1390,35+t,-7,1395+t,35+t,-7,'me3a:vein')
    # Concealed dwarf treasury beyond a notch in the west wall.
    B(1381,35,20,1389,38,22,'air');B(1381,34,20,1389,34,22,dark)
    B(1375,34,17,1381,40,25,wall);B(1376,35,18,1381,39,24,'air')
    for z in (18,24):
        B(1376,35,z,1380,35,z,'gold_block');Q(1378,36,z,lamp);Q(1377,36,z,'me3a:gem_crate')
    Q(1385,37,20,'me3a:vein')
    # Chasm and north detour, with voussoirs that narrow to a spine at midspan.
    B(1414,-6,20,1454,73,76,'air')
    B(1414,-7,20,1454,-7,76,'blackstone')
    for x in range(1414,1455):
        v=abs(x-1434)
        width=2+(v//9)
        for c,r in [(48,width),(25,2)]:
            depth=2+round(22*(1-math.sqrt(max(0,1-(v/21)**2))))
            B(x,34-depth,c-r,x,34,c+r,wall)
            B(x,34,c-r+1,x,34,c+r-1,'stone_bricks')
            for t in (-r,r):
                Q(x,34-depth,c+t,tile)
                Q(x,35,c+t,dark)
                if x%6==0:Q(x,36,c+t,lamp)
            if x%7==0:Q(x,34,c,'sea_lantern')
        for c in (20,76):
            n=(x*31)%14
            B(x,-6,c,x,61-n,c,'polished_deepslate')
            for h in range(0,60-n,7):Q(x,h,c,'me3a:vein')
        if x%4==0:B(x,-6,36,x+(x%3),-6,57,'me3a:hearth')
    for a in (1411,1457):
        start=a if a==1411 else a-2
        B(start,34,23,a+2,43,48,wall);B(start,35,23,a+2,42,48,'air')
        for z in range(27,44,5):Q(start,35,z,lamp)
        B(a-2,35,45,a+2,42,51,'air')
        for z in (24,26,47,48,49):
            Q(1414 if a==1411 else 1454,35,z,'air')
        post(w,a,35,43,'Обход −Z\nDetour −Z\nМост X\nBridge X')
    # A ruined side vault separated from the through route.
    vault(1391,1413,34,70,94,50)
    court=Room(w,'trial','Круг клятв','Moria',1391,34,70,1413,50,94,(1406,35,70),(1406,35,74))
    B(1404,34,53,1408,43,70,wall);B(1404,35,53,1408,42,70,'air')
    for z in (56,62,68):
        for x in (1404,1408):Q(x,35,z,lamp)
    for x in (1394,1402,1410):
        for z in (73,82,91):court.light(x,34,z,'sea_lantern')
    for i in range(12):
        t=i*math.pi/6;x=1402+round(8*math.cos(t));z=82+round(8*math.sin(t))
        if z<=76 and x>=1404:continue
        B(x,35,z,x,37+i%6,z,'me3a:iron_flute')
        court.place(x,38+i%6,z,'me3a:iron_crown')
        court.light(x,39+i%6,z)
    for x in range(1395,1410):
        for z in range(75,90):
            if 5.2<math.hypot(x-1402,z-82)<6.2:Q(x,34,z,tile)
    post(w,1404,35,71,'Круг клятв\nTrial ring\nПо желанию\nOptional')
    # Eight ascending flights and east-facing threshold.
    def climb(x):
        k=max(0,min(x-1460,40))
        return 34+4*(k//5)+min(4,k%5)
    for x in range(1455,1505):
        y=climb(x)
        B(x,y,42,x,y+12,54,wall)
        B(x,y+1,43,x,y+11,53,'air')
        for z in range(44,53):
            if climb(x)>climb(x-1):stairs(w,x,y,z,1)
            else:Q(x,y,z,'stone_bricks')
        if x%5==0:
            for z in (44,52):Q(x,y+1,z,lamp)
        if x%10==0:arch(x,y,48,5,5)
    # Re-open the link at the east detour after carving the stairs.
    B(1455,35,25,1458,42,47,'air')
    post(w,1457,35,43,'Обход −Z\nDetour −Z\nМост X\nBridge X')
    for z in (28,34,40):Q(1455,35,z,lamp)
    # Guide lights in the centre of dark flights, avoiding the stair noses.
    for a in range(1268,1502):
        if 1316<=a<=1380 or 1414<=a<=1454:continue
        y=height(a) if a<1316 else lower(a) if a<1414 else climb(a)
        if a%4==0:
            for c in (45,51):
                if NAMES[w.get(a,y,c)] in ('minecraft:polished_deepslate','minecraft:stone_bricks','minecraft:deepslate_bricks'):
                    Q(a,y,c,'sea_lantern')
    for a in (1327,1339,1351,1363,1375):
        for c in (46,50):Q(a,46,c,'sea_lantern')
    for a in (1328,1368):
        for c in (25,71):Q(a,46,c,'sea_lantern')
    for a in (1267,1319,1348,1377,1405,1458,1502):
        y=70 if a==1267 else 46 if a<1400 else 34 if a<1500 else 66
        msg={1319:'Кузня −Z\nForge −Z\nЖильё +Z\nBeds +Z',1377:'Мазарбул −Z\nBooks −Z\nСклад +Z\nStores +Z',
             1405:'Копи −Z\nMines −Z\nАрена +Z\nRing +Z'}.get(a,'← Озеро\nLake −X\nЛориэн →\nLórien +X')
        post(w,a,y+1,50,msg)
    for a,y,name,en in [(1268,71,'Западные врата','West Gate'),(1348,47,'Кхазад-дум','Khazad-dum'),
                        (1434,35,'Мост Кхазад-дума','Bridge of Khazad-dum'),(1510,67,'Восточные врата','East Gate')]:
        stop(w,a,y,48,name,en)
    stop(w,1406,35,20,'Глубокие копи','Deep mines')
    court.place(1403,35,75,"me3a:rosette")
    post(w,1404,35,75,"Коснитесь ←\nНачать / стоп\nTap star ←\nSpar / Stop")
    w.people.extend([dict(kind="me3a:orekeeper",name="Кремень · Flint",pos=[1406,35,18]),
        dict(kind="me3a:lamp_beetle",name="Искра · Spark",pos=[1391,35,12])])
    w.people.extend([dict(kind='me3a:dwarf',name='Уголь · Coal',pos=[1328,47,11]),
                     dict(kind='me3a:dwarf',name='Ард · Ard',pos=[1367,47,16])])
