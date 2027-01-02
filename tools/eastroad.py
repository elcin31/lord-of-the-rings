"""Plan and axial sections from tests/world.py's LevelDB readback."""
from PIL import Image,ImageDraw,ImageFont,ImageColor
import numpy as np,json
from colors import color
data=np.load('build/decoded.npz')
vox=data['vox'];names=[s.split(':')[1] for s in data['names']]
a=json.load(open('docs/WORLD_ATLAS.json'))
x0,z0,X,Z=a['bounds']
dark='#12212b';gold='#ffd08a';paper='#fff6dd';teal='#96d8cb'
palette=np.array([ImageColor.getrgb('#'+color(k) if k!='air' else dark) for k in names])
def font(n,b=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def text(x,y,s,n=18,c=paper,b=False,anchor='lm'):d.text((x,y),s,font=font(n,b),anchor=anchor,fill=c)
def label(x,y,s,dx,dz,size=15):
    u,v=x+dx,y+dz
    W=d.textlength(s,font=font(size,True))/2+9
    d.line((x,y,u,v),fill=paper,width=2)
    d.ellipse((x-5,y-5,x+5,y+5),fill=gold,outline=dark,width=2)
    d.rounded_rectangle((u-W,v-15,u+W,v+15),5,fill=dark,outline='#506345')
    text(u,v,s,size,paper,True,'mm')
def section(x,z,end,y,Y,u,v,s):
    t=vox[x-x0,z-z0:end+1-z0,y+8:Y+9]
    cols=palette[t].copy()
    cols[t==0]=[41,62,77]
    for k,n in enumerate(names):
        if n.endswith('stairs'):cols[t==k]=[255,164,45]
        elif 'lamp' in n or n in ('sconce','sea_lantern','glowstone','coal_cage','fen_light'):cols[t==k]=[255,246,171]
    w,h=t.shape
    im.paste(Image.fromarray(cols[:,::-1].transpose(1,0,2).astype('uint8')).resize((s*w,s*h),Image.Resampling.NEAREST),(u,v))
    for level in range((y+9)//10*10,Y+1,10):
        b=v+(Y-level+.5)*s
        text(u-9,b,str(level),14,teal,False,'rm')
    text(u,v+h*s+17,'Z '+str(z),14,teal)
    text(u+w*s,v+h*s+17,str(end),14,teal,False,'rm')
def plan(l,t,r,b,u,v,sc):
    for x,z,m,n in a['regions']:
        x,z,m,n=max(l,x),max(t,z),min(r,m),min(b,n)
        if x>=m or z>=n:continue
        part=vox[x-x0:m-x0,z-z0:n-z0]
        h=part.shape[2]-1-(part[:,:,::-1]!=0).argmax(axis=2)
        idx=np.take_along_axis(part,h[:,:,None],axis=2)[:,:,0]
        shade=np.clip(1+.061*np.gradient(h,axis=1)+.04*np.gradient(h,axis=0),.6,1.3)
        col=(palette[idx]*shade[:,:,None]).clip(0,255).astype('uint8')
        pic=Image.fromarray(col.transpose(1,0,2)).resize(((m-x)*sc,(n-z)*sc),Image.Resampling.NEAREST)
        im.paste(pic,(u+(x-l)*sc,v+(z-t)*sc))
    def xy(x,z):return u+(x-l)*sc,v+(z-t)*sc
    for key,line in a['paths'].items():
        ps=[xy(x,z) for x,y,z in line if l<=x<r and t<=z<b]
        if len(ps)>1:d.line(ps,'#572a18',5);d.line(ps,gold,2)
    return xy

im=Image.new('RGB',(2020,1560),dark);d=ImageDraw.Draw(im)
text(60,48,'Гондор   /   Дорога от Рохана до Итилиэна',35,gold,True)
text(1955,48,'LEVELDB     •     СЕВЕР ↑     /     2 ПИКСЕЛЯ НА БЛОК',17,teal,True,'rm')
p=plan(1440,920,2400,1616,54,104,2)
for x,z,name,dx,dz in [(1510,996,'Степи Рохана',2,-85),(1510,1190,'Эдорас',115,85),(1664,996,'Стык карт',-52,109),
 (1800,1016,'Сигнальные огни',24,-118),(2020,1370,'Пеленнор',0,-85),(2020,1417,'Минас-Тирит',-160,15),
 (2020,1510,'Белое дерево',-135,78),(2020,1530,'Белая башня',84,112),(2200,1510,'Осгилиат',-32,103),
 (2240,1510,'Андуин',50,-146),(2362,1512,'Итилиэн',-48,127)]:label(*p(x,z),name,dx,dz)
text(1210,156,'Четыре террасы Белого города',26,paper,True)
for i,(y,note) in enumerate([(67,'Рынок, дом ткача и пекарня'),(77,'Караульная и кузница'),(87,'Зал совета и дом переписчика'),(97,'Цитадель, дерево и гостевые покои')]):
    text(1210,226+54*i,'Y '+str(y),20,gold,True);text(1302,226+54*i,note,20)
text(1210,505,'Выход на крышу   /   Y 117',22,teal,True)
text(55,994,'Мост Андуина',25,gold,True)
text(55,1034,'Осгилиат   /   фрагмент без подписей',17)
plan(2162,1468,2318,1556,55,1070,4)
text(55,1458,'4 пикселя на блок',16,teal)
text(55,1526,'Золотая линия — дороги. Тёмный фон вне контуров — земля за границами авторской карты.',18)
im.save('docs/Gondor.png')
im=Image.new('RGB',(1980,1320),dark);d=ImageDraw.Draw(im)
text(65,49,'Минас-Тирит   /   Подъём к Белому дереву',32,gold,True)
text(1910,49,'X 2020     •     СЕВЕР СЛЕВА',18,teal,True,'rm')
section(2020,1390,1554,60,127,81,104,11)
for i,(z,y,name) in enumerate([(1417,66,'Торговый круг'),(1441,76,'Гарнизон'),(1465,86,'Совет'),(1488,96,'Цитадель'),(1536,116,'Крыша')]):
    label(81+(z-1390)*11,104+(127-y)*11,name,-29,-117 if i!=4 else -70)
for x,u,title in [(2028,83,'Лестница в архив'),(2032,645,'Подъём на крышу')]:
    text(u,923,title+'   /   X '+str(x),21,paper,True)
    section(x,1519,1551,93,126,u,959,8)
text(1210,932,'Белая башня',25,gold,True)
for i,note in enumerate(['Y 97    Тронный зал','Y 107  Архив','Y 117  Смотровая площадка']):text(1210,1000+i*54,note,21)
text(1210,1220,'Оранжевым отмечены ступени.',17,teal)
text(81,1283,'Продольные срезы сохранённых блоков. Вверху 11 пикселей на блок, внизу 8. Без имитации клиента.',16,teal)
im.save('docs/WhiteTower.png')

# North-up, one coordinate transform throughout. Never tile the empty region bands.
im=Image.new('RGB',(2020,1600),dark);d=ImageDraw.Draw(im)
text(60,50,'Мордор   /   две дороги из Итилиэна',36,gold,True)
text(1960,50,'LEVELDB    •    СЕВЕР ↑    /    2 ПИКСЕЛЯ НА БЛОК',17,teal,True,'rm')
p=plan(2200,848,2912,1584,44,92,2)
for x,z,n,dx,dz in [
 (2240,1510,'Андуин',6,100),(2362,1512,'Итилиэн',-52,103),
 (2310,1220,'Лесная тропа',24,103),(2240,1220,'Затон',-9,-95),(2400,940,'Мораннон',-32,-126),(2530,1030,'Удун',22,-113),
 (2592,1180,'Горгорот',23,-105),(2785,1180,'Мост',-60,-82),(2840,1200,'Барад-дур',0,-165),
 (2700,1290,'Роковая гора',53,180),(2426,1480,'Минас-Моргул',-130,-86),
 (2500,1480,'Кирит-Унгол',66,-86),(2500,1531,'Логово',131,12)]:
    label(*p(x,z),n,dx,dz,18)
text(1510,158,'Северная дорога',25,gold,True)
for i,note in enumerate(['У развилки пройдите на север.', 'Путь огибает горный отрог.', 'За вратами поверните на восток', 'к литейной и складу Удуна.']):text(1510,215+i*37,note,19)
text(1510,423,'Южный перевал',25,gold,True)
for i,note in enumerate(['Мимо зелёных врат идите на восток.', 'У заставы к северу лежит крепость,', 'к югу спускаются ступени в логово.', 'Встреча начинается касанием звезды.']):text(1510,480+i*37,note,19)
text(1510,700,'Вершины',25,gold,True)
for i,(y,note) in enumerate([(91,'Дозор Мораннона'),(97,'Минас-Моргул'),(109,'Кирит-Унгол'),(111,'Край кратера'),(115,'Барад-дур')]):
    text(1510,760+47*i,'Y '+str(y),18,teal,True);text(1610,760+47*i,note,19)
text(1510,1070,'Порог Итилиэна',25,gold,True)
plan(2330,1448,2440,1534,1510,1112,4)
text(1510,1503,'Врезка   /   4 пикселя на блок',16,teal)
im.save('docs/Mordor.png')

im=Image.new('RGB',(2010,1450),dark);d=ImageDraw.Draw(im)
text(62,51,'Барад-дур   /   подъём от двора к верхнему дозору',34,gold,True)
text(62,105,'Меридиональные разрезы LevelDB     •     Оранжевым выделены ступени, светлым — источники света',18,teal)
for u,x,n in [(74,2843,'Обстановка залов'),(548,2849,'Прямые марши'),(1022,2852,'Обратные марши')]:
    text(u,167,n+'   /   X '+str(x),19,paper,True)
    section(x,1180,1219,60,127,u,204,9)
text(1470,183,'Высота ног',21,gold,True)
for i,n in enumerate(['Верхний дозор','Сигнальная палата','Зал совета','Архив цепей','Оружейная','Карты и приказы']):
    text(1470,315+i*90,'Y '+str(115-10*i),19,teal,True)
    text(1575,315+i*90,n,19)
text(75,925,'Роковая гора   /   X 2700',23,gold,True)
section(2700,1208,1319,59,126,75,979,6)
text(846,925,'Спуск в логово   /   X 2500',23,gold,True)
section(2500,1476,1547,51,108,846,979,7)
text(1443,977,'Свободный маршрут',22,gold,True)
for i,note in enumerate(['От подножия на Y 67 к ограде', 'на Y 111 ведут три марша.', 'Красное свечение у склона', 'обозначает магму и лаву.', '', 'Логово лежит ниже перевала', 'на 24 блока. Главная дорога', 'проходит мимо спуска.']):text(1443,1044+i*42,note,20)
im.save('docs/ShadowSections.png')

im=Image.new('RGB',(3216,2030),dark);d=ImageDraw.Draw(im)
text(65,67,'СРЕДИЗЕМЬЕ    /    Третья эпоха       0.5.0',49,gold,True)
text(3150,67,'ПРОЕКЦИЯ LEVELDB      •      1 ПИКСЕЛЬ НА БЛОК      /      СЕВЕР ↑',25,teal,True,'rm')
p=plan(x0,z0,X,Z,64,142,1)
d.line([p(x,z) for x,y,z in json.load(open('build/route.json'))],gold,3)
for x,z,n,dx,dz in [
 (0,6,'Шир',-36,-112),(430,0,'Бри',-43,131),(702,-32,'Заверть',-35,-103),
 (1008,0,'Ривенделл',-31,110),(1175,21,'Карадрас',20,-116),(1348,48,'Мория',3,113),(1650,48,'Лотлориэн',15,-151),
 (1536,780,'Фангорн',140,-130),(1240,880,'Изенгард',-107,-90),(1280,1140,'Хельмова Падь',-4,161),
 (1510,1190,'Эдорас',17,127),(1800,1016,'Гондорские огни',108,-155),(2020,1510,'Минас-Тирит',-157,40),
 (2240,1510,'Осгилиат',-65,-116),(2240,1220,'Затон',-96,-79),(2400,940,'Мораннон',-72,-115),(2530,1030,'Удун',82,-132),
 (2426,1480,'Минас-Моргул',-30,95),(2500,1480,'Кирит-Унгол',152,52),
 (2840,1200,'Барад-дур',-28,-127),(2700,1290,'Роковая гора',72,132)]:label(*p(x,z),n,dx,dz,24)
text(122,774,'Как читать карту',39,gold,True)
for i,note in enumerate(['Золотая линия показывает дороги и проход под горой.', 'Тёмный фон оставлен за пределами авторских участков.', 'Высота меняется от шахт и пещер до перевалов и крыш.', 'Две дороги на востоке замыкаются в кольцо.']):text(122,861+i*61,note,29)
text(122,1230,'Белый город   /   Андуин     ·     3 пикселя на блок',29,teal,True)
plan(1930,1360,2320,1580,122,1280,3)
text(2150,265,'Мораннон   /   Удун     ·     3 пикселя на блок',29,teal,True)
plan(2290,867,2590,1085,2150,321,3)
im.save('docs/Map.png')
