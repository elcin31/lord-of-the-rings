"""Sparse southern catchment. Preserve the northern rectangle including the old road."""
import math,random
import numpy as np
from scipy.ndimage import gaussian_filter
from .bedrock import World,SEED,block,NAMES,LO
from .range import post,stop

# Centreline survey. Entries are X, Z and deck height, bends are kept on level runs.
TRAIL=[(1576,55,66),(1576,100,66),(1576,124,65),(1576,178,65),(1576,208,64),
 (1576,243,64),(1576,269,68),(1589,302,68),(1589,337,72),(1562,387,72),
 (1562,424,68),(1542,461,68),(1542,507,68),(1572,566,68),(1572,610,72),
 (1572,647,70),(1552,685,70),(1552,709,70),(1536,747,70),(1536,812,70),
 (1556,851,70),(1556,885,66),(1556,940,66),(1510,998,66),(1510,1040,66),
 (1510,1095,66),(1510,1117,70),(1510,1128,70),(1510,1144,76),
 (1510,1159,76),(1510,1177,84),(1510,1195,84)]
def curve(points):
    out=[]
    for (x,z,h),(X,Z,H) in zip(points,points[1:]):
        n=max(abs(X-x),abs(Z-z))
        for t in range(n):
            pos=(round(x+(X-x)*t/n),round(z+(Z-z)*t/n),round(h+(H-h)*t/n))
            if out and pos[0]!=out[-1][0] and pos[1]!=out[-1][1]:
                out.append((pos[0],out[-1][1],pos[2]))
            out.append(pos)
    out.append(points[-1])
    return out

def pave(w,key,points,axis=1,span=3,bridges=(),lit=True):
    # Gently curving roads use cross sections perpendicular to the main axis.
    path=curve(points)
    w.paths[key]=[[x,y+1,z] for x,z,y in path]
    for j,(x,z,y) in enumerate(path):
        a,b,h=path[max(j-1,0)];c,d,H=path[min(j+1,len(path)-1)]
        stair=0 if h>=y and H>=y else (1 if h<y else -1)
        if stair:
            assert (x==a==c if axis else z==b==d)
        s=z if axis else x
        bridge=any(lo<=s<=hi for lo,hi in bridges)
        for t in range(-span,span+1):
            u,v=(x+t,z) if axis else (x,z+t)
            if z>=240:w.box(u,y+1,v,u,125 if z<1084 else y+6,v,'air')
            else:w.box(u,y+1,v,u,y+5,v,'air')
            if bridge:
                w.box(u,y-1,v,u,y,v,'spruce_planks')
                if abs(t)==span:
                    w.put(u,y+1,v,'dark_oak_log')
                    if s%6==0:
                        w.box(u,58,v,u,y+1,v,'stripped_spruce_log')
                        w.put(u,y+2,v,'lantern')
            else:
                w.box(u,60,v,u,y-1,v,'stone')
                mat=['coarse_dirt','gravel','andesite','grass_path','gravel'][(u*31+v*3+v*u)%5]
                if z>=1090 or z<237:mat=['stone_bricks','andesite','gravel'][(u*19+v*7)%3]
                if abs(t)==span:mat='mossy_cobblestone' if z<893 else 'cobblestone'
                if stair:
                    w.put(u,y,v,'stone_brick_stairs',weirdo_direction=axis*2+int(stair<0))
                else:w.put(u,y,v,mat)
                if lit and s%9==0 and abs(t)==span:
                    if stair:w.put(u,y,v,'mossy_cobblestone')
                    w.put(u,y+1,v,'stripped_oak_log')
                    w.put(u,y+2,v,'me3a:bower_lamp')
    return path

def giant(w,r,x,y,z):
    Q=w.put;B=w.box
    h=r.randint(18,33);style=r.randrange(3)
    wood=['dark_oak_log','oak_log','stripped_dark_oak_log'][style]
    foliage=['dark_oak_leaves','oak_leaves','azalea_leaves'][style]
    def cluster(a,b,c,k):
        for i in range(-k,k+1):
            for j in range(-k,k+1):
                f=k*k-i*i-j*j+r.uniform(-4,3)
                if f<=0:continue
                q=round(math.sqrt(f)*[.54,1.04,.74][style])
                B(a+i,b-q,c+j,a+i,b+q,c+j,foliage)
                if i%4==0 and r.random()<.14:B(a+i,b-q-r.randint(2,5),c+j,a+i,b-q,c+j,foliage)
    for i,j in [(0,0),(1,0),(0,1),(1,1)]+([(-1,0),(0,-1)] if h>25 else []):
        B(x+i,y-2,z+j,x+i,y+h-3,z+j,wood)
    for i in range(6):
        ang=i*1.05+r.uniform(-.27,.27)
        dx,dz=math.cos(ang),math.sin(ang)
        for j in range(1,r.randint(4,8)):
            u,v=x+round(j*dx),z+round(j*dz)
            B(u,y-2,v,u,y+max(0,5-j),v,wood)
            Q(u,y+max(0,5-j)+1,v,'moss_block')
        a,b,c=x,y+h-10+i%3,z
        for j in range(1,r.randint(5,9)):
            u,v=x+round(j*dx),z+round(j*dz)
            B(a,b,c,u,b+1,v,wood)
            a,b,c=u,b+r.choice([0,1,1,2]),v
        cluster(a,b+1,c,r.randint(3,5))
    cluster(x,y+h,z,5)

