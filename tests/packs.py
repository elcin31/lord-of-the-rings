"""Integrity, scoped schema and cross-pack validation on the distributed files."""
import hashlib,io,json,re,uuid,zipfile
from pathlib import Path
from PIL import Image
import numpy as np
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else "dist")
for row in (root/'SHA256SUMS').read_text().splitlines():
    digest,file=row.split()
    assert hashlib.sha256((root/file).read_bytes()).hexdigest()==digest,file
def archive(p):
    with zipfile.ZipFile(p) as z:
        names=z.namelist()
        assert z.testzip()==None and len(names)==len(set(names))
        assert not any(n.startswith('/') or '..' in n.split('/') for n in names)
        return {k:z.read(k) for k in names}
world=archive(root/'MiddleEarth-0.5.0.mcworld')
addon=archive(root/'MiddleEarth-0.5.0.mcaddon')
skin=archive(root/'MiddleEarth-0.5.0-Skins.mcpack')
ids=set()
def check(pack):
    for k,data in pack.items():
        if k.endswith('.json'):json.loads(data)
        if k.endswith('.png'):
            img=Image.open(io.BytesIO(data))
            assert img.format=='PNG' and img.width in (32,64,128,256) and img.height in (32,64,128,256)
            img.verify()
    m=json.loads(pack['manifest.json'])
    for obj in [m['header'],*m['modules']]:
        uid=uuid.UUID(obj['uuid'])
        assert uid not in ids and obj['version']==[0,5,0]
        ids.add(uid)
    assert m['format_version']==(1 if pack is skin else 2)
    if pack is not skin:assert m['header']['min_engine_version']==[1,26,70]
    return m
bp,rp=[archive(io.BytesIO(addon[k+'_pack.mcpack'])) for k in ('behavior','resource')]
bm,rm,sm=map(check,[bp,rp,skin])
for key,pack,manifest in [('behavior',bp,bm),('resource',rp,rm)]:
    folder=key+'_packs/ME3A/'
    assert {k[len(folder):]:d for k,d in world.items() if k.startswith(folder)}==pack
    assert json.loads(world['world_'+key+'_packs.json'])==[dict(pack_id=manifest['header']['uuid'],version=[0,5,0])]
assert bm['dependencies']==[dict(uuid=rm['header']['uuid'],version=rm['header']['version']),
                           dict(module_name='@minecraft/server',version='2.12.0'),dict(module_name='@minecraft/server-ui',version='2.4.0')]
assert bm['modules'][1]['entry'] in bp and 'scripts/route.js' in bp
def strings(pack):
    langs=[]
    for locale in ('ru_RU','en_US'):
        lines=pack['texts/'+locale+'.lang'].decode().splitlines()
        lang=dict(line.split('=',1) for line in lines)
        assert len(lang)==len(lines) and all(lang.values())
        langs.append(lang)
    assert langs[0].keys()==langs[1].keys()
    return langs[0]
loc=strings(rp)
assert all('me3a.local'+str(i) in loc for i in range(42,58))
for filename in ('main.js','route.js','travel.js'):
    assert bp['scripts/'+filename]==Path('packs/behavior_pack/scripts',filename).read_bytes()
assert loc==strings(bp)
assert all('me3a.guide.'+k in loc for k in ('pass','lake','forge','records','mine','bypass','east','pool','harp','hall'))
skloc=strings(skin)
skins=json.loads(skin['skins.json'])
for s in skins['skins']:
    assert s['geometry']=='geometry.humanoid.custom' and s['type']=='free'
    assert 'skin.ME3A.'+s['localization_name'] in skloc
    im=np.asarray(Image.open(io.BytesIO(skin[s['texture']])))
    assert im.shape==(64,64,4)
    for x,y,w,h in [(0,8,32,8),(8,0,16,8),(16,20,24,12),(20,16,16,4),(40,20,16,12),(0,20,16,12),(16,52,16,12),(32,52,16,12),
                    (44,16,8,4),(4,16,8,4),(20,48,8,4),(36,48,8,4)]:
        assert (im[y:y+h,x:x+w,3]==255).all()
    assert (im[:,:,3]==0).any()
geo={}
for k,data in rp.items():
    if not k.endswith('.geo.json'):continue
    for g in json.loads(data)['minecraft:geometry']:
        desc=g['description'];width=desc['texture_width'];height=desc['texture_height']
        assert desc['identifier'] not in geo
        geo[desc['identifier']]=g
        for bone in g['bones']:
            for c in bone['cubes']:
                a,b,d=c['size']
                assert min(a,b,d)>0
                if isinstance(c['uv'],list):
                    u,v=c['uv'];assert u+2*(a+d)<=width and v+b+d<=height
                else:
                    for side in c['uv'].values():
                        u,v=side['uv'];du,dv=side['uv_size']
                        assert 0<=u<=u+du<=width and 0<=v<=v+dv<=height
tex={}
for atlas in ['terrain','item']:
    reg=json.loads(rp['textures/'+atlas+'_texture.json'])['texture_data']
    for k,v in reg.items():
        assert v['textures']+'.png' in rp;tex[k]=v
