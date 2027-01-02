"""Plan drawings from tests/world.py's independently decoded voxel array."""
import numpy as np,json
from PIL import Image,ImageDraw,ImageFont,ImageColor
from pathlib import Path
from colors import color
data=np.load('build/decoded.npz')
vox=data['vox']
names=[s.split(':')[1] for s in data['names']]
atlas=json.load(open('docs/WORLD_ATLAS.json'))
x0,z0,*_=atlas['bounds']
buildings=json.load(open('docs/BUILDING_REGISTER.json'))
out=Path('docs/checks');out.mkdir(exist_ok=True)
font=lambda size:ImageFont.truetype('DejaVuSans.ttf',size)
bold=lambda size:ImageFont.truetype('DejaVuSans-Bold.ttf',size)
def top(arr):
    hei=arr.shape[2]-1-np.argmax(arr[:,:,::-1]!=0,axis=2)
    return np.take_along_axis(arr,hei[:,:,None],axis=2)[:,:,0],hei
def plotmap():
    idx,y=top(vox[:1904,:448])
    pal=np.array([ImageColor.getrgb('#'+color(k)) for k in names])
    shade=np.clip(1+.059*(y-np.roll(y,1,1))+.045*(y-np.roll(y,1,0)),.68,1.30)
    a=np.clip(pal[idx]*shade[:,:,None],0,255).astype('uint8')
    im=Image.fromarray(np.transpose(a,[1,0,2])).resize((3808,896),Image.Resampling.NEAREST)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,3808,74),'#172e2b')
    d.text((29,17),'ТРЕТЬЯ ЭПОХА    /    Шир — Бри — Ривенделл — Мория — Лотлориэн',font=bold(31),fill='#fff5d5')
    d.text((3766,37),'1 904 × 448     •     3 332 чанка     •     СЕВЕР ↑',anchor='rm',font=font(19),fill='#e8ca85')
    def coords(x,z):return ((x-x0)*2,(z-z0)*2)
    route=[coords(x,z) for x,y,z in json.load(open('build/route.json'))]
    d.line(route,fill='#543b25',width=7);d.line(route,fill='#ffd774',width=3)
    for x,z,label,dx,dz in [(0,6,'Бэг-Энд',-80,115),(0,-20,'Зелёный дракон',-55,-207),(75,-70,'Мельница',53,-92),
        (104,0,'Вода',18,103),(239,0,'Брендивайн',-18,-133),(299,76,'Старый лес',-58,99),
        (365,0,'Ворота Бри',-72,-162),(429,-17,'Гарцующий пони',46,-208),(430,0,'Площадь Бри',68,175),(702,-32,'Заверть',23,-161),(938,0,'Бруинен',-75,160),(935,-38,'Водопады',-80,-165),(1008,0,'Ривенделл',55,116),
        (1175,21,'Карадрас',-48,-170),(1268,48,'Западные врата',-97,130),(1348,48,'Кхазад-дум',-50,-154),
        (1434,48,'Мост',-40,136),(1510,48,'Восточные врата',-24,-184),(1619,48,'Карас Галадон',12,133),
        (1650,14,'Зал встречи',5,-106)]:
        u,v=coords(x,z);s,t=u+dx,v+dz
        d.line([(u,v),(s,t)],fill='#fdf1cd',width=2)
        d.ellipse((u-6,v-6,u+6,v+6),'#f8cb65','#162926',2)
        width=d.textlength(label,font=bold(18))/2+12
        d.rounded_rectangle((s-width,t-16,s+width,t+16),radius=6,fill='#172e2b')
        d.text((s,t-1),label,font=bold(18),anchor='mm',fill='#fff5d5')
    d.rectangle((0,850,3808,896),'#172e2b')
    d.text((30,873),'ПРОЕКЦИЯ LEVELDB     /     Золотом отмечен проверенный путь в Лотлориэн, включая подземный переход',font=font(17),fill='#fff5d5',anchor='lm')
    d.line([(2382,872),(2510,872)],fill='#e8ca85',width=4)
    d.text((2521,872),'64 м',font=font(16),fill='#e8ca85',anchor='lm')
    im.save('docs/North.png')
def roomplan(b):
    x,y,z,X,Y,Z=b['bounds']
    ii,he=top(vox[x-x0:X-x0+1,z-z0:Z-z0+1,y+8:y+11])
    sc=12 if b["region"]=="Moria" else 22;w,h=ii.shape
    im=Image.new('RGB',(max(560,w*sc+44),h*sc+117),'#142b28')
    d=ImageDraw.Draw(im)
    d.text((22,12),b['name'],font=bold(21),fill='#fff2ca')
    d.text((im.width-22,17),'X %s   Z %s'% (b['entrances'][0][0],b['entrances'][0][2]),font=font(14),anchor='ra',fill='#f7ce7d')
    for u,v in np.ndindex(ii.shape):
        a,c=22+sc*u,53+sc*v
        name=names[ii[u,v]]
        fill='#'+color(name)
        d.rectangle((a,c,a+sc-1,c+sc-1),fill=fill,outline='#261d18' if he[u,v]==2 else '#4e3827')
        if name.endswith('_door') or [x+u,y+1,z+v] in b['entrances']:d.rectangle((a+2,c+2,a+sc-3,c+sc-3),fill='#f4d447')
        if name=='lantern':d.ellipse((a+5,c+5,a+17,c+17),fill='#ffeab9')
        if name=='bookshelf':
            for e in range(3):d.line((a+4,c+5+5*e,a+17,c+5+5*e),fill='#ffc276',width=2)
        if name=='barrel':d.ellipse((a+3,c+3,a+18,c+18),outline='#2d2117',width=2)
    for room in b['rooms']:
        u,_,v=room['target']
        a,c=22+(u-x+.5)*sc,53+(v-z+.5)*sc
        d.ellipse((a-5,c-5,a+5,c+5),fill='#c1f2c4',outline='#203328')
    d.text((22,im.height-44),f'Срез Y {y}–{y+2}   •   жёлтый вход   •   зелёные точки обхода',font=font(15),fill='#fff2ca')
    im.save(Path('docs')/b['frame'])
    return im
plotmap()
page=Image.new('RGB',(4*349,((len(buildings)+3)//4)*255),'#10201e')
for i,b in enumerate(buildings):
    im=roomplan(b);im.thumbnail((343,249))
    page.paste(im,(i%4*349,i//4*255))
page.save('docs/Interiors.png')
