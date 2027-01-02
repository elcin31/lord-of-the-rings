"""Static and stepped projections of the actual armour and NPC resources from the MCWORLD."""
import io,json,math,re,zipfile,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from portraits import classic,draw_model,sheet,overlay,font,OUTPUT

east='--east' in sys.argv
with zipfile.ZipFile('dist/MiddleEarth-0.5.0.mcworld' if '--shadow' in sys.argv else 'releases/0.4.0/MiddleEarth-0.4.0.mcworld' if '--south' in sys.argv else 'releases/0.3.0/MiddleEarth-0.3.0.mcworld' if east else 'releases/0.2.0/MiddleEarth-0.2.0.mcworld') as arc:
    prefix='resource_packs/ME3A/'
    rp={p[len(prefix):]:arc.read(p) for p in arc.namelist() if p.startswith(prefix)}
def obj(path):return json.loads(rp[path])
geo={m['description']['identifier']:m['bones'] for p in rp if p.endswith('.geo.json')
     for m in obj(p)['minecraft:geometry']}
anims={k:v['bones'] for p in rp if p.startswith('animations/') for k,v in obj(p)['animations'].items()}
def load(key,attachment=False):
    path='attachables/'+key+'.json' if attachment else 'entity/'+key+'.entity.json'
    d=obj(path)['minecraft:attachable' if attachment else 'minecraft:client_entity']['description']
    assert d['identifier']=='me3a:'+key
    return d,Image.open(io.BytesIO(rp[d['textures']['default']+'.png'])),geo[d['geometry']['default']]

def sample(expression,t,d):
    # Only the sine/cosine expressions present in the shipped clips.
    if not isinstance(expression,str):return expression
    m=re.fullmatch(r'(math.abs\()?math.(sin|cos)\(query.(life_time|modified_distance_moved) \* ([.0-9]+)\)\)? \* ([-.0-9]+)',expression)
    assert m,expression
    absolute,func,source,hz,amp=m.groups()
    a=getattr(math,func)(math.radians(float(hz)*(t if source=='life_time' else d)))
    return (abs(a) if absolute else a)*float(amp)

def pose(bones,clip=None,t=0,distance=0):
    out=[]
    for b in bones:
        tracks=anims[clip].get(b['name'],{}) if clip else {}
        def values(attr):
            return np.array([sample(s,t,distance) for s in tracks.get(attr,[0,0,0])])
        x,y,z=np.radians(values('rotation'))
        a,bx,c=np.cos([x,y,z]);e,f,g=np.sin([x,y,z])
        R=np.array([[c,-g,0],[g,c,0],[0,0,1]])@np.array([[bx,0,f],[0,1,0],[-f,0,bx]])@np.array([[1,0,0],[0,a,-e],[0,e,a]])
        out.extend(dict(cube,_pose=(np.array(b['pivot']),R,values('position'))) for cube in b['cubes'])
    return out

def plate(im,d,png,boxes,i,j,angle,label,scale=8.7):
    x=170+i*260;y=130+j*405
    tile=draw_model(png,boxes,angle,scale=scale)
    overlay(im,tile,x,y)
    d.text((x,y+367),label,font=font(16,True),anchor='mm',fill='#243d37')
    return tile

def wardrobe():
    im,d=sheet(4,2,'Доспехи Цитадели   /   четыре слота','Модели и текстуры из MCWORLD 0.2.0     •     Проекция вне игры     •     Без эффектов и освещения клиента')
    _,png,_=load('gondor')
    maps=[load('citadel_'+k,True) for k in ('helm','mail','tassets','boots')]
    assert all(pic.tobytes()==png.tobytes() for _,pic,_ in maps)
    base=classic()
    full=base+pose([b for _,_,bones in maps for b in bones])
    for i,angle in enumerate([26,206,26,206]):
        plate(im,d,png,base if i<2 else full,i,0,angle,'Classic' if i<2 else '4 × attachable',8.4)
    for i,(_,_,bones) in enumerate(maps):
        plate(im,d,png,pose(bones),i,1,26,['Шлем','Кираса','Набедренники','Сабатоны'][i],8.4)
    im.save(OUTPUT/'armour.png')

