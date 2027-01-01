"""Original eastern NPCs, a harmless lamp beetle and an opt-in sparring beast."""
import json
from dataclasses import replace
from PIL import Image
from content import dump,RP,BP
from tailor import Painter,colors
from relief import CAST,atlas,rig,add

def write(key,template,names,shade,trim,bones,tex,labels,clips=None):
    kind='me3a:'+key
    labels['entity.'+kind+'.name']=list(names)
    labels['item.spawn_egg.entity.'+kind+'.name']=['Призвать · '+names[0],'Spawn '+names[1]]
    model='geometry.me3a.'+key
    dump(RP/('models/entity/'+key+'.geo.json'),{'format_version':'1.12.0','minecraft:geometry':[dict(
        description=dict(identifier=model,texture_width=tex.width,texture_height=tex.height,
            visible_bounds_width=3,visible_bounds_height=3,visible_bounds_offset=[0,1.3,0]),bones=bones)]})
    tex.save(RP/('textures/entity/'+key+'.png'))
    client=json.loads((RP/f'entity/{template}.entity.json').read_text())
    d=client['minecraft:client_entity']['description']
    d.update(identifier=kind,geometry=dict(default=model),textures=dict(default='textures/entity/'+key),
             spawn_egg=dict(base_color='#'+shade,overlay_color='#'+trim))
    if clips:
        d['animations']={alias:'animation.me3a.'+key+'_'+alias for alias in clips}
        d['scripts']['animate']=['idle','walk']
        dump(RP/f'animations/{key}.animation.json',dict(format_version='1.8.0',animations={
            d['animations'][alias]:dict(loop=True,animation_length=1,bones=pose) for alias,pose in clips.items()}))
    dump(RP/f'entity/{key}.entity.json',client)
    bp=json.loads((BP/f'entities/{template}.json').read_text())
    bp['minecraft:entity']['description']['identifier']=kind
    return bp

def person(key,base,c,names,labels):
    bones=rig(base)
    tex=atlas(base,c)
    painter=Painter(base);painter.c=c;painter.pal=colors(c)
    tex.paste(painter.create(),(0,0))
    head=bones[1]['cubes'];body=bones[0]['cubes']
    if key=='goldwarden':
        # High amber diadem and a train with five individual leaves.
        add(head,0,31,-4.85,9.7,.98,9.7,'g',2)
        for i in range(-3,4):
            add(head,1.27*i,31.9,-4.87,1.18,1.18+(3-abs(i))*.7,1,'g',3)
            add(head,1.27*i,32.35+(3-abs(i))*.7,-4.99,.64,.65,.53,'u',3)
        for i in range(-2,3):
            add(body,i*1.82,3+abs(i),3.7,1.86,14-abs(i),.84,'a',3-i%2)
            add(body,i*1.82,3+abs(i),4.4,1.84,.82,.39,'g',3)
        for s in (-1,1):
            add(body,s*2.52,6,-2.61,2.4,9,.5,'a',2)
            add(body,s*2.52,6,-2.95,2.49,.91,.58,'g',3)
    else:
        add(head,0,24,-4.86,9.72,2.7,9.72,'m',1)
        add(head,0,26.61,-4.26,8.52,1,8.52,'l',2)
        add(head,0,23.72,-5.27,10.1,.77,10.55,'g',2)
        add(head,0,23.89,-5.98,3.5,2.92,1.44,'b',2)
        add(head,0,24.41,-6.27,2.37,1.98,.83,'u',3)
        add(body,0,9,2.04,7.52,7,3.15,'l',1)
        for i in (-2,0,2):add(body,i,8.47,5.08,1.52,8.11,1.42,'m',2)
        add(body,0,10,5.98,7.59,1.53,.81,'g',2)
    bp=write(key,base,names,c.coat,c.trim,bones,tex,labels)
    bp['minecraft:entity']['components']['minecraft:behavior.random_stroll']['xz_dist']=2
    dump(BP/f'entities/{key}.json',bp)

