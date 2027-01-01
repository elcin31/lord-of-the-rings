"""Misty Mountains. The old valley survives except for a narrow eastern approach."""
import random,math
from scipy.ndimage import gaussian_filter
import numpy as np
from .bedrock import World,SEED,LO,block,sign,NAMES

# Coordinates are surveyed from west to east, height is the walking surface.
PROFILE=[(1046,0,79),(1058,6,79),(1070,4,79),(1102,12,71),(1122,20,81),
 (1148,9,97),(1170,18,110),(1181,24,110),(1206,38,92),(1236,48,70),
 (1264,48,70),(1504,48,66),(1532,48,66),(1556,59,65),(1582,48,66),(1616,48,66),(1650,48,66),(1678,48,66)]
ROAD=[p[:2] for p in PROFILE]
def post(w,x,y,z,text):
    w.put(x,y,z,'standing_sign',ground_sign_direction=0)
    w.entity(x,y,z,'Sign',**sign(text))
def stop(w,x,y,z,ru,en):
    w.sites.append(dict(ru=ru,en=en,pos=[x,y,z]))
def stairs(w,x,y,z,delta,wood=False):
    w.put(x,y,z,'birch_stairs' if wood else 'stone_brick_stairs',weirdo_direction=0 if delta>0 else 1)
