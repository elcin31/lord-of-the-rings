"""Original 64×64 classic skins and separate, jointed role-specific entity rigs."""
import sys,json,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageColor
sys.path.insert(0,'src')
from content import dump,BP,RP,SK
data={
# title, hair, cloth, trim, leather, complexion
'gardener':('Садовница','Gardener','532f22','456637','e8bf54','76452f','efbb83'),
'baker':('Пекарь','Baker','8e4829','83392f','ffd288','533327','d5956e'),
'miller':('Мельничиха','Miller','512820','316360','f2c472','6f4022','d49465'),
'host':('Трактирщик','Innkeeper','864631','a56b26','f4db96','4e2c22','ecac82'),
'watch':('Дозорный','Watchman','3b2724','304460','b6c4cf','513426','d69460'),
'smith':('Кузнец','Smith','302323','504345','f2a357','804527','b1704e'),
'merchant':('Торговка','Merchant','351e1c','663554','e7bf6d','502c23','b6764e')}
labels={}
skin_defs=[]
def texture(key,vals):
    ru,en,hair,cloth,trim,belt,skin=vals
    cols=['#'+v for v in (hair,cloth,trim,belt,skin)]+['#2b2023','#ede0bb','#444753','#8f9fa9','#ab5642','#6b7c3e','#467078']
    im=Image.new('RGBA',(64,64));d=ImageDraw.Draw(im);r=random.Random(key)
    def rect(x,y,X,Y,c,shade=0):
        rgb=ImageColor.getrgb(cols[c])
        for a in range(x,X+1):
            for b in range(y,Y+1):
                q=shade+r.randint(-8,8)
                im.putpixel((a,b),tuple(max(0,min(255,p+q)) for p in rgb)+(255,))
    # All six base faces per limb. Outer layers are reserved for hair, cuffs and a jacket.
    rect(8,0,23,7,0);rect(0,8,31,15,0);rect(8,10,15,15,4)
    rect(9,11,10,11,0);rect(13,11,14,11,0)
    for x in (9,13):
        rect(x,12,x+1,12,6);rect(x+1,12,x+1,12,5);rect(x,13,x,13,9,24)
    rect(11,14,12,14,9)
    for x in (5,16):rect(x,11,x+2,13,4,-12)
    rect(40,0,55,7,0,8);rect(32,8,63,9,0,8)
    for x in (32,35,39,40,47,49,53,57,62):rect(x,9,x,10+r.randint(0,2),0,4)
    if key in ['watch','smith','host']:
        rect(40,13,40,14,0);rect(47,13,47,14,0);rect(41,15,46,15,0);rect(42,13,45,13,0,8)
    if key in ['merchant','miller','gardener']:rect(56,10,63,15,0);rect(59,13,60,14,2)
    if key in ['baker','watch','miller']:
        c={'baker':6,'watch':8,'miller':3}[key]
        rect(40,0,55,7,c);rect(32,8,63,9,c);rect(32,9,63,9,2)
    rect(20,16,35,19,1);rect(16,20,39,31,1);rect(20,20,27,20,2)
    rect(23,20,24,21,4);rect(23,22,23,31,2)
    for y in range(22,31,2):rect(24,y,24,y,2)
    for t in range(4):
        rect(20+t,20+t,20+t,20+t,3)
        rect(27-t,20+t,27-t,20+t,3)
    rect(16,28,39,29,3);rect(22,28,25,29,2);rect(23,28,24,28,5)
    rect(16,31,39,31,2,-14)
    for x,y in [(40,16),(32,48),(0,16),(16,48)]:
        arm=x>=32
        rect(x+4,y,x+11,y+3,1 if arm else 3)
        rect(x,y+4,x+15,y+15,1 if arm else 3)
        rect(x,y+12,x+15,y+15,4 if arm or key in ('gardener','baker','miller','host') else 5)
        rect(x,y+11,x+15,y+11,2 if arm else 0)
        if arm:rect(x,y+5,x+15,y+5,2)
        else:rect(x,y+4,x+15,y+5,1)
    if key in ['baker','smith','host']:
        rect(21,38,26,47,6 if key!='smith' else 3)
        rect(21,43,26,43,3);rect(22,45,25,46,1)
    else:
        rect(20,36,20,47,2);rect(27,36,27,47,2);rect(32,36,39,47,1,-17)
        for t in range(3):rect(33+t,39+t,38-t,39+t,2)
    # Accessory swatches use an unwrapped transparent corner of the NPC atlas only.
    im.save(SK/(key+'.png'))
    for i in range(12):rect((i%8)*4,32+i//8*4,(i%8)*4+3,35+i//8*4,i)
    (RP/'textures/entity').mkdir(parents=True,exist_ok=True)
    im.save(RP/('textures/entity/'+key+'.png'))
    skin_defs.append(dict(localization_name=key,geometry='geometry.humanoid.custom',texture=key+'.png',type='free'))
    labels['entity.me3a:'+key+'.name']=[ru,en]
    labels['item.spawn_egg.entity.me3a:'+key+'.name']=['Призвать · '+ru,'Spawn '+en]

def piece(origin,size,c):
    uv={s:dict(uv=[(c%8)*4,32+(c//8)*4],uv_size=[4,4]) for s in ('up','down','north','south','east','west')}
    return dict(origin=origin,size=size,uv=uv)
def rig(key):
    short=key in ('gardener','baker','miller','host')
    leg=8 if short else 12
    torso=10 if short else 12
    edge=leg+torso
    bones=[dict(name='body',pivot=[0,leg,0],cubes=[dict(origin=[-4,leg,-2],size=[8,torso,4],uv=[16,16])]),
           dict(name='head',pivot=[0,edge,0],cubes=[dict(origin=[-4,edge,-4],size=[8,8,8],uv=[0,0]),
                   dict(origin=[-4,edge,-4],size=[8,8,8],uv=[32,0],inflate=.25)])]
    for s,side in [(1,'left'),(-1,'right')]:
        bones.append(dict(name=side+'Leg',pivot=[2*s,leg,0],cubes=[dict(origin=[2*s-2,0,-2],size=[4,leg,4],uv=[16,48] if s==1 else [0,16])]))
        bones.append(dict(name=side+'Arm',pivot=[5*s,edge-2,0],cubes=[dict(origin=[6*s-2,leg,-2],size=[4,torso,4],uv=[32,48] if s==1 else [40,16])]))
        if short:bones[-2]['cubes'].append(piece([s*2-2,0,-3],[4,2,5],4))
        if key in ('smith','watch'):bones[-1]['cubes'].append(piece([s*6-2.25,edge-3,-2.4],[4.5,3.3,4.8],8))
    coat=bones[0]['cubes'];hair=bones[1]['cubes']
    coat.extend([piece([-4.15,leg+2,-2.3],[8.3,1.3,4.6],3),piece([-.9,leg+2,-2.6],[1.8,1.3,.5],2)])
    if key=='gardener':
        hair.extend([piece([-6,edge+6,-6],[12,1,12],2),piece([-3,edge+7,-3],[6,3,6],10)])
        coat.append(piece([-3,leg+2,2],[6,6,3],3))
    if key=='baker':hair.append(piece([-4.4,edge+7,-4.4],[8.8,3,8.8],6))
    if key=='miller':hair.extend([piece([-5,edge+5,-5],[10,2,10],11),piece([2,edge-3,3],[2,8,2],0)])
    if key in ('host','baker','smith'):coat.append(piece([-3,leg-1,-2.4],[6,torso-1,.55],6 if key!='smith' else 3))
    if key=='host':hair.append(piece([-3,edge-1,-4.4],[6,2,1],0))
    if key=='merchant':
        coat.append(piece([-4,leg-4,2],[8,torso+4,1],1))
        hair.extend([piece([-5,edge+6,-5],[10,2,10],1),piece([-1,edge+6,-5.2],[2,2,1],2)])
    if key=='watch':hair.extend([piece([-4.6,edge+5.5,-4.6],[9.2,3,9.2],7),piece([-.5,edge+6,-5],[1,4,10],2)])
    if key=='smith':hair.extend([piece([-3,edge-2,-4.4],[6,3,1],0),piece([-2,edge-3,-4.5],[4,2,1],0)])
    return bones
walk={'loop':True,'animation_length':1,'bones':{}}
for bone,coef in [('leftLeg',1),('rightLeg',-1),('rightArm',1),('leftArm',-1)]:
    walk['bones'][bone]={'rotation':['math.sin(query.modified_distance_moved * 42.0) * '+str(32*coef)+'.0',0,0]}
dump(RP/'animations/town.animation.json',{'format_version':'1.8.0','animations':{
    'animation.me3a.walk':walk,'animation.me3a.idle':{'loop':True,'animation_length':4,'bones':{
       'head':{'rotation':['math.sin(query.life_time*72.0)*3.0','math.sin(query.life_time*32.0)*12.0',0]},
       'body':{'position':[0,'math.sin(query.life_time*90.0)*0.12',0]}}}}})
dump(RP/'animation_controllers/town.json',{'format_version':'1.10.0','animation_controllers':{
    'controller.animation.me3a.town':{'initial_state':'idle','states':{
    'idle':{'animations':['idle'],'transitions':[{'walk':'query.modified_move_speed > 0.02'}],'blend_transition':.25},
    'walk':{'animations':['walk'],'transitions':[{'idle':'query.modified_move_speed <= 0.02'}],'blend_transition':.25}}}}})
dump(RP/'render_controllers/town.json',{'format_version':'1.8.0','render_controllers':{
    'controller.render.me3a.town':dict(geometry='Geometry.default',materials=[{'*':'Material.default'}],textures=['Texture.default'])}})
for key,vals in data.items():
    texture(key,vals)
    id='me3a:'+key
    short=key in ('gardener','baker','miller','host')
    g='geometry.me3a.'+key
    dump(RP/('models/entity/'+key+'.geo.json'),{'format_version':'1.12.0','minecraft:geometry':[dict(
        description=dict(identifier=g,texture_width=64,texture_height=64,visible_bounds_width=2.5,visible_bounds_height=3,
                     visible_bounds_offset=[0,1.25,0]),bones=rig(key))]})
    desc=dict(identifier=id,materials=dict(default='entity_alphatest'),textures=dict(default='textures/entity/'+key),
              geometry=dict(default=g),animations=dict(idle='animation.me3a.idle',walk='animation.me3a.walk',town='controller.animation.me3a.town'),
              scripts=dict(animate=['town']),render_controllers=['controller.render.me3a.town'],
              spawn_egg=dict(base_color='#'+vals[3],overlay_color='#'+vals[4]))
    dump(RP/('entity/'+key+'.entity.json'),{'format_version':'1.10.0','minecraft:client_entity':dict(description=desc)})
    comp={'type_family':{'family':['me3a_townsfolk','mob']},'collision_box':{'width':.62,'height':1.62 if short else 1.94},
      'health':{'value':24,'max':24},'physics':{},'persistent':{},'nameable':{'always_show':False},
      'pushable':{'is_pushable':False,'is_pushable_by_piston':False},'movement':{'value':.18 if short else .22},
      'movement.basic':{},'navigation.walk':{'avoid_water':True,'can_path_over_water':False},
      'jump.static':{},'behavior.float':{'priority':0},'behavior.look_at_player':{'priority':1,'look_distance':5,'probability':.06},
      'behavior.random_stroll':{'priority':4,'speed_multiplier':.55,'interval':130,'xz_dist':4,'y_dist':1},
      'behavior.random_look_around':{'priority':6},'damage_sensor':{'triggers':[{'cause':'all','deals_damage':'no'}]},
      'interact':{'interactions':[{'interact_text':'action.interact.me3a_listen','on_interact':{'event':'me3a:greet','target':'self'}}]}}
    dump(BP/('entities/'+key+'.json'),{'format_version':'1.21.90','minecraft:entity':dict(
        description=dict(identifier=id,is_spawnable=True,is_summonable=True,is_experimental=False),
        components={'minecraft:'+k:v for k,v in comp.items()},events={'me3a:greet':{}})})
dump(SK/'skins.json',dict(serialize_name='ME3A',localization_name='ME3A',skins=skin_defs))
for idx,lang in enumerate(['ru_RU','en_US']):
    (SK/'texts').mkdir(exist_ok=True)
    lines=['skinpack.ME3A='+['Путники Эриадора','Travellers of Eriador'][idx]]
    lines+=['skin.ME3A.'+k+'='+vals[idx] for k,vals in data.items()]
    (SK/'texts'/(lang+'.lang')).write_text('\n'.join(lines)+'\n')
dump(SK/'texts/languages.json',['en_US','ru_RU'])
labels['action.interact.me3a_listen']=['Поговорить','Talk']
dump(Path('build/resident_names.json'),labels)