def shell(key,labels):
    big=key=='geode'
    k=1 if big else .49
    tex=Image.new('RGBA',(64,128))
    source=atlas('dwarf' if big else 'elf')
    tex.paste(source.crop((0,64,64,128)),(0,64))
    bones=[];idle={};walk={}
    def bone(name,x,y,z):
        cubes=[]
        bones.append(dict(name=name,pivot=[x*k,y*k,z*k],cubes=cubes))
        def block(cx,y,z,w,h,d,m,t):
            add(cubes,cx*k,y*k,z*k,w*k,h*k,d*k,m,t)
        return block
    box=bone('shell',0,8,1)
    box(0,4,-7,14,7,17,'i',1)
    for i in range(4):
        box(0,7,i*4-6,16-abs(i-1)*2,6-abs(i-1),3.85,'m' if big else 'v',1+i%2)
        for s in (-1,1):box(s*(6-abs(i-1)),8,i*4-6,2,4,3.94,'g',2)
    for i in (-1,0,1):
        for j in (0,1):
            hh=10-abs(i)*4-2*j
            box(i*3.5,10,4*j-2,2.7,hh,3,'u' if big else 'g',2)
            box(i*3.5,10+hh,4*j-1.6,1.46,1.76,1.97,'n',3)
    idle['shell']=dict(position=[0,'math.sin(query.life_time*151.0)*0.22',0])
    head=bone('mask',0,7,-6)
    head(0,4,-11,11,6,6,'m' if big else 'a',1)
    for s in (-1,1):
        head(3*s,7,-11.5,3,1.45,1.2,'g' if big else 'u',3)
        head(4*s,3,-14,2,2,5,'n',2)
        head(3*s,2,-14,1.5,1.5,2,'m',2)
        for i in range(3):
            name=('right' if s<0 else 'left')+str(i)
            z=i*5-5
            leg=bone(name,6*s,7,z)
            leg(8*s,5,z,6,3,2,'l' if big else 'a',2)
            leg(11*s,1,z,2.5,6,2.5,'m',1)
            leg(11*s,0,z-1,2.5,1.63,3.65,'g',2)
            walk[name]=dict(rotation=[f'math.sin(query.modified_distance_moved*88.0)*{s*(29 if i%2 else -29)}.0',0,0])
    idle['mask']=dict(rotation=['math.sin(query.life_time*90.0)*4.0',0,0])
    if big:idle['mask']['rotation'][0]='math.sin(query.life_time*90.0)*4.0 - query.is_angry*8.0'
    bp=write(key,'hare',('Кристальный панцирник','Crystal carapace') if big else ('Жук-фонарик','Lantern beetle'),
             '234965','ebc552',bones,tex,labels,dict(idle=idle,walk=walk))
    c=bp['minecraft:entity']['components']
    c['minecraft:collision_box']=dict(width=1.36*k,height=1.24*k)
    c['minecraft:movement']['value']=.26 if big else .13
    c['minecraft:behavior.random_stroll'].update(interval=55,xz_dist=3)
    if big:
        del c['minecraft:damage_sensor']
        c['minecraft:type_family']=dict(family=['me3a_sentinel','mob'])
        c['minecraft:health']=dict(value=32,max=32)
        c['minecraft:attack']=dict(damage=3)
        c['minecraft:behavior.nearest_attackable_target']=dict(priority=1,must_see=True,reselect_targets=True,
            entity_types=[dict(filters=dict(test='has_tag',subject='other',value='me3a_trial'),max_dist=14)])
        c['minecraft:behavior.melee_attack']=dict(priority=2,speed_multiplier=1.16,track_target=True)
        c['minecraft:behavior.look_at_player']['priority']=5
        c['minecraft:timer']={'looping':False,'time':90,'time_down_event':{'event':'me3a:rest','target':'self'}}
        bp['minecraft:entity']['component_groups']={'me3a:gone':{'minecraft:instant_despawn':{}}}
        bp['minecraft:entity']['events']={'me3a:rest':{'add':{'component_groups':['me3a:gone']}}}
    dump(BP/f'entities/{key}.json',bp)

def register(labels):
    person('goldwarden','elf',replace(CAST['elf'],hair='542925',skin='bf7645',eye='84b9a2',coat='144c43',
        lining='ae6821',sleeve='e5bd70',trim='ffe182',trousers='076051'),('Хранительница рощи','Grove warden'),labels)
    person('orekeeper','dwarf',replace(CAST['dwarf'],hair='776259',skin='c18b5f',trim='d88c42',coat='2f4d57',
        sleeve='465464',lining='295e62'),('Смотритель копей','Mine steward'),labels)
    labels['me3a.goldwarden']=['На западной площадке слышна арфа. К югу от неё растят травы для красок.',
                               'Listen for the harp on the west terrace. We grow dye herbs to its south.']
    labels['me3a.orekeeper']=['За голубой жилой на западной стене ищите тайник.',
                              'Look for a cache behind the blue vein in the west wall.']
    for key in ('geode','lamp_beetle'):shell(key,labels)
