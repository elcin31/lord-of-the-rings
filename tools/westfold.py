"""Plan and longitudinal cutaways drawn only from the public LevelDB decoder."""
from PIL import Image,ImageDraw,ImageFont,ImageColor
import numpy as np,json
from pathlib import Path
from colors import color
data=np.load('build/decoded.npz')
vox=data['vox']
names=[s.split(':')[1] for s in data['names']]
a=json.load(open('docs/WORLD_ATLAS.json'))
x0,z0,X,Z=a['bounds']
dark='#102823';ink='#193932';gold='#ffcf73';paper='#fff1d2';teal='#87d5c3'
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
def header(title,desc):
    text(55,43,title,32,paper,True)
    text(im.width-54,43,desc,17,gold,True,'rm')
    d.line((55,79,im.width-55,79),fill='#5a7564',width=2)

plan=Image.new('RGB',(X-x0,Z-z0),dark)
chunks=0
for x,z,u,v in a['regions']:
    part=vox[x-x0:u-x0,z-z0:v-z0]
    h=part.shape[2]-1-(part[:,:,::-1]!=0).argmax(axis=2)
    idx=np.take_along_axis(part,h[:,:,None],axis=2)[:,:,0]
    shade=np.clip(1+.061*np.gradient(h,axis=1)+.04*np.gradient(h,axis=0),.6,1.3)
    col=(palette[idx]*shade[:,:,None]).clip(0,255).astype('uint8')
    plan.paste(Image.fromarray(col.transpose(1,0,2)),(x-x0,z-z0))
    chunks+=(u-x)*(v-z)//256
im=Image.new('RGB',(2020,1670),dark);d=ImageDraw.Draw(im)
header('Третья эпоха   /   Дороги юга','0.4.0     •     LEVELDB     /     '+str(chunks)+' ЧАНКА     /     СЕВЕР ↑')
im.paste(plan,(55,106))
p=lambda x,z:(55+x-x0,106+z-z0)
for k,vs in [('westward',json.load(open('build/route.json'))),*a['paths'].items()]:
    path=[p(x,z) for x,y,z in vs]
    d.line(path,'#704125',5)
    d.line(path,gold if k in ['westward','south','coomb','west','ring','court'] else paper,2)
for x,z,s,u,v in [(0,6,'Хоббитон',-43,103),(430,0,'Бри',0,94),(702,-32,'Заверть',0,-93),(1008,0,'Ривенделл',-31,98),
    (1175,21,'Карадрас',-33,-112),(1348,48,'Мория',0,102),(1619,48,'Лотлориэн',0,-138),(1576,239,'Старая граница',-182,24),
    (1542,475,'Теснина',-137,10),(1536,780,'Фангорн',-135,-57),(1466,780,'Круг камней',-83,59),
    (1556,913,'Переправа',93,19),(1510,996,'Рохан',91,44),(1510,1190,'Эдорас',117,32),
    (1280,996,'Вестфолд',61,46),(1240,880,'Изенгард',-50,-110),(1280,1140,'Хельмова Падь',-78,-66),
    (1280,1216,'Агларонд',4,41)]:label(*p(x,z),s,u,v)
text(58,597,'Детали поселений',27,paper,True)
text(1260,597,'Четыре фрагмента  •  один блок равен двум пикселям',16,teal,False,'rm')
for i,(x,z,title,code) in enumerate([(1506,770,'01    Фангорн','Кряж и круг камней'),(1510,1140,'02    Эдорас','Террасы и Медусельд'),
    (1280,1140,'03    Хельмова Падь','Стена и двор'),(1240,880,'04    Изенгард','Сады, башня и печи')]):
    u=55+(i%2)*617;v=638+(i//2)*471
    d.rectangle((u,v,u+590,v+445),fill=ink)
    crop=plan.crop((x-x0-142,z-z0-96,x-x0+142,z-z0+96))
    im.paste(crop.resize((568,384),Image.Resampling.NEAREST),(u+11,v+10))
    text(u+16,v+418,title,19,gold,True);text(u+574,v+418,code,15,paper,False,'rm')
d.line((55,1609,1965,1609),fill='#5a7564',width=2)
text(55,1635,'Золотая линия показывает основной путь, светлая — боковые дороги. Тёмный фон за контуром обозначает участки вне авторской карты.',17,paper)
d.line((1717,1634,1845,1634),fill=gold,width=4);text(1858,1635,'128 блоков',16,gold)
im.save('docs/Map.png')

# True sections. No perspective, back walls, generated silhouettes or artificial room fills.
im=Image.new('RGB',(1950,1300),dark);d=ImageDraw.Draw(im)
header('Горные крепости   /   Разрезы','0.4.0     •     БЛОКИ ИЗ MCWORLD     /     СЕВЕР СЛЕВА')
def section(u,v,x,z,Z,y,Y,s):
    t=vox[x-x0,z-z0:Z+1-z0,y+8:Y+9]
    cols=palette[t].copy()
    cols[t==0]=[37,68,64]
    for k,n in enumerate(names):
        if n.endswith('stairs'):cols[t==k]=[255,178,65]
        elif 'lamp' in n or n in ('sconce','sea_lantern','glowstone'):cols[t==k]=[255,246,171]
    w,h=t.shape
    im.paste(Image.fromarray(cols[:,::-1].transpose(1,0,2).astype('uint8')).resize((s*w,s*h),Image.Resampling.NEAREST),(u,v))
    for level in range((y+9)//10*10,Y+1,10):
        b=v+(Y-level+.5)*s
        text(u-9,b,str(level),13,teal,False,'rm');d.line((u-5,b,u,b),fill=teal)
    text(u,v+h*s+17,'Z '+str(z),14,teal)
    text(u+w*s,v+h*s+17,str(Z),14,teal,False,'rm')
    return lambda c,b:(u+(c-z+.5)*s,v+(Y-b+.5)*s)
text(58,118,'01    Хельмова Падь',23,gold,True)
text(1894,118,'X 1280    /    центральная ось ворот, двора и спуска в Агларонд    /    11 пикселей на блок',16,paper,False,'rm')
q=section(94,149,1280,1081,1240,51,87,11)
for c,b,s,dx,dy in [(1103,83,'Длинная стена',119,-9),(1140,72,'Двор',0,-106),(1190,62,'Лестница',-100,-100),(1216,56,'Агларонд',15,-95)]:
    label(*q(c,b),s,dx,dy)
for u,x,z,Z,y,Y,title in [(92,1240,865,895,61,126,'02    Залы Ортханка'),(564,1249,865,895,61,126,'03    Западные марши'),
        (1036,1251,865,895,61,126,'04    Восточные марши'),(1508,1240,1074,1104,61,126,'05    Дозор Рога')]:
    text(u,604,title,20,gold,True)
    text(u,640,'X '+str(x)+'     /     Y 61–126',15,teal)
    section(u,671,x,z,Z,y,Y,8)
    # Each adjacent pair shows complementary flights in a separate stairwell.
d.line((55,1242,1895,1242),fill='#5a7564',width=2)
text(58,1268,'Оранжевый — ступени, светло-жёлтый — источники света. Попарные пролёты соединены на площадках. В нижнем ряду восемь пикселей на блок.',17,paper)
im.save('docs/Towers.png')