def extend(old):
    w=World((old.x0,old.z0,1728,old.z1))
    start=old.x1
    k=start-w.x0
    w.blocks[:k]=old.blocks
    w.biomes[:k//16]=old.biomes
    w.actors,w.sites,w.buildings,w.people=old.actors,old.sites,old.buildings,old.people
    rng=np.random.default_rng(SEED+307);r=random.Random(SEED+308)
    x,z=np.mgrid[start:1728,w.z0:w.z1]
    def noise(s):
        a=gaussian_filter(rng.normal(size=x.shape),s)
        return a/a.std()
    def ease(t):
        a=np.clip(t,0,1)
        return a*a*(3-2*a)
    fine,coarse,vein=noise(2),noise(13),noise(5)
    X,Z,Y=zip(*PROFILE)
    axis=np.interp(x,X,Z)
    surface=np.interp(x,X,Y)
    d=np.abs(z-axis)
    # Serrated strata and snowfields cut by two glacial valleys. The central
    # massif preserves real vertical cover over the halls.
    border=ease(np.minimum.reduce([x-start,1727-x,z-w.z0,w.z1-z-1])/31)
    rock=84+19*coarse+11*np.sin(.061*x+.09*z)+4*fine+9*vein
    spine=120-abs(x-1352-52*np.sin(z/31))*.27+3*vein
    flank=119-abs(x-1187+10*np.sin(z/15))*.85-abs(z-10)*.23+4*vein
    mountain=np.clip(np.maximum.reduce([rock,spine,flank]),67,124)
    mountain-=29*ease((15-abs(z-74-11*np.sin(x*.087)))/11)*ease((1260-x)/30)
    mountain=np.maximum(mountain,101+6*np.sin(x*.17)+6*coarse.clip(-1,1))
    shoulder=ease(np.minimum(x-1227,1544-x)/38)
    mountain=mountain*shoulder+(1-shoulder)*np.clip(np.maximum(rock,flank),64,123)
    # Snow cornices and a plunge on the south edge of the pass.
    cliff=np.clip(117+8*coarse+4*vein,102,124)
    cut=np.where(z>axis, np.maximum(65,surface-31+coarse*4),cliff)
    cut=surface+(cut-surface)*ease((d-3)/10)
    path=cut+(mountain-cut)*ease((d-20)/35)
    mountain=np.where(x<1264,path,mountain)
    # A lake under the west cliff. Shores taper down to a contained basin.
    lake=np.hypot((x-1238)/23,(z-71)/18)+.035*fine
    mountain=np.where(x<1264, np.where(lake<1,61+6*lake,
                  69+(mountain-69)*ease((lake-1)/.55)),mountain)
    mountain=np.where((x>=1264)&(x<=1504)&(abs(z-48)<65),
                      np.maximum(99+4*vein,mountain),mountain)
    east=66+3*coarse+1.6*vein+1.6*np.cos(z/7)
    mountain=mountain+(east-mountain)*ease((x-1504)/34)
    mountain=np.where((x>1504)&(x<=1590),surface+(mountain-surface)*ease((d-4)/18),mountain)
    forest=np.maximum.reduce([1580-x,x-1683,1-z,z-100])
    mountain=66+(mountain-66)*ease(forest/19)
    creek=abs(x-1554-4*np.sin((z-59)/12))
    mountain=60+creek*.6+(mountain-60-creek*.6)*ease((creek-4)/6)
    mountain=np.where((x>1504)&(x<=1520)&(d<13),surface+(mountain-surface)*ease((d-5)/8),mountain)
    h=np.rint(64+border*(np.clip(mountain,59,124)-64)).astype(int)
    # The road climbs above the old flat map edge. Grade the embankment on
    # both sides at that seam, and preserve three clear lanes.
    shelf=(x<1264)&(d<9)
    h=np.where(shelf,np.rint(surface+(h-surface)*ease((d-3)/6)).astype(int),h)
    h=np.where((x<1264)&(lake<1),np.rint(61+6*lake).astype(int),h)
    wet=(lake<1)&(x<1264)
    stream=(creek<6)&(h<64)&(abs(z)<175)
    water=np.where(wet,68,np.where(stream,64,-1))
    steep=(np.abs(np.gradient(h,axis=0))+np.abs(np.gradient(h,axis=1))>1.55)
    crust=np.select([wet|stream,(h>104)&(vein>-.8),steep&(coarse>0),steep|(h>97)],
                    [block('gravel'),block('snow'),block('tuff'),block('andesite')],block('grass_block'))
    local=w.blocks[k:]
    local[:,:,0]=block('bedrock')
    local[:,:,1:59-LO]=block('stone')
    for y in range(59,125):
        local[:,:,y-LO]=np.select([h==y,h>y+3,(h>y)&steep,h>y,water>=y],
            [crust,block('stone'),block('andesite'),block('dirt'),block('water')],0)
    w.biomes[k//16:]=np.select([water[8::16,8::16]>0,x[8::16,8::16]>1535],[7,4],3)
    wild=(crust==block('grass_block'))&(border>.2)&(forest>2)&(d>9)&(lake>1.4)
    u,v=np.where(wild&(rng.random(x.shape)<.12))
    local[u,v,h[u,v]-LO+1]=rng.choice([block(k) for k in ('short_grass','short_grass','allium','azure_bluet')],len(u))
    from .land import tree
    count=0
    for i,j in np.argwhere(wild&(rng.random(x.shape)<.004)):
        a,c=int(x[i,j]),int(z[i,j])
        if 1255<=a<=1514 and abs(c-48)<69:continue
        tree(w,a,int(h[i,j]),c,r);count+=1
    def elevations(a):return tuple(round(float(np.interp(a,X,t))) for t in (Z,Y))
    for a in range(1046,1584):
        if 1264<=a<=1504:continue
        c,b=elevations(a)
        prev=elevations(a-1)[1]
        after=elevations(a+1)[1]
        step=1 if b>prev else -1 if b>after else 0
        stream_bridge=1543<=a<=1566
        for t in range(-3,4):
            q=c+t
            w.box(a,b+1,q,a,125,q,'air')
            if stream_bridge:
                w.box(a,b-1,q,a,b,q,'spruce_planks')
                if step and abs(t)<3:stairs(w,a,b,q,step,wood=True)
                if a%7==0 and abs(t)==3:w.box(a,59,q,a,b,q,'oak_log')
            else:
                if a<start:
                    ground=int(np.argmax(w.blocks[a-w.x0,q-w.z0,::-1]!=0))
                    bottom=min(b-1,127-ground)
                else:bottom=min(b-1,int(h[a-start,q-w.z0]))
                w.box(a,bottom,q,a,b-1,q,'stone')
                if step:stairs(w,a,b,q,step)
                else:w.put(a,b,q,r.choice(['gravel','andesite','stone_bricks','coarse_dirt']))
            if abs(t)==3 and (stream_bridge or 1116<=a<=1235):
                w.put(a,b+1,q,'me3a:baluster' if stream_bridge else 'stone_bricks')
            if abs(t)==3 and (a%13==0 or a in (1174,1249,1514)):
                w.put(a,b+1,q,'mossy_stone_bricks');w.put(a,b+2,q,'lantern')
    for a,text in [(1050,'Карадрас →\nPass +X\n← Ривенделл'),(1130,'Мория →\nMoria +X\n← Rivendell'),
                   (1175,'Карадрас\nCaradhras\n110 m\nВрата →'),(1243,'Западные\nврата →\nWest Gate'),
                   (1517,'← Мория\nЛориэн →\nLórien +X'),(1567,'Роща →\nGrove +X\n← Moria')]:
        c,y=elevations(a)
        w.put(a,y,c-3,'stone_bricks')
        w.put(a,y+2,c-3,'air')
        post(w,a,y+1,c-3,text)
    # Small snowy lookout, weathered twin cairns and the remains of a watch arch.
    for a in (1169,1179):
        c,y=elevations(a)
        for t in (-3,3):
            w.box(a,y+1,c+t,a,y+5,c+t,'stone_bricks')
            w.put(a,y+5,c+t,'me3a:khazad')
            w.put(a,y+6,c+t,'snow')
            for j in (1,2):w.put(a,y+4+j,c+t-j*int(np.sign(t)),'cracked_stone_bricks')
        w.put(a,y+7,c,'stone_bricks')
    for a in range(1239,1250):
        w.box(a,69,51,a,70,56,'spruce_planks')
        w.box(a,71,51,a,78,56,'air')
        for q in (53,56):
            if a in (1239,1249):
                w.box(a,58,q,a,71,q,'oak_log');w.put(a,72,q,'lantern')
    for a in (1240,1241,1247,1248):w.put(a,71,55,'me3a:bench')
    stop(w,1175,111,21,'Перевал Карадрас','Caradhras Pass')
    stop(w,1244,71,48,'Озеро у Западных врат','West Gate Lake')
    return w,count
