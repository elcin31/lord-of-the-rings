"""Little-endian Bedrock 1.26.70. Coordinates in memory are X,Z,Y, Y starts at -64."""
from collections import defaultdict
from functools import lru_cache
import io, json, struct
from pathlib import Path
import leveldb
import nbtlib as n
import numpy as np

VERSION = "0.4.0"
SEED = 30180912
TITLE = "Middle-earth · The Third Age | Shire – Isengard " + VERSION
SPAWN = [0,65,6]
LO = -64
HI = 128
PROPS = json.loads(Path("src/worldgen/states.json").read_text())
NAMES = []
STATES = []
IDS = {}

def block(name, **states):
    if isinstance(name, (int, np.integer)):
        return name
    identifier = name if ':' in name else 'minecraft:'+name
    defaults = {} if ':' in name else PROPS[name]
    if states.keys() - defaults.keys():
        raise KeyError((name,states))
    values = {**defaults, **states}
    key = identifier,tuple(sorted(values.items()))
    if key not in IDS:
        IDS[key] = len(NAMES)
        NAMES.append(identifier)
        STATES.append(values)
    return IDS[key]

AIR = block('air')
STONE = block('stone')

def nbt(fields):
    stream = io.BytesIO()
    n.File(fields).write(stream,byteorder='little')
    return stream.getvalue()

@lru_cache(None)
def palette(idx):
    fields = {k:{bool:n.Byte,int:n.Int,str:n.String}[type(v)](v) for k,v in STATES[idx].items()}
    return nbt(dict(name=n.String(NAMES[idx]),states=n.Compound(fields),version=n.Int(18168865)))

def metadata(folder):
    flat = dict(biome_id=1,block_layers=[dict(block_name='minecraft:'+name,count=count) for name,count in
                [('bedrock',1),('stone',123),('dirt',4),('grass_block',1)]],
                encoding_version=6,structure_options=None,world_version="version.post_1_18")
    m = {k:n.Int(v) for k,v in dict(GameType=1,Difficulty=0,Generator=2,StorageVersion=10,
        WorldVersion=1,NetworkVersion=2259,SpawnX=SPAWN[0],SpawnY=SPAWN[1],SpawnZ=SPAWN[2],
        spawnradius=0,randomtickspeed=0,NetherScale=8,serverChunkTickRange=4).items()}
    m.update({k:n.Byte(1) for k in ('commandsEnabled','cheatsEnabled','hasBeenLoadedInCreative',
        'keepinventory','showcoordinates','MultiplayerGame','MultiplayerGameIntent','texturePacksRequired')})
    m.update({k:n.Byte(0) for k in ('tntexplodes','dofiretick','domobspawning','mobgriefing','pvp',
        'doweathercycle','dodaylightcycle','ForceGameType','falldamage','firedamage','drowningdamage')})
    m.update(LevelName=n.String(TITLE),RandomSeed=n.Long(SEED),Time=n.Long(2200),currentTick=n.Long(0),
       LastPlayed=n.Long(1796000000),FlatWorldLayers=n.String(json.dumps(flat)),
       MinimumCompatibleClientVersion=n.List[n.Int]([1,26,70,0,0]),lastOpenedWithVersion=n.List[n.Int]([1,26,70,3,0]),
       InventoryVersion=n.String("1.26.70"),worldStartCount=n.Long(4294967294))
    data=nbt(m)
    (folder/'level.dat').write_bytes(struct.pack('<II',10,len(data))+data)
    (folder/'levelname.txt').write_text(TITLE)

