"""Last Homely House, a wooded mountain pass and the Bruinen gorge."""
import math,random
import numpy as np
from scipy.ndimage import gaussian_filter
import nbtlib as n
from .bedrock import World,SEED,LO,block,NAMES,sign
from .halls import halls

ROAD=[(726,-32),(756,-21),(791,-43),(823,-37),(852,-17),(893,0),(969,0),(1008,0)]
RIVER=[(935,-82),(938,-54),(932,-26),(938,-8),(938,14),(946,41),(927,72),(894,105),(878,154),(902,221)]
FLOOR=79
def grade(x):
    return int(np.rint(np.interp(x,[702,726,789,814,870,904,913,963],[92,92,68,68,82,79,79,79])))
def course(x):return round(float(np.interp(x,*zip(*ROAD))))
def extend(old):
    from .land import tree
    w=World((old.x0,old.z0,1120,old.z1))
    start=736
    cut=start-w.x0
    w.blocks[:cut]=old.blocks[:cut]
    w.biomes[:cut//16]=old.biomes[:cut//16]
    w.actors,w.sites,w.buildings,w.people=old.actors,old.sites,old.buildings,old.people
    rng=np.random.default_rng(SEED+904);r=random.Random(SEED+938)
    x,z=np.mgrid[start:w.x1,w.z0:w.z1]
    def noise(s):
        raw=gaussian_filter(rng.normal(size=x.shape),s)
        return raw/raw.std()
    def ease(t):
        k=np.clip(t,0,1)
        return k*k*(3-2*k)
    fine,coarse=noise(2.5),noise(11)
    edge=ease(np.minimum.reduce([1119-x,239-z,z+208])/38)
    # Oblique bands, snow caps, glacial hanging valley, then a cut through the saddle.
    ridge=abs(z+6+24*np.sin(x/35))
    peak=np.maximum(0,1-abs(ridge-106)/87)
    hills=69+10*coarse+3*fine+48*peak+7*np.cos(.069*x+.08*z)
    heights=np.clip(hills,65,123)
    blend=ease((x-start)/47)
    heights=heights*blend+(64+np.clip(35-.49*np.hypot(x-702,z+32),0,29)+coarse)*(1-blend)
    terrace=np.maximum.reduce([962-x,x-1067,-48-z,z-53])
    heights=79+(heights-79)*ease(terrace/29)
    path=abs(z-np.interp(x,*zip(*ROAD)))
    slope=np.array([grade(i) for i in range(start,w.x1)])[:,None]
    heights=np.where(x<972,slope+(heights-slope)*ease((path-3)/17),heights)
    rx=np.interp(z,[k[1] for k in RIVER],[k[0] for k in RIVER])
    dist=abs(x-rx)
    broad=8+np.sin(.12*z)*1.6
    bank=ease((dist-broad)/16)
    gorge=np.where(dist<=broad,59+dist*.45,65+(np.maximum(heights,77)-65)*bank)
    heights=np.where((z>=-53)&(z<222)&(dist<24),gorge,heights)
    # Rock wall behind the paired cataracts. The water stops at a closed basin upstream.
    cliff=np.maximum(abs(x-938)-11,abs(z+64)-10)
    heights=np.where(z<=-54,np.maximum(heights,65+44*(1-ease(cliff/12))),heights)
    heights=np.where((z<-53)&(abs(x-938)<=12)&(z>-76),109,heights)
    h=np.rint(64+(heights-64)*edge).astype(int)
    water=(h<64)&(z>=-53)&(z<220)&(dist<12)
    grade_rock=(abs(np.gradient(h,axis=0))+abs(np.gradient(h,axis=1))>1.3)|(h>98)
    cover=np.select([water,h>=115,grade_rock&(fine>0),grade_rock],
                    [block('gravel'),block('snow'),block('andesite'),block('stone')],block('grass_block'))
    local=w.blocks[cut:]
    local[:,:,0]=block('bedrock')
    local[:,:,1:59-LO]=block('stone')
    for y in range(59,124):
        local[:,:,y-LO]=np.select([h==y,h>y+3,(h>y)&grade_rock,h>y,water&(y<=64)],
            [cover,block('stone'),block('tuff'),block('dirt'),block('water')],0)
    w.biomes[cut//16:]=np.select([dist[8::16,8::16]<10,h[8::16,8::16]>86],[7,3],4)
    wild=(cover==block('grass_block'))&(terrace>4)&(path>5)&(dist>13)&(edge>.2)
    a,b=np.where(wild&(rng.random(x.shape)<.18))
    local[a,b,h[a,b]+1-LO]=rng.choice([block(k) for k in ['short_grass']*6+['azure_bluet','allium','pink_tulip']],len(a))
    count=0
    for i,j in np.argwhere(wild&(path>9)&(rng.random(x.shape)<.008)):
        tx,tz=int(x[i,j]),int(z[i,j])
        if tx<742 or (abs(tx-938)<54 and -85<=tz<=18):continue
        tree(w,tx,int(h[i,j]),tz,r,bool(coarse[i,j]<-.22))
        count+=1
    # Cut the exit through the eastern ruins. Trim only the road prism.
    for a in range(719,1009):
        y,c=grade(a),course(a)
        if 914<=a<=962:continue
        for t in range(-3,4):
            w.box(a,y+1,c+t,a,123,c+t,'air')
            w.box(a,y-4,c+t,a,y-1,c+t,'stone')
            material=r.choice(['gravel','grass_path','andesite','coarse_dirt']) if a<893 else r.choice(['polished_diorite','calcite','quartz_block'])
            w.put(a,y,c+t,material if abs(t)<3 else 'stone_bricks')
        if a%17==0:
            s=3 if a%2 else -3
            w.put(a,y+1,c+s,'mossy_stone_bricks' if a<880 else 'me3a:flute')
            w.put(a,y+2,c+s,'lantern')
    for a in (732,790,869,911,969):
        zc=course(a)-3; y=grade(a)
        w.put(a,y+1,zc,'standing_sign')
        w.entity(a,y+1,zc,'Sign',**sign('Ривенделл →\nRivendell +X\n← Заверть\nWeathertop'))
    # Twin drops and plunge pool. Neighbouring full-height shoulders retain sources.
    for a in range(925,952):
        for c in range(-53,-33):
            if ((a-938)/13)**2+((c+51)/18)**2<1:
                w.box(a,65,c,a,124,c,'air')
                w.box(a,59,c,a,64,c,'water')
                w.put(a,58,c,'gravel')
    for a in (931,932,933,934,940,941,942,943,944):
        w.box(a,108,-72,a,109,-54,'water')
        w.box(a,65,-53,a,108,-53,'water')
        w.put(a,109,-53,'water')
        w.put(a,64,-51,'sea_lantern')
    for a in (929,936,938,946):
        w.box(a,65,-54,a,111,-54,'stone')
        w.put(a,112,-54,'azalea_leaves_flowered')
    for a in range(926,951):
        for c in (-73,-52):
            if c==-73:w.put(a,110,c,'moss_block')
    # Cleaved ribs of alternating rock project from the bluff between the
    # falls. Each ledge tapers on approach to the jets. Roots hang below.
    for a in range(922,955):
        if 931<=a<=934 or 940<=a<=944:continue
        ribs=2+int(2.4*(1+math.sin((a-919)*1.58)))
        for y in range(64,110):
            relief=max(1,ribs+round(1.59*math.sin(y*.29+a*.37)))
            c=-54+relief
            stone=['andesite','stone','tuff','stone','mossy_cobblestone'][(a//2+y//9)%5]
            w.box(a,y,-54,a,y,c,stone)
            if (y+a*3)%17==0 and y<107:
                w.put(a,y,c+1,'moss_block')
                w.put(a,y+1,c+1,'azalea_leaves_flowered')
                w.put(a,y-1,c+1,'me3a:wisteria')
        w.put(a,110,-53,'moss_block')
        if a%3==0:w.put(a,111,-53,'azalea_leaves')
    for a in (928,937,949):
        tree(w,a,109,-58,r);count+=1
    # Rim plantings frame the view without covering either walkway.
    for a,c in ((915,-27),(914,-15),(954,-25),(960,-17),(953,-7),(959,-8),(916,10)):
        y=int(h[a-start,c-w.z0])
        if y<=103:
            w.put(a,y,c,'grass_block')
            tree(w,a,y,c,r);count+=1
    # A three-span river bridge and a narrower second crossing under the falls.
    def bridge(zc,mid,span,y,side):
        for a in range(mid-span,mid+span+1):
            t=abs(a-mid)
            width=span//3
            arch=abs((a-mid+width)%(2*width)-width)/width
            deep=2+round(9*(1-math.sqrt(max(0,1-arch**2))))
            for k in range(-side,side+1):
                c=zc+k
                w.box(a,y+1,c,a,123,c,'air')
                w.put(a,y,c,'quartz_block' if abs(k)<side else 'quartz_pillar')
                w.box(a,y-deep,c,a,y-1,c,'calcite')
                w.put(a,y-deep,c,'quartz_block')
                if abs(t-width)<=1 or t>=span-1:w.box(a,58,c,a,y-1,c,'polished_diorite')
                if abs(k)==side:
                    w.put(a,y+1,c,'me3a:baluster')
                    if (a-mid)%8==0:
                        w.put(a,y+1,c,'me3a:flute');w.put(a,y+2,c,'me3a:capital');w.put(a,y+3,c,'lantern')
                    if t in (width,span):w.put(a,y-1,c,'me3a:rosette')
        for s in (-1,1):
            a=mid+s*(span-1)
            for k in (-side,side):
                w.box(a,y+1,zc+k,a,y+6,zc+k,'me3a:flute')
                w.put(a,y+7,zc+k,'me3a:capital')
                w.put(a,y+8,zc+k,'lantern')
                for i in range(1,side+1):
                    w.put(a,y+5+i,zc+k-(i if k>0 else -i),'quartz_block')
            w.put(a,y+4+side,zc,'me3a:pendant')
    bridge(0,938,24,79,3)
    bridge(-38,935,27,79,2)
    # Overlook shelter, with an explicit landing and a continuous path back to the garden.
    w.box(900,66,-44,908,79,-32,'stone_bricks')
    w.box(900,80,-44,908,125,-32,'air')
    w.box(900,79,-44,908,79,-32,'quartz_block')
    for a in (901,907):
        for c in (-43,-33):
            w.box(a,80,c,a,85,c,'me3a:flute');w.put(a,86,c,'me3a:capital')
    for i in range(5):w.box(900+i,87+i,-44+i,908-i,87+i,-32-i,'oxidized_cut_copper')
    w.put(904,86,-38,'me3a:pendant')
    for c in (-41,-35):w.put(903,80,c,'me3a:bench')
    w.put(902,80,-38,'me3a:starwheel')
    # Terrace lanes, garden channels and a shaped marble fountain.
    for a,A,c,C in [(963,977,-39,-37),(963,965,-38,0),(977,1045,-2,2),(975,979,-16,0),
                     (1043,1047,-16,0),(1006,1010,0,18),(981,1035,9,11),(979,981,9,20),
                     (1035,1037,9,20),(990,1026,-13,-4),(999,1017,-5,6)]:
        w.box(a,79,c,A,79,C,'polished_diorite')
        for i in range(a,A+1):
            for j in range(c,C+1):
                if (i+j)%7==0:w.put(i,79,j,'quartz_block')
    for dx in range(-5,6):
        for dz in range(-5,6):
            dist2=math.hypot(dx,dz)
            if dist2>5:continue
            a,c=1008+dx,-8+dz
            w.put(a,79,c,'sea_lantern' if dist2<2 else 'prismarine_bricks')
            w.put(a,80,c,'water' if dist2<4.2 else 'quartz_block')
    w.box(1008,80,-8,1008,84,-8,'quartz_pillar')
    w.put(1008,85,-8,'sea_lantern')
    for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
        w.put(1008+dx,83,-8+dz,'quartz_stairs',upside_down_bit=True)
        w.box(1008+dx*2,81,-8+dz*2,1008+dx*2,83,-8+dz*2,'water')
    for a,c in [(968,9),(975,16),(982,6),(986,-9),(997,-23),(1022,-24),(1028,-8),(1042,10),
                (1054,-7),(1058,0),(1057,32),(971,38),(1058,46),(987,-39),(1026,-39),(1012,-34)]:
        tree(w,a,79,c,r);count+=1
    for a,c in [(990,-13),(1026,-13),(990,-4),(1026,-4),(997,10),(1019,10),(1000,-2),(1016,-2)]:
        w.put(a,80,c,'me3a:flute');w.put(a,81,c,'me3a:capital');w.put(a,82,c,'lantern')
    for a in (994,999,1017,1022):
        for c in (-11,-6):
            for dx in (-1,0,1):w.put(a+dx,80,c,'me3a:bench' if not dx else 'me3a:planter')
    for a,c in [(987,5),(1028,5),(990,13),(1025,13),(1016,-18),(1000,-18),(1035,-9),(980,-9),(988,-33),(1035,16)]:
        for i in range(-3,4):
            for j in range(-2,3):
                if i*i+j*j<=9 and NAMES[w.get(a+i,79,c+j)]=='minecraft:grass_block' and w.get(a+i,80,c+j)==0:
                    w.put(a+i,80,c+j,r.choice(['pink_tulip','allium','azure_bluet','azalea_leaves_flowered']))
    # A raised garden walk behind the main house. Both ends are reached
    # by five gradually rising steps. No teleport, ladder or flight needed.
    for a in range(981,1036):
        level=79+min(5,a-981,1035-a)
        w.box(a,level-1,42,a,level,46,'quartz_block')
        for c in (42,46):
            w.put(a,level+1,c,'me3a:baluster')
            if a%6==0:
                w.box(a,78,c,a,max(78,level-2),c,'quartz_pillar')
                w.put(a,level+1,c,'me3a:capital')
                w.put(a,level+2,c,'lantern')
            if a%6==3:w.put(a,level-2,c,'me3a:wisteria')
    for a in (970,1049):
        w.box(a-1,79,6,a+1,79,45,'polished_diorite')
        w.box(a-1,79,43,980 if a==970 else 1036,79,45,'polished_diorite')
    for a in range(986,1032,5):
        tree(w,a,79,50,r);count+=1
    halls(w)
    w.sites.extend([dict(ru='Мост через Бруинен',en='Bruinen Bridge',pos=[938,80,0]),
                    dict(ru='Ривенделл',en='Rivendell',pos=[1008,80,0]),
                    dict(ru='Водопады',en='Falls',pos=[935,80,-38])])
    for key,name,a,c in [('elf','Ирис · Iris',1005,-3),('elf','Ольха · Alder',1006,22),
                          ('dwarf','Медь · Copper',977,-13),('elf','Звезда · Star',1031,0)]:
        w.people.append(dict(kind='me3a:'+key,name=name,pos=[a,80,c]))
    return w,count