def survey(w,full):
    # Equal-height feathered edges meet the flat generator, even at reentrant corners.
    l=1136 if full else 1392
    x,z=np.mgrid[l:1664,240:1280]
    rng=np.random.default_rng(SEED+401)
    def noise(s):
        a=gaussian_filter(rng.normal(size=x.shape),s)
        return a/a.std()
    def ramp(a):return np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
    edge=np.full(x.shape,-1000)
    for L,T,R,B in w.regions[1:]:
        edge=np.maximum(edge,np.minimum.reduce([x-L,R-1-x,z-T,B-1-z]))
    # Distance to *outside* of the union, avoiding a stripe at each band transition.
    from scipy.ndimage import distance_transform_edt
    dist=distance_transform_edt(np.pad(edge>=0,1))[1:-1,1:-1]-1
    large,fine,rock=noise(20),noise(4),noise(10)
    Z=[a[1] for a in TRAIL]; axis=np.interp(z,Z,[a[0] for a in TRAIL]); grade=np.interp(z,Z,[a[2] for a in TRAIL])
    wild=68+5*large+fine*1.4
    ridge=72+np.clip((abs(x-1560)-35)*.96,0,29)+5*rock+2*fine
    wild+=ramp((650-z)/120)*(ridge-wild)
    # Ring of hills, then a bowl with an open north-facing gorge.
    if full:
        rim=np.abs(np.hypot(x-1240,z-880)-96)
        wild+=np.maximum(0,33+rock*6-rim*1.4)*ramp(np.maximum(900-z,abs(x-1240)-16)/34)
        gorge=np.maximum(abs(x-1280)-55,z-1193)
        wild+=ramp((z-1030)/70)*ramp((gorge+10)/36)*(42+8*rock+fine)
        # Feather both citadels and the highway into the mountain shelf.
        for delta,level in [(np.hypot(x-1240,z-880)-75,66),(abs(z-996)+np.maximum(x-1450,1240-x)-19,66),(np.maximum(abs(x-1280)-10,abs(z-1043)-48),66+6*ramp((z-1030)/34)),(np.maximum(abs(x-1280)-60,abs(z-1130)-55),72)]:
            wild+=ramp((17-delta)/17)*(level-wild)
    h=grade+(wild-grade)*ramp((abs(x-axis)-4)/16)
    h=64+(h-64)*ramp(dist/14)
    # Two crossings and a low tributary in the foothills.
    stream=abs(z-475-5*np.sin((x-1542)/15))
    spring=abs(z-736-5*np.sin((x-1536)/20))
    river=abs(z-913-7*np.sin((x-1556)/22))
    wet=np.minimum.reduce([stream-3,spring-2,river-6])+np.maximum(0,1430-x)
    cut=ramp((8-wet)/8)*ramp((dist-1)/14)
    h=h+(62+np.minimum(0,wet*.53)-h)*cut
    # Streets rise in terraces, with distinct banks outside the timber palisade.
    city=np.maximum(abs(x-1510)-60,abs(z-1142)-82)
    h=h+(grade-h)*ramp((21-city)/21)
    for a,c,rad,level in [(1536,780,17,70),(1466,780,12,70),(1510,996,60,66),(1572,585,10,70)]:
        m=ramp((rad+11-np.hypot(x-a,z-c))/11)
        h+=m*(level-h)
    h=np.clip(np.rint(h),54,121).astype(int)
    water=(h<63)&(wet<8)&(dist>2)
    forest=(z<870)&(z>586)&(x>1408)
    local=w.blocks[l-w.x0:1664-w.x0,240-w.z0:]
    ids=np.select([water,h>106,h>86,forest&(fine>.3)],
        [block('gravel'),block('snow'),block('stone'),block('moss_block')],default=block('grass_block'))
    local[:,:,0]=block('bedrock')
    local[:,:,1:floor_index(50)]=block('stone')
    for Y in range(50,122):
        local[:,:,floor_index(Y)]=np.select([h==Y,h>Y+3,h>Y,water&(Y<=63)],
            [ids,block('stone'),block('dirt'),block('water')],default=0)
    w.biomes[(l-w.x0)//16:(1664-w.x0)//16,(240-w.z0)//16:]=np.select([forest,wet<8,h>86],[29,7,3],default=1)[8::16,8::16]
    r=random.Random(SEED+409)
    usable=(dist>5)&(h<85)&~water&(abs(x-axis)>5)&(city>7)&(wet>4)
    for i,j in np.argwhere(usable&(rng.random(h.shape)<.21)):
        w.put(int(x[i,j]),int(h[i,j]+1),int(z[i,j]),r.choice(['short_grass']*17+['poppy','cornflower','oxeye_daisy','dandelion']))
    from .land import tree
    trunks=np.zeros_like(forest)
    total=0
    for i,j in rng.permutation(np.argwhere(usable&(dist>14)&(rng.random(h.shape)<np.where(forest,.015,.0016)))):
        a,b,c=map(int,(x[i,j],h[i,j],z[i,j]))
        if (abs(a-1510)<64 and 960<c<1035) or (a<1392 and c>740):continue
        if forest[i,j]:
            if abs(a-axis[i,j])<10 or min(abs(c-692),abs(c-830))<8 and a<=1560:continue
            if abs(a-1466)<8 and 685<c<841:continue
            if min(math.hypot(a-X,c-Z) for X,Z in [(1536,780),(1466,780)])<19:continue
            if trunks[i-10:i+11,j-10:j+11].any():continue
            giant(w,r,a,b,c)
        elif abs(a-axis[i,j])>8:tree(w,a,b,c,r)
        else:continue
        total+=1;trunks[i,j]=True
    return total

def floor_index(y):return int(y-LO)

def extend(old):
    full=True
    w=World((old.x0,old.z0,old.x1,1280))
    n=old.z1-old.z0
    w.blocks[:,:n]=old.blocks;w.biomes[:,:n//16]=old.biomes
    w.actors,w.sites,w.buildings,w.people=old.actors,old.sites,old.buildings,old.people
    w.regions=[[old.x0,old.z0,old.x1,old.z1],[1488,240,1664,608],[1392,608,1664,1280]]
    if full:w.regions.append([1136,736,1392,1280])
    w.paths={}
    trees=survey(w,full)
    from .riddermark import build
    trail=pave(w,'south',TRAIL,bridges=[(465,485),(727,745),(896,930)])
    # Woodland circuit and an old moot in the west clearing.
    pave(w,'roots',[(1466,692,70),(1466,830,70)],span=2,bridges=[(724,746)])
    pave(w,'hollow',[(1466,692,70),(1552,692,70)],0,2)
    pave(w,'ruins',[(1466,780,70),(1536,780,70)],0,2)
    # Last loop follows a single terrace through the fork.
    pave(w,'dew',[(1466,830,70),(1545,830,70)],0,2)
    for a,c in [(1536,780),(1466,780)]:
        for i in range(-14,15):
            for j in range(-14,15):
                f=math.hypot(i,j)
                if f>14:continue
                u,v=a+i,c+j
                w.box(u,71,v,u,78,v,'air');w.box(u,62,v,u,69,v,'stone')
                w.put(u,70,v,'mossy_stone_bricks' if 10<f<11 or f<4 else 'grass_block')
                if 10.8<f<11.6 and min(abs(i),abs(j))>3:
                    w.put(u,71,v,'mossy_cobblestone')
        for k in range(8):
            angle=(k+.5)*math.pi/4
            x,z=a+round(math.cos(angle)*9),c+round(math.sin(angle)*9)
            h=2+k%4 if a==1466 else 1
            w.box(x,71,z,x,70+h,z,'cracked_stone_bricks')
            w.put(x,71+h,z,'me3a:bower_lamp')
            if a==1536:w.put(x,71,z+1,'me3a:bench')
        w.put(a,70,c,'sea_lantern')
    for x,y,z,msg in [(1573,67,58,'Фангорн +Z\nFangorn +Z\nЛориэн −Z\nGrove −Z'),
        (1573,65,240,'Южная тропа\nSouth road'),(1549,71,686,'Круг −X\nRing −X\nЭдорас +Z\nEdoras +Z'),
        (1533,71,789,'Камни −X\nRuins −X\nСтепи +Z\nPlains +Z'),(1559,67,934,'Рохан +Z\nRohan +Z')]:
        post(w,x,y,z,msg)
    stop(w,1576,67,58,'Южная тропа','South road')
    stop(w,1542,69,475,'Мост у теснины','Narrows bridge')
    stop(w,1536,71,780,'Фангорн','Fangorn')
    stop(w,1466,71,780,'Круг старых камней','Old stone circle')
    w.people.append(dict(kind='me3a:rowanheart',name='Кряж · Burl',pos=[1541,71,781]))
    build(w)
    from .towers import fortresses
    fortresses(w)
    return w,trees
