"""Rooms are placed in local coordinates. v points into the house, y=0 is the floor."""
import nbtlib as n
from .bedrock import block, NAMES, AIR, sign
from .layout import ROLES

TILES=['red','green','yellow','blue','cyan','magenta','brown']
TIMBER=['oak_planks','spruce_planks','birch_planks','mangrove_planks']
BLOOM=['red_tulip','oxeye_daisy','allium','cornflower','pink_tulip','poppy']
WORK={'P':'composter','F':'anvil','G':'me3a:herbs','W':'loom','C':'crafting_table','S':'cartography_table',
      'A':'me3a:pottery','M':'me3a:millstone','H':'hay_block','T':'me3a:pie_table','D':'me3a:pie_table'}
def house(w,p,i):
    a,d=p.a,p.d
    hob=p.style=='burrow'
    inn=p.style=='inn'
    ceiling=5 if hob else (7 if inn else 6)
    beam='stripped_dark_oak_log' if i%2 else 'spruce_log'
    floor=TIMBER[(i+1)%4]
    wall=(['white_terracotta','yellow_terracotta','stripped_oak_log'][i%3] if hob else
          ['white_terracotta','light_gray_terracotta','calcite'][i%3])
    if p.style in ('barn','stable'):wall='oak_planks'
    accent=TILES[(2*i+1)%7]+'_carpet'
    ridges=['dark_oak_stairs','spruce_stairs','acacia_stairs']
    tile=ridges[i%3]
    rooms=[]
    def xyz(u,h,v):return p.x+u,64+h,p.z+p.face*v
    def pos(u,v):return list(xyz(u,1,v))
    def put(u,h,v,b,**state):
        x,y,z=xyz(u,h,v)
        w.put(x,y,z,b,**state)
        if b=='barrel':w.entity(x,y,z,'Barrel',Items=n.List[n.Compound]([]),Findable=n.Byte(0))
        if b in ('smoker','blast_furnace'):
            w.entity(x,y,z,'Smoker' if b=='smoker' else 'BlastFurnace',Items=n.List[n.Compound]([]))
        if b=='bed':w.entity(x,y,z,'Bed',color=n.Byte([14,13,11,4,10][i%5]))
        if b=='campfire':w.entity(x,y,z,'Campfire')
    def box(u,h,v,U,H,V,b):
        w.box(*xyz(u,h,v),*xyz(U,H,V),b)
    def room(role,u,v,U,V,tu,tv):
        x,y,z=xyz(u,1,v); X,Y,Z=xyz(U,ceiling-1,V)
        bounds=[min(x,X),y,min(z,Z),max(x,X),Y,max(z,Z)]
        rooms.append(dict(use=role,bounds=bounds,target=pos(tu,tv),furniture=[],lights=[]))
    def furnish(u,h,v,b,**s):
        put(u,h,v,b,**s)
        entry=[*xyz(u,h,v),NAMES[w.get(*xyz(u,h,v))]]
        rooms[-1]['lights' if b in ('lantern','me3a:hearth','shroomlight') else 'furniture'].append(entry)
    def lamp(u,v,height=3):
        if height<ceiling-1:box(u,height+1,v,u,ceiling-1,v,'spruce_fence')
        furnish(u,height,v,'lantern',hanging=True)
    # Continuous sill, header and weather shell.
    box(-a-1,1,-3,a+1,19,d+1,AIR)
    box(-a,-2,0,a,0,d,'stone_bricks')
    box(1-a,0,1,a-1,0,d-1,floor)
    for v in (0,d):box(-a,1,v,a,ceiling,v,wall)
    for u in (-a,a):box(u,1,0,u,ceiling,d,wall)
    box(-a,ceiling,0,a,ceiling,d,'spruce_planks')
    for v in (0,d):
        for u in (-a, -a+2, -3, 3, a-2,a):
            box(u,1,v,u,ceiling,v,beam)
        box(-a,ceiling-1,v,a,ceiling-1,v,'stripped_spruce_log')
        for side in (-1,1):
            center=side*((a+1)//2+1)
            for du in (-1,0,1):
                for h in range(2,4 if hob else 5):
                    b='yellow_stained_glass' if du or h==2 else 'glass'
                    if hob and abs(du) and h==3:b='me3a:star_tile'
                    put(center+du,h,v,b)
                if v==0:
                    put(center+du,1,-1,'me3a:planter')
            if v==0:
                box(center-1,ceiling-1,-1,center+1,ceiling-1,-1,'spruce_slab')
    for side in (-1,1):
        for v in range(3,d,5):
            box(a*side,1,v,a*side,ceiling,v,beam)
            if not hob and v+2<d:
                box(a*side,2,v+1,a*side,4,v+2,'yellow_stained_glass')
    if hob:
        # Rounded turf shoulders nest the structure in a planted bank.
        for u in range(-a-4,a+5):
            for v in range(0,d+5):
                if v>d and abs(u)<=a:continue
                over=max(abs(u)-a,v-d,0)
                c=ceiling+round(2.6*(1-(u/a)**2)*min(1,(v+1)/4,(d+1-v)/4))
                top=max(1,c-over)
                if over==0:
                    box(u,ceiling+1,v,u,max(ceiling+1,top),v,'dirt')
                    top=max(top,ceiling+1)
                else:
                    box(u,1,v,u,top,v,'dirt')
                put(u,top,v,'grass_block')
                if (u*29+v*37+i)%17==0:put(u,top+1,v,BLOOM[(u+v)%6])
                if v==0 and abs(u)>3 and (u+i)%4==0:put(u,top-1,-1,'azalea_leaves_flowered')
        box(-a,ceiling,-1,a,ceiling,-1,'dark_oak_planks')
        for u in (-2,2):
            box(u,1,-1,u,3,-1,'stripped_spruce_log')
            put(u,4,-1,'spruce_stairs',weirdo_direction=0 if u<0 else 1,upside_down_bit=True)
        for u in (-1,1):
            for h in (1,2,3):put(u,h,0,'me3a:greenwood')
            put(u,1,-1,'oak_stairs',weirdo_direction=1 if u<0 else 0)
            put(u,3,-1,'oak_stairs',weirdo_direction=1 if u<0 else 0,upside_down_bit=True)
        put(0,3,0,'me3a:greenwood')
        put(0,4,-1,'me3a:star_tile')
    else:
        # Enclosed rafters. The ridge follows the short span for a steeper silhouette.
        for v in range(-2,d+3):
            height=ceiling+min(v+2,d+2-v)
            direction=(2 if v<d/2 else 3) if p.face>0 else (3 if v<d/2 else 2)
            if 0<=v<=d:
                for u in (-a,a):
                    box(u,ceiling,v,u,height-1,v,wall)
                    if abs(v-d//2)<2:box(u,ceiling,v,u,height-1,v,beam)
            box(-a-1,height,v,a+1,height,v,block(tile,weirdo_direction=direction))
            if v==d//2:box(-a-1,height+1,v,a+1,height+1,v,'dark_oak_slab')
            for u in (-a-1,a+1):put(u,height,v,'dark_oak_planks')
        for u in range(-a+2,a-1,5):
            box(u,ceiling,-2,u,ceiling,0,beam)
        for u in (-3,3):
            box(u,1,-2,u,ceiling,-2,beam)
            put(u,1,-2,'stone_bricks')
        box(-3,ceiling-1,-2,3,ceiling-1,-2,'spruce_planks')
        put(0,ceiling-1,-3,'me3a:star_tile')
        for u in (-1,1):box(u,1,0,u,4,0,'dark_oak_log')
    # A two-part vanilla door retains the game's interaction and collision.
    for h in (1,2):
        put(0,h,0,'warped_door' if hob else 'spruce_door',
            upper_block_bit=h==2,**{'minecraft:cardinal_direction':'south' if p.face>0 else 'north'})
    for side in (-1,1):
        put(side*3,1,-1,'stone_bricks')
        put(side*3,2,-1,'lantern')
        for u in range(4,a+1):
            put(u*side,0,-2,'grass_block')
            put(u*side,1,-2,BLOOM[(i+u*side)%6] if u%4 else 'azalea_leaves')
    put(2,1,-3,'standing_sign',ground_sign_direction=8 if p.face>0 else 0)
    w.entity(*xyz(2,1,-3),'Sign',**sign(p.name.replace(' ','\n',1)+'\n'+p.key.replace('_',' ').title()))
    # Handed rooms flank a through gallery. A central beam marks each side passage.
    mid=d//2+(i%3-1 if d>=16 else 0)
    hall=3 if a>=12 else 2
    partition=len(p.rooms)==4
    if not partition:mid=d
    for side in (-1,1):
        u=side*hall
        box(u,1,1,u,ceiling-1,d-1,wall)
        if partition:box(side*(hall+1),1,mid,side*(a-1),ceiling-1,mid,wall)
        for v in ([1,mid,d-1] if partition else [1,d-1]):box(u,1,v,u,ceiling-1,v,beam)
    room('Прихожая и галерея',1-hall,1,hall-1,d-1,0,2)
    for v in range(1,d):
        put(0,1,v,accent if v%4 else 'yellow_carpet')
        if hall==3:
            for u in (-1,1):put(u,1,v,'me3a:runner')
    for v in range(2,d,5):lamp(0,v,4)
    for side in (-1,1):
        furnish(side*(hall-1),1,1,'me3a:umbrella' if side==1 else 'me3a:herbs')
        furnish(side*(hall-1),1,d-1,'bookshelf')
        furnish(side*(hall-1),2,d-1,'lantern')
    if partition:
        for side in (-1,1):furnish(side*(hall-1),1,mid,'me3a:ottoman')
    hearth=False
    for j,role in enumerate(p.rooms):
        side=-1 if j%2==0 else 1
        lo,hi=(1,mid-1) if j<2 else (mid+1,d-1)
        cv=(lo+hi)//2
        outer=(a-1)*side
        inner=(hall+1)*side
        center=side*((hall+a)//2)
        room(ROLES[role],inner,lo,outer,hi,inner,cv)
        for t in (-1,1):box(hall*side,1,cv+2*t,hall*side,ceiling-1,cv+2*t,beam)
        box(hall*side,1,cv-1,hall*side,3,cv+1,AIR)
        for t in (-1,1):
            put(hall*side,3,cv+t,'spruce_stairs',upside_down_bit=True,weirdo_direction=2 if t*p.face>0 else 3)
        put(hall*side,4,cv,'me3a:star_tile')
        for u in range(hall+1,a-1):
            for v in range(lo+1,hi):
                if abs(v-cv)<=2:put(u*side,1,v,accent if (u+v+i)%5 else 'me3a:runner')
        lamp(center,cv,4)
        # Work wall, corner shelves and seating vary with trade and parcel.
        for v in (lo,hi):
            furnish(outer,1,v,'barrel' if role in 'PKMHT' else 'bookshelf')
            furnish(outer,2,v,'lantern' if v==lo else 'me3a:pottery')
            furnish(inner,1,v,['me3a:herbs','me3a:pottery','bookshelf','me3a:ottoman'][(i+j+v)%4])
        flip=(i+j)%2
        first,last=(lo,hi) if flip else (hi,lo)
        if role=='B':
            for nbed in range(2 if a>11 else 1):
                ud=outer-side*(1+nbed)
                step=1 if first==lo else -1
                for piece in (0,1):
                    furnish(ud,1,first+step*piece,'bed',direction=2 if step*p.face>0 else 0,head_piece_bit=piece==0)
            furnish(center,1,last,'me3a:ottoman')
            furnish(outer,1,cv,'barrel')
            furnish(outer,2,cv,'me3a:herbs')
        elif role in 'LK':
            if role=='L':
                for dv in (-1,1):
                    box(outer,1,cv+dv,outer,3,cv+dv,'brick_block')
                furnish(outer,1,cv,'me3a:hearth')
                box(outer,2,cv,outer,ceiling,cv,'brick_block')
                if not hearth:
                    top=(ceiling+5 if hob else ceiling+min(cv+2,d+2-cv)+3)
                    box(outer,ceiling,cv,outer,top,cv,'brick_block')
                    put(outer,top+1,cv,'campfire')
                    hearth=True
                for v in (cv-1,cv+1):furnish(center,1,v,'me3a:ottoman')
                furnish(center,1,cv,'me3a:tea_table')
                for t in range(3):furnish(outer-side*(t+1),1,last,'bookshelf')
            else:
                furnish(outer,1,cv,'smoker')
                for v in (cv-1,cv+1):
                    furnish(outer,1,v,'barrel')
                    furnish(outer,2,v,'me3a:pottery' if v>cv else 'me3a:herbs')
                furnish(center,1,cv,'me3a:pie_table')
                furnish(center-side,1,cv+1,'me3a:ottoman')
                furnish(center,1,first,'crafting_table')
                furnish(center,2,first,'cake')
        elif role in 'DT':
            for v in range(lo+1,hi):
                furnish(center,1,v,'me3a:pie_table' if v%2 else 'me3a:tea_table')
                if v%2:
                    for side2 in (-1,1):furnish(center+side2,1,v,'me3a:ottoman')
                if role=='T':
                    furnish(outer,1,v,'barrel')
                    furnish(outer,2,v,'me3a:pottery' if v%2 else 'me3a:herbs')
            if role=='D':furnish(outer,1,cv,'me3a:hearth')
        else:
            furnish(outer,1,cv,WORK[role])
            if role=='F':furnish(outer,1,cv+1,'blast_furnace')
            if role in 'PHM':
                for v in range(lo+2,hi-1,3):
                    for t in (0,1):
                        furnish(center+t*side,1,v,'hay_block' if role!='P' else 'barrel')
                    furnish(center,2,v,'me3a:millstone' if role=='M' else 'hay_block')
                    if role=='H':
                        box(center+side*2,1,v,outer,1,v,'spruce_fence')
            else:
                furnish(center,1,cv,WORK[role])
                furnish(center,1,cv-1,'me3a:ottoman')
                furnish(center,1,first,'bookshelf')
                furnish(center,2,first,'me3a:herbs' if role=='G' else 'me3a:pottery')
                if role=='S':
                    box(outer,1,cv+1,outer,3,hi-1,'bookshelf')
    x,z,X,Z=p.limits
    w.buildings.append(dict(id=p.key,region=p.town,name=p.name,type=p.style,bounds=[x,64,z,X,64+ceiling+(5 if hob else d//2+6),Z],
       entrances=[pos(0,0)],rooms=rooms,status='built; see validation report',frame='checks/'+p.key+'.png'))