def subchunk(section, sy):
    ids, idx = np.unique(section.ravel(), return_inverse=True)
    bits=next(b for b in (1,2,3,4,5,6,8,16) if len(ids)<=1<<b)
    per=32//bits
    words=np.zeros(((4095//per)+1)*per,dtype='<u4')
    words[:4096]=idx
    packed=np.bitwise_or.reduce(words.reshape(-1,per) << (bits*np.arange(per,dtype='<u4')), axis=1)
    return (struct.pack('<BBbB',9,1,sy,bits*2)+packed.astype('<u4').tobytes()+struct.pack('<I',len(ids))
            + b''.join(map(palette,ids)))

def actor(x,y,z,kind,**props):
    return nbt(dict(x=n.Int(x),y=n.Int(y),z=n.Int(z),id=n.String(kind),BlockEntityVersion=n.Int(0),**props))

def sign(text):
    side = n.Compound(dict(Text=n.String(text),FilteredText=n.String(text),TextOwner=n.String(''),
        SignTextColor=n.Int(-16777216),PersistFormatting=n.Byte(1),HideGlowOutline=n.Byte(0),IgnoreLighting=n.Byte(0)))
    return dict(FrontText=side,BackText=side,IsWaxed=n.Byte(1))

class World:
    def __init__(self,bounds):
        self.x0,self.z0,self.x1,self.z1=bounds # half-open
        self.blocks=np.zeros((self.x1-self.x0,self.z1-self.z0,HI-LO),dtype=np.uint16)
        self.biomes=np.ones((self.blocks.shape[0]//16,self.blocks.shape[1]//16),dtype=np.uint32)
        self.actors=defaultdict(dict)
        self.buildings=[]
        self.sites=[]
        self.people=[]
    def put(self,x,y,z,b,**state):
        assert self.x0<=x<self.x1 and self.z0<=z<self.z1 and LO<=y<HI,(x,y,z)
        self.blocks[x-self.x0,z-self.z0,y-LO]=block(b,**state)
    def get(self,x,y,z):
        return self.blocks[x-self.x0,z-self.z0,y-LO]
    def box(self,x,y,z,X,Y,Z,b):
        x,X=sorted((x,X)); z,Z=sorted((z,Z)); y,Y=sorted((y,Y))
        assert self.x0<=x<=X<self.x1 and self.z0<=z<=Z<self.z1 and LO<=y<=Y<HI
        self.blocks[x-self.x0:X-self.x0+1,z-self.z0:Z-self.z0+1,y-LO:Y-LO+1]=block(b)
    def entity(self,x,y,z,kind,**props):
        self.actors[x//16,z//16][x,y,z]=actor(x,y,z,kind,**props)
    def write(self,folder):
        metadata(folder)
        db=leveldb.LevelDB(str(folder/'db'),True)
        common={}
        for i in range(0,self.blocks.shape[0],16):
            for j in range(0,self.blocks.shape[1],16):
                cx,cz=(i+self.x0)//16,(j+self.z0)//16
                if hasattr(self,"regions") and not any(l<=i+self.x0<r and t<=j+self.z0<b for l,t,r,b in self.regions):continue
                key=struct.pack('<ii',cx,cz)
                chunk=self.blocks[i:i+16,j:j+16]
                height=chunk.shape[2]-np.argmax(chunk[:,:,::-1]!=AIR,axis=2)
                biome=struct.pack('<BI',1,self.biomes[i//16,j//16])
                data={key+b'+':height.T.astype('<u2').tobytes()+biome*24,key+b',':b'*',
                      key+b'6':struct.pack('<I',2)}
                if (cx,cz) in self.actors:
                    data[key+b'1']=b''.join(self.actors[cx,cz].values())
                for sy in range(-4,(int(height.max())+15)//16-4):
                    section=chunk[:,:,(sy+4)*16:(sy+5)*16]
                    if not section.any(): continue
                    subkey=key+b'/'+struct.pack('b',sy)
                    if sy<2:
                        cache=(sy,section.tobytes())
                        if cache not in common: common[cache]=subchunk(section,sy)
                        data[subkey]=common[cache]
                    else: data[subkey]=subchunk(section,sy)
                db.putBatch(data)
        db.close(compact=True)
