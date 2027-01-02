"""Small upstream arm of the Anduin. Footbridge, two inhabited quays and a moored lighter."""
import math,random
import numpy as np
from .gondor import residence,LAMP,STONE,TRIM,WHITE,BLUE
from .mordor import expand,ground,road,yard,SEED,stop,post
from .land import tree

BANDS=[[2192,1168,2288,1312],[2224,1312,2288,1392]]
def relief(x,z,n,q):
    return 66+3*q+1.4*n, x>0

def extend(old):
    w=expand(old,BANDS)
    count=ground(w,BANDS,relief,SEED+618)
    Q=w.put;B=w.box;r=random.Random(301807)
    # The arm ends at a stone sill before the old dry strip. No edits to the Osgiliath bank.
    for z in range(1176,1391):
        cx=2240+round(5*math.sin((z-1220)/22))+int(z>1304)*7
        radius=min(13+round(3*math.sin(z/12)),max(1,(z-1175)//2),max(3,(1396-z)//2))
        for x in range(cx-radius-3,cx+radius+4):
            i=radius-abs(x-cx)
            h=64-min(6,i+1) if i>=0 else 64
            B(x,h,z,x,126,z,'air')
            Q(x,h,z,'sand' if i>-2 else 'grass_block')
            if i>=0:B(x,h+1,z,x,63,z,'water')
            elif i==-1 and z%9==0:Q(x,65,z,'allium')
    for x in (2213,2268):
        yard(w,x-10,68,1205,x+10,1251,'stone_bricks')
        B(x-10,68,1205,x+10,68,1251,STONE)
        hand=1 if x==2213 else -1
        for z in range(1206,1252,6):
            B(x+10*hand,57,z,x+10*hand,69,z,'stripped_spruce_log')
            Q(x+10*hand,70,z,LAMP)
        for t in (1210,1244):
            B(x+hand*10,68,t-3,x+hand*18,68,t+3,'spruce_planks')
            for j in (-3,3):
                B(x+hand*18,57,t+j,x+hand*18,69,t+j,'stripped_oak_log')
                Q(x+hand*18,70,t+j,LAMP)
            for i in range(3):Q(x+hand*(11+i),69,t+2,'me3a:gem_crate')
        # Hoists, sheaves and a suspended cargo sling.
        u=x+hand*14
        B(u,68,1244,u,79,1244,'stripped_dark_oak_log')
        B(u-2*hand,78,1244,u+7*hand,78,1244,'stripped_spruce_log')
        for k in range(4):Q(u+k*hand,74+k,1244,'dark_oak_log')
        Q(u,76,1243,'me3a:millstone')
        B(u+6*hand,72,1244,u+6*hand,77,1244,'spruce_fence')
        Q(u+6*hand,71,1244,'me3a:gem_crate')
        Q(u,79,1244,'me3a:beacon_lamp')
    residence(w,'ferryman','Гостевой дом паромщика',2213,68,1228,6,14,'inn','Anduin')
    residence(w,'rigging','Мастерская парусов',2268,68,1228,7,12,'loom','Anduin')
    # Stacked canvas rolls, covered waiting bays and a working table at the dock.
    for x in (2213,2268):
        for s in (-1,1):
            for j in (-2,2):B(x+4*s,69,1211+j,x+4*s,73,1211+j,TRIM)
            for j in range(4):Q(x+3*s,69,1209+j,'me3a:bench')
            Q(x+4*s,72,1212,LAMP)
        for j in range(-3,4):B(x-5,74,1211+j,x+5,74,1211+j,BLUE if j%2 else WHITE)
        Q(x,69,1211,'cartography_table');Q(x,70,1211,'me3a:ledger')
    road(w,'quays',[(2213,1220,68),(2310,1220,68)],0,True)
    for x in range(2221,2261):
        B(x,67,1217,x,68,1223,'spruce_planks')
        if 2224<=x<=2257:
            B(x,64,1217,x,66,1223,'air')
            B(x,60,1217,x,63,1223,'water')
        for z in (1217,1223):
            Q(x,69,z,'dark_oak_log')
            if x%9==0:
                B(x,57,z,x,70,z,TRIM);Q(x,71,z,LAMP)
            for i in range(2):
                if min(x%9,9-x%9)<=i+1:Q(x,65+i,z,WHITE)
    # A moored sail lighter, static scenery beside the two docks.
    for j in range(-9,10):
        span=min(3,10-abs(j))
        for i in range(-span,span+1):
            Q(2240+i,63,1242+j,'dark_oak_planks')
            Q(2240+i,64,1242+j,'spruce_planks')
            if abs(i)==span or abs(j)==9:Q(2240+i,65,1242+j,'dark_oak_log')
    B(2240,65,1242,2240,80,1242,'stripped_dark_oak_log')
    for i in range(9):
        for j in range(-4,5):
            if abs(j)>3 and i in (0,8):continue
            Q(2241+(i//3)%2,69+i,1242+j,'blue_wool' if j in (-3,3) or i==0 else 'white_wool')
    Q(2240,80,1242,LAMP)
    for j in (-6,6):
        Q(2240,65,1242+j,'me3a:gem_crate');Q(2239,65,1242+j,'me3a:pottery')
    # A slipway down to water level for the starting boat.
    for t in range(1,5):
        for x in range(2253,2256):w.put(x,69-t,1247+t,'stone_brick_stairs',weirdo_direction=3)
    B(2253,64,1252,2255,64,1256,'spruce_planks')
    B(2253,65,1252,2255,90,1256,'air')
    for x in (2253,2255):B(x,58,1256,x,64,1256,'stripped_spruce_log')
    for z in range(1268,1381,12):
        x=2270+r.randrange(-2,3)
        B(x-3,60,z-3,x+3,65,z+3,'grass_block')
        B(x-3,66,z-3,x+3,95,z+3,'air')
        tree(w,x,65,z,r);count+=1
    B(2239,62,1391,2250,65,1391,STONE)
    post(w,2308,69,1218,'Пристани −X\nQuays −X\nМораннон −Z\nGate −Z')
    stop(w,2240,69,1220,'Затон Андуина','Anduin quays')
    w.people.extend([dict(kind='me3a:merchant',name='Паромщик · Keel',pos=[2213,69,1230]),
        dict(kind='me3a:weaver',name='Парусница · Luff',pos=[2268,69,1230])])
    return w,count
