"""Side by side surface heights from the two actual LevelDBs. Empty chunks stay empty."""
from pathlib import Path
import tempfile,zipfile,leveldb,struct
import numpy as np
from PIL import Image,ImageDraw,ImageFont
dark='#12212b';gold='#ffd08a';paper='#fff6dd';teal='#96d8cb'
im=Image.new('RGB',(2752,1060),dark)
d=ImageDraw.Draw(im)
def text(x,y,s,n,c=paper,b=True,anchor='lm'):
    d.text((x,y),s,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n),anchor=anchor,fill=c)
text(52,59,'От Рохана до пепельных равнин',44,gold)
text(2700,58,'ПОВЕРХНОСТЬ LEVELDB     /     СЕВЕР ↑     /     1 ПИКСЕЛЬ НА БЛОК',21,teal,True,'rm')
for col,(folder,v) in enumerate([('checkpoints/0.4.1','0.4.1'),('dist','0.5.0')]):
    h=np.zeros((1312,768),dtype=int);u=48+col*1344
    with tempfile.TemporaryDirectory(dir='build') as temp:
        with zipfile.ZipFile(Path(folder)/('MiddleEarth-'+v+'.mcworld')) as world:world.extractall(temp)
        db=leveldb.LevelDB(temp+'/db')
        for x in range(1600,2912,16):
            for z in range(848,1616,16):
                p=struct.pack('<ii',x//16,z//16)+b'+'
                if p in db:h[x-1600:x-1584,z-848:z-832]=np.frombuffer(db[p][:512],dtype='<u2').reshape(16,16).T-65
        db.close()
    hgt=np.array([58,64,70,83,98,118,127])
    pal=np.array([[39,92,134],[74,127,126],[106,150,108],[198,170,104],[180,99,66],[255,208,138],[255,252,238]])
    cols=np.stack([np.interp(h,hgt,c) for c in pal.T],axis=-1)
    shade=np.clip(1+.061*np.gradient(h,axis=1)+.04*np.gradient(h,axis=0),.55,1.3)
    img=(cols*shade[:,:,None]).clip(0,255).astype('uint8')
    img[h==0]=[25,46,57]
    im.paste(Image.fromarray(img.transpose(1,0,2)),(u,177))
    text(u,137,v+('     /     до Итилиэна' if not col else '     /     затон, перевал и Горгорот'),28)
    for x,z,label in [(2020,1510,'Минас-Тирит'),(2362,1512,'Итилиэн'),(2400,940,'Мораннон'),
                      (2840,1200,'Барад-дур'),(2700,1290,'Кратер'),(2240,1220,'Затон')]:
        if not h[x-1600,z-848]:continue
        X,Y=x-1600+u,z-848+177
        d.ellipse((X-6,Y-6,X+6,Y+6),fill=gold,outline=dark,width=2)
        d.line((X,Y+7,X,Y+33),fill=paper,width=2)
        d.rounded_rectangle((X-85,Y+32,X+85,Y+64),6,fill=dark)
        text(X,Y+47,label,20,paper,True,'mm')
text(51,998,'Y верхнего блока',24)
for i,(c,y) in enumerate(zip(pal,hgt)):
    x=353+135*i
    d.rectangle((x,982,x+38,1014),fill=tuple(c.tolist()))
    text(x+51,998,str(y),22)
text(2700,998,'Фон без рельефа обозначает участки вне сохранения. Кадры в одном масштабе.',23,teal,False,'rm')
im.save('docs/Expansion.png')