def walking():
    im,d=sheet(5,2,'Ривенделл   /   модели и шаг','Модели, суставы и выражения из RP в мире 0.2.0     •     Расчёт поз по дистанции и времени вне клиента')
    frames=[]
    for j,key in enumerate(['elf','dwarf']):
        desc,png,bones=load(key)
        idle,walk=[desc['animations'][c] for c in ('idle','walk')]
        assert key in idle and key in walk
        freq=float(anims[walk]['leftLeg']['rotation'][0].split('*')[1].split(')')[0])
        for i,(angle,label) in enumerate([(28,'Покой'),(208,'Спина'),(51,'Шаг · 90°'),(51,'Шаг · 270°'),(227,'Шаг · 90°')]):
            posed=pose(bones,idle,2.7) if i<2 else pose(bones,walk,distance=(270 if i==3 else 90)/freq)
            tile=plate(im,d,png,posed,i,j,angle,label)
            if i==2:left=tile
            if i==3:assert np.abs(np.asarray(left).astype(int)-np.asarray(tile)).sum()>100000
        frames.append((png,bones,walk,freq))
    im.save(OUTPUT/'stride.png')
    gif=[]
    for k in range(16):
        scene=Image.new('RGB',(800,410),'#efe8da')
        d=ImageDraw.Draw(scene)
        for i,(png,bones,walk,freq) in enumerate(frames):
            boxes=pose(bones,walk,distance=360*k/(16*freq))
            for j,angle in enumerate([44,219]):
                tile=draw_model(png,boxes,angle,width=200,height=360,scale=8)
                scene.paste(tile,(200*(2*i+j),3),tile)
        d.text((400,371),'0.2.0   /   Шаг     •     Вычислено из моделей и анимаций RP вне Minecraft',font=font(16,True),fill='#243d37',anchor='mm')
        gif.append(scene)
    gif[0].save(OUTPUT/'walk.gif',save_all=True,append_images=gif[1:],loop=0,duration=80)

def cast():
    im,d=sheet(6,2,'Путники   /   силуэты NPC','Пропорции, плащи, бороды и оружейный декор     •     Геометрия и UV из встроенного RP 0.2.0, вне клиента')
    for i,key in enumerate(['hobbit','elf','dwarf','gondor','mage','orc']):
        desc,png,bones=load(key)
        boxes=pose(bones)
        for j in (0,1):plate(im,d,png,boxes,i,j,26+180*j,key.upper() if not j else str(len(boxes))+' кубов',8.35)
    im.save(OUTPUT/'npc.png')

def eastern(south=False):
    im,d=sheet(4,2,'Мория и Лотлориэн   /   новые обитатели','Модели и UV из встроенного RP 0.3.0     •     Проекция вне Minecraft     •     Спереди и сзади')
    if south:im,d=sheet(4,2,'Фангорн и Вестфолд   /   силуэты','Геометрия и UV из встроенного RP 0.4.0     •     Проекция вне Minecraft     •     Спереди и сзади')
    for i,(key,title) in enumerate([('rowanheart','Кряж'),('rider','Всадник'),('weaver','Пряха'),('orc','Сажа')] if south else [('orekeeper','Кремень'),('goldwarden','Янтарь'),('lamp_beetle','Искра'),('geode','Страж жеоды')]):
        desc,png,bones=load(key)
        for j in (0,1):
            boxes=pose(bones)
            # Keep all feet on the common plate baseline at different scales.
            scale=(4.5 if i==0 else 8.3) if south else 8.0 if i in (1,3) else 9.5
            for cube in boxes:cube['_pose'][2][1]-=16*(9.5/scale-1)
            plate(im,d,png,boxes,i,j,29+180*j,title if j==0 else f"{len(boxes)} кубов",scale)
    im.save(OUTPUT/('south.png' if south else 'east.png'))