anims={k:v for path,data in rp.items() if path.startswith('animations/') for k,v in json.loads(data)['animations'].items()}
ctrls=json.loads(rp['animation_controllers/town.json'])['animation_controllers']
renders=json.loads(rp['render_controllers/town.json'])['render_controllers']
entries=set()
for k,data in bp.items():
    if not k.startswith(('blocks/','items/','entities/')):continue
    kind={'blocks':'block','items':'item','entities':'entity'}[k.split('/')[0]]
    definition=json.loads(data)['minecraft:'+kind]
    name=definition['description']['identifier'];key=name.split(':')[1];c=definition['components']
    assert name.startswith('me3a:') and name not in entries
    entries.add(name)
    if kind=='block':
        assert 'tile.'+name+'.name' in loc and name in json.loads(rp['blocks.json'])
        assert c['minecraft:material_instances']['*']['texture'] in tex
        assert c['minecraft:geometry'] in {*geo,'minecraft:geometry.full_block'}
    elif kind=='item':
        assert c['minecraft:display_name']['value'] in loc and c['minecraft:icon'] in tex
        if 'minecraft:wearable' in c:
            ad=json.loads(rp['attachables/'+key+'.json'])['minecraft:attachable']['description']
            assert ad['identifier']==name and ad['render_controllers']==['controller.render.armor']
            im=Image.open(io.BytesIO(rp[ad['textures']['default']+'.png']))
            model=geo[ad['geometry']['default']]
            assert im.size==(64,128)
            slot=c['minecraft:wearable']['slot'].split('.')[-1]
            bones={'head':{'head'},'chest':{'body','leftArm','rightArm'},'legs':{'leftLeg','rightLeg'},'feet':{'leftLeg','rightLeg'}}
            assert {b['name'] for b in model['bones']}==bones[slot]
            for bone in model['bones']:
                assert len(bone['cubes'])>=2
                for box in bone['cubes']:
                    for face in box['uv'].values():
                        u,v=face['uv']
                        assert v>=64 and im.getpixel((u,v))[3]==255
    else:
        assert 'entity.'+name+'.name' in loc and 'item.spawn_egg.entity.'+name+'.name' in loc
        desc=json.loads(rp['entity/'+key+'.entity.json'])['minecraft:client_entity']['description']
        assert desc['identifier']==name
        model=geo[desc['geometry']['default']]
        im=Image.open(io.BytesIO(rp[desc['textures']['default']+'.png']))
        assert im.size==tuple(model['description']['texture_'+k] for k in ('width','height'))
        if key+'.png' in skin:
            assert 'me3a.'+key in loc
            assert np.array_equal(np.array(im)[:64],np.array(Image.open(io.BytesIO(skin[key+'.png']))))
            assert all(len(b['cubes'])>=2 for b in model['bones'])
        assert set(desc['render_controllers'])<=renders.keys()
        assert set(desc['animations'].values())<={*anims,*ctrls}
        for ref in desc['animations'].values():
            if ref in anims:assert anims[ref]['bones'].keys()<={b['name'] for b in model['bones']}
        assert set(desc['scripts']['animate'])<=desc['animations'].keys()
        for ref in desc['scripts']['animate']:
            if desc['animations'][ref] not in ctrls:continue
            ctrl=ctrls[desc['animations'][ref]]
            assert ctrl['initial_state'] in ctrl['states']
            for st in ctrl['states'].values():
                assert set(st['animations'])<=desc['animations'].keys()
                assert all(t.keys()<=ctrl['states'].keys() for t in st['transitions'])
for name in np.load('build/decoded.npz')['names']:
    if name.startswith('me3a:'):assert name in entries
for obj in json.load(open('docs/WORLD_ATLAS.json'))['residents']:
    assert obj['kind'].startswith('minecraft:') or obj['kind'] in entries
print('CRC, SHA256, UUIDs, embedded packs, manifests, registries, skins, UV bounds, localization: OK')
print('files',len(world),len(bp),len(rp),len(skin),'definitions',len(entries),'models',len(geo),'labels',len(loc))

# Compare UUIDs and actual previous resources with the archived prerelease.
previous=Path('checkpoints/0.4.2')
old=archive(previous/'MiddleEarth-0.4.2.mcaddon')
oldskin=archive(previous/'MiddleEarth-0.4.2-Skins.mcpack')
assert len(skins['skins'])==13
assert {k:v for k,v in skin.items() if k!='manifest.json'}=={k:v for k,v in oldskin.items() if k!='manifest.json'}
def uuids(pack):
    m=json.loads(pack['manifest.json'])
    return [v['uuid'] for v in [m['header'],*m['modules']]]
assert uuids(skin)==uuids(oldskin)
for kind,current in [('behavior',bp),('resource',rp)]:
    past=archive(io.BytesIO(old[kind+'_pack.mcpack']))
    assert uuids(past)==uuids(current)
    if kind=='resource':
        for table in ('textures/terrain_texture.json','textures/item_texture.json'):
            new=json.loads(current[table])['texture_data']
            assert all(new[k]==v for k,v in json.loads(past[table])['texture_data'].items())
    for k,data in past.items():
        if k=='textures/item_texture.json':continue
        if k.startswith(('scripts/','texts/')) or k in ('manifest.json','blocks.json','textures/terrain_texture.json'):continue
        assert data==current[k],k
    if kind=='behavior':
        def routes(pack):
            return [json.loads(row.split(' = ',1)[1]) for row in pack['scripts/route.js'].decode().strip().rstrip(';').split(';\n')]
        for oldrows,now in zip(routes(past),routes(current)):assert oldrows==now[:len(oldrows)]
assert sum(k.startswith('attachables/') for k in rp)==10
print('0.4.2 regression: pack and module UUIDs, 13 skins, 10 retained attachables, previous entities, animations, atlas and spawns retained')
print('blocks, items, entities, clips:',*(sum(k.startswith(prefix) for k in bp) for prefix in ('blocks/','items/','entities/')),len(anims))
