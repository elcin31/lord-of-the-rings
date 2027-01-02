"""Burl, the horse guard and the dyer. Sixteenths of a block."""
from keepers import write
from relief import add,atlas,CAST,equipment,rig,mantle
from tailor import Painter,colors
from content import dump,BP,RP
from dataclasses import replace
import json

def register(labels):
    bones=[];idle={};walk={}
    def joint(name,x,y,z):
        boxes=[]
        bones.append(dict(name=name,pivot=[x,y,z],cubes=boxes))
        def put(*params):add(boxes,*params)
        return put
    # Unequal arches of heartwood, knotted face and split root fingers.
    trunk=joint('heart',0,21,0)
    trunk(0,17,-5,15,24,11,'b',2)
    for i in range(-3,4):
        trunk(i*2.35,15+abs(i),-6.1-(i%2),2.6,26-abs(i),13,'l' if i%2 else 'b',1+i%3)
        trunk(i*2.35,34+abs(i),-7,2.9,6,14,'a',1+i%3)
    for i in (-1,1):
        for j in range(4):trunk(i*(1.4+j*1.6),27+j,-7.75,2.1,2,2,'g',2)
    crown=joint('crown',0,39,0)
    crown(0,38,-6,16,14,13,'b',3)
    for i in (-1,1):
        crown(i*4.4,44,-7.8,4.6,3,2,'i',1)
        crown(i*4,44.3,-8.1,2.8,1.7,1,'g',3)
        crown(i*4,47,-8.4,7.2,2,3,'b',1)
        for j in range(4):
            crown(i*(5.6+1.7*j),48+j*2,-2+j,3,5,4,'l',1+j%2)
            crown(i*(6+j*2),52+j*2,-5+j,6,3+(j%3),8,'a' if j%2 else 'v',j%3)
    crown(0,41,-9.6,3,6,4,'l',2)
    for i in range(-3,4):
        crown(i*1.95,30+abs(i)*2,-8,2,10-abs(i),2,'a' if i%2 else 'v',2)
        crown(i*2,50,-5,3.6,4+i%3,11,'a',i%3)
    idle['crown']=dict(rotation=['math.sin(query.life_time * 38.0) * 4.0','math.cos(query.life_time * 22.0) * 13.0',0])
    idle['heart']=dict(position=[0,'math.sin(query.life_time * 65.0) * 0.4',0])
    for s,side in [(1,'left'),(-1,'right')]:
        for limb in ('leg','arm'):
            name=side+limb
            arm=limb=='arm';x=(11 if arm else 5)*s;y=36 if arm else 19
            put=joint(name,x,y,0)
            for i in range(4):
                put(x+s*i*.94,y-4-i*4,-3+i%2,6,6,6,'b' if i%2 else 'l',1+i%3)
            if arm:
                put(x,y,-4.5,10,4,10,'a',3)
                for j in range(4):put(x+(j-1)*s*1.8,y-22+j%2,-4+1.55*j,2.3,7,2.4,'b',2)
            else:
                for j in range(3):put(x+(j+1)*s,0,-6+j,3,4+j,10,'l',j)
            walk[name]=dict(rotation=[f'math.sin(query.modified_distance_moved * 41.0) * {s*(-14 if arm else 21)}.0',0,0])
    c=replace(CAST['elf'],coat='416236',lining='91a842',boots='674025',trim='ffbf3e')
    bp=write('rowanheart','elf',('Энт старой переправы','Ford elder'),c.coat,c.trim,bones,atlas('elf',c),labels,dict(idle=idle,walk=walk))
    comp=bp['minecraft:entity']['components']
    comp['minecraft:collision_box']=dict(width=1.36,height=3.72)
    comp['minecraft:movement']['value']=.115
    comp['minecraft:behavior.random_stroll'].update(xz_dist=3,y_dist=1,interval=42)
    comp['minecraft:health']=dict(value=70,max=70)
    dump(BP/'entities/rowanheart.json',bp)
    path=RP/'models/entity/rowanheart.geo.json'
    obj=json.loads(path.read_text())
    obj['minecraft:geometry'][0]['description'].update(visible_bounds_height=5,visible_bounds_width=4,visible_bounds_offset=[0,2,0])
    dump(path,obj)
    labels['me3a.rowanheart']=['Я помню корни тех камней. Ищи старый круг на западе, за тремя лампами.','The roots remember those stones. Follow the western lamps to the old circle.']
    for key,base,title,en,green,hem,hair in [
        ('rider','watch','Всадник Марки','Rider of the Mark','285538','284526','c89446'),
        ('weaver','merchant','Мастерица Эдораса','Dyer of Edoras','853738','214f52','ad692f')]:
        c=replace(CAST[base],coat=green,lining=hem,hair=hair,trim='eab557',sleeve='dbbd88')
        tex=atlas(base,c);painter=Painter(base);painter.c=c;painter.pal=colors(c)
        tex.paste(painter.create(),(0,0))
        bones=rig(base)
        body,head=[b['cubes'] for b in bones[:2]]
        if key=='rider':
            head.extend(equipment('horse_crest')[0]['cubes'])
            mantle(body,{1:bones[3]['cubes'],-1:bones[5]['cubes']},24,17)
            for i in range(5):add(body,3-i*1.44,15+i*1.44,-3,1.68,1.99,1,'l',2)
        else:
            for i in range(6):
                add(head,-3.5+i%2,27-i*1.56,4.1,2.56,1.85,2.21,'h',3-i%2)
                add(body,0,9+i*1.4,-2.61,8-i*.8,1.56,.86,'v' if i else 'g',2)
            add(head,0,29,-4.6,9.21,1.28,9.2,'a',2)
        bp=write(key,base,(title,en),green,c.trim,bones,tex,labels)
        dump(BP/f'entities/{key}.json',bp)
    labels['me3a.rider']=['На северной улице в караульной есть бочка с гребнем. Кони стоят через дорогу.','Look for a crested helm in the guardhouse barrel. Horses are across the road.']
    labels['me3a.weaver']=['Узоры Золотого Чертога сотканы здесь из шерсти наших овец.','We wove the Golden Hall hangings here from local wool.']
    for k,base,name,name_en,coat,hair in [
        ('warden','watch','Страж Белой башни','Tower sentry','192b54','483424'),
        ('illuminator','merchant','Писец Гондора','Gondor illuminator','305b79','a56538')]:
        c=replace(CAST[base],coat=coat,lining='b39c67',hair=hair,trim='e4d9b3',sleeve='7795b4')
        tex=atlas(base,c);brush=Painter(base);brush.c=c;brush.pal=colors(c)
        tex.paste(brush.create(),(0,0))
        bones=rig(base)
        body,head=[b['cubes'] for b in bones[:2]]
        if k=='warden':
            head.extend(equipment('swan_crown')[0]['cubes'])
            for s in (-1,1):
                arm=bones[3 if s>0 else 5]['cubes']
                for i in range(3):add(arm,s*(6.1+.2*i),23-i*1.07,-2.94,5.6-i*.37,1.95,6,'m',3-i)
                for i in range(3):add(body,s*(.63+i*.7),19+i*.7,-2.99,1,.62,.9,'n',3)
            add(body,0,16.3,-3,1,5.6,.9,'n',3)
            for i in range(6):add(body,0,8+i*2.35,2.36+(5-i)*.32,10-i*.3,3,1.22,'v',1+i%2)
        else:
            for i in range(7):
                add(body,3.2-i*1.07,14+i*1.33,-2.9,1.7,1.7,1,'l',2)
                add(head,2.36-i%2,23-i*1.3,4.15,2.35,1.76,1.6,'h',3-i%2)
            add(body,3.14,10.94,-3.15,4,4.1,2.22,'l',2)
            for i in range(3):add(body,2.26+i,13.6,-3.3,.91,3+i%2,1.09,'n',3)
        bp=write(k,base,(name,name_en),coat,c.trim,bones,tex,labels)
        dump(BP/f'entities/{k}.json',bp)
    labels['me3a.warden']=['Венец хранится в караульной. От ворот поднимайтесь к дереву.','The diadem is in the guardhouse. Climb from the gates to the tree.']
    labels['me3a.illuminator']=['Дорога к Андуину уходит на восток от городской развилки.','The river road leaves the city crossroads to the east.']
    c=replace(CAST['orc'],coat='81251d',lining='44201a',sleeve='462e30',trim='ee9337',hair='231e21')
    tex=atlas('orc',c);brush=Painter('orc');brush.c=c;brush.pal=colors(c)
    tex.paste(brush.create(),(0,0))
    bones=rig('orc')
    body,head=[b['cubes'] for b in bones[:2]]
    head.extend(equipment('slag_mask')[0]['cubes'])
    # Riveted apron, copper piping, asymmetric heat shield and chimney on the back.
    for i in range(5):
        add(body,0,9+i*1.98,-3.22,8.5-i*.45,2.25,1.14,'l',1+i%2)
        for s in (-1,1):add(body,s*(3.74-i*.2),9.35+i*1.98,-3.45,.64,.64,.52,'g',3)
        add(bones[3]['cubes'],6+i*.29,19.5+i,-3.67,6.32-i*.34,1.8,7.23,'m',i%3)
    for i in range(3):
        add(body,2,14+i*3.1,2,4,3.53,4.07,'g' if i==1 else 'b',1)
        add(body,-2.36,14+i*3.1,2,3.91,3.4,4,'m',i)
    add(body,2,23.12,2.87,2.7,4.24,2.65,'m',1)
    bp=write('smelter','orc',('Плавильщик Удуна','Udun smelter'),c.coat,c.trim,bones,tex,labels)
    dump(BP/'entities/smelter.json',bp)
    labels['me3a.smelter']=['В бочке у задней стены литейной лежит запасное забрало. Не сходи с камня у разлива!','A spare visor is in the barrel against the back wall of the foundry. Stay on stone near the spill!']
    from shadow_cast import register as eastern
    eastern(labels)
