"""Equipment definition, original armour icons, model and RP attachment."""
from relief import GEAR,equipment
from PIL import Image,ImageDraw
from content import dump,BP,RP

def register(textures,labels):
    for key,(texture,slot,ru,en) in GEAR.items():
        name='me3a:'+key
        label='item.'+name+'.name'
        labels[label]=[ru,en]
        protection={'head':2,'chest':6,'legs':5,'feet':2}[slot] if key.startswith('citadel') else 0
        dump(BP/('items/'+key+'.json'),{'format_version':'1.21.100','minecraft:item':{
            'description':dict(identifier=name,menu_category=dict(category='equipment')),
            'components':{'minecraft:icon':'me3a_'+key,'minecraft:display_name':dict(value=label),
                          'minecraft:max_stack_size':1,'minecraft:wearable':dict(slot='slot.armor.'+slot,protection=protection)}}})
        g='geometry.me3a.'+key
        dump(RP/('models/entity/'+key+'.geo.json'),{'format_version':'1.12.0','minecraft:geometry':[dict(
            description=dict(identifier=g,texture_width=64,texture_height=128,visible_bounds_width=3,
                             visible_bounds_height=3,visible_bounds_offset=[0,1.35,0]),bones=equipment(key))]})
        dump(RP/('attachables/'+key+'.json'),{'format_version':'1.10.0','minecraft:attachable':{'description':dict(
            identifier=name,materials=dict(default='armor',enchanted='armor_enchanted'),
            textures=dict(default='textures/entity/'+texture,enchanted='textures/misc/enchanted_actor_glint'),
            geometry=dict(default=g),render_controllers=['controller.render.armor'])}})
        textures['me3a_'+key]=dict(textures='textures/items/'+key)
        img=Image.new('RGBA',(32,32));d=ImageDraw.Draw(img)
        edge='#18213a';silver='#a4b1c8';pale='#fff4d2';navy='#253e61';gold='#efb94f'
        if key=='slag_mask':
            d.polygon([(2,3),(9,9),(16,6),(23,9),(30,3),(27,17),(25,26),(16,30),(6,26),(4,16)],'#483940',edge)
            d.line([(5,13),(16,10),(26,13)],'#f6772c',2)
            for i in range(7):
                x=7+3*i
                d.line((x,19,x,27-abs(i-3)),'#cf985b' if i==3 else '#867373',2)
            d.line((16,7,16,21),gold,2)
            for x in (6,17):d.line((x,15,x+8,15),'#120a0a',2)
        elif key=='swan_crown':
            for i in range(4):
                for s in (-1,1):
                    x=16+s*(7+i*2)
                    d.polygon([(x,25),(x-s*4,20),(x,11-i*3),(x+s*2,9-i*2)],pale,edge)
            d.line([(5,20),(16,24),(27,20)],silver,4)
            d.polygon([(16,18),(20,23),(16,29),(12,23)],gold,navy)
        elif key=='horse_crest':
            d.polygon([(4,25),(5,13),(12,7),(23,8),(28,15),(28,26),(21,28),(20,17),(10,18),(9,28)],'#246344',edge)
            d.line([(6,16),(16,13),(27,16)],gold,3)
            d.polygon([(10,10),(10,4),(16,1),(24,4),(30,12),(21,8),(14,7)],pale,edge)
            d.line((15,12,15,20),gold,2)
        elif key=='citadel_helm':
            d.polygon([(5,28),(5,11),(10,6),(15,2),(22,6),(26,11),(26,28),(21,26),(20,17),(11,17),(10,26)],silver,edge)
            for x in (4,26):d.polygon([(x,18),(x-3,4),(x+2,9),(x+2,18)],pale,edge)
            d.line((15,5,15,20),pale,2);d.line((5,14,26,14),navy,2)
        elif slot=='chest':
            cloak=key=='hill_mantle'
            d.polygon([(2,28),(8,5),(23,5),(29,28),(16,30)],'#53682b' if cloak else navy,edge)
            for x in (1,20):
                for i in range(3):d.rectangle((x+i,4+i*3,x+10-i,8+i*3),'#789243' if cloak else silver,edge)
            d.line((15,12,15,26),pale,2)
            for j in (17,21):d.line([(11,j-4),(15,j),(20,j-4)],gold if cloak else pale,2)
        elif slot in ('legs','feet'):
            for x in (4,17):
                y=5 if slot=='legs' else 12
                d.rectangle((x,y,x+10,27),navy if y==5 else silver,edge)
                for j in range(y+2,26,5):d.rectangle((x,j,x+10,j+2),silver,edge)
                if y==12:d.rectangle((x-3,23,x+10,29),silver,edge)
            if slot=='legs':d.rectangle((4,4,27,9),'#704231',edge)
        elif key=='forge_braids':
            for j in range(3):
                x=4+j*9
                for i in range(6):d.rectangle((x+i%2,4+3*i+j%2*4,x+6+i%2,8+3*i+j%2*4),gold if i==4 else '#b65526',edge)
        else:
            d.ellipse((2,9,29,23),gold,edge);d.ellipse((5,11,26,19),(0,0,0,0),edge)
            d.polygon([(10,21),(16,14),(22,21),(16,28)],'#56bbb3',edge)
        img.save(RP/('textures/items/'+key+'.png'))
