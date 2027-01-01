"""Five purpose-built elven buildings on the south and north garden walks."""
import nbtlib as n
from .bedrock import NAMES,sign
TITLES={
 'council':'Зал совета','archive':'Библиотека','feast':'Обеденный зал',
 'forge':'Кузница','guest':'Гостевые покои','weave':'Ткацкая',
 'herbs':'Сад лекарей','sky':'Звёздный кабинет'}

def halls(w):
    # The long hall and connected wings straddle shared, arched partitions.
    for key,name,centres,front,direction,depth in [
        ('last_house','Последний домашний приют',[(994,'archive'),(1008,'council'),(1022,'feast')],18,1,20),
        ('vale_forge','Кузница у Бруинена',[(977,'forge')],-16,-1,16),
        ('lodging','Дом ткачей',[(1031,'weave'),(1045,'guest')],-16,-1,18),
        ('healers','Дом лекарей',[(980,'herbs')],20,1,14),
        ('astrarium','Дом звёзд',[(1036,'sky')],20,1,16)]:
        rooms=[];doors=[]
        for i,(cx,role) in enumerate(centres):
            tall=role in ('council','sky')
            H=12 if tall else 10 if role in ('archive','feast') else 8
            def xyz(u,h,v):return cx+u,79+h,front+direction*v
            def put(u,h,v,what,**kw):
                w.put(*xyz(u,h,v),what,**kw)
            def box(u,h,v,U,B,V,what):w.box(*xyz(u,h,v),*xyz(U,B,V),what)
            def post(u,v,top):
                put(u,1,v,'quartz_block')
                box(u,2,v,u,top-1,v,'me3a:flute')
                put(u,top,v,'me3a:capital')
            def lamp(u,h,v):
                if h<H-1:box(u,h+1,v,u,H-1,v,'quartz_pillar')
                put(u,h,v,'me3a:pendant')
                room['lights'].append([*xyz(u,h,v),'me3a:pendant'])
            def furnish(u,h,v,k,**props):
                put(u,h,v,k,**props)
                a=xyz(u,h,v)
                room['furniture'].append([*a,NAMES[w.get(*a)]])
                if k=='bed':w.entity(*a,'Bed',color=n.Byte(9))
                if k=='blast_furnace':w.entity(*a,'BlastFurnace',Items=n.List[n.Compound]([]))
            z,Z=sorted((front+direction,front+direction*(depth-1)))
            room=dict(use=TITLES[role],bounds=[cx-6,80,z,cx+6,79+H-1,Z],
                      target=list(xyz(0,1,3)),furniture=[],lights=[])
            rooms.append(room)
            doors.append(list(xyz(0,1,0)))
            box(-7,-3,-3,7,0,depth+2,'calcite')
            box(-6,0,1,6,0,depth-1,'birch_planks')
            for side in (-1,1):
                box(5*side,0,1,5*side,0,depth-1,'dark_prismarine')
                box(6*side,0,1,6*side,0,depth-1,'prismarine_bricks')
            box(-7,H,0,7,H,depth,'stripped_oak_log')
            box(-6,H,1,6,H,depth-1,'birch_planks')
            # Full-height arched windows and ribbed oak beams. Only the side
            # partitions that face an adjacent room get a passage cut into them.
            for s in (-1,1):
                adjacent=0<=i+s<len(centres)
                box(7*s,1,0,7*s,H,depth,'calcite')
                for t in range(3,depth-1,4):
                    for j in range(-1,2):
                        if t+j<depth:box(s*7,2,t+j,s*7,H-2-abs(j),t+j,'glass' if not adjacent else 'stripped_oak_log')
                    if not adjacent:post(s*7,t-2,H-1)
                if adjacent:
                    for j in range(-2,3):box(7*s,1,depth//2+j,7*s,6-abs(j),depth//2+j,'air')
            for t in (0,depth):
                box(-7,1,t,7,H,t,'calcite')
                face=-1 if t==0 else depth+1
                box(-6,H-1,face,6,H-1,face,'quartz_block')
                for u in (-6,-2,2,6):
                    post(u,face,H-1)
                    box(u,1,t,u,H-1,t,'quartz_pillar')
                for centre in (-4,0,4):
                    for j in (-1,0,1):
                        u=centre+j
                        tip=H-2-abs(j)
                        box(u,2,t,u,tip,t,'glass' if j==0 else 'white_stained_glass')
                        put(u,tip+1,face,'quartz_stairs' if j else 'me3a:rosette',
                            **(dict(weirdo_direction=0 if j<0 else 1,upside_down_bit=True) if j else {}))
                    if centre or t==depth:
                        put(centre,1,face,'me3a:planter')
                        put(centre,H-3,face,'me3a:pendant')
                        put(centre,H-2,face,'dark_prismarine')
                # Latticed gables, stepped white ribs and narrow spires.
                for u in range(-6,7):
                    ridge=7-abs(u)
                    box(u,H,t,u,H+ridge,t,'stripped_oak_log' if abs(u) in (0,4) else 'calcite')
                    if abs(u)<3:box(u,H+1,t,u,H+4-abs(u),t,'yellow_stained_glass')
                    put(u,H+ridge,face,'quartz_block')
                    if abs(u)==3:put(u,H+1,face,'me3a:wisteria')
                put(0,H+3,face,'me3a:rosette')
                box(0,H+7,face,0,H+10,face,'quartz_pillar')
                put(0,H+11,face,'lantern')
            # Oxidized copper slopes with inset alternating courses and pale verge.
            for u in range(-7,8):
                y=H+8-abs(u)
                for v in range(-2,depth+3):
                    if u==0:put(u,y,v,'dark_prismarine')
                    elif v in (-2,depth+2):put(u,y,v,'quartz_stairs',weirdo_direction=int(u>0))
                    else:put(u,y,v,'dark_prismarine_stairs' if v%5==1 else 'oxidized_cut_copper_stairs',weirdo_direction=int(u>0))
            for s in (-1,1):
                for v in range(0,depth+1,4):
                    put(s*6,H-1,v,'stripped_oak_log')
                    put(s*5,H-1,v,'quartz_stairs',weirdo_direction=int(s<0),upside_down_bit=True)
                for u in range(3,7):put(s*u,1,-3,'me3a:baluster')
                put(s*2,1,-3,'quartz_block')
                put(s*2,2,-3,'lantern')
                put(s,3,-1,'quartz_stairs',weirdo_direction=int(s>0),upside_down_bit=True)
                put(s*2,4,-1,'me3a:wisteria')
            # A projecting porch under the central gable, with a second
            # tracery arch, crossing beams, pendants and green pennants.
            put(0,5,-1,'quartz_pillar')
            for side in (-1,1):
                put(2*side,5,-1,'quartz_pillar')
                if role in ('council','feast','archive','sky'):
                    for v in range(2,depth-1,4):
                        for j in range(3):
                            put(side*(6-j),H-2+j,v,'stripped_oak_log')
            if role=='council':
                for side in (-1,1):
                    post(side*3,-5,7)
                    box(side*3,8,-5,side*3,8,-1,'quartz_block')
                    for j in range(4):
                        u=(3-j)*side
                        box(u,8+j,-5,u,8+j,-1,'oxidized_cut_copper')
                        put(u,8+j,-6,'quartz_block')
                        put(u,7+j,-5,'quartz_stairs',weirdo_direction=int(side>0),upside_down_bit=True)
                    box(side*6,4,-2,side*6,9,-2,'green_wool')
                    put(side*6,6,-2,'me3a:rosette')
                    put(side*6,10,-2,'stripped_oak_log')
                    put(side*6,3,-2,'me3a:wisteria')
                put(0,9,-5,'me3a:rosette')
                put(0,8,-5,'me3a:pendant')
            elif role in ('feast','archive'):
                for u in (-6,-4,4,6):put(u,H-2,-2,'me3a:wisteria')
                box(-6,H-1,-2,6,H-1,-2,'dark_prismarine')
                for u in (-6,-2,2,6):put(u,H-1,-2,'quartz_block')
            # Both directions of the gallery remain passable from the terrace.
            for y in (1,2):put(0,y,0,'birch_door',upper_block_bit=y==2,
                               **{'minecraft:cardinal_direction':'south' if direction>0 else 'north'})
            put(0,3,0,'me3a:rosette')
            put(0,4,-1,'me3a:pendant')
            put(-3,1,-4,'standing_sign',ground_sign_direction=8 if direction>0 else 0)
            w.entity(*xyz(-3,1,-4),'Sign',**sign(TITLES[role]+'\n'+role.title()))
            # One reading light per quadrant, aisle runner, decorative borders.
            for u in (-3,3):
                for v in (4,depth-4):lamp(u,4,v)
            mid=depth//2
            for v in range(1,depth):
                for u in (-1,0,1):
                    put(u,1,v,'me3a:runner' if u else 'cyan_carpet')
            for u in (-5,5):
                for v in (2,depth-2):
                    furnish(u,1,v,'quartz_block')
                    furnish(u,2,v,'me3a:herbs' if (u+v)%3 else 'me3a:starwheel')
            if role in ('archive','sky'):
                for s in (-1,1):
                    for t in (4,depth-6):
                        for v in range(t,t+3):
                            for y in range(1,6):
                                furnish(6*s,y,v,'bookshelf' if v!=t+1 or y!=3 else 'me3a:rosette')
                        furnish(3*s,1,t+1,'me3a:reading_desk')
                        furnish(3*s,1,t+2,'me3a:velvet')
                furnish(0,1,mid,'quartz_pillar')
                furnish(0,2,mid,'me3a:starwheel' if role=='sky' else 'me3a:folio')
                for s in (-1,1):
                    furnish(3*s,1,depth-1,'cartography_table')
                    furnish(3*s,2,depth-1,'me3a:folio')
            if role=='council':
                # Central crown of lights and a mosaic under the council ring.
                for u in range(-5,6):
                    for v in range(-5,6):
                        if 13<=u*u+v*v<=18:put(u,0,10+v,'prismarine_bricks')
                        if 7<=u*u+v*v<=11:put(u,H-4,10+v,'stripped_oak_log')
                for u,v in ((-3,0),(3,0),(0,3),(0,-3)):
                    box(u,H-3,10+v,u,H-1,10+v,'quartz_pillar')
                    put(u,H-5,10+v,'me3a:pendant')
                for u,v in [(0,5),(-3,6),(3,6),(-4,8),(4,8),(-4,12),(4,12),(-3,14),(3,14),(0,15)]:
                    furnish(u,1,v,'me3a:velvet')
                for u in (-1,0,1):
                    for v in (9,10,11):
                        furnish(u,1,v,'quartz_block' if u==0 or v==10 else 'prismarine_bricks')
                furnish(0,2,10,'me3a:starwheel')
                for u in (-2,2):
                    furnish(u,1,17,'me3a:reading_desk')
                    box(u,3,depth-1,u,9,depth-1,'green_wool')
                    put(u,4,depth-1,'me3a:rosette')
                    put(u,9,depth-1,'gold_block')
                furnish(0,1,18,'me3a:velvet')
            if role=='feast':
                for s in (-1,1):
                    for v in range(4,17):
                        if abs(v-mid)<=1:continue
                        furnish(s*3,1,v,'me3a:tea_table' if v%2 else 'me3a:pie_table')
                        if v%2:furnish(s*4,1,v,'me3a:velvet')
                    for u in range(2,5):
                        furnish(u*s,1,depth-1,'spruce_planks')
                        furnish(u*s,2,depth-1,'me3a:larder' if u!=3 else 'me3a:pottery')
            if role=='forge':
                for u in range(-3,4):
                    furnish(u,1,depth-1,'polished_deepslate')
                    furnish(u,2,depth-1,'me3a:hearth' if abs(u)<2 else 'deepslate_bricks')
                    furnish(u,3,depth-1,'deepslate_bricks')
                box(-1,4,depth-1,1,H+10,depth,'deepslate_bricks')
                for s in (-1,1):
                    furnish(4*s,1,5,'anvil')
                    furnish(4*s,1,11,'blast_furnace')
                    furnish(4*s,1,12,'crafting_table')
                    for v in (6,7,8):
                        furnish(6*s,1,v,'dark_prismarine')
                        furnish(6*s,2,v,'copper_block' if v!=7 else 'me3a:pottery')
            if role=='guest':
                for s in (-1,1):
                    for k in (3,4):
                        for j in (0,1):furnish(s*k,1,5+j,'bed',direction=0,head_piece_bit=j==0)
                    furnish(2*s,1,5,'bookshelf');furnish(2*s,2,5,'me3a:folio')
                    furnish(4*s,1,13,'me3a:bench')
                    furnish(3*s,1,12,'me3a:tea_table')
                    furnish(2*s,1,13,'me3a:ottoman')
            if role=='weave':
                for s in (-1,1):
                    for v in (4,6,12,14):
                        furnish(s*4,1,v,'loom')
                        furnish(s*3,1,v,'me3a:ottoman')
                        for y in (1,2,3):furnish(s*6,y,v,['cyan_wool','white_wool','blue_wool'][(v+y)%3])
            if role=='herbs':
                for s in (-1,1):
                    for u in (3,5):
                        for v in range(4,11):
                            furnish(s*u,1,v,'me3a:planter' if v%3 else 'me3a:herbs')
                            if u==5 and v%2:put(s*u,H-1,v,'me3a:wisteria')
                furnish(0,1,11,'me3a:reading_desk')
        z,Z=sorted((front,front+depth*direction))
        w.buildings.append(dict(id=key,region='Rivendell',name=name,type=key,
            bounds=[centres[0][0]-7,79,z,centres[-1][0]+7,102,Z],entrances=doors,
            rooms=rooms,status='built; see validation report',frame='checks/'+key+'.png'))
