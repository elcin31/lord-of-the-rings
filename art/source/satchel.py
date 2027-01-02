"""Item sprites and bilingual labels."""
import sys,json
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,'src')
from content import dump,RP,BP
labels={}
for f in ['block','resident']:labels.update(json.load(open('build/'+f+'_names.json')))
items={
 'atlas':('Дорожный атлас','Wayfarer’s atlas',0),
 'light':('Свет звезды','Starlight',0),
 'ring':('Кольцо дымки','Ring of mist',0),
 'sword':('Клинок дозорного','Watch sword',7),
 'knife':('Нож садовника','Orchard knife',4),
 'staff':('Ясеневый посох','Ash staff',3)}
pale='#fff5cd';gold='#e7ae4b';edge='#402330';brown='#835133';blue='#569ea4';silver='#e3eeec'
textures={}
for key,(ru,en,power) in items.items():
    img=Image.new('RGBA',(32,32));d=ImageDraw.Draw(img)
    if key=='atlas':
        d.polygon([(2,7),(10,3),(20,6),(29,2),(29,25),(20,29),(10,26),(2,30)],gold,edge)
        d.polygon([(4,8),(10,5),(20,8),(27,5),(27,24),(20,27),(10,24),(4,27)],pale)
        d.line([(6,7),(8,13),(16,17),(15,22),(19,27)],blue,2)
        d.line([(10,5),(10,24)],'#ca9a57')
        for x,y in [(17,13),(22,15),(9,20)]:d.polygon([(x-3,y),(x,y-6),(x+3,y)],'#496242')
        for s in (-1,1):d.line((21+2*s,19,21-2*s,23),'#ab4431',2)
    if key=='ring':
        d.ellipse((2,7,30,25),gold,edge);d.ellipse((5,9,27,19),brown,edge)
        d.ellipse((6,12,26,19),(0,0,0,0))
        d.arc((3,7,29,23),0,180,pale,2)
        for x in range(6,29,4):d.point((x,22-(x-16)**2//26),edge)
    if key=='light':
        d.polygon([(13,4),(18,4),(18,10),(24,17),(23,25),(16,30),(8,25),(7,17),(13,10)],blue,edge)
        d.polygon([(16,11),(21,19),(16,27),(10,19)],'#a5ebff')
        d.polygon([(16,12),(17,18),(22,19),(17,20),(16,26),(14,20),(9,19),(14,18)],'#ffffff')
        d.rectangle((12,3,19,8),gold,edge);d.line((14,5,17,5),pale)
        for x,y in ((5,8),(27,13),(22,4)):
            d.line((x-1,y,x+1,y),pale);d.line((x,y-1,x,y+1),pale)
    if key in ['sword','knife','staff']:
        d.line((3,29,25 if key=='staff' else 12,7 if key=='staff' else 20),edge,5)
        d.line((3,29,25 if key=='staff' else 12,7 if key=='staff' else 20),brown,3)
        d.rectangle((1,26,5,30),gold,edge)
        if key=='staff':
            d.polygon([(19,10),(19,4),(24,1),(29,4),(29,10),(24,15)],gold,edge)
            d.polygon([(20,7),(24,2),(28,7),(24,12)],pale)
            d.line((5,25,11,22,10,19,17,17,16,14,22,10),gold)
        else:
            top=30 if key=='sword' else 23
            d.polygon([(8,20),(top-6,32-top+1),(top,32-top),(top-1,32-top+6),(12,24)],silver,edge)
            d.line((11,21,top-2,34-top),blue,2)
            d.line((5,16,16,27),edge,4);d.line((5,16,16,27),gold,2)
            d.rectangle((9,20,12,23),'#284f65',pale)
    (RP/'textures/items').mkdir(exist_ok=True,parents=True)
    img.save(RP/('textures/items/'+key+'.png'))
    textures['me3a_'+key]=dict(textures='textures/items/'+key)
    label='item.me3a:'+key+'.name'
    labels[label]=[ru,en]
    c={'minecraft:icon':'me3a_'+key,'minecraft:display_name':{'value':label},'minecraft:max_stack_size':1}
    if power:c.update({'minecraft:damage':power,'minecraft:hand_equipped':True})
    if key not in ('sword','knife'):
        c.update({'me3a:activate':{},'minecraft:interact_button':True})
    dump(BP/('items/'+key+'.json'),{'format_version':'1.21.100','minecraft:item':dict(
        description=dict(identifier='me3a:'+key,menu_category=dict(category='equipment')),components=c)})
from armory import register
register(textures,labels)
dump(RP/'textures/item_texture.json',dict(resource_pack_name='ME3A',texture_name='atlas.items',texture_data=textures))
labels.update({
'me3a.trial':['Испытание на 90 секунд. Выход или касание звезды завершает его.','90 second trial. Leave the ring or tap the star to stop.'],
'me3a.rest':['Испытание окончено.','Trial ended.'],
'me3a.hobbit':['На кухне за зелёной дверью есть бочка с доспехами.','The barrel in the kitchen behind the green door holds armour.'],
'me3a.elf':['Пойдёте на север от фонтана — услышите молот.','Go north from the fountain and listen for a hammer.'],
'me3a.dwarf':['Воду для закалки берём у подножия водопада.','We draw quenching water at the foot of the falls.'],
'me3a.gondor':['Серебро на шлеме ловит свет даже в сумерках.','Silver on the helm catches even the last light of day.'],
'me3a.mage':['За восточной аркой тропа спускается в долину.','The trail descends into the valley past the eastern arch.'],
'me3a.orc':['Здесь и камень помнит следы путников.','Even the rocks remember travellers here.'],
'me3a.welcome':['Шир  •  Загляните в Бэг-Энд за зелёной дверью. Используйте атлас, чтобы открыть карту пути.','The Shire  •  Visit Bag End behind the green door. Use the atlas to open the route guide.'],
'me3a.blocked':['Площадка занята или ещё не загрузилась. Попробуйте позже.','Landing obstructed or unavailable. Please try again later.'],
'me3a.guide.south':['Фангорн +Z  •  Галереи +X','Fangorn +Z  •  Galleries +X'],
'me3a.guide.ruin':['Камни −X  •  Энт +Z','Ruins −X  •  Elder +Z'],
'me3a.guide.trees':['Поговорите с Кряжем, чтобы видеть в темноте. Эдорас +Z','Speak with Burl to see in the dark. Edoras +Z'],
'me3a.guide.mark':['Ворота Эдораса +Z  •  Вестфолд −X  •  Конный двор +X','Edoras +Z  •  Westfold −X  •  Stables +X'],
'me3a.guide.horse':['Караульная −X  •  Стойла +X  •  Медусельд +Z','Guardhouse −X  •  Stalls +X  •  Meduseld +Z'],
'me3a.guide.court':['Золотой Чертог +Z  •  Обратный спуск −Z','Golden Hall +Z  •  Downhill −Z'],
'me3a.guide.fork':['Падь +Z  •  Изенгард −X, затем −Z  •  Эдорас +X','Deep +Z  •  Isengard −X, then −Z  •  Edoras +X'],
'me3a.guide.fort':['Подъёмы на стену ±X  •  Агларонд +Z','Ramparts ±X  •  Caves +Z'],
'me3a.guide.ringwall':['Ортханк −Z  •  Сады −X  •  Литейная +X','Orthanc −Z  •  Gardens −X  •  Foundry +X'],
'me3a.guide.beyond':['Идите на восток к развилке у перевала','Head east to the crossroads below the pass'],
'me3a.guide.blackgate':['Мораннон −Z  •  Минас-Моргул +X  •  Итилиэн +Z','Black Gate −Z  •  Minas Morgul +X  •  Ithilien +Z'],
'me3a.guide.gatehouse':['Дозоры ±X  •  Удун +Z','Watchtowers ±X  •  Udun +Z'],
'me3a.guide.visor':['Забрало в бочке в литейной −Z  •  Равнина +X','Visor in the foundry barrel −Z  •  Ash plain +X'],
'me3a.guide.ash':['Удун −Z  •  Барад-дур +X  •  Кирит-Унгол +Z','Udun −Z  •  Barad-dur +X  •  Cirith Ungol +Z'],
'me3a.guide.doom':['Смотровая кратера +Z  •  Барад-дур +X','Crater overlook +Z  •  Barad-dur +X'],
'me3a.guide.den':['Логово +Z  •  Бой только по касанию звезды  •  Крепость −Z','Den +Z  •  Tap the star to opt into combat  •  Keep −Z'],
'me3a.guide.gondor':['Гондор +X  •  Эдорас +Z','Gondor +X  •  Edoras +Z'],
'me3a.guide.fork_e':['Белый город +Z  •  Андуин +X','White City +Z  •  Anduin +X'],
'me3a.guide.tree':['Башня +Z  •  Белое дерево −X','Tower +Z  •  White Tree −X'],
'me3a.route':['Шир → Бри → Ривенделл → Карадрас → Мория → Лотлориэн → Фангорн → Эдорас → Хельмова Падь → Изенгард → Минас-Тирит → Осгилиат → Мордор\nВыберите точку. Держите атлас в руке у восточных развилок для подсказок.','Shire → Bree → Rivendell → Caradhras → Moria → Lothlórien → Fangorn → Edoras → Helm’s Deep → Isengard → Minas Tirith → Osgiliath → Mordor\nChoose a stop. Hold the atlas at eastern junctions for directions.'],
'me3a.guide.pass':['Карадрас +X   •   Бруинен −X','Caradhras +X   •   Bruinen −X'],
'me3a.guide.lake':['Западные врата +X   •   Причал +Z','West Gate +X   •   Jetty +Z'],
'me3a.guide.forge':['Кузница −Z   •   Жильё горняков +Z','Forge −Z   •   Miners’ quarters +Z'],
'me3a.guide.records':['Мазарбул −Z   •   Грузовой двор +Z','Mazarbul −Z   •   Freight yard +Z'],
'me3a.guide.mine':['Копи −Z   •   Арена по желанию +Z','Mines −Z   •   Optional ring +Z'],
'me3a.guide.bypass':['Северный обход −Z   •   По мосту вдоль X','North bypass −Z   •   Main bridge along X'],
'me3a.guide.east':['Лотлориэн +X   •   Мория −X','Lothlórien +X   •   Moria −X'],
'me3a.guide.pool':['Сад −Z   •   В кроны по лестнице +X','Garden −Z   •   Up to the canopy +X'],
'me3a.guide.harp':['Дом арф −Z   •   Покои +Z   •   Галерея +X','Harps −Z   •   Bedrooms +Z   •   Gallery +X'],
'me3a.guide.hall':['Зал встречи −Z   •   Ткацкая +Z   •   Дозор +X','Meeting hall −Z   •   Weaving +Z   •   Watch +X'],
'me3a.only':['Для путешествий откройте мир Middle-earth · The Third Age.','Open the Middle-earth · The Third Age world to use the travel atlas.'],
'me3a.wait':['Подождите немного.','Please wait a moment.'],
'me3a.light':['Звезда • ночное зрение на 25 с','Star • night vision for 25 s'],
'me3a.ring':['Дымка • 12 с, пока кольцо в руке','Mist • 12 s while held'],
'me3a.staff':['Оберег • сопротивление на 15 с','Ward • resistance for 15 s'],
'me3a.gardener':['Вечером цветы на крыше пахнут сильнее всего.','The roof flowers smell sweetest at dusk.'],
'me3a.baker':['Я оставил яблочный пирог у праздничного дерева.','I left an apple pie by the party tree.'],
'me3a.miller':['Слышите колесо? Речка сегодня быстрая.','Can you hear the wheel? The brook runs fast today.'],
'me3a.host':['С дороги? Выбирайте столик поближе к свету.','Off the road? Take a table by the light.'],
'me3a.watch':['За воротами держитесь дороги. У курганов легко сбиться.','Keep to the road beyond the gate. The barrows can be confusing.'],
'me3a.smith':['Сталь для здешних подков я меняю на шерсть.','I trade wool for the steel I use in these horseshoes.'],
'me3a.merchant':['На площади сегодня торгуют льном и мёдом.','Find linen and honey on the square today.']})
# Stable resident slots, not the species. The same guard rig serves different posts.
for idx,line in enumerate([
    ('Серебряный венец хранится в бочке у задней стены караульной.', 'The diadem rests in a barrel against the back wall of the guardhouse.'),
    ('Хочешь увидеть Андуин с высоты? В Белой башне поднимись на два пролёта.', 'For a view of the Anduin, climb two flights inside the White Tower.'),
    ('У Белого дерева площадь открыта на север. Внизу видны все четыре террасы.', 'The square by the White Tree looks north across all four terraces.'),
    ('Пряности приходят по реке. Пройди через Осгилиат и сверни на север у лесной развилки.', 'The spices arrive by river. Cross Osgiliath and turn north at the forest fork.'),
    ('Иди на восток, затем на север до развилки. Прямо путь к Чёрным вратам, направо к зелёным огням.', 'Head east, then north to the fork. Go straight for the Black Gate or right for the green lights.'),
    ('На верхнем дозоре видно, как дорога огибает отрог. Вниз ведут восточные пролёты.', 'See how the road curls around the spur from the upper watch. Take the eastern flights down.'),
    ('В бочке у печей есть запасное забрало. Вынь его и надень в ячейку шлема.', 'The barrel beside the furnaces holds a spare visor. Put it in the head slot.'),
    ('Моя смена начинается у ворот. Сначала на запад по тракту, затем на север.', 'My watch starts at the gate. First west on the road, then north.'),
    ('Сюда свозят руду. Печи по ту сторону улицы выдают две трубы.', 'The ore comes here. Across the road, two chimneys mark the furnaces.'),
    ('Над аптекой хранятся книги. Ещё выше стоят сигнальные зеркала.', 'The books are kept above the apothecary. The signal mirrors are higher still.'),
    ('Спуск в логово к югу от дороги. Пока не коснёшься звезды, пряха не выйдет.', 'The den lies south of the road. The spinner stays hidden until you touch the star.'),
    ('Пять маршей связывают двор с крышей. На каждом этаже переходи к соседнему пролёту.', 'Five flights lead from court to crown. Change to the other flight at each landing.'),
    ('За лавовым мостом держись запада. У горы ступени уходят на юг к кромке.', 'Keep west beyond the lava bridge. At the mountain, the steps lead south to the rim.'),
    ('Внизу чертят карты, а здесь мы храним старые списки караула.', 'They chart the roads downstairs. We keep the old watch rolls here.'),
    ('Перейди мост к парусной мастерской. Спуск для лодки рядом с южным краном.', 'Cross to the sail loft. The boat slip is by the southern crane.'),
    ('Синий край паруса видно с моста. В затоне можно грести до каменной перемычки.', 'Look for the blue hem of the sail from the bridge. You can row as far as the stone sill.')
],42):
    labels['me3a.local'+str(idx)]=list(line)
for idx,site in enumerate(json.load(open('docs/WORLD_ATLAS.json'))['waypoints']):
    labels['me3a.stop'+str(idx)]=[site['ru'],site['en']]
langs=['ru_RU','en_US']
for pack in [BP,RP]:
    dump(pack/'texts/languages.json',langs[::-1])
    for i,lang in enumerate(langs):
        (pack/'texts'/(lang+'.lang')).write_text(''.join(k+'='+v[i].replace('\n','%1')+'\n' for k,v in sorted(labels.items())))
