"""Same scale, same height shader and camera window on both shipping databases."""
import numpy as np,sys,json
from PIL import Image,ImageDraw,ImageFont,ImageColor
from colors import color
sys.path.insert(0,'tests')
import world as reader
base='releases/0.3.0/MiddleEarth-0.3.0.mcworld'
reader.z1=240
reader.atlas.update(regions=[[-176,-208,1728,240]],residents=reader.atlas['residents'][:30],waypoints=reader.atlas['waypoints'][:22])
old,names,*_=reader.read_world(base)
current=np.load('build/decoded.npz')
dark='#102823';paper='#fff1d2';gold='#ffcf73'
im=Image.new('RGB',(1492,1126),dark);d=ImageDraw.Draw(im)
def text(x,y,s,n=18,c=paper):
    d.text((x,y),s,font=ImageFont.truetype('DejaVuSans-Bold.ttf',n),anchor='lm',fill=c)
text(30,40,'Южный выход Лотлориэна',30)
text(1040,40,'X 1488–1663    /    Z 24–255',20,gold)
for side,(ar,nn,end,label) in enumerate([(old,names,240,'0.3.0    /    Край прежней карты'),(current['vox'],current['names'],256,'0.4.0    /    Дорога в Фангорн')]):
    x=30+728*side
    text(x,98,label,21,gold)
    part=ar[1488+176:1664+176,24+208:end+208]
    h=part.shape[2]-1-(part[:,:,::-1]!=0).argmax(axis=2)
    palette=np.array([ImageColor.getrgb('#'+color(k.split(':')[1])) for k in nn])
    idx=np.take_along_axis(part,h[:,:,None],axis=2)[:,:,0]
    shade=np.clip(1+.061*np.gradient(h,axis=1)+.04*np.gradient(h,axis=0),.6,1.3)
    col=(palette[idx]*shade[:,:,None]).clip(0,255).astype('uint8')
    im.paste(Image.fromarray(col.transpose(1,0,2)).resize((704,(end-24)*4),Image.Resampling.NEAREST),(x,135))
    for j in range(0,704,16):d.line((x+j,999,x+j+8,999),fill=paper,width=2)
    if not side:text(x+14,1031,'За этой линией нет записанных чанков 0.3.0',16)
text(30,1093,'План LevelDB без наложения маршрута. Пунктир отмечает Z 240. Четыре пикселя на блок.',17)
im.save('docs/Seam.png')
