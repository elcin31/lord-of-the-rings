"""North pass. The valley bends round the spur to enter the gate from the north."""
import math,random
import nbtlib as n
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from .bedrock import World,SEED,block,NAMES
from .south import curve,pave
from .chambers import Room
from .range import post,stop
from .towers import straight
from .riddermark import door

INK='blackstone';ASH='polished_deepslate';IRON='deepslate_bricks';RED='red_nether_brick'
LAMP='me3a:coal_cage';STAMP='me3a:tongs';JADE='dark_prismarine'
NORTH=[[2400,1392,2432,1536],[2288,1104,2448,1392],[2272,848,2608,1104]]
VALLEY=[(2330,884,70),(2330,936,70),(2320,985,70),(2320,1032,74),(2320,1060,74),
 (2344,1092,74),(2344,1132,68),(2310,1192,68),(2310,1255,68),(2366,1320,68),
 (2366,1330,68),(2408,1381,68),(2408,1420,66),(2408,1510,66)]

def expand(old,bands):
    w=World((old.x0,old.z0,max(old.x1,*[b[2] for b in bands]),max(old.z1,*[b[3] for b in bands])))
    for k in ('actors','people','buildings','paths','sites'):setattr(w,k,getattr(old,k))
    w.regions=old.regions+bands
    for a,b,c,d in old.regions:
        i=slice(a-w.x0,c-w.x0);j=slice(b-w.z0,d-w.z0)
        w.blocks[i,j]=old.blocks[i,j]
    w.biomes[:old.biomes.shape[0],:old.biomes.shape[1]]=old.biomes
    return w

def ramp(v):
    f=np.clip(v,0,1)
    return f*f*(3-2*f)

