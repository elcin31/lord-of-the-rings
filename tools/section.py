"""Section along the checked walk plus floor slices made from the decoded MCWORLD."""
from pathlib import Path
import json
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageColor
from colors import color
data=np.load('build/decoded.npz')
v,n=data['vox'],data['names']
n=[s.split(':')[-1] for s in n]
x0,z0,*_=json.load(open('docs/WORLD_ATLAS.json'))['bounds']
road=json.load(open('build/route.json'))
links=json.load(open('build/links.json'))
bypass=json.load(open('build/bypass.json'))
buildings=json.load(open('docs/BUILDING_REGISTER.json'))
line={x:(y,z) for x,y,z in road}
lo,hi=1008,1650
navy='#10232b'; gold='#f5cb70'; ivory='#fff4d8'; teal='#8dd8cb'; grey='#9eb9be'
im=Image.new('RGB',(2070,1390),navy)
d=ImageDraw.Draw(im)
@lru_cache(None)
def face(size,bold):
    return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def text(x,y,msg,size=20,col=ivory,bold=False,anchor='lm'):
    d.text((x,y),msg,fill=col,font=face(size,bold),anchor=anchor)
def col(x,y,z):
    return n[v[x-x0,z-z0,y+8]]
text(64,54,'За Мглистыми горами',42,ivory,True)
text(2000,53,'ТРЕТЬЯ ЭПОХА     /     0.3.0     •     ВОСТОЧНЫЙ УЧАСТОК',19,gold,True,'rm')
text(67,108,'Разрез по маршруту   •   Восток справа   •   Каждая колонка проходит через точку пути с данным X. Золотая линия показывает высоту ног.',21,grey)
def uv(x,y):return (71+3*(x-lo),160+3*(127-y))
for y in (120,100,80,60,40,20,0):
    a,b=uv(lo,y)
    d.line((a,b,2000,b),'#253c45',1)
    text(55,b,str(y),16,grey,False,'rm')
for x in range(lo,hi+1):
    y,z=line[x]
    for h in range(-8,128):
        b=col(x,h,z)
        if b=='air':continue
        a,c=uv(x,h)
        fill={'stone':'#425861','dirt':'#816248','deepslate_bricks':'#768997','polished_deepslate':'#62747e',
            'sea_lantern':ivory,'dwarf_lamp':gold,'snow':'#f3f5ef'}.get(b,'#'+color(b))
        d.rectangle((a,c,a+2,c+2),fill)
pts=[uv(x,y) for x,y,z in road if x>=lo]
d.line(pts,navy,8);d.line(pts,gold,4)
for x,msg,tx,ty in [(1008,'Ривенделл',150,171),(1175,'Карадрас',549,147),(1268,'Западные врата',786,236),
                    (1348,'Двадцать опор',1080,339),(1434,'Мост',1353,246),
                    (1510,'Восточные врата',1557,189),(1650,'Карас Галадон',1869,147)]:
    y,z=line[x];a,b=uv(x,y)
    d.line((a,b,a,ty,tx,ty),ivory,2)
    d.ellipse((a-6,b-6,a+6,b+6),fill=gold,outline=navy,width=2)
    label=msg+'  ·  '+str(y)
    w=d.textlength(label,font=face(18,True))/2+10
    d.rounded_rectangle((tx-w,ty-16,tx+w,ty+16),6,navy)
    text(tx,ty,label,18,ivory,True,'mm')
for x in (1008,1100,1200,1300,1400,1500,1600,1650):
    text(uv(x,0)[0],592,'X '+str(x),15,grey,False,'mm')
