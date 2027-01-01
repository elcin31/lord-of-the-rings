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
        if b=='barrel':
            stock=n.List[n.Compound]([])
            if (x,y,z)==(13,65,18):
                for slot,key in enumerate(('citadel_helm','citadel_mail','citadel_tassets','citadel_boots',
                                           'hill_mantle','forge_braids','vale_circlet'),9):
                    stock.append(n.Compound(Name=n.String('me3a:'+key),Count=n.Byte(1),
                                Damage=n.Short(0),Slot=n.Byte(slot),WasPickedUp=n.Byte(0)))
            w.entity(x,y,z,'Barrel',Items=stock,Findable=n.Byte(0))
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
            for h,prefix in enumerate(['s','','n'],1):
                put(u,h,0,'me3a:arch_'+prefix+('w' if u<0 else 'e'))


        put(0,3,0,'me3a:arch_n')
        # Gardens, stepped eaves and earthen wings.
        for side in (-1,1):
            for k in range(4,a+1):
                u=k*side
                if (k+i)%5<3:put(u,6,-1,'azalea_leaves_flowered' if (k+i)%2 else 'oak_leaves')
                if (k+i)%6==0:
                    put(u,5,-2,'azalea_leaves')
                    put(u,4,-2,'azalea_leaves_flowered')
                if k>=a-1:
                    for v in range(-4,0):
                        top=max(1,5+v-(k-a+1))
                        box(u,1,v,u,top,v,'dirt')
                        put(u,top,v,'grass_block')
                        if v%2:put(u,top+1,v,'azalea_leaves_flowered')
                elif k<a-2:
                    put(u,1,-5,'mossy_cobblestone' if k%4==0 else 'cobblestone_slab')
                    if k%4==0:put(u,2,-5,'lantern')
                    if k%3==0:put(u,1,-3,'me3a:herbs')
            if i%3==0:
                box(side*3,1,-3,side*3,4,-3,beam)
                box(side*3,4,-3,side*3,4,-1,'dark_oak_planks')
                put(side*3,1,-4,'me3a:planter')
            elif i%3==1:
                put(side*4,2,-1,'me3a:greenwood')
                put(side*4,3,-1,'me3a:greenwood')
            else:
                put(side*3,3,-1,'me3a:star_tile')
        if i%3==0:
            box(-3,4,-3,3,4,-3,'spruce_planks')
            box(-2,5,-3,2,5,-1,'moss_block')
            for u in (-2,2):put(u,3,-3,'lantern',hanging=True)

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
        # Carved gables and lit dormers. These are roof ornaments over closed rafters.
        for side in (-1,1):
            for t in range(1,d,3):
                put(side*(a+1),ceiling-1,t,'stripped_spruce_log')
                if t+2<d:
                    for m in range(3):put(side*(a+1),ceiling-2-m,t+m,beam)
            for t in range(1,d):
                put(side*(a+1),ceiling,t,beam)
            for t in range(-2,3):
                put(side*(a+1),ceiling+3-abs(t),d//2+t,'me3a:star_tile' if not t else 'stripped_oak_log')
            # Projecting mullions and solid shutters.
            center=side*((a+1)//2+1)
            for t in (-2,2):
                box(center+t,2,-1,center+t,4,-1,'me3a:greenwood' if inn else 'stripped_spruce_log')
            if p.style in ('house','post','inn','watch'):
                u=(a-5)*side
                if inn or i%2==0 or side<0:
                    for t in range(-2,3):
                        box(u+t,ceiling+2,0,u+t,ceiling+5-abs(t),2,wall)
                        put(u+t,ceiling+3,0,'yellow_stained_glass' if abs(t)<2 else beam)
                        box(u+t,ceiling+6-abs(t),-1,u+t,ceiling+6-abs(t),3,'dark_oak_planks')
                    put(u,ceiling+4,0,'me3a:star_tile')
        if inn:
            for t in range(-6,7):
                box(t,ceiling-2,-4,t,ceiling-2,-2,'dark_oak_planks')
                put(t,ceiling-3,-4,'green_wool' if p.key=='dragon' else 'red_wool')
                if t%3==0:put(t,ceiling-3,-4,'me3a:star_tile')
            for t in (-6,6):
                box(t,1,-4,t,ceiling-2,-4,'stripped_oak_log')
                put(t,1,-4,'stone_bricks')
                put(t,2,-5,'lantern')
                box(t,1,-5,t,1,-5,'stone_bricks')
            for t in (-5,-4,4,5):put(t,1,-3,'me3a:bench')
        if p.style in ('forge','mill','barn','stable'):
            for t in (-6,6):
                put(t,1,-3,'hay_block' if p.style!='forge' else 'anvil')
                put(t+1,1,-3,'me3a:millstone' if p.style=='mill' else 'crafting_table')
        if p.style=='forge' or inn:
            u=a-3
            box(u,ceiling,4,u+1,ceiling+9,5,'brick_block')
            box(u,ceiling+10,4,u+1,ceiling+10,5,'stone_bricks')
            put(u,ceiling+11,4,'campfire')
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
    split={s:(mid if not partition else max(7,min(d-7,mid+(s if i%3==1 else 0)))) for s in (-1,1)}
    for side in (-1,1):
        mid=split[side]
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
        mid=split[side]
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
                if abs(v-cv)<=2:
                    border=u in (hall+1,a-2) or v in (lo+1,hi-1)
                    put(u*side,1,v,'me3a:runner' if border else accent)
        if i%3==2 and role in 'LKDT':
            for t in (-2,2):box(hall*side,1,cv+t,hall*side,3,cv+t,AIR)
        if role in 'LBKDS':
            for t in (lo,hi):box(inner,ceiling-1,t,outer,ceiling-1,t,beam)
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
        # Supplemental built-ins keep a two-block line of sight from the passage.
        def free(uu,vv):
            val=NAMES[w.get(*xyz(uu,1,vv))]
            return val.endswith((':air','_carpet',':runner'))
        for k in range(hall+2,a-1):
            u=k*side
            if role in 'BSLW' and free(u,last):
                furnish(u,1,last,'bookshelf')
                for t in range(2,4 if role in 'SL' else 3):
                    furnish(u,t,last,'bookshelf' if k%3 or t==2 else 'me3a:folio')
            if role in 'KGA' and free(u,last):
                furnish(u,1,last,'barrel')
                furnish(u,2,last,['me3a:herbs','me3a:pottery','me3a:folio'][(k+i)%3])
            if role in 'LDT' and free(u,first):
                furnish(u,1,first,'me3a:bench' if k%4 else 'me3a:herbs')
        if role in 'LBS' and a>=11:
            for t in (-1,1):
                if free(center+side,cv+t):furnish(center+side,1,cv+t,'me3a:ottoman')
            if role=='B' and free(center,cv):
                furnish(center,1,cv,'me3a:tea_table')
        if role in 'FSWCA' and free(outer,cv-1):
            furnish(outer,1,cv-1,'crafting_table')
            furnish(outer,2,cv-1,'me3a:folio')
    # Hanging bouquets, timber corbels, books on reading stands and stocked
    # larders. Attach everything to a real beam or counter, leaving doors clear.
    for side in (-1,1):
        for k in (4,a-2):
            u=side*k
            if w.get(*xyz(u,ceiling-1,-1))==AIR and w.get(*xyz(u,ceiling,-1))!=AIR:
                put(u,ceiling-1,-1,'me3a:wisteria')
        for v in range(2,d-1,4):
            u=side*(hall-1)
            if w.get(*xyz(u,ceiling-1,v))==AIR:
                put(u,ceiling-1,v,'me3a:wisteria' if (v//4+i)%2 else 'me3a:pendant')
        for v in range(2,d-1):
            u=side*(a-1)
            if w.get(*xyz(u,1,v))==block('barrel') and w.get(*xyz(u,3,v))==AIR:
                put(u,3,v,'me3a:larder')
            if w.get(*xyz(u,1,v))==block('bookshelf') and w.get(*xyz(u,2,v))==AIR:
                put(u,2,v,'me3a:starwheel' if (i+v)%2 else 'me3a:folio')
        u=side*((a+1)//2+1)
        if hob:
            for t in (-2,2):
                if abs(u+t)<=3:continue
                put(u+t,2,-1,'me3a:greenwood')
                put(u+t,3,-1,'me3a:rosette')
            put(u,4,-1,'me3a:wisteria')
        elif inn:
            for t in (-2,2):put(u+t,5,-1,'me3a:pendant')
    x,z,X,Z=p.limits
    w.buildings.append(dict(id=p.key,region=p.town,name=p.name,type=p.style,bounds=[x,64,z,X,64+ceiling+(5 if hob else max(d//2+6,11)),Z],
       entrances=[pos(0,0)],rooms=rooms,status='built; see validation report',frame='checks/'+p.key+'.png'))
