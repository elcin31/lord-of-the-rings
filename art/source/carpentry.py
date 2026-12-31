"""Small-scale joinery. UV swatches for solid wood, brass, linen, glaze and plants."""
from PIL import Image,ImageDraw,ImageColor
from pathlib import Path
import random,sys,json
sys.path.insert(0,'src')
from content import dump,RP,BP,SK,manifests
manifests()
TOOLS=['#744526','#ae6e3c','#eebc59','#435931','#8d2e31','#e5d8aa','#8ca7a5','#344e4f',
       '#e8a12c','#aa572a','#d98b91','#274731','#dcd5c7','#71933d','#452924','#785386']
def grain(col,r):
    return tuple(max(0,min(255,c+r)) for c in ImageColor.getrgb(col))
def sprite():
    img=Image.new('RGB',(32,32))
    r=random.Random(3018)
    for y in range(32):
        for x in range(32):img.putpixel((x,y),grain(TOOLS[x//8+y//8*4],r.randint(-9,9)+(4 if y%8==0 else 0)))
    return img
def cube(x,y,z,X,Y,Z,c):
    uv={s:dict(uv=[8*(c%4),8*(c//4)],uv_size=[8,8]) for s in ('up','down','north','south','east','west')}
    return dict(origin=[x-8,y,z-8],size=[X-x,Y-y,Z-z],uv=uv)
def geo(identifier,cubes):
    return {'format_version':'1.12.0','minecraft:geometry':[dict(description=dict(identifier=identifier,texture_width=32,texture_height=32,
           visible_bounds_width=2,visible_bounds_height=2,visible_bounds_offset=[0,0.5,0]),bones=[dict(name='base',pivot=[0,0,0],cubes=cubes)])]}
materials={}
labels={}
def add(key,ru,en,parts=None,height=16,light=0):
    name='me3a:'+key
    labels['tile.'+name+'.name']=[ru,en]
    components={'minecraft:material_instances':{'*':dict(texture='me3a_'+(key if not parts else 'craft'),render_method='opaque')},
       'minecraft:geometry':'minecraft:geometry.full_block','minecraft:destructible_by_mining':dict(seconds_to_destroy=.6),
       'minecraft:light_emission':light,'minecraft:map_color': '#a2673b'}
    if parts:
        code='geometry.me3a.'+key
        dump(RP/'models/blocks'/(key+'.geo.json'),geo(code,parts))
        components['minecraft:geometry']=code
        for kind in ['collision','selection']:
            components['minecraft:'+kind+'_box']=dict(origin=[-8,0,-8],size=[16,max(1,height),16]) if height or kind=='selection' else False
        components['minecraft:light_dampening']=0
    dump(BP/'blocks'/(key+'.json'),{'format_version':'1.21.90','minecraft:block':dict(description=dict(identifier=name,
        menu_category=dict(category='construction')),components=components)})
def save(key,img):
    p='textures/blocks/'+key
    materials['me3a_'+key]={'textures':p}
    (RP/'textures/blocks').mkdir(exist_ok=True,parents=True)
    img.save(RP/(p+'.png'))
save('craft',sprite())
for key,ru,en in [('greenwood','Дуб под зелёным лаком','Lacquered oak'),('star_tile','Розетка Воды','Water rosette'),('hearth','Огонь в камине','Ember grate')]:
    img=sprite();d=ImageDraw.Draw(img);r=random.Random(32)
    for y in range(32):
        for x in range(32):
            img.putpixel((x,y),grain('#225539' if key=='greenwood' else '#824925',r.randint(-9,9)+[13,-14,-8,3,7,-4,-1,6][x%8]))
    if key=='hearth':
        d.rectangle((3,4,28,30),'#2d1f24')
        for x in range(6,28,4):
            h=r.randint(7,19)
            d.polygon([(x-3,26),(x,h),(x+3,24),(x+3,28),(x,29)],'#e65523')
            d.polygon([(x-2,27),(x+1,h+5),(x+2,28)],'#ffcc4a')
        for k in (3,15,27):
            d.line((k,0,k+4,3),'#452b2b',2)
            d.line((0,k,3,k+3),'#452b2b',2)
        d.rectangle((3,26,28,27),'#403136')
    else:
        d.rectangle((1,1,30,30),outline='#472c1c')
        d.rectangle((2,2,29,29),outline='#bf8435')
        if key=='star_tile':
            d.ellipse((4,4,27,27),'#204432','#f0b850')
            d.polygon([(16,5),(18,13),(26,16),(18,18),(16,26),(13,18),(5,16),(13,13)],'#ffcc60')
            d.rectangle((14,14,17,17),'#fff3b6')
        else:
            for y in (4,26):d.rectangle((4,y,6,y+1),'#dca44b')
    save(key,img);add(key,ru,en,light=14 if key=='hearth' else 0)
C=cube
table=[C(0,8,0,16,10,16,1)]+[C(x,0,z,x+2,8,z+2,0) for x in (1,13) for z in (1,13)]
add('tea_table','Стол для чая','Tea service',table+[C(2,10,4,14,11,12,5),C(4,11,6,9,15,10,7),C(5,15,7,8,16,9,2),
    C(2,13,7,4,14,9,7),C(10,11,5,13,13,8,6),C(11,11,9,13,13,11,6)],10)
add('pie_table','Пирог с яблоками','Apple pie table',table+[C(3,10,1,13,11,15,5),C(3,11,3,13,13,13,9),C(4,13,4,12,14,12,8)]+
    [C(x,14,4,x+1,15,12,2) for x in (5,8,11)],10)
add('ottoman','Бархатная банкетка','Velvet stool',table[1:]+[C(1,6,1,15,9,15,4),C(1,8,1,15,9,15,2),C(2,9,2,14,10,14,4)],9)
add('runner','Дорожка с вышивкой','Embroidered runner',[C(0,0,0,16,.5,16,3),C(1,.5,0,2,.75,16,2),C(14,.5,0,15,.75,16,2),
   C(6,.5,6,10,.75,10,5),C(7,.5,3,9,.75,6,2),C(7,.5,10,9,.75,13,2)],0)
pot=[C(4,0,4,12,6,12,9),C(3,5,3,13,7,13,1),C(4,7,4,12,8,12,14)]
stems=sum(([C(x,7,z,x+1,y,z+1,3),C(x-1,y-2,z-1,x+2,y,z+2,c)] for x,z,y,c in [(4,9,12,10),(8,6,16,5),(11,10,14,15),(9,8,11,13)]),[])
add('herbs','Душистые травы','Pot of herbs',pot+stems,7)
add('planter','Ящик с мальвами','Hollyhocks',[C(0,0,2,16,7,14,0),C(0,5,1,16,7,15,1),C(1,7,2,15,9,14,3)]+stems,8)
add('pottery','Кувшин и миска','Pitcher and bowl',[C(2,0,4,9,8,11,7),C(3,8,5,8,11,10,6),C(2,11,4,9,12,11,2),
    C(9,4,6,11,8,9,6),C(9,0,10,15,3,15,5),C(10,3,11,14,4,14,8)],8)
add('umbrella','Трости у двери','Walking sticks',pot+[C(5,5,6,7,15,8,0),C(5,14,6,10,16,8,2),C(9,6,9,11,14,11,1)],8)
add('millstone','Мельничный жёрнов','Quern',[C(2,0,2,14,5,14,7),C(1,5,1,15,10,15,6),C(6,10,6,10,14,10,0),
    C(7,13,7,16,15,9,1)],10)
# Seven carved sections around the real hinged 1x2 opening. Symmetric front/back relief.
for u,h,part in [(-1,1,'sw'),(1,1,'se'),(-1,2,'w'),(1,2,'e'),(-1,3,'nw'),(1,3,'ne'),(0,3,'n')]:
    parts=[]
    for j in range(8):
        dy=h-2+(j-3.5)/8
        runs=[]
        for k in range(8):
            dx=u+(k-3.5)/8
            radius=(dx*dx+dy*dy)**.5
            m=11 if radius<1.26 else 2 if radius<1.36 else 0 if radius<1.56 else 1
            if runs and runs[-1][1]==m:continue
            runs.append((k,m))
        runs.append((8,-1))
        for (start,m),(end,_) in zip(runs,runs[1:]):
            bevel={0:0,1:2,2:.5,11:1.75}[m]
            parts.append(C(start*2,j*2,bevel,end*2,j*2+2,16-bevel,m))
    add('arch_'+part,'Круглый наличник · '+part.upper(),'Round surround · '+part.upper(),parts)
add('bench','Садовая скамья','Garden bench',table[1:]+[C(0,6,0,16,9,16,0),C(0,9,1,16,11,15,4),
      C(0,8,13,16,16,16,1),C(0,12,12,16,15,14,4)],10)
add('folio','Книги и свеча','Books and taper',[C(1,0,3,11,2,13,4),C(3,2,1,10,5,12,3),
      C(1,5,4,12,7,14,0),C(2,7,5,11,8,13,5),C(12,0,7,16,2,11,2),C(13,2,8,15,11,10,5),C(13,11,8,15,14,10,8)],7,10)
dump(RP/'textures/terrain_texture.json' ,dict(resource_pack_name='ME3A',texture_name='atlas.terrain',padding=8,num_mip_levels=4,texture_data=materials))
dump(RP/'blocks.json',{'format_version':'1.19.30',**{'me3a:'+p.stem:{'sound':'wood'} for p in (BP/'blocks').glob('*.json')}})
dump(Path('build/block_names.json'),labels)
icon=Image.open(RP/'textures/blocks/star_tile.png').resize((256,256),Image.Resampling.NEAREST)
for pack in [RP,BP,SK]:icon.save(pack/'pack_icon.png')
icon.save('build/world_icon.jpeg',quality=97)
