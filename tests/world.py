"""Decode the shipped archive from scratch. No imports from the authoring code."""
import io,json,struct,tempfile,zipfile,sys
from itertools import product
from pathlib import Path
from collections import Counter,deque
import numpy as np
import nbtlib as n
import leveldb
from PIL import Image,ImageDraw,ImageFont

atlas=json.load(open('docs/WORLD_ATLAS.json'))
buildings=json.load(open('docs/BUILDING_REGISTER.json'))
x0,z0,x1,z1=atlas['bounds']
def read_world(path):
    ids={'minecraft:air':0}
    vox=np.zeros((x1-x0,z1-z0,192),dtype=np.uint16)
    doors={}; stairs={}; count=0; actors={}; biomes=Counter(); variants=set()
    with tempfile.TemporaryDirectory(dir='build') as temp:
        with zipfile.ZipFile(path) as a:
            assert a.testzip() is None
            a.extractall(temp)
            script=a.read('behavior_packs/ME3A/scripts/route.js').decode()
            stops,residents=script.strip().split(';\nexport const residents = ')
            assert json.loads(stops.split(' = ',1)[1])==[s['pos'] for s in atlas['waypoints']]
            assert json.loads(residents[:-1])==atlas['residents']
        f=Path(temp)
        data=(f/'level.dat').read_bytes()
        assert struct.unpack_from('<II',data)==(10,len(data)-8)
        m=n.File.parse(io.BytesIO(data[8:]),byteorder='little')
        assert [int(m['Spawn'+k]) for k in 'XYZ']==atlas['spawn'] and m['GameType']==1 and m['spawnradius']==0
        db=leveldb.LevelDB(str(f/'db'))
        for x,z in product(range(x0,x1,16),range(z0,z1,16)):
            prefix=struct.pack('<ii',x//16,z//16)
            if not any(a<=x<c and b<=z<d for a,b,c,d in atlas['regions']):
                assert prefix+b',' not in db
                continue
            assert db[prefix+b',']==b'*' and db[prefix+b'6']==b'\x02\0\0\0'
            surface=db[prefix+b'+']
            b=surface[512:]
            assert len(b)==120 and b==b[:5]*24 and b[0]==1
            biome=struct.unpack_from('<I',b,1)[0]
            assert biome in atlas['biomes']
            biomes[biome]+=1
            height=np.frombuffer(surface[:512],dtype='<u2').reshape(16,16).T
            chunk=vox[x-x0:x-x0+16,z-z0:z-z0+16]
            for sy in range(-4,8):
                sub=prefix+struct.pack('<Bb',47,sy)
                if sub not in db:continue
                raw=db[sub]
                ver,nlayers,section,flag=struct.unpack_from('<BBbB',raw)
                assert (ver,nlayers,section)==(9,1,sy) and flag%2==0
                bits=flag//2; per=32//bits
                nw=(4096+per-1)//per
                words=np.frombuffer(raw,'<u4',nw,4)
                indices=((words[:,None]>>np.arange(0,per*bits,bits,dtype='<u4'))&((1<<bits)-1)).ravel()[:4096]
                stream=io.BytesIO(raw[4+nw*4:])
                pal=[]
                for _ in range(struct.unpack('<I',stream.read(4))[0]):
                    item=n.File.parse(stream,byteorder='little')
                    variants.add(item.snbt())
                    name=str(item['name'])
                    if z>=240 and name.endswith('_door'):
                        for idx in np.flatnonzero(indices==len(pal)):
                            doors[x+int(idx)//256,sy*16+int(idx)%16,z+(int(idx)//16)%16]=(name,bool(item['states']['upper_block_bit']))
                    if x>=1040 and name in ('minecraft:stone_brick_stairs','minecraft:birch_stairs'):
                        st=item['states']
                        assert not st.get('upside_down_bit',0)
                        for idx in np.flatnonzero(indices==len(pal)):
                            stairs[x+int(idx)//256,sy*16+int(idx)%16,z+(int(idx)//16)%16]=int(st['weirdo_direction'])
                    pal.append(ids.setdefault(name,len(ids)))
                assert not stream.read(1) and indices.max()<len(pal)
                k=sy*16+64
                chunk[:,:,k:k+16]=np.take(pal,indices).reshape(16,16,16)
            assert (chunk[:,:,0]==ids['minecraft:bedrock']).all()
            assert np.array_equal(height,192-np.argmax(chunk[:,:,::-1]!=0,axis=2)),(x,z)
            if prefix+b'1' in db:
                stream=io.BytesIO(db[prefix+b'1'])
                while stream.tell()<len(stream.getbuffer()):
                    obj=n.File.parse(stream,byteorder='little')
                    pos=tuple(int(obj[k]) for k in 'xyz')
                    actors[pos]=str(obj['id'])
                    if pos==(2531,67,1007):assert str(obj["Items"][0]["Name"])=="me3a:slag_mask"
                    if pos==(2000,77,1454):assert str(obj["Items"][0]["Name"])=="me3a:swan_crown"
                    if pos==(13,65,18):
                        assert {int(e['Slot']):str(e['Name']) for e in obj['Items'] if e['Count']==1}=={
                            i:'me3a:'+key for i,key in enumerate(['citadel_helm','citadel_mail','citadel_tassets','citadel_boots',
                            'hill_mantle','forge_braids','vale_circlet'],9)}
                    assert pos[0]//16==x//16 and pos[2]//16==z//16
            count+=1
        for (x,y,z),(name,upper) in doors.items():
            assert doors.get((x,y+(-1 if upper else 1),z))==(name,not upper),(x,y,z)
        print('southern doors',len(doors)//2)
        db.close()
    print('chunks',count,'biomes',biomes,'states',len(variants),'actors',Counter(actors.values()))
    return vox,list(ids),actors,stairs

def verify(vox,names,actors,stairs):
    def at(x,y,z):return names[vox[x-x0,z-z0,y+64]]
    err=[]
    assert actors[(13,65,18)]=='Barrel'
    assert actors[(2000,77,1454)]=="Barrel"
    assert all(at(938,79,k)=='minecraft:quartz_block' for k in range(-2,3))
    assert all(at(940,y,-53)=='minecraft:water' for y in range(65,110))
    assert all(at(x,64,0)=='minecraft:water' for x in range(934,943))
    assert at(1008,81,28)=='me3a:starwheel'
    assert at(1008,80,33)=='me3a:velvet'
    assert at(988,83,22)=='minecraft:bookshelf'
    assert at(981,80,-21)=='minecraft:anvil'
    assert at(1042,80,-21)=='minecraft:bed'
    assert at(980,80,31)=='me3a:reading_desk'
    assert at(1036,81,28)=='me3a:starwheel'
    assert sum(b['region']=='Rivendell' for b in buildings)==5
    for pos,actor in actors.items():
        name={'Sign':'standing_sign','BlastFurnace':'blast_furnace'}.get(actor,actor.lower())
        if at(*pos)!='minecraft:'+name:err.append(('block entity',pos,actor,at(*pos)))
    # Conservative walk test. Doors may open, rugs pass, furniture is always solid.
    clear=np.array([s.endswith(('_carpet','_door',':runner',':air',':short_grass',':poppy',':dandelion',':cornflower',
            ':allium',':azure_bluet','_daisy','_tulip',':standing_sign')) for s in names])
    support=np.array([s.split(':')[1] in 'moss_block obsidian basalt red_nether_brick polished_andesite blackstone grass_block polished_deepslate khazad stone_brick_stairs birch_stairs deepslate_bricks sea_lantern stripped_oak_log cherry_planks dark_oak_planks quartz_block quartz_pillar polished_diorite calcite prismarine_bricks dark_prismarine star_tile cracked_stone_bricks stone_bricks andesite cobblestone mossy_cobblestone mossy_stone_bricks gravel coarse_dirt grass_path dirt spruce_planks oak_planks mangrove_planks birch_planks oak_log'.split() for s in names])
    LOW=32
    layer=vox[:,:,LOW+63:191]
    walk=support[layer[:,:,:-2]]&clear[layer[:,:,1:-1]]&clear[layer[:,:,2:]]
    valid=walk.any(axis=2)
    # A bridge deck and a river bank can supply two valid heights at the
    # same X,Z. Search actual foot positions, never collapse a column.
    sx,sy,sz=atlas['spawn']
    assert walk[sx-x0,sz-z0,sy-LOW]
    def trace(seed,mask,graded=False):
        q=deque([seed]); seen={seed:None}
        while q:
            i,j,h=q.popleft()
            for u,v in [(i+1,j),(i-1,j),(i,j-1),(i,j+1)]:
                if not (0<=u<x1-x0 and 0<=v<z1-z0 and mask[u,v]):continue
                for y in range(max(h-1,LOW),min(h+2,LOW+walk.shape[2])):
                    dest=u,v,y
                    if dest in seen or not walk[u,v,y-LOW]:continue
                    if y>h and not clear[vox[i,j,h+66]]:continue
                    if y<h and not clear[vox[u,v,y+66]]:continue
                    if graded and u+x0>=1047 and h!=y:
                        a,b,dx,dz=(u,v,u-i,v-j) if y>h else (i,j,i-u,j-v)
                        facing={(1,0):0,(-1,0):1,(0,1):2,(0,-1):3}[dx,dz]
                        if stairs.get((a+x0,max(h,y)-1,b+z0))!=facing:continue
                    seen[dest]=i,j,h
                    q.append(dest)
        return seen
    reach=trace((sx-x0,sz-z0,sy),valid)
    def target(pos,label,reachable=reach):
        x,y,z=pos
        if (x-x0,z-z0,y) not in reachable:
            err.append(('route',label,pos,at(x,y-1,z),at(x,y,z),at(x,y+1,z)))
    for site in atlas['waypoints']:
        target(site['pos'],site['en'])
        x,y,z=site['pos']
        assert all(at(x,Y,z)=='minecraft:air' for Y in (y,y+1))
    for person in atlas['residents']:
        x,y,z=person['pos']
        if not walk[x-x0,z-z0,y-LOW]:err.append(('spawn',person,at(x,y-1,z)))
    for b in buildings:
        for entrance in b['entrances']:
            target(entrance,b['id'])
            assert at(*entrance).endswith('_door') or (b['type'] in ('chamber','stable','vault','tower') and at(*entrance)=='minecraft:air'),(b['id'],entrance)
        for room in b['rooms']:
            label=b['id']+' '+room['use']
            target(room['target'],label)
            x,y,z,X,Y,Z=room['bounds']
            floors=vox[x-x0:X-x0+1,z-z0:Z-z0+1,y+63]
            top=vox[x-x0:X-x0+1,z-z0:Z-z0+1,Y+65]
            if 'void' in room:
                i,j,I,J=room['void']
                assert b['id']=='lode' and at(1396,10,5)=='minecraft:air'
                floors=floors.copy()
                floors[i-x:I-x+1,j-z:J-z+1]=1
            if b['region']=='Moria':
                assert all(at(i,Y+3,j)!='minecraft:air' for i in range(x,X+1) for j in range(z,Z+1)),label
            if not (np.all(floors) and np.all(top)):err.append(('shell',label))
            assert len(room['furniture'])>=3 and room['lights']
            for u,v,t,s in room['lights']+room['furniture']:
                if at(u,v,t)!=s:err.append((label,(u,v,t),s,at(u,v,t)))
            # Light proxy only, no claim of engine light propagation.
            radius=max(min(abs(u-a)+abs(t-c)+abs(y-bb) for a,bb,c,_ in room['lights']) for u,t in product(range(x,X+1),range(z,Z+1)))
            if radius>15:err.append(('lamp',label,radius))
    # Restrict the cross-country test to the surveyed road, so a field detour cannot hide a severed bridge.
    xc,zc=np.mgrid[x0:x1,z0:z1]
    near=np.abs(zc-np.interp(xc,*zip(*atlas['road'])))<3
    east=trace((-x0,-z0,65),valid&near,True)
    print('furthest X',max(i+x0 for i,j,y in east))
    target([430,65,0],'East Road',east)
    target([702,93,-32],'Tower path',east)
    target([938,80,0],'Bruinen crossing',east)
    target([1008,80,0],'Rivendell arrival',east)
    target([904,80,-38],'Western lookout')
    target([1008,85,44],'Garden gallery')
    target([12,65,18],'Citadel kit barrel access')
    # Require both directions between the valley and the first eastern landing.
    landmarks=[(1175,111,21),(1244,71,48),(1268,71,48),(1348,47,48),(1434,35,48),(1510,67,48)]
    for p in landmarks:target(p,'Pass / Moria',east)
    target([1379,35,21],'Hidden treasury')
    target([1244,71,54],'Lakeshore')
    assert all(at(1434,y,48)=='minecraft:air' for y in range(0,32))
    assert at(1238,68,71)=='minecraft:water'
    assert at(1348,47,42)=='minecraft:polished_deepslate'
    assert at(1402,35,5)=='minecraft:deepslate_bricks'
    assert at(1368,49,11)=='me3a:ledger'
    assert at(1328,48,5)=='me3a:hearth'
    assert at(1263,83,48)=='me3a:star_gate'
    for a in range(1268,1502):
        deck=[y for y in range(34,72) if walk[a-x0,48-z0,y-LOW]]
        assert deck,(a,deck)
        assert any(at(a,y,48)!='minecraft:air' for y in range(73,98)),('roof',a)
    def backtrack(point,seen):
        out=[]
        while point in seen:
            i,j,y=point;out.append([i+x0,y,j+z0]);point=seen[point]
        return out[::-1]
    bypass=trace((1407-x0,48-z0,35),valid&(xc>=1406)&(xc<=1460)&(zc>=22)&(zc<=51)&~((xc==1434)&(zc>=30)),True)
    target([1459,35,48],'North detour',bypass)
    detour=backtrack((1459-x0,48-z0,35),bypass)
    assert [1434,35,25] in detour or any(x==1434 and z<28 for x,y,z in detour)
    Path('build/bypass.json').write_text(json.dumps(detour))
    target([1619,87,48],'First terrace',east)
    target([1650,92,48],'Lorien high crossing',east)
    target([1678,97,48],'East lookout',east)
    assert at(1602,65,29)=='minecraft:water'
    assert at(1650,97,13)=='me3a:starwheel'
    assert at(1619,91,11)=='me3a:harp'
    assert at(1615,90,86)=='minecraft:bed'
    assert at(1654,96,81)=='minecraft:loom'
    assert at(1682,98,48)=='me3a:starwheel'
    # Constrain the upper walks to the actual links. Require BOTH directions
    # on every bridge. A detour via another terrace cannot make these pass.
    flets=[(1619,87,48),(1650,92,48),(1619,91,14),(1650,96,14),
           (1619,90,82),(1650,96,82),(1678,97,48)]
    links=[]
    for i,j in [(0,1),(2,0),(3,1),(0,4),(1,5),(2,3),(4,5),(1,6)]:
        a,b,c=flets[i];A,D,C=flets[j]
        mask=valid&(xc>=a-1)&(xc<=A+1)&(zc>=c-1)&(zc<=C+1)
        for src,dst in [(flets[i],flets[j]),(flets[j],flets[i])]:
            u,h,v=src
            seen=trace((u-x0,v-z0,h),mask,True)
            target(dst,'Upper bridge '+str((i,j)),seen)
            if src==flets[i]:
                pts=backtrack((A-x0,C-z0,D),seen)
                assert all(y>84 for x,y,z in pts)
                links.extend(pts)
    Path('build/links.json').write_text(json.dumps(links))
    reverse=trace((1650-x0,48-z0,92),valid&near&(xc>=1008),True)
    target([1008,80,0],'Return to Rivendell',reverse)
    point=(1650-x0,48-z0,92); path=[]
    while point in east:
        i,j,y=point;path.append([i+x0,y,j+z0]);point=east[point]
    print('road steps',len(path)-1,'buildings',len(buildings),'rooms',sum(len(b['rooms']) for b in buildings),'errors',len(err))
    for e in err[:40]:print(e)
    assert not err,err[:14]
    # Include exact paths into each new chamber, not only the threshold.
    roompaths=set()
    branches=trace((1348-x0,48-z0,47),valid&(xc>=1160)&(xc<=1690)&(zc>=-10)&(zc<=95),True)
    for b in buildings[29:41]:
        for entrance in b['entrances']:target(entrance,b['id'],branches)
        for room in b['rooms']:
            x,y,z=room['target']
            target([x,y,z],b['id'],branches)
            roompaths.update(map(tuple,backtrack((x-x0,z-z0,y),branches)))
    for point in [(1379,35,21),(1244,71,54),(1402,35,84)]+[p['pos'] for p in atlas['waypoints'][12:22]]:
        x,y,z=point
        target(point,'east',branches)
        roompaths.update(map(tuple,backtrack((x-x0,z-z0,y),branches)))
    roompaths=sorted(p for p in roompaths if p[0]>=1046)
    assert not err,err[:14]
    Path('build/roompaths.json').write_text(json.dumps(roompaths))
    Path('build/stairs.json').write_text(json.dumps([[*p,s] for p,s in stairs.items() if p[2]<240]))
    print('stair blocks',len(stairs),'Moria steps',sum(x>=1268 and x<=1502 and z==48 for x,y,z in stairs))
    Path('build/route.json').write_text(json.dumps(path[::-1]))
    from southcheck import check
    check(atlas,buildings,at,stairs,valid,xc,zc,trace,target,backtrack,err,reach)
    assert not err,err[:15]
    counts=sum(np.bincount(part.ravel(),minlength=len(names)) for part in np.array_split(vox,32))
    print('placed',int(counts[1:].sum()),'custom',sum(int(n) for n,s in zip(counts,names) if s.startswith('me3a:')))
    np.savez_compressed('build/incoming.npz',vox=vox[:,:,56:],names=names)
    Path('build/incoming.npz').replace('build/decoded.npz')

if __name__=='__main__':verify(*read_world(sys.argv[1]))
