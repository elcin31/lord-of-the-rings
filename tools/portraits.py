"""Orthographic depth-buffer renderer of real archive textures. No Minecraft assets.
Coordinate system used here: Y up, face looks toward -Z, left hand at +X.
"""
import io,json,math,zipfile,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache

OUTPUT=Path('docs/skins')
NEW=Path('releases/0.2.0/MiddleEarth-0.2.0-Skins.mcpack')
OLD=Path('releases/0.1.0/MiddleEarth-0.1.0-Skins.mcpack')
# Classic meridian, at rest. Width, height and depth are in skin pixels.
CLASSIC=[
    ([-4,24,-4],[8,8,8],[0,0],[32,0]),
    ([-4,12,-2],[8,12,4],[16,16],[16,32]),
    ([-8,12,-2],[4,12,4],[40,16],[40,32]),
    ([4,12,-2],[4,12,4],[32,48],[48,48]),
    ([-4,0,-2],[4,12,4],[0,16],[0,32]),
    ([0,0,-2],[4,12,4],[16,48],[0,48])]
def classic():
    return [dict(origin=o,size=s,uv=tex,inflate=0 if layer==0 else .5 if i==0 else .25)
        for i,(o,s,b,h) in enumerate(CLASSIC) for layer,tex in enumerate([b,h])]

def faces(c):
    k=c.get('inflate',0)
    x,y,z=np.array(c['origin'])-k
    w,h,d=np.array(c['size'])+2*k
    X,Y,Z=x+w,y+h,z+d
    # origin, texel-right axis, texel-down axis, normal and UV box
    for name,p,r,b,n,offset in [
        ('north',(x,Y,z),(w,0,0),(0,-h,0),(0,0,-1),(d-k*2,d-k*2)),
        ('south',(X,Y,Z),(-w,0,0),(0,-h,0),(0,0,1),(2*d+w-k*6,d-k*2)),
        ('east',(X,Y,z),(0,0,d),(0,-h,0),(1,0,0),(d+w-k*4,d-k*2)),
        ('west',(x,Y,Z),(0,0,-d),(0,-h,0),(-1,0,0),(0,d-k*2)),
        ('up',(x,Y,Z),(w,0,0),(0,0,-d),(0,1,0),(d-k*2,0)),
        ('down',(x,y,Z),(w,0,0),(0,0,-d),(0,-1,0),(w+d-k*4,0))]:
        uv=c['uv']
        if isinstance(uv,dict):
            if name not in uv:continue
            u,v=uv[name]['uv']; a,l=uv[name]['uv_size']
        else:
            u,v=np.add(uv,offset)
            a,l=np.linalg.norm(r)-2*k,np.linalg.norm(b)-2*k
        yield np.array([p,r,b]),np.array(n),np.array([u,v,a,l])

def draw_model(im,boxes,yaw,width=252,height=360,scale=9.6,tilt=10):
    S=2
    W,H=width*S,height*S
    src=np.array(im.convert('RGBA'))
    theta,phi=map(math.radians,(yaw,tilt))
    C,T=math.cos(theta),math.sin(theta)
    V=np.array([T*math.cos(phi),math.sin(phi),-C*math.cos(phi)])
    A=np.array([[C,0,T],[-T*math.sin(phi),math.cos(phi),C*math.sin(phi)],V])
    A[0]*=S*scale; A[1]*=-S*scale
    depth=np.full((H,W),-1e5)
    buf=np.zeros((H,W,4),np.float32)
    for c in boxes:
        for vectors,n,(u,v,w,h) in faces(c):
            if '_pose' in c:
                pivot,matrix,offset=c['_pose']
                vectors=vectors@matrix.T
                vectors[0]+=pivot+offset-matrix@pivot
                n=matrix@n
            if V@n<1e-5:continue
            p,r,b=vectors@A.T
            p=p+np.array((W*.5,H*.482,0))-A[:,1]*16
            corners=np.array([p,p+r,p+b,p+r+b])
            x,y=np.maximum(0,np.floor(corners.min(0)[:2]).astype(int))
            X,Y=np.minimum([W,H],np.ceil(corners.max(0)[:2]).astype(int))
            if X<=x or Y<=y:continue
            j,i=np.mgrid[y:Y,x:X]+.5
            det=r[0]*b[1]-r[1]*b[0]
            s=((i-p[0])*b[1]-(j-p[1])*b[0])/det
            t=((j-p[1])*r[0]-(i-p[0])*r[1])/det
            z=p[2]+s*r[2]+t*b[2]
            mask=(s>=0)&(s<1)&(t>=0)&(t<1)&(z>depth[y:Y,x:X])
            iy,ix=np.where(mask)
            col=src[np.floor(v+h*t[mask]).astype(int),np.floor(u+w*s[mask]).astype(int)]
            solid=col[:,3]>0
            iy,ix,col=iy[solid],ix[solid],col[solid].astype(float)
            strength=1.09 if n[1]>.6 else .80 if abs(n[0])>.6 else 1.0
            # Soft contact shadows below the head. Material colour always comes from the atlas.
            world_y=vectors[0,1]+vectors[2,1]*t[iy,ix]
            ao=1-.18*np.exp(-np.maximum(0,24-world_y)*.9)*(world_y<24)
            col[:,:3]*=strength*ao[:,None]
            depth[iy+y,ix+x]=z[iy,ix]
            buf[iy+y,ix+x]=col
    rgba=buf.reshape(height,S,width,S,4).mean(axis=(1,3))
    rgba[:,:,:3]/=np.maximum(rgba[:,:,3:4]/255,.001)
    return Image.fromarray(rgba.clip(0,255).astype('uint8'))