d.line((64,626,2000,626),'#3c5660',2)
text(65,674,'Кхазад-дум',32,ivory,True)
text(65,713,'Два яруса   /   Y 35 и 47   •   Бирюзовая линия ведёт в обход главного моста',18,grey)
text(1470,674,'Кроны Лотлориэна',32,ivory,True)
text(1470,713,'Семь площадок   /   Y 87–97   •   Север вверху',18,grey)
def paint(block,wall,local):
    if block in ('air','stone','snow','dirt','grass_block','bedrock','mallorn','honey_leaf','sun_leaf'):return '#1b333c'
    if block in ('dwarf_lamp','lantern','sconce','sea_lantern'):return '#fff4bd'
    if block=='deepslate_bricks' and wall:return '#314351'
    if block in ('polished_deepslate','stone_bricks','stone_brick_stairs'):return '#667d8a' if not wall else '#354c5a'
    if block in ('birch_planks','birch_stairs','cherry_planks'):return '#b68b50'
    if block in ('dark_oak_planks','stripped_birch_log','oak_planks'):return '#6b503d'
    return '#'+color(block)
def mine(x,z):return (67+(x-1233)*5,751+(z+9)*5)
def wood(x,z):return (1470+(x-1582)*5,751+(z+5)*5)
flets=[(1619,86,48),(1650,91,48),(1619,90,14),(1650,95,14),(1619,89,82),(1650,95,82),(1678,96,48)]
walks={(x,z):y-1 for x,y,z in road+links}
for x in range(1233,1504):
    floor=line[x][0]-1
    for z in range(-9,97):
        level=34 if 1388<=x<=1413 and (z<=42 or z>=53) else floor
        a,b=mine(x,z)
        if 1375<=x<=1389 and 17<=z<=25:level=34
        series=[col(x,h,z) for h in range(level,level+3)]
        if z in (47,48,49) and 1268<=x<=1501:assert series[0]!='air'
        block=next((k for k in series[::-1] if k!='air'),'air')
        if x<1264 and block=='air' and col(x,68,z)=='water':block='water'
        if x>=1264 and block in ('andesite','calcite','tuff','gravel'):block='stone'
        d.rectangle((a,b,a+4,b+4),paint(block,series[-1]!='air',False))
for x in range(1582,1688):
    for z in range(-5,101):
        a,b=wood(x,z)
        found=next((h for X,h,Z in flets if max(abs(x-X),abs(z-Z))<=9),None)
        if found is None:
            found=next((walks[x+u,z+t] for u,t in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(-2,0),(0,2),(0,-2)] if (x+u,z+t) in walks),None)
        series=[col(x,h,z) for h in range(found,found+3)] if found is not None else []
        block=next((k for k in series[::-1] if k!='air'),'air')
        d.rectangle((a,b,a+4,b+4),paint(block,False,True))
for pts,c,fn,u,U in ((road,gold,mine,1233,1503),(bypass,teal,mine,1407,1459),(road,gold,wood,1582,1650),(links,teal,wood,1610,1687)):
    prev=None
    for x,y,z in pts:
        if not u<=x<=U:continue
        a,b=fn(x,z)
        if prev and abs(a-prev[0])+abs(b-prev[1])<=5:
            d.line((prev[0]+2,prev[1]+2,a+2,b+2),c,3)
        prev=a,b
def label(x,z,msg,fn):
    a,b=fn(x,z)
    w=d.textlength(msg,font=face(16,True))/2+7
    d.rounded_rectangle((a-w,b-13,a+w,b+13),4,navy)
    text(a,b,msg,16,ivory,True,'mm')
for x,z,msg in [(1328,9,'Кузница'),(1368,9,'Мазарбул'),(1328,84,'Жильё'),(1368,84,'Склад'),
    (1401,3,'Копи'),(1402,84,'Арена'),(1434,12,'Обход'),(1434,59,'Мост'),(1256,72,'Озеро'),
    (1290,37,'Спуск'),(1480,37,'Подъём'),(1348,38,'Чертог')]:label(x,z,msg,mine)
for x,z,msg in [(1619,14,'Дом арф'),(1650,14,'Зал встречи'),(1619,82,'Покои'),(1650,82,'Ткацкая'),(1678,48,'Дозор')]:label(x,z,msg,wood)
text(64,1339,'Срезы по полу и двум блокам над ним. Озеро на Y 68. В копях показан нижний ход к сокровищнице.',19,grey)
text(2000,1339,'ИСТОЧНИК    /    LEVELDB MCWORLD',17,gold,True,'rm')
im.save('docs/East.png')
