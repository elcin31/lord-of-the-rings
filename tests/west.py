"""Compare saved chunk metadata, block entities and all subchunks to the western release."""
import zipfile,tempfile,leveldb,struct,json
from pathlib import Path
import numpy as np
with tempfile.TemporaryDirectory(dir="build") as root:
    worlds=[]
    for i,path in enumerate(['releases/0.2.0/MiddleEarth-0.2.0.mcworld','dist/MiddleEarth-0.3.0.mcworld']):
        with zipfile.ZipFile(path) as a:a.extractall(root+'/'+str(i))
        worlds.append(leveldb.LevelDB(root+'/'+str(i)+'/db'))
    changes=[]
    for x in range(-176,1120,16):
        for z in range(-208,240,16):
            prefix=struct.pack('<ii',x//16,z//16)
            for k in [b',',b'+',b'1',b'6']+[struct.pack('<Bb',47,sy) for sy in range(-4,8)]:
                key=prefix+k
                a,b=[d[key] if key in d else None for d in worlds]
                if a!=b:changes.append((x,z,k))
    for d in worlds:d.close()
    joins={(1040,-16),(1040,0),(1056,0),(1072,0),(1088,0),(1104,0),(1104,16)}
    changed={(x,z) for x,z,_ in changes}
    assert changed<=joins,changed-joins
    print('0.2.0 chunks unchanged',2268-len(changed),'eastern road seam',sorted(changed))
data=np.load('build/decoded.npz')
vox,names=data['vox'],data['names']
walk=json.loads(Path('docs/checks/route-0.2.0.json').read_text())
assert len(walk)==1165
for x,y,z in walk:
    floor,feet,head=names[vox[x+176,z+208,y+7:y+10]]
    assert floor not in ('minecraft:air','minecraft:water') and feet in ('minecraft:air','minecraft:short_grass') and head=='minecraft:air'
reg=json.loads(Path('docs/BUILDING_REGISTER.json').read_text())
assert sum(len(b['rooms']) for b in reg[:29])==116
print('previous West route',len(walk)-1,'steps, 116 rooms retained')