@lru_cache(None)
def font(pt,bold=False,serif=False):
    return ImageFont.truetype('DejaVu'+('Serif' if serif else 'Sans')+('-Bold' if bold else '')+'.ttf',pt)
def sheet(cols,rows,title,sub,header=130,bg='#efe8da',cw=260,rh=405):
    w=cw*cols+80;h=rh*rows+header+44
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    d.text((40,26),title,font=font(36,True,True),fill='#263e37')
    d.text((41,81),sub,font=font(17),fill='#635440')
    d.line((41,113,w-42,113),fill='#a38c64',width=2)
    return im,d
def overlay(sheet,tile,x,y):
    # Small diffuse footprint, clear of the actual geometry.
    d=ImageDraw.Draw(sheet)
    for i in range(10):
        d.ellipse((x-89+5*i,y+313+i,x+89-5*i,y+341-i),fill=(229-4*i,219-4*i,202-4*i))
    sheet.paste(tile,(x-tile.width//2,y),tile)
def load_players(path):
    with zipfile.ZipFile(path) as a:
        player_names=json.loads(a.read('skins.json'))['skins']
        ru=dict(s.split('=',1) for s in a.read('texts/ru_RU.lang').decode().splitlines())
        return {s['localization_name']:(ru['skin.ME3A.'+s['localization_name']],Image.open(io.BytesIO(a.read(s['texture'])))) for s in player_names}

def players():
    old=load_players(OLD); new=load_players(NEW)
    for keys,path,title in [(list(old),'shire','Жители Шира и Бри'),(list(new)[7:],'travellers','Путники Средиземья')]:
        im,d=sheet(len(keys),2,title,'MIDDLE-EARTH     /     0.2.0      •      Classic 64 × 64      •      Обе UV-оболочки      •      Расчётный вид из MCPACK, вне клиента')
        for i,key in enumerate(keys):
            name,png=new[key]
            x=170+i*260
            for j,angle in enumerate([26,206]):
                overlay(im,draw_model(png,classic(),angle),x,130+405*j)
            d.text((x,506),name,font=font(16,True),fill='#253c35',anchor='mm')
            d.text((x,906),key.upper(),font=font(15,True),fill='#82643c',anchor='mm')
        im.save(OUTPUT/(path+'.png'))
    im,d=sheet(4,7,'Семь жителей   /   до и после','Слева 0.1.0, справа 0.2.0     •     Одинаковые модель, масштаб и ракурсы     •     Рендер текстур из MCPACK')
    for j,key in enumerate(old):
        y=130+j*405
        d.line((560,y+14,560,y+337),fill='#bcac91')
        for i,pack in enumerate([old,new]):
            for side,angle in enumerate([26,206]):
                name,png=pack[key]
                overlay(im,draw_model(png,classic(),angle),170+(i*2+side)*260,y)
            d.text((300+i*520,y+370),name+('   /   0.2.0' if i else '   /   0.1.0'),
                   font=font(19,True),anchor='mm',fill='#243d37' if i else '#755e45')
        d.line((40,y+397,1080,y+397),fill='#cbbaa0')
    im.save(OUTPUT/'before-after.png')
if __name__=='__main__':players()