def ground(w,bands,shape,seed):
    """Populate only registered bands. A level apron tapers into the flat generator."""
    from .land import tree
    a,b=min(p[0] for p in bands),min(p[1] for p in bands)
    X,Z=max(p[2] for p in bands),max(p[3] for p in bands)
    x,z=np.mgrid[a:X,b:Z];rng=np.random.default_rng(seed)
    mask=np.zeros_like(x,bool)
    for u,v,U,V in bands:mask[u-a:U-a,v-b:V-b]=True
    dist=distance_transform_edt(np.pad(mask,1))[1:-1,1:-1]-1
    def noise(s):
        p=gaussian_filter(rng.normal(size=x.shape),s)
        return p/p.std()
    crag=noise(4);h,green=shape(x,z,crag,noise(14))
    h=np.rint(np.clip(64+(h-64)*ramp(dist/13),59,122)).astype(int)
    tile=np.select([green&(h<84),green,crag>1,crag<-.9,h>95],
        [block('grass_block'),block('stone'),block('basalt'),block('tuff'),block(INK)],default=block(ASH))
    for u,v,U,V in bands:
        m=np.s_[u-a:U-a,v-b:V-b];q=h[m]
        p=w.blocks[u-w.x0:U-w.x0,v-w.z0:V-w.z0]
        p[:,:,0]=block('bedrock');p[:,:,1:123]=block('stone')
        for y in range(59,123):
            p[:,:,y+64]=np.select([q==y,q>y+5,q>y],[tile[m],block('stone'),np.where(green[m],block('stone'),block(INK))],default=0)
        w.biomes[(u-w.x0)//16:(U-w.x0)//16,(v-w.z0)//16:(V-w.z0)//16]=np.where(green[m],4,3)[8::16,8::16]
    r=random.Random(seed);count=0
    for i,j in np.argwhere((dist>8)&(h<90)&(rng.random(h.shape)<.018)):
        u,v,Y=int(x[i,j]),int(z[i,j]),int(h[i,j])
        if green[i,j]:
            if r.random()<.54 and Y<82:tree(w,u,Y,v,r);count+=1
        else:
            d=r.choice([1,1,1,2,2,3,5])
            w.box(u,Y,v,u,Y+d,v,r.choice([INK,'basalt',IRON]))
            if d>2:w.box(u+1,Y-2,v,u+1,Y+d-2,v,'basalt')
    return count

def bank(x,z,n,q):
    # Vertical spur of Ephel Duath and transverse ash ridge, split at the portcullis.
    barrier=np.maximum(0,43-abs(x-2380-14*np.sin(z/32))*.84)*ramp((z-958)/83)*ramp((1380-z)/100)
    ridge=np.maximum(0,52-abs(z-940-6*np.cos(x/37))*1.28)*ramp((x-2334)/30)*ramp((abs(x-2400)-26)/35)
    forest=(x<2370)|(z>1104)
    h=68+q*4+n*2+np.maximum(barrier,ridge)*(1+n*.09)
    route=np.interp(z,[t[1] for t in VALLEY],[t[0] for t in VALLEY])
    deck=np.interp(z,[t[1] for t in VALLEY],[t[2] for t in VALLEY])
    h+=(deck-h)*ramp((22-abs(x-route))/16)
    return h,forest

def yard(w,x,y,z,X,Z,mat=IRON):
    w.box(x,57,z,X,y,Z,mat);w.box(x,y+1,z,X,126,Z,'air')

def road(w,key,line,axis=1,green=False):
    for x,z,h in curve(line):
        i,j=(3,0) if axis else (0,3)
        w.box(x-i,h+1,z-j,x+i,126,z+j,'air')
    pave(w,key,line,axis,3,lit=False)
    path=w.paths[key]
    for k,(x,y,z) in enumerate(path):
        for s in range(-3,4):
            u,v=(x+s,z) if axis else (x,z+s)
            if not green and not NAMES[w.get(u,y-1,v)].endswith('stairs'):
                w.put(u,y-1,v,IRON if abs(s)==3 else [ASH,IRON,ASH,INK][(u*7+v+u*v)%4])
        if 6<k<len(path)-7 and k%11==8:
            s=3 if k%2 else -3
            u,v=(x+s,z) if axis else (x,z+s)
            w.put(u,y-1,v,'stone_bricks' if green else IRON)
            w.put(u,y,v,'cobblestone' if green else INK)
            w.put(u,y+1,v,'me3a:bower_lamp' if green else LAMP)

def spill(w,x,z,y,length,radius,phase):
    # Cut a shallow sinuous trough in an unbroken basalt bed. No flowing edges.
    for j in range(-length,length+1):
        a=x+round(3*math.sin(phase+j/6)+1.5*math.sin(j/2.5))
        r=round(radius*(1-abs(j/length)**2)*(.89+.22*math.sin(phase+j)))
        w.box(a-r-2,56,z+j-1,a+r+2,y+2,z+j+1,INK)
        w.box(a-r-2,y+3,z+j-1,a+r+2,126,z+j+1,'air')
    for j in range(-length,length+1):
        a=x+round(3*math.sin(phase+j/6)+1.5*math.sin(j/2.5))
        r=round(radius*(1-abs(j/length)**2)*(.89+.22*math.sin(phase+j)))
        for u in range(a-r,a+r+1):
            w.box(u,y+1,z+j,u,y+2,z+j,'air')
            w.put(u,y,z+j,'magma' if abs(u-a)==r and j%2 else 'lava')

def room(w,key,title,x,y,z,style,face=-1,tint=RED,light=LAMP):
    """Chamber with a central aisle. Stair landings lie outside the room envelope."""
    B=w.box;Q=w.put
    B(x-6,y,z-8,x+6,y+10,z+8,IRON)
    B(x-5,y+1,z-7,x+5,y+9,z+7,'air')
    B(x-5,y,z-7,x+5,y,z+7,ASH)
    for d in (-1,1):
        for i in (-4,4):
            B(x+i,y+3,z+8*d,x+i,y+7,z+8*d,'lime_stained_glass' if tint==JADE else 'orange_stained_glass')
            Q(x+i,y+2,z+8*d,'sea_lantern' if tint==JADE else 'glowstone')
        for i in (-6,0,6):
            B(x-6,y+3,z+i,x-6,y+6,z+i,'glass')
        for i in (-5,0,5):
            B(x+d*5,y+1,z+i,x+d*5,y+7,z+i,'basalt')
            Q(x+d*5,y+7,z+i,'me3a:iron_crown')
            for j in range(3):Q(x+d*(5-j),y+7+j,z+i,tint)
        B(x+d*3,y,z-7,x+d*3,y,z+7,tint)
        B(x+d*2,y+1,z+8*face,x+d*2,y+5,z+8*face,INK)
    B(x-1,y+1,z+8*face,x+1,y+4,z+8*face,'air')
    B(x-1,y+5,z+8*face,x+1,y+5,z+8*face,tint)
    r=Room(w,key,title,'Mordor',x-6,y,z-8,x+6,y+10,z+8,(x,y+1,z+8*face),(x,y+1,z))
    w.buildings[-1]['type']='vault'
    for i in (-4,4):
        for j in (-5,0,5):
            Q(x+i,y+2,z+j,ASH);Q(x+i,y+1,z+j,INK)
            r.light(x+i,y+3,z+j,light)
    def f(i,j,b,h=1):r.place(x+i,y+h,z-face*j,b)
    if style=='bunks':
        for s in (-1,1):
            for j in (-4,-1,2):r.bed(x+s*3,y+1,z+j)
            for j in (-3,2):f(s*5,j,'me3a:tool_rack')
            f(s*3,6,'barrel');f(s*2,6,'me3a:larder')
        f(0,7,'me3a:hearth');f(0,7,'me3a:hearth',2)
    elif style=='foundry':
        for i in range(-3,4):
            f(i,7,'blast_furnace' if i%2 else 'me3a:hearth')
            f(i,7,'me3a:hearth',2)
            for j in range(3,10):Q(x+i,y+j,z-face*7,INK if j!=4 else STAMP)
        for i in (-3,3):
            for j in (-4,-1,2):f(i,j,'anvil');f(i+(-2 if i<0 else 2),j,'me3a:tool_rack')
            f(i,5,'me3a:gem_crate')
        f(1,5,'barrel')
        item=n.Compound(Name=n.String('me3a:slag_mask'),Count=n.Byte(1),Damage=n.Short(0),Slot=n.Byte(0),WasPickedUp=n.Byte(0))
        w.entity(x+1,y+1,z-face*5,'Barrel',Items=n.List[n.Compound]([item]),Findable=n.Byte(0))
    elif style=='stores':
        for i in (-3,3):
            for j in range(-5,7,2):
                f(i,j,'barrel');f(i,j,'me3a:gem_crate' if j%4==1 else 'me3a:larder',2)
        f(0,6,'me3a:reading_desk');f(-1,6,'me3a:ledger')
    elif style=='watch':
        for i in (-3,3):
            for j in (-3,0,3):f(i,j,'me3a:tool_rack' if j else 'anvil')
            f(i,6,'barrel')
        for i in range(-2,3):
            f(i,4,'cartography_table' if not i else 'dark_oak_planks')
            f(i,5,'me3a:bench')
        for i in (-2,1):f(i,4,'me3a:ledger',2)
    else:style(w,r,x,y,z)
    return r

def turret(w,key,x,y,z,floors,tint=RED,light=LAMP):
    B=w.box;Q=w.put;cap=y+10*len(floors)
    B(x-7,57,z-9,x+15,y,z+9,INK)
    B(x+6,y,z-8,x+15,cap,z+8,INK)
    B(x+7,y+1,z-7,x+14,cap+1,z+7,'air')
    for s in (-1,1):
        for dx in (-6,6,11,15):
            h=min(126,cap+5+(dx+6)%7)
            B(x+dx,y,z+s*9,x+dx,h-4,z+s*9,INK)
            B(x+dx,y+1,z+s*10,x+dx,h-6,z+s*10,'basalt')
            B(x+dx,h-4,z+s*9,x+dx,h,z+s*9,tint)
        for dx in (-3,3):
            B(x+dx,y+1,z+s*9,x+dx,cap+2,z+s*9,ASH)
            for i in range(len(floors)):
                Q(x+dx,y+6+i*10,z+s*9,STAMP if tint!=JADE else 'me3a:star_gate')
    for i,(title,style) in enumerate(floors):
        h=y+10*i;s=1 if i%2 else -1
        room(w,key+str(i),title,x,h,z,style,s,tint,light)
        # Upper portals overlook the entrance. Leave a stone balcony outside each.
        if i:
            B(x-4,h,z+s*9,x+4,h,z+s*11,ASH)
            B(x-4,h+1,z+s*11,x+4,h+1,z+s*11,tint)
            for dx in (-4,4):B(x+dx,h+1,z+s*9,x+dx,h+1,z+s*11,tint)
        else:
            B(x-2,h,z-10,x+2,h,z-9,IRON)
        straight(w,x+(12 if i%2 else 9),h,z+(4 if i%2 else -5),10,-s)
        for j in (-4,0,4):
            Q(x+15,h+5,z+j,light)
            Q(x+6,h+5,z+j,light)
        for j in (-7,6):
            B(x+6,h+1,z+j,x+6,h+4,z+j+1,'air')
            Q(x+11,h+3,z+(8 if j>0 else -8),light)
        for xx in (x-6,x+15):
            for dz in (-7,-3,3,7):
                B(xx+(-1 if xx<x else 1),h+1,z+dz,xx+(-1 if xx<x else 1),h+10,z+dz,'basalt')
        for side in (-1,1):
            for dx in range(-5,16):
                if i==0 and abs(dx)<3:continue
                Q(x+dx,h+9,z+side*9,tint)
            for dx in (-1,0,1):Q(x+dx,h+7,z+side*8,STAMP if tint!=JADE else 'sea_lantern')
    for i in range(len(floors)+1):
        h=y+i*10
        for a,b in [(-7,-6),(5,7)]:B(x+7,h,z+a,x+14,h,z+b,ASH)
    for dx in range(-6,16):
        for s in (-1,1):
            B(x+dx,cap+1,z+s*8,x+dx,cap+1+(dx%3==0),z+s*8,INK)
    for dx in (-6,15):
        for j in range(-7,8):B(x+dx,cap+1,z+j,x+dx,cap+1+(j%3==0),z+j,INK)
    for j in range(-5,5):Q(x+6,cap+1,z+j,IRON);Q(x+14,cap+1,z+j,IRON)
    if key not in ('fang','claw'):
        # Guard the unused end of each switchback and close the blind top shaft.
        for dx in (7,11,14):B(x+dx,y+1,z-5,x+dx,cap+1,z+4,ASH)
        for i in range(len(floors)+1):
            v=z+(-6 if i%2 else 5)
            B(x+7,y+i*10+1,v,x+14,y+i*10+1,v,IRON)
        a=(11 if len(floors)%2 else 8)
        B(x+a,cap,z-5,x+a+2,cap,z+4,ASH)
    for dx in (-5,5,14):
        for j in (-7,7):Q(x+dx,cap+1,z+j,light)

def morannon(w):
    B=w.box;Q=w.put
    # A traversable pair of bastions, the portcullis is suspended above the road.
    for i in range(-55,81):
        if abs(i)<6 or -30<=i<=-7 or 8<=i<=31:continue
        u=2400+i
        h=87+(i%4==0)*2
        B(u,61,936,u,h,944,INK)
        B(u,77,935,u,78,945,IRON);B(u,85,935,u,85,945,ASH)
        if i%5==0:
            B(u,67,934,u,h+3,935,'basalt');Q(u,80,934,LAMP)
            B(u,67,945,u,h+3,946,'basalt');Q(u,80,946,STAMP)
    for x,k,style,name in [(2377,'claw','stores','Склад цепей'),(2415,'fang','bunks','Караул Мораннона')]:
        turret(w,k,x,70,940,[(name,style),('Сигнальная палата' if k=='claw' else 'Штаб дозора','watch')])
    for s in (-1,1):
        for i in range(7):
            x=2400+s*i
            B(x,85-i,935,x,88,945,INK)
            Q(x,87,935,STAMP)
            if not i%2:B(x,80+int(i/2),938,x,85,938,'basalt')
        for i in (4,6):
            x=2400+s*i
            B(x,70,934,x,91,946,INK)
            B(x,75,933,x,92+i,934,ASH)
            for y in (73,79,85,90):Q(x,y,933,LAMP)
        for i in range(6):
            x=2400+s*i
            B(x,89,934,x,96-i,935,RED)
            Q(x,94-i,933,STAMP)
    # Roads to the side towers, outside the grating.
    B(2374,70,924,2418,70,931,IRON)
    for x in range(2377,2416,6):Q(x,71,924,LAMP)
    stop(w,2400,71,914,'Мораннон','Black Gate')
    stop(w,2377,91,940,'Западный дозор','Western watch')
    w.people.append(dict(kind='me3a:orc',name='Смотритель · Rasp',pos=[2377,81,940]))

def udun(w):
    Q=w.put;B=w.box
    for x,z,face,name,title,style in [(2492,1012,1,'ashbeds','Казармы пепельного полка','bunks'),
        (2530,1012,1,'casting','Медеплавильня','foundry'),(2510,1048,-1,'coffers','Склад руды','stores')]:
        room(w,name,title,x,66,z,style,face)
        door(w,x,67,z+face*8,'dark_oak_door','south' if face>0 else 'north')
        for s in (-1,1):
            B(x+6*s,66,z-8,x+6*s,78,z+8,INK)
            # Window slits in the black flank.
            for j in (-5,0,5):
                B(x+6*s,69,z+j,x+6*s,72,z+j,'orange_stained_glass')
                B(x+7*s,66,z+j-1,x+7*s,76,z+j-1,'basalt')
                Q(x+7*s,71,z+j-1,STAMP)
            for i in range(7):
                B(x+s*(6-i),76,z-9,x+s*(6-i),77+i//2,z+9,RED if i%2 else INK)
            B(x+2*s,67,z+face*9,x+2*s,75,z+face*9,ASH);Q(x+2*s,72,z+face*10,LAMP)
        Q(x,73,z+face*9,STAMP)
        if style=='foundry':
            for dx in (-4,3):
                B(x+dx,76,z-5,x+dx+2,91+dx,z-3,INK)
                B(x+dx,88+dx,z-5,x+dx+2,89+dx,z-3,RED)
                Q(x+dx+1,92+dx,z-4,'campfire');w.entity(x+dx+1,92+dx,z-4,'Campfire')
    for u in (2476,2509,2546):
        for v in (1024,1036):
            B(u,67,v,u,72,v,'basalt');Q(u,73,v,LAMP);Q(u,71,v-1,STAMP)
    for u in (2472,2529,2544):
        for dz in range(-5,6):
            h=68+int(2*math.cos(dz*.3)**2)
            B(u-2,66,1049+dz,u+2,h,1049+dz,INK)
            Q(u+1,h+1,1049+dz,'me3a:gem_crate')
    for u,v in [(2455,1000),(2485,1063),(2559,988),(2570,1045)]:
        spill(w,u,v,65,21,5,u)
    stop(w,2530,67,1030,'Удун · литейная','Udun foundry')
    w.people.extend([dict(kind='me3a:smelter',name='Литейщик · Dross',pos=[2530,67,1012]),
        dict(kind='me3a:orc',name='Смена · Soot',pos=[2492,67,1013]),
        dict(kind='me3a:smelter',name='Весовщик · Scale',pos=[2510,67,1048])])

def extend(old):
    w=expand(old,NORTH)
    count=ground(w,NORTH,bank,SEED+602)
    yard(w,2355,70,911,2435,968)
    yard(w,2466,66,998,2550,1062)
    road(w,'rangers',[(2362,1510,66),(2408,1510,66)],0,True)
    road(w,'ithilien',VALLEY,green=True)
    road(w,'north spur',[(2330,884,70),(2400,884,70)],0)
    road(w,'portcullis',[(2400,884,70),(2400,971,70),(2400,1010,66),(2400,1030,66)])
    road(w,'udun',[(2400,1030,66),(2530,1030,66)],0)
    morannon(w);udun(w)
    for x,y,z,t in [(2384,67,1508,'Мораннон +X\nGate +X\nИтилиэн −X\nIthilien −X'),
        (2406,67,1508,'Север −Z\nGate −Z\nЗапад −X\nWest −X'),(2332,71,886,'Врата +X\nGate +X\nЮг +Z\nSouth +Z'),
        (2398,71,886,'Удун +Z\nUdun +Z\nЛес −X\nForest −X'),(2398,71,926,'Дозор ±X\nWatch ±X\nУдун +Z\nUdun +Z'),
        (2402,67,1028,'Кузня +X\nForge +X\nВрата −Z\nGate −Z'),(2528,67,1028,'Забрало −Z\nVisor −Z\nВрата −X\nGate −X')]:
        post(w,x,y,z,t)
    return w,count
