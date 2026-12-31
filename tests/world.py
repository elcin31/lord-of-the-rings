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
    count=0; actors={}; biomes=Counter(); variants=set()
    with tempfile.TemporaryDirectory(dir='build') as temp:
        with zipfile.ZipFile(path) as a:
            assert a.testzip() is None
            a.extractall(temp)
        f=Path(temp)
        data=(f/'level.dat').read_bytes()
        assert struct.unpack_from('<II',data)==(10,len(data)-8)
        m=n.File.parse(io.BytesIO(data[8:]),byteorder='little')
        assert [int(m['Spawn'+k]) for k in 'XYZ']==atlas['spawn'] and m['GameType']==1 and m['spawnradius']==0
        db=leveldb.LevelDB(str(f/'db'))
        for x,z in product(range(x0,x1,16),range(z0,z1,16)):
            prefix=struct.pack('<ii',x//16,z//16)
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
                    assert pos[0]//16==x//16 and pos[2]//16==z//16
            count+=1
        db.close()
    print('chunks',count,'biomes',biomes,'states',len(variants),'actors',Counter(actors.values()))
    return vox,list(ids),actors

def verify(vox,names,actors):
    def at(x,y,z):return names[vox[x-x0,z-z0,y+64]]
    err=[]
    for pos,actor in actors.items():
        name={'Sign':'standing_sign','BlastFurnace':'blast_furnace'}.get(actor,actor.lower())
        if at(*pos)!='minecraft:'+name:err.append(('block entity',pos,actor,at(*pos)))
    # Conservative walk test. Doors may open, rugs pass, furniture is always solid.
    clear=np.array([s.endswith(('_carpet','_door',':runner',':air',':short_grass',':poppy',':dandelion',':cornflower',
            ':allium',':azure_bluet','_daisy','_tulip',':standing_sign')) for s in names])
    support=np.array([s.split(':')[1] in 'grass_block star_tile cracked_stone_bricks stone_bricks andesite cobblestone mossy_cobblestone mossy_stone_bricks gravel coarse_dirt grass_path dirt spruce_planks oak_planks mangrove_planks birch_planks oak_log'.split() for s in names])
    layer=vox[:,:,127:165]
    walk=support[layer[:,:,:-2]]&clear[layer[:,:,1:-1]]&clear[layer[:,:,2:]]
    valid=walk.any(axis=2)
    height=np.argmax(walk,axis=2).astype(int)+64
    sx,sy,sz=atlas['spawn']
    assert valid[sx-x0,sz-z0] and height[sx-x0,sz-z0]==sy
    def trace(seed,mask):
        q=deque([seed]); seen={seed:None}
        while q:
            i,j=q.popleft()
            for u,v in [(i+1,j),(i-1,j),(i,j-1),(i,j+1)]:
                if not (0<=u<x1-x0 and 0<=v<z1-z0 and mask[u,v]) or (u,v) in seen:continue
                if abs(height[i,j]-height[u,v])<=1:
                    seen[u,v]=i,j;q.append((u,v))
        return seen
    reach=trace((sx-x0,sz-z0),valid)
    def target(pos,label,reachable=reach):
        x,y,z=pos
        if (x-x0,z-z0) not in reachable or height[x-x0,z-z0]!=y:
            err.append(('route',label,pos,at(x,y-1,z),at(x,y,z),at(x,y+1,z)))
    for site in atlas['waypoints']:
        target(site['pos'],site['en'])
        x,y,z=site['pos']
        assert all(at(x,Y,z)=='minecraft:air' for Y in (y,y+1))
    for person in atlas['residents']:
        x,y,z=person['pos']
        if not valid[x-x0,z-z0] or height[x-x0,z-z0]!=y:err.append(('spawn',person,at(x,y-1,z)))
    for b in buildings:
        entrance=b['entrances'][0];target(entrance,b['id'])
        assert at(*entrance).endswith('_door')
        for room in b['rooms']:
            label=b['id']+' '+room['use']
            target(room['target'],label)
            x,y,z,X,Y,Z=room['bounds']
            floors=vox[x-x0:X-x0+1,z-z0:Z-z0+1,y+63]
            top=vox[x-x0:X-x0+1,z-z0:Z-z0+1,Y+65]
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
    east=trace((-x0,-z0),valid&near)
    print('furthest X',max(i+x0 for i,j in east))
    target([430,65,0],'East Road',east)
    target([702,93,-32],'Tower path',east)
    point=(702-x0,-32-z0); path=[]
    while point in east:
        i,j=point;path.append([i+x0,int(height[i,j]),j+z0]);point=east[point]
    print('road steps',len(path)-1,'buildings',len(buildings),'rooms',sum(len(b['rooms']) for b in buildings),'errors',len(err))
    for e in err[:40]:print(e)
    assert not err
    Path('build/route.json').write_text(json.dumps(path[::-1]))
    counts=np.bincount(vox.ravel())
    print('placed',int(counts[1:].sum()),'custom',sum(int(n) for n,s in zip(counts,names) if s.startswith('me3a:')))
    np.savez_compressed('build/decoded.npz',vox=vox[:,:,118:180],names=names)

if __name__=='__main__':verify(*read_world(sys.argv[1]))
