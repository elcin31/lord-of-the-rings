"""Survey, landforms, watercourses, roads and planted areas."""
import math,random
import numpy as np
from scipy.ndimage import gaussian_filter,distance_transform_edt
from .bedrock import World,SEED,block,NAMES,SPAWN,LO,AIR
from .layout import PLOTS
from .houses import house
from .outdoors import landmarks
from content import dump
from pathlib import Path

FLOWERS='dandelion dandelion pink_tulip red_tulip oxeye_daisy cornflower allium poppy azure_bluet'.split()
BOUNDS=(-176,-208,592,240)
ROAD=[(-152,-12),(-118,-5),(-94,0),(110,0),(132,6),(153,19),(173,21),(198,8),(225,0),(256,0),(281,-11),(303,-13),(325,-9),(354,0),(494,0),(520,-3),(559,-14),(591,-14)]
RIVERS=[[(119,-210),(114,-128),(98,-90),(97,-65),(106,-27),(104,0),(100,33),(104,58),(122,120),(137,180),(145,240)],
        [(238,-210),(252,-143),(228,-78),(239,-21),(239,22),(219,87),(231,131),(203,240)]]

def taper(v):
    t=np.clip(v,0,1)
    return t*t*(3-2*t)

def survey(w,rng):
    X,Z=np.mgrid[w.x0:w.x1,w.z0:w.z1]
    shape=X.shape
    border=np.minimum.reduce([X-w.x0,w.x1-1-X,Z-w.z0,w.z1-1-Z])
    nw=np.maximum(np.maximum(abs(X)-86,abs(Z)-93),0)
    east=np.maximum(np.maximum(abs(X-432)-65,abs(Z)-95),0)
    # Road raster, each pixel stores distance to the nearest centreline.
    roads=np.zeros(shape,bool)
    def line(x,z,x1,z1):
        m=max(abs(x1-x),abs(z1-z))+1
        roads[np.rint(np.linspace(x,x1,m)).astype(int)-w.x0,np.rint(np.linspace(z,z1,m)).astype(int)-w.z0]=True
    for (x,z),(u,v) in zip(ROAD,ROAD[1:]):line(x,z,u,v)
    for x in (-91,-20,20,87,374,410,447,483):line(x,-57,x,56)
    for z in (-57,56):
        line(-91,z,87,z)
        line(374,z,483,z)
    for p in PLOTS:line(p.x,p.z,p.x,p.road)
    line(299,-13,299,58); line(299,58,324,78); line(324,78,355,79)
    road_dist=distance_transform_edt(~roads)
    def noise(s):
        a=gaussian_filter(rng.normal(size=shape),s)
        return a/a.std()
    smooth=noise(12); fine=noise(3)
    h=(7+smooth*4+fine*0.9+noise(24)*5+23*taper((np.abs(Z)-96)/70))*taper(np.minimum(nw,east)/29)
    h=np.maximum(h,-1)*taper((road_dist-3)/19)
    for x,z,a,r in [(166,15,6,40),(297,-14,4,36),(-128,-5,4,23),(536,-6,4,21)]:
        h+=a*np.exp(-((X-x)**2+(Z-z)**2)/r**2)
    for x,z in [(342,101),(373,119),(361,92)]:
        h+=9*np.maximum(0,1-((X-x)**2+(Z-z)**2)/210)**1.4
    h*=taper(border/32)
    h=np.rint(np.clip(h,-2,40)).astype(int)+64
    river=np.full(shape,999.)
    for route,width in zip(RIVERS,(6,11)):
        rx=np.interp(Z,[z for x,z in route],[x for x,z in route])
        river=np.minimum(river,np.abs(X-rx)-width-np.clip(fine*.8,-1.2,1.2))
    h=np.where(river<0,60+np.maximum(0,(river+2).astype(int)),np.rint(63+(h-63)*taper(river/10)).astype(int))
    h=np.rint(64+(h-64)*taper(border/14)).astype(int)
    # Flat pads extend only under the streets and buildings.
    plaza=((abs(X)<14)&(abs(Z)<10))|((abs(X-430)<14)&(abs(Z)<11))
    path=(road_dist<=(1.68+0.5*rng.random(shape)+0.68*(np.abs(Z-np.interp(X,*zip(*ROAD)))<4)))|plaza
    bridge=path & (((abs(X-104)<=11)&(abs(Z)<=4))|((abs(X-239)<=17)&(abs(Z)<=4)))
    h=np.where(path&~bridge,np.maximum(64,h),h)
    for y in range(-64,h.max()+1):
        layer=w.blocks[:,:,y-LO]
        if y==-64:layer[:]=block('bedrock')
        elif y<56:layer[:]=block('stone')
        else:
            layer[:]=np.select([h>y+3,h>y,h==y,y<=62],[block('stone'),block('dirt'),block('grass_block'),block('water')],AIR)
    def surface(mask,materials):
        x,z=np.where(mask)
        w.blocks[x,z,h[x,z]-LO]=rng.choice([block(k) for k in materials.split()],len(x))
    surface((river<1)&~path,'sand gravel sand dirt')
    surface(path&~bridge,'coarse_dirt coarse_dirt grass_path gravel gravel andesite')
    surface(plaza,'cobblestone stone_bricks andesite cobblestone mossy_cobblestone')
    surface((h>85)&(fine>1),'stone andesite tuff mossy_cobblestone')
    forest=((X-294)/55)**2+((Z-97)/57)**2<1
    w.biomes[:]=np.select([river[8::16,8::16]<1,forest[8::16,8::16],h[8::16,8::16]>80,smooth[8::16,8::16]>.9],
                          [7,29,3,4],1)
    # Keep crowns out of houses, wheat, streets, mill sails and gates.
    reserved=((nw<=3)&(abs(Z)>44)) | (east<=5) | ((abs(X)<24)&(abs(Z)<23))
    for p in PLOTS:
        a,b,c,d=p.limits
        reserved|=(X>=a-6)&(X<=c+6)&(Z>=b-5)&(Z<=d+5)
    free=(river>2)&~path&(border>6)&(h<95)
    meadow=free&(rng.random(shape)<(0.10+0.24*(fine>.45)))
    x,z=np.where(meadow)
    w.blocks[x,z,h[x,z]+1-LO]=rng.choice([block(i) for i in FLOWERS+['short_grass']*29],size=len(x))
    grove=free&~reserved&(road_dist>5)&(rng.random(shape)<np.where(forest,.065,.005+.011*(smooth>.3)))
    randomizer=random.Random(SEED+1)
    trunks=np.zeros(shape,bool)
    for i,j in rng.permutation(np.argwhere(grove)):
        if trunks[i-4:i+5,j-4:j+5].any():continue
        trunks[i,j]=True
        tree(w,int(i+w.x0),int(h[i,j]),int(j+w.z0),randomizer,forest[i,j])
    return int(trunks.sum()),h

