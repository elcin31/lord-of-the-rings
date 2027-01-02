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
        elif 'lamp' in n or n in ('sconce','sea_lantern','glowstone'):cols[t==k]=[255,246,171]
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
