"""Safety margins and archive/atlas consistency on the LevelDB decoded by tests/world.py."""
import json,sys,zipfile
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt
a=json.loads(Path('docs/WORLD_ATLAS.json').read_text())
b=json.loads(Path('docs/BUILDING_REGISTER.json').read_text())
x0,z0,_,_=a['bounds']
d=np.load('build/decoded.npz')
vox=d['vox'];names=[s.split(':')[1] for s in d['names']]
def at(x,y,z):
    return names[vox[x-x0,z-z0,y+8]]
with zipfile.ZipFile(sys.argv[1]) as archive:
    lines=archive.read('behavior_packs/ME3A/scripts/route.js').decode().strip().rstrip(';').split(';\n')
    assert [json.loads(row.split(' = ',1)[1]) for row in lines]==[[s['pos'] for s in a['waypoints']],a['residents']]
    for lang in ('ru_RU','en_US'):
        entries=archive.read('resource_packs/ME3A/texts/'+lang+'.lang').decode().splitlines()
        for i,s in enumerate(a['waypoints']):
            assert 'me3a.stop'+str(i)+'='+s[lang[:2]] in entries,(i,s)
east=vox[2272-x0:,848-z0:,60+8:]
hot=np.isin(east,[names.index('lava'),names.index('magma')])
lava=east==names.index('lava')
print('upper basin lava sources',lava.sum(),'hot blocks',hot.sum())
assert lava.sum()>1200
# Also include the deep rift sources, one block below the deck volume above.
deep=vox[2272-x0:,848-z0:,56+8:]
ix,iz,iy=np.where(deep==names.index('lava'))
for dx,dz,dy in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,-1)]:
    adjacent={names[int(q)] for q in np.unique(deep[ix+dx,iz+dz,iy+dy])}
    assert adjacent<=set('stone lava blackstone basalt polished_deepslate magma obsidian deepslate_bricks netherrack red_nether_brick'.split()),adjacent
print('contained sources',len(ix))
assert len(b[:75])==75 and sum(len(q['rooms']) for q in b[:75])==162
for site in a['waypoints'][37:]:
    x,y,z=site['pos']
    for i in (-1,0,1):
        for j in (-1,0,1):
            assert all(at(x+i,Y,z+j)=='air' for Y in (y,y+1)),(site,i,j,at(x+i,y,z+j))
            assert at(x+i,y-1,z+j) not in ('air','water','magma','lava'),site
tests=set()
for k,line in a['paths'].items():
    if k=='osgiliath':continue
    for p in line:
        if p[0]>=2288:tests.add(tuple(p))
for key,line in json.load(open('build/legs.json')).items():
    for x,y,z in line:
        if x>=2288:tests.add((x,y,z))
for x,y,z in tests:
    for i in (-1,0,1):
        for j in (-1,0,1):
            for h in range(y-1,y+2):
                assert at(x+i,h,z+j) not in ('lava','magma'),(x,y,z)
print('road samples clear of nearby heat',len(tests),'3x3 clear landings',len(a['waypoints'])-37)
print('room contents',[(q['id'],len(q['rooms'][0]['furniture']),len(q['rooms'][0]['lights'])) for q in b[75:]])