def tree(w,x,y,z,r,old=False):
    height=r.randint(7,11) if old else r.randint(4,8)
    kind=r.choice(['dark_oak','oak']) if old else r.choice(['oak','oak','oak','birch','cherry'])
    log=block(kind+'_log'); leaf=block(kind+'_leaves')
    w.box(x,y+1,z,x,y+height,z,log)
    for u,v in [(0,0),(2,0),(-2,1),(0,-2)]:
        crown=height+(1 if u==v==0 else r.randint(-2,0))
        w.box(x,y+crown-1,z,x+u,y+crown-1,z+v,log)
        radius=r.choice([2,2.4,2.8])+.45*old
        for a,b,c in CLOUD:
            if a*a+c*c+1.6*b*b>radius**2+r.random():continue
            X,Y,Z=x+u+a,y+crown+b,z+v+c
            if w.get(X,Y,Z)==0:w.put(X,Y,Z,leaf)
CLOUD=[(a,b,c) for a in range(-3,4) for b in range(-2,3) for c in range(-3,4) if a*a+b*b+c*c<13]

def build():
    w=World(BOUNDS)
    trees,h=survey(w,np.random.default_rng(SEED))
    for i,p in enumerate(PLOTS):house(w,p,i)
    landmarks(w,h)
    w.put(0,62,6,'gold_block')
    w.put(0,61,6,'lapis_block')
    w.box(-1,65,5,1,67,7,'air')
    # Bedrock serializes horizontal connections even when the neighbour is a full block.
    for idx,name in list(enumerate(NAMES)):
        if not name.endswith('_fence'):continue
        for i,j,k in np.argwhere(w.blocks==idx):
            links={'minecraft:connection_'+side:bool(w.blocks[i+dx,j+dz,k]) for side,dx,dz in
                   [('north',0,-1),('south',0,1),('west',-1,0),('east',1,0)]}
            w.blocks[i,j,k]=block(name[10:],**links)
    from .weather import extend,EAST
    w,new_trees=extend(w)
    trees+=new_trees
    from .valley import extend as valley,ROAD as PASS,RIVER
    w,wood=valley(w)
    trees+=wood
    from .range import extend as mountains,ROAD as HIGH
    from .chambers import moria
    w,wood=mountains(w)
    trees+=wood
    moria(w)
    from .lorien import lorien
    trees+=lorien(w)
    from .south import extend as south
    w,wood=south(w);trees+=wood
    from .gondor import extend as gondor
    w,wood=gondor(w);trees+=wood
    from .mordor import extend as shadow
    w,wood=shadow(w);trees+=wood
    from .gorgoroth import extend as basin
    w,wood=basin(w);trees+=wood
    from .backwater import extend as quays
    w,wood=quays(w);trees+=wood
    dump(Path('docs/BUILDING_REGISTER.json'),w.buildings)
    dump(Path('docs/WORLD_ATLAS.json'),dict(bounds=[w.x0,w.z0,w.x1,w.z1],seed=SEED,spawn=SPAWN,road=ROAD+EAST+PASS+HIGH,rivers=RIVERS+[RIVER],
        regions=w.regions,paths=w.paths,trees=trees,waypoints=w.sites,residents=w.people,biomes=[1,3,4,7,29]))
    import json
    Path('packs/behavior_pack/scripts/route.js').write_text(
        'export const stops = '+json.dumps([s['pos'] for s in w.sites])+';\n'+
        'export const residents = '+json.dumps(w.people,ensure_ascii=False,indent=2)+';\n')
    print('trees' ,trees,'buildings',len(w.buildings),'rooms',sum(len(b['rooms']) for b in w.buildings))
    return w
