"""Small animals from box rigs. Reuses the town atlas swatch convention."""
from residents import piece as P,labels,Path,RP,BP,dump,json,Image,ImageDraw
kinds={
'pony':('Пони Шира','Shire pony',1.14,1.48,'884527','f0bb58'),
'goose':('Речной гусь','River goose',.58,.99,'f7e9ca','e38c31'),
'hare':('Полевой заяц','Meadow hare',.48,.63,'a7805f','fae6c6')}
def bone(name,pivot,*cubes):return dict(name=name,pivot=pivot,cubes=list(cubes))
def rig(key):
    if key=='pony':
        bones=[bone('body',[0,13,0],P([-6,9,-10],[12,11,21],0),P([-4,10,10],[8,8,2],0),
            P([-7,16,-5],[14,4,11],11),P([-5,20,-4],[10,2,9],3),P([-6,21,4],[12,2,2],3),
            P([-7.5,12,1],[2,5,6],3),P([5.5,12,1],[2,5,6],3),P([-2,5,11],[4,14,3],5)),
            bone('head',[0,17,-8],P([-4,14,-13],[8,11,7],0),P([-4,20,-18],[8,7,9],0),
            P([-3,17,-20],[6,5,5],1),P([-2,20,-18.3],[4,6,.5],6),P([-2,21,-10],[4,7,5],5),
            P([-4,26,-14],[2,4,2],0),P([2,26,-14],[2,4,2],0),P([-4.4,22,-16],[9,2,2],5),
            P([-3.3,18,-20.3],[6.6,1,6],3))]
        for x,s in [(-4,'left'),(4,'right')]:
            for z,label in [(-7,'Arm'),(7,'Leg')]:
                bones.append(bone(s+label,[x,11,z],P([x-1.6,2,z-1.6],[3.2,10,3.2],0),P([x-1.8,0,z-2],[3.6,2.4,4],5)))
    elif key=='goose':
        bones=[bone('body',[0,5,0],P([-4,3,-4],[8,6,11],6),P([-3,7,5],[6,3,4],6)),
            bone('head',[0,7,-4],P([-1.5,6,-6],[3,9,3],6),P([-2,13,-8],[4,4,5],6),
            P([-2.2,14,-7],[4.4,1,1],5),P([-1.5,13,-11],[3,1.5,3],2))]
        for x,s in [(-2,'left'),(2,'right')]:
            bones.append(bone(s+'Leg',[x,4,0],P([x-.5,0,0],[1,4,1],2),P([x-1,0,-2],[2,1,3],2)))
            bones.append(bone(s+'Arm',[x*2,8,0],P([x*2-1,4,-2],[2,4,8],8)))
    else:
        bones=[bone('body',[0,4,0],P([-3,2,-3],[6,6,8],0),P([-1,4,5],[2,2,2],6)),
            bone('head',[0,6,-3],P([-2.5,5,-7],[5,5,5],0),P([-2.7,7,-6.5],[5.4,1,1],5),P([-1,5.5,-8],[2,1,1],9))]
        for x,s in [(-2,'left'),(2,'right')]:
            bones[1]['cubes']+=[P([x-1,9,-5],[2,6,1.5],0),P([x-.5,10,-5.1],[1,4,.2],9)]
            bones.append(bone(s+'Leg',[x,5,3],P([x-1.5,0,0],[3,5,4],0),P([x-1,0,-1],[2,1,3],6)))
            bones.append(bone(s+'Arm',[x,4,-2],P([x-.75,0,-3],[1.5,4,2],0)))
    return bones
for key,(ru,en,width,height,base,accent) in kinds.items():
    ident='me3a:'+key
    labels['entity.'+ident+'.name']=[ru,en]
    labels['item.spawn_egg.entity.'+ident+'.name']=['Призвать · '+ru,'Spawn '+en]
    g='geometry.me3a.'+key
    tex=Image.new('RGB',(32,64),'#'+base)
    d=ImageDraw.Draw(tex)
    for i,c in enumerate([base,'b37953',accent,'603627','ce9667','281b19','fff3cf','585760','d6cebc','e19b98','709443','31675e']):
        x,y=i%8*4,32+i//8*4
        d.rectangle((x,y,x+3,y+3),'#'+c)
    tex.save(RP/('textures/entity/'+key+'.png'))
    dump(RP/('models/entity/'+key+'.geo.json'),{'format_version':'1.12.0','minecraft:geometry':[dict(
        description=dict(identifier=g,texture_width=32,texture_height=64,visible_bounds_width=3,visible_bounds_height=3,
                     visible_bounds_offset=[0,1.25,0]),bones=rig(key))]})
    client=json.load(open(RP/'entity/host.entity.json'))
    client['minecraft:client_entity']['description'].update(identifier=ident,geometry=dict(default=g),
        textures=dict(default='textures/entity/'+key),spawn_egg=dict(base_color='#'+base,overlay_color='#'+accent))
    dump(RP/('entity/'+key+'.entity.json'),client)
    ent=json.load(open(BP/'entities/host.json'))['minecraft:entity']
    ent['description']['identifier']=ident
    del ent['events']
    c=ent['components']
    del c['minecraft:interact']
    c['minecraft:type_family']=dict(family=['animal','mob'])
    c['minecraft:collision_box']=dict(width=width,height=height)
    if key=='pony':
        c.update({'minecraft:is_saddled':{},'minecraft:is_tamed':{},'minecraft:input_ground_controlled':{},
                  'minecraft:can_power_jump':{},'minecraft:horse.jump_strength':{'value':.55},
                  'minecraft:behavior.player_ride_tamed':{'priority':1},'minecraft:movement':{'value':.26},
                  'minecraft:rideable':dict(seat_count=1,crouching_skip_interact=True,family_types=['player'],
                       interact_text='action.interact.ride.horse',seats=[{'position':[0,1.21,0]}])})
        del c['minecraft:behavior.random_stroll']
    dump(BP/('entities/'+key+'.json'),{'format_version':'1.21.90','minecraft:entity':ent})
from keepers import register
register(labels)
from southern_cast import register as southern
southern(labels)
dump(Path('build/resident_names.json'),labels)
