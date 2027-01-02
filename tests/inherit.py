"""Binary regression across the old play area. Changes confined to named road joins."""
import zipfile,tempfile,leveldb,struct,json,sys
from pathlib import Path
world=Path(sys.argv[1])
atlas=json.load(open('docs/WORLD_ATLAS.json'))
def compare(base,regions,count,joins):
    with tempfile.TemporaryDirectory(dir="build") as root:
        worlds=[]
        for i,path in enumerate([Path('checkpoints',base,'MiddleEarth-'+base+'.mcworld'),world]):
            with zipfile.ZipFile(path) as a:a.extractall(root+'/'+str(i))
            worlds.append(leveldb.LevelDB(root+'/'+str(i)+'/db'))
        chunks={(x,z) for a,b,c,d in atlas['regions'][:regions] for x in range(a,c,16) for z in range(b,d,16)}
        assert len(chunks)==count
        changed=set()
        for x,z in chunks:
            prefix=struct.pack('<ii',x//16,z//16)
            for k in [b',',b'+',b'1',b'6']+[struct.pack('<Bb',47,sy) for sy in range(-4,8)]:
                key=prefix+k
                a,b=[d[key] if key in d else None for d in worlds]
                if a!=b:changed.add((x,z))
        for d in worlds:d.close()
        assert changed<=joins,changed-joins
        print(base,'chunks unchanged',count-len(changed),'edited at joins',sorted(changed))
compare('0.4.1',9,5747,{(x,1504) for x in range(2352,2400,16)})