def south_detail():
    im,d=sheet(4,2,'Гребень всадника и энт   /   0.4.0','Сверху Classic и шлем из RP     •     Снизу расчёт двух клипов Кряжа     •     Вне Minecraft')
    desc,png,bones=load('horse_crest',True)
    texture=png.convert('RGBA')
    with zipfile.ZipFile('releases/0.4.0/MiddleEarth-0.4.0-Skins.mcpack') as arc:
        skin=Image.open(io.BytesIO(arc.read('watch.png')))
        texture.paste(skin,(0,0))
    helmet=pose(bones)
    assert all(face['uv'][1]>=64 for c in helmet for face in c['uv'].values())
    for i,angle in enumerate([28,208,28,208]):
        plate(im,d,texture,classic()+([] if i<2 else helmet),i,0,angle,'Classic' if i<2 else 'Гребень всадника',8.4)
    desc,png,bones=load('rowanheart')
    for i,(clip,t,dist) in enumerate([('idle',0,0),('idle',6,0),('walk',0,2.2),('walk',0,6.6)]):
        boxes=pose(bones,desc['animations'][clip],t,dist)
        scale=4.5
        for c in boxes:c['_pose'][2][1]-=16*(9.5/scale-1)
        plate(im,d,png,boxes,i,1,39,('Покой' if i<2 else 'Шаг')+'   /   '+str(i%2+1),scale)
    im.save(OUTPUT/'south-detail.png')

def shadow():
    im,d=sheet(5,2,'Гондор и Мордор   /   рост и силуэт','MCWORLD 0.5.0    •    Проекции реальных геометрий и текстур RP    •    Передний и задний ракурс вне игры')
    for i,(key,title) in enumerate([('warden','Страж'),('illuminator','Переписчица'),('smelter','Плавильщик'),
                                     ('reedguard','Болотный страж'),('spindle','Опаловая пряха')]):
        desc,png,bones=load(key)
        for j,yaw in enumerate((30,210)):
            plate(im,d,png,pose(bones),i,j,yaw,title,6.1 if key=='spindle' else 7.7)
    im.save(OUTPUT/'shadow.png')
    im,d=sheet(4,2,'Забрало и пряха   /   рельеф и шаг','MCWORLD 0.5.0    •    Верхний ряд показывает слот головы    •    Нижний ряд рассчитан по выражениям анимации RP')
    _,png,bones=load('slag_mask',True)
    texture=png.convert('RGBA')
    with zipfile.ZipFile('dist/MiddleEarth-0.5.0-Skins.mcpack') as arc:
        texture.paste(Image.open(io.BytesIO(arc.read('watch.png'))),(0,0))
    for i,yaw in enumerate([28,208,28,208]):
        plate(im,d,texture,classic()+([] if i<2 else pose(bones)),i,0,yaw,'Classic' if i<2 else 'Classic + забрало',7.9)
    desc,png,bones=load('spindle')
    for i,(t,distance) in enumerate([(0,0),(.7,0),(0,90/102),(0,270/102)]):
        clip=desc['animations']['idle' if i<2 else 'walk']
        result=plate(im,d,png,pose(bones,clip,t,distance),i,1,39,('Покой' if i<2 else 'Шаг')+'   /   '+str(i%2+1),6.1)
        if i%2:assert result.tobytes()!=prior
        prior=result.tobytes()
    im.save(OUTPUT/'shadow-detail.png')

if __name__=='__main__':
    if '--shadow' in sys.argv:
        shadow()
        sys.exit()
    if '--south' in sys.argv:south_detail()
    if east or '--south' in sys.argv:eastern('--south' in sys.argv)
    else:wardrobe();cast();walking()
