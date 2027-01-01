"""Jointed town and travelling NPCs. Player PNGs are read-only inputs."""
import sys,json
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,'src')
from content import dump,BP,RP
from relief import CAST,atlas,rig,SHORT
labels={}
def piece(origin,size,c):
    uv={s:dict(uv=[(c%8)*4,32+(c//8)*4],uv_size=[4,4]) for s in ('up','down','north','south','east','west')}
    return dict(origin=origin,size=size,uv=uv)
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
# The smith's shorter stride and the lighter, slower elven gait use
# distance for the step cycle and life_time only for relaxed breathing.
styles={}
for who,speed,stride,bob in [('dwarf',61,28,.53),('elf',33,23,.21)]:
    styles['animation.me3a.'+who+'_walk']={'loop':True,'animation_length':1,'bones':{
        **{part:{'rotation':[f'math.sin(query.modified_distance_moved * {speed}.0) * {stride*sign}.0',0,0]}
           for part,sign in [('leftLeg',1),('rightLeg',-1),('rightArm',1),('leftArm',-1)]},
        'body':{'position':[0,f'math.abs(math.cos(query.modified_distance_moved * {speed}.0)) * {bob}',0]},
        'head':{'rotation':[f'math.sin(query.modified_distance_moved * {speed*2}.0) * 2.0',0,0]}}}
    styles['animation.me3a.'+who+'_idle']={'loop':True,'animation_length':5,'bones':{
        'head':{'rotation':[f'math.sin(query.life_time * {speed}.0) * 3.0',f'math.sin(query.life_time * {stride}.0) * 9.0',0]},
        'body':{'position':[0,f'math.sin(query.life_time * {speed}.0) * 0.13',0]},
        'rightArm':{'rotation':[0,0,f'math.sin(query.life_time * {speed}.0) * 2.0']}}}
dump(RP/'animations/travellers.animation.json',{'format_version':'1.8.0','animations':styles})
for key,costume in CAST.items():
    (RP/'textures/entity').mkdir(parents=True,exist_ok=True)
    atlas(key).save(RP/('textures/entity/'+key+'.png'))
    labels['entity.me3a:'+key+'.name']=[costume.ru,costume.en]
    labels['item.spawn_egg.entity.me3a:'+key+'.name']=['Призвать · '+costume.ru,'Spawn '+costume.en]
    id='me3a:'+key
    short=key in SHORT
    g='geometry.me3a.'+key
    dump(RP/('models/entity/'+key+'.geo.json'),{'format_version':'1.12.0','minecraft:geometry':[dict(
        description=dict(identifier=g,texture_width=64,texture_height=128,visible_bounds_width=2.5,visible_bounds_height=3,
                     visible_bounds_offset=[0,1.25,0]),bones=rig(key))]})
    desc=dict(identifier=id,materials=dict(default='entity_alphatest'),textures=dict(default='textures/entity/'+key),
              geometry=dict(default=g),animations=dict(idle='animation.me3a.idle',walk='animation.me3a.walk',town='controller.animation.me3a.town'),
              scripts=dict(animate=['town']),render_controllers=['controller.render.me3a.town'],
              spawn_egg=dict(base_color='#'+costume.coat,overlay_color='#'+costume.trim))
    if key in ['dwarf','elf']:
        for clip in ['walk','idle']:desc['animations'][clip]='animation.me3a.'+key+'_'+clip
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
labels['action.interact.me3a_listen']=['Поговорить','Talk']
dump(Path('build/resident_names.json'),labels)
