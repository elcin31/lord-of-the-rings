"""Parcel survey. X, facade Z, inward Z direction, half width, depth, room program."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Plot:
    key:str
    name:str
    x:int
    z:int
    face:int
    a:int
    d:int
    rooms:str
    style:str='burrow'
    @property
    def town(self):
        return 'Bree' if self.x>360 else 'Hobbiton'
    @property
    def road(self):
        return (56 if self.z>50 else -57 if self.z< -50 else 0)
    @property
    def limits(self):
        return self.x-self.a,self.z+min(0,self.d*self.face),self.x+self.a,self.z+max(0,self.d*self.face)

PLOTS=[
 Plot('bag_end','Бэг-Энд',0,17,1,14,19,'LKBS'),
 Plot('painter','Кисть и клевер',-39,16,1,11,15,'KLAB'),
 Plot('baker','Пекарская нора',-72,12,1,10,14,'LKPB'),
 Plot('bee','Медовый двор',39,13,1,10,16,'PKBL'),
 Plot('weaver','Дом ткачихи',69,17,1,11,17,'KLWB'),
 Plot('nursery','Сад у оврага',-69,-15,-1,12,14,'LKBG'),
 Plot('cartographer','Старые карты',-36,-18,-1,10,18,'SKBL'),
 Plot('dragon','Зелёный дракон',0,-20,-1,14,19,'TDKP','inn'),
 Plot('gardener','Окно в сад',38,-16,-1,11,14,'KGLB'),
 Plot('potter','Глиняный кувшин',68,-14,-1,10,16,'LKBA'),
 Plot('woodcarver','Резной порог',-22,69,1,11,16,'KLBC'),
 Plot('herbalist','Чабрец',19,70,1,10,15,'GLKB'),
 Plot('granary','Амбар у пашни',-28,-71,-1,10,13,'PF','barn'),
 Plot('mill','Мельница на Воде',75,-70,-1,10,15,'MP','mill'),
 Plot('pony','Гарцующий пони',429,-17,-1,15,20,'DTKB','inn'),
 Plot('smith','Кузня у ворот',392,-13,-1,10,14,'FC','forge'),
 Plot('stables','Западная конюшня',392,15,1,11,16,'HP','stable'),
 Plot('candles','Свечной дом',428,18,1,10,15,'LKBA','house'),
 Plot('cloth','Лён и шерсть',463,15,1,11,17,'WKLB','house'),
 Plot('post','Почтовый двор',468,-16,-1,11,15,'SP','post'),
 Plot('scribe','Дом летописца',411,70,1,12,16,'KLSB','house'),
 Plot('brewer','Яблочная ветвь',450,70,1,10,14,'KLPB','house'),
 Plot('guard','Караульная',411,-71,-1,11,14,'FS','watch'),
 Plot('healer','Приют травника',453,-69,-1,10,16,'GKBL','house')
]
ROLES=dict(L='Гостиная',K='Кухня',B='Спальня',S='Кабинет картографа',P='Кладовая',A='Мастерская',
           W='Ткацкая',G='Травная лавка',C='Столярная',T='Трактирная стойка',D='Обеденный зал',
           M='Жернова',H='Стойла',F='Рабочая мастерская')
