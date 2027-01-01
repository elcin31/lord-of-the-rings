"""The broken watch on the eastern spur. Appended without resampling western plots."""
import math,random
import numpy as np
from scipy.ndimage import gaussian_filter
from .bedrock import block,World,AIR,LO,SEED,sign

EAST=[(592,-14),(613,-8),(632,-9),(655,-26),(679,-32),(702,-32)]
def extend(base):
    from .land import tree
    w=World((base.x0,base.z0,816,base.z1))
    start=base.x1
    w.blocks[:start-w.x0]=base.blocks
    w.biomes[:(start-w.x0)//16]=base.biomes
    w.actors,w.sites,w.buildings,w.people=base.actors,base.sites,base.buildings,base.people
    rng=np.random.default_rng(SEED+75);r=random.Random(SEED-7)
    x,z=np.mgrid[start:816,w.z0:w.z1]
    radius=np.hypot(x-702,z+32)
    rim=np.clip(np.minimum.reduce([x-start,815-x,z-w.z0,w.z1-1-z])/32,0,1)
    raw=gaussian_filter(rng.normal(size=x.shape),6)
    raw/=raw.std()
    rings=3+raw*1.6+np.sin(.08*z)*2+np.cos(.045*x)*2
    ridge=31*np.clip(1-(radius-25)/57,0,1)
    step=np.round(64+np.clip((x-609)*.4,0,28))
    road_z=np.rint(np.interp(x,*zip(*EAST)))
    distance=abs(z-road_z)
    ramp=np.clip((distance-3)/10,0,1)
    h=np.minimum(92-np.clip((radius-23)*.38,0,24),64+np.maximum(0,(rings+ridge)*rim))
    h=np.where(x<684,h*ramp+step*(1-ramp),h)
    h=np.rint(np.where(radius<23,92,h)).astype(int)
    local=w.blocks[start-w.x0:]
    w.biomes[(start-w.x0)//16:]=np.where(h[8::16,8::16]>75,3,1)
    for y in range(-64,102):
        if y==-64:local[:,:,0]=block('bedrock')
        elif y<61:local[:,:,y-LO]=block('stone')
        else:local[:,:,y-LO]=np.select([h>y+3,h>y,h==y],[block('stone'),block('dirt'),block('grass_block')],0)
    track=(x<=702)&(distance<=2)
    bare=~track&(radius<70)&(raw>.2)
    for where,kinds in [(track,['andesite','coarse_dirt','gravel','grass_path']),
                        (bare,['stone','andesite','tuff','cobblestone'])]:
        u,v=np.where(where)
        local[u,v,h[u,v]-LO]=rng.choice([block(k) for k in kinds],size=len(u))
    wild=(~track)&(radius>24)&(distance>3)&(rng.random(x.shape)<.16)
    u,v=np.where(wild)
    local[u,v,h[u,v]-LO+1]=rng.choice([block('short_grass')]*12+[block('allium'),block('oxeye_daisy')],size=len(u))
    count=0
    for i,j in np.argwhere((radius>61)&(rim>.3)&(distance>9)&(rng.random(x.shape)<.004)):
        tree(w,start+int(i),int(h[i,j]),w.z0+int(j),r)
        count+=1
    # Rubble ring, four radial paths, worn central pavement and a fragmented western arch.
    for dx in range(-21,22):
        for dz in range(-21,22):
            a,c=702+dx,-32+dz
            dist=math.hypot(dx,dz)
            axis=min(abs(dx),abs(dz))
            if dist<9 or (axis<=2 and dist<=19):
                w.put(a,92,c,r.choice(['stone_bricks','cracked_stone_bricks','mossy_stone_bricks','andesite']))
            if 16<dist<19 and axis>2:
                for t in range(r.randint(1,4)):
                    w.put(a,93+t,c,r.choice(['mossy_stone_bricks','cracked_stone_bricks','stone_bricks']))
            if 9<dist<15 and axis>4 and r.random()<.14:w.put(a,93,c,'cobblestone_slab')
    for n in range(12):
        angle=math.radians(15+30*n)
        a,c=702+round(17*math.cos(angle)),-32+round(17*math.sin(angle))
        tall=[8,13,9,6,9,7,9,5,4,8,7,5][n]
        w.box(a-1,93,c-1,a+1,95,c+1,'mossy_stone_bricks')
        w.box(a,96,c,a,92+tall,c,'stone_bricks')
        w.put(a,93+tall,c,'cracked_stone_bricks')
        if n%3==1:
            w.box(a-1,93+tall,c-1,a+1,93+tall,c+1,'stone_bricks')
            w.put(a,94+tall,c,'me3a:star_tile')
    for s in (-1,1):
        w.box(683,93,-32+s*4,686,99,-32+s*3,'stone_bricks')
        w.box(684,98,-32+s*2,685,100,-32+s*3,'cracked_stone_bricks')
        w.put(682,96,-32+s*3,'me3a:star_tile')
        for u in range(618,681,12):
            i=u-start
            zc=int(road_z[i,0]+s*3)
            y=int(h[i,zc-w.z0])
            w.put(u,y+1,zc,'mossy_stone_bricks')
            w.put(u,y+2,zc,'lantern')
    w.box(684,100,-34,685,101,-30,'stone_bricks')
    w.put(702,92,-32,'me3a:star_tile')
    for a,c in [(698,-36),(706,-28)]:
        w.put(a,93,c,'campfire');w.entity(a,93,c,'Campfire')
        w.put(a+2,93,c,'me3a:bench')
        w.put(a+1,93,c+1,'me3a:tea_table')
    w.put(594,65,-11,'standing_sign')
    w.entity(594,65,-11,'Sign',**sign('Заверть +X\nWeathertop\n702 93 −32'))
    w.sites.append(dict(ru='Заверть',en='Weathertop',pos=[702,93,-32]))
    w.people.append(dict(kind='me3a:mage',pos=[705,93,-32],name='Рун · Rune'))
    return w,count
