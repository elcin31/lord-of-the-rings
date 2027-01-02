"""The stonewrights' and canopy houses' joinery. Units are sixteenths of a block."""
from PIL import Image,ImageDraw
import random

def make(add,save,C):
    # Recessed gold on blue-black stone, and four related, irregular leaf clusters.
    for key,ru,en,base in [('mallorn','Золотая крона','Golden canopy',(217,150,29)),
        ('honey_leaf','Янтарные листья','Amber leaves',(174,96,23)),
        ('sun_leaf','Светлая крона','Sunlit leaves',(238,192,60)),
        ('khazad','Гномья кладка','Dwarven masonry',(48,56,66)),
        ('vein','Синяя жила','Blue vein',(51,60,66)),
        ('star_gate','Серебряная вязь','Silver tracery',(31,46,61))]:
        img=Image.new('RGB',(32,32))
        r=random.Random(key)
        for y in range(32):
            for x in range(32):
                q=r.randint(-11,11)+((x//3+y//5)%3)*4
                img.putpixel((x,y),tuple(min(255,v+q) for v in base))
        p=ImageDraw.Draw(img)
        if key in ['khazad','star_gate']:
            ink='#e8ca76' if key=='khazad' else '#d3faff'
            p.rectangle((0,0,31,31),outline='#101a22')
            p.rectangle((2,2,29,29),outline='#687482')
            for i in [3,9]:
                p.line([(i,16),(16,i),(32-i,16),(16,32-i),(i,16)],ink,2)
            for x in (4,26):
                for y in (4,26):p.rectangle((x,y,x+1,y+1),ink)
            p.line((16,1,16,30),ink,2)
        elif key=='vein':
            for j in range(5):
                x,y=r.randint(0,23),r.randint(0,24)
                p.polygon([(x,y+5),(x+3,y),(x+6,y+2),(x+7,y+6),(x+2,y+7)],'#027990','#162633')
                p.line([(x+2,y+4),(x+4,y+1),(x+5,y+4)],'#75eeff',2)
        else:
            for i in range(102):
                x,y=r.randrange(-2,32),r.randrange(-3,32)
                t=r.choice([-46,-20,-6,16,32,55])
                col=tuple(min(255,max(0,c+t)) for c in base)
                p.polygon([(x,y+2),(x+3,y),(x+5,y),(x+3,y+3),(x+1,y+4)],col)
                p.point((x+1,y+2),tuple(min(255,c+26) for c in col))
        save(key,img)
        add(key,ru,en,light={'star_gate':12,'vein':6}.get(key,0))

    def band(y,h,w,c):
        return C(8-w/2,y,8-w/2,8+w/2,y+h,8+w/2,c)
    add('dwarf_lamp','Светильник камнерезов','Stonewright lantern',
        [band(0,2,14,14),band(2,1,12,2),band(3,9,9,8),band(4,7,9.3,5),
         band(12,1,13,2),band(13,2,15,14),band(15,1,7,2)]+
        [C(x,2,z,x+2,13,z+2,14) for x in (2,12) for z in (2,12)],14,15)
    add('iron_flute','Столб глубин','Deep fluted shaft',[band(0,16,12,7)]+[
        C(x,0,z,x+4,16,z+4,14) for x in (0,12) for z in (0,12)]+[
        C(7,0,1,9,16,15,2),C(1,0,7,15,16,9,2)])
    add('iron_crown','Резной импост','Carved impost',[band(0,5,12,7),band(5,2,14,2),band(7,5,15,14),
         band(12,2,16,2),band(14,2,16,7)]+[C(x,8,0,x+1,11,16,2) for x in (1,5,10,14)])
    add('tool_rack','Инструмент мастера','Smith’s rack',[C(1,0,4,15,2,12,0),C(0,8,6,16,10,10,1)]+
        [C(x,0,7,x+2,14,9,14) for x in (1,13)]+[C(x,2,4,x+1,13,6,1) for x in (3,7,12)]+
        [C(1,12,3,6,15,7,6),C(7,10,3,8,16,7,2),C(10,11,3,15,13,7,7)],10)
    add('ledger','Плита летописца','Stone annals',
        [band(0,3,14,7),band(3,1,13,2),C(2,4,5,14,15,11,6),C(3,5,4,13,14,12,7)]+
        [C(x,6,z,x+1,y,z+.45,2) for z in (3.7,11.86) for x,y in [(4,12),(6,10),(8,13),(10,9)]],14)
    add('gem_crate','Ларь с рудой','Ore bin',[band(0,7,14,0),band(5,2,16,1),band(7,2,15,14)]+
        [C(x,8,z,x+4,h,z+4,col) for x,z,h,col in [(2,2,11,6),(8,5,15,7),(4,9,13,2),(9,9,10,6),(5,5,12,12)]],9)
    add('sconce','Бра в виде листа','Leaf lantern',
        [band(14,2,6,2),band(9,5,2,1),band(3,6,7,5),band(1,2,5,8),band(0,1,2,2)]+
        [C(x,4,z,x+2,11,z+2,3) for x in (3,11) for z in (3,11)],0,15)
    add('leaf_rail','Золотые перила','Leaf balustrade',
        [C(0,0,5,16,2,11,11),C(0,13,5,16,16,11,2)]+
        [C(x,2,7,x+1,13,9,1) for x in (1,7,14)]+[C(2+i,4+i,6,4+i,6+i,10,3) for i in range(7)])
    add('harp','Арфа рощи','Grove harp',[C(1,0,4,15,3,12,1),C(2,3,6,4,16,10,2)]+
        [C(3+i,14-i//3,6,5+i,16-i//3,10,1) for i in range(10)]+[C(x,3,7,x+.6,14-(x-3)//3,9,5) for x in (5,7,9,11)]+
        [C(12,3,6,14,12,10,2)],12)
    add('leaf_couch','Ложе под листвой','Leaf couch',
        [band(0,5,12,0),C(0,5,0,16,7,16,2),C(0,7,1,16,9,15,3),C(1,9,10,15,13,15,5),
         C(0,9,14,16,16,16,11),C(7,10,13,9,15,14,2)],9)
    # Pierced timber post and caged amber lamps at trail forks.
    add('sun_pillar','Солнечный столб','Sun post',[band(0,16,12,0),band(1,2,15,2),band(13,2,15,2)]+
        [C(x,0,z,x+3,16,z+3,11) for x in (0,13) for z in (0,13)]+
        [C(3+i,3+i,1,5+i,5+i,15,2) for i in range(8)])
    add('bower_lamp','Дорожный фонарь','Trail lantern',[band(0,2,15,0),band(2,2,12,2),
        band(4,8,10,5),band(12,2,14,11),band(14,2,8,2)]+
        [C(x,3,z,x+2,13,z+2,0) for x in (2,12) for z in (2,12)],16,15)
    img=Image.new('RGB',(32,32),'#18412f')
    p=ImageDraw.Draw(img)
    for j in range(3,30,3):p.line((j,2,j,29),'#22523a')
    p.rectangle((0,0,31,31),outline='#a76226',width=2)
    p.rectangle((2,2,29,29),outline='#ffe29e')
    p.polygon([(8,26),(12,17),(12,13),(6,17),(4,13),(11,6),(10,3),(15,6),(19,4),(18,7),(24,11),(27,21),(24,24),(22,18),(20,13),(20,22),(24,26)],'#fff0c1')
    p.line([(19,7),(23,11),(26,16)],'#ca9138',2)
    p.rectangle((11,9,12,10),'#20100f')
    p.line([(10,25),(14,21),(19,20)],'#b98437',2)
    save('horse_tile',img);add('horse_tile','Золотой конь','Horse of the Mark')
    # A silver branch and seven stars in a double border of midnight enamel.
    img=Image.new('RGB',(32,32),'#162745')
    p=ImageDraw.Draw(img)
    for i in range(32):p.line((i,1,i,30),['#192c4b','#233755','#1d3152'][i%3])
    p.rectangle((0,0,31,31),outline='#cbc5ae');p.rectangle((2,2,29,29),outline='#99733c')
    for s in (-1,1):
        for j in range(3):
            p.line([(16,23-4*j),(16+s*(8-j*2),18-4*j),(16+s*(9-j*2),15-4*j)],'#f5f4e3',2)
        p.line((16,22,16+s*6,26),'#d0dbef',2)
    p.line((16,24,16,10),'#fffae7',2)
    for x,y in [(5,12),(7,8),(11,5),(16,4),(21,5),(25,8),(27,12)]:
        p.line((x-1,y,x+1,y),'#ffd88c');p.line((x,y-1,x,y+1),'#fff7e2')
    save('silver_bough',img);add('silver_bough','Серебряная ветвь','Silver bough')
    add('beacon_lamp','Фонарь Белого города','White City lamp',
        [band(0,2,14,12),band(2,2,12,2),band(4,8,8,5),band(12,2,14,12),band(14,2,6,2)]+
        [C(x,3,z,x+2,13,z+2,7) for x in (2,12) for z in (2,12)],16,15)
    # A broken ingot stamped with the red three-pronged tongs of Udun.
    img=Image.new('RGB',(32,32),'#271d25')
    p=ImageDraw.Draw(img)
    for i in range(32):
        p.line((i,1,i,30),['#211e27','#302630','#211b23','#311e23'][i%4])
    for s in (-1,1):
        p.line([(16,26),(16+s*9,13),(16+s*10,5),(16+s*5,10)],'#a02a19',4)
        p.line([(16,25),(16+s*8,13),(16+s*10,5)],'#ff8640',1)
        p.line([(16+s*4,25),(16+s*10,19)],'#a63c25',2)
    p.polygon([(16,3),(19,14),(16,21),(13,14)],'#ffb53b')
    p.rectangle((0,0,31,31),outline='#634035',width=2)
    for i in (2,28):
        for j in (2,28):p.rectangle((i,j,i+1,j+1),'#cd8f5a')
    save('tongs',img);add('tongs','Чеканка Удуна','Udun forge mark')
    add('coal_cage','Клеть с углями','Ember cage',
        [band(0,2,16,0),band(2,2,12,7),band(4,8,9,5),band(12,2,15,0),band(14,2,7,7)]+
        [C(x,1,z,x+2,15,z+2,0) for x in (2,7,12) for z in (2,7,12) if x!=7 or z!=7],16,15)
    img=Image.new('RGB',(32,32),'#132031')
    p=ImageDraw.Draw(img)
    for x in range(0,32,3):p.line((x,0,x,31),'#123039')
    p.rectangle((0,0,31,31),outline='#507475',width=2)
    for s in (-1,1):
        p.line([(16,28),(16+s*11,16),(16+s*6,7),(16+s*5,14),(16,19)],'#60b9a2',2)
        p.line([(16,23),(16+s*6,16)],'#a5ffc4',2)
    p.polygon([(16,3),(18,10),(16,15),(14,10)],'#deffdd')
    save('fen_tile',img);add('fen_tile','Печать тихой воды','Stillwater seal',light=10)
    add('fen_light','Свет болот','Fen lantern',[band(0,2,16,0),band(2,2,11,8),band(4,8,7,9),band(12,2,11,8),band(14,2,7,0)]+
        [C(x,1,z,x+2,15,z+2,7) for x in (2,12) for z in (2,12)],16,15)
