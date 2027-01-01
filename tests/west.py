"""Compare saved chunk metadata, block entities and all subchunks to the western release."""
import zipfile,tempfile,leveldb,struct,json,sys
from pathlib import Path
import numpy as np
with tempfile.TemporaryDirectory(dir="build") as root:
    worlds=[]
    for i,path in enumerate(['releases/0.4.0/MiddleEarth-0.4.0.mcworld',sys.argv[1] if len(sys.argv)>1 else "dist/MiddleEarth-0.4.1.mcworld"]):
        with zipfile.ZipFile(path) as a:a.extractall(root+'/'+str(i))
        worlds.append(leveldb.LevelDB(root+'/'+str(i)+'/db'))
    changes=[]
    chunks=[(x,z) for a,b,c,d in json.load(open('docs/WORLD_ATLAS.json'))['regions'][:4]
            for x in range(a,c,16) for z in range(b,d,16)]
    assert len(set(chunks))==4843
    for x,z in chunks:
            prefix=struct.pack('<ii',x//16,z//16)
            for k in [b',',b'+',b'1',b'6']+[struct.pack('<Bb',47,sy) for sy in range(-4,8)]:
                key=prefix+k
                a,b=[d[key] if key in d else None for d in worlds]
                if a!=b:changes.append((x,z,k))
    for d in worlds:d.close()
    joins={(x,992) for x in range(1552,1664,16)}
    changed={(x,z) for x,z,_ in changes}
    assert changed<=joins,changed-joins
    print('0.4.0 chunks unchanged',4843-len(changed),'south road seam',sorted(changed))
data=np.load('build/decoded.npz')
vox,names=data['vox'],data['names']
walk=json.loads(Path('docs/checks/route-0.3.0.json').read_text())
assert len(walk)==1887
for x,y,z in walk:
    floor,feet,head=names[vox[x+176,z+208,y+7:y+10]]
    assert floor not in ('minecraft:air','minecraft:water') and feet in ('minecraft:air','minecraft:short_grass','minecraft:standing_sign') and head=='minecraft:air'
reg=json.loads(Path('docs/BUILDING_REGISTER.json').read_text())
assert sum(len(b['rooms']) for b in reg[:41])==128
print('previous West route',len(walk)-1,'steps, 128 rooms retained')
