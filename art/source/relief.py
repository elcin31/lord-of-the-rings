"""Model-space tailoring for jointed NPCs and wearable accessories, units = 1/16 block."""
from PIL import Image
from tailor import CAST, colors, faces

MATERIALS='shawvgbmlnturiop'
DIRECTIONS=dict(north='front',south='back',east='left',west='right',up='top',down='bottom')
SHORT={'gardener','baker','miller','host','hobbit','dwarf'}
GEAR={
    'slag_mask':('smelter','head','Забрало плавильщика','Smelter visor'),
    'swan_crown':('warden','head','Венец Белой башни','White Tower diadem'),
    'horse_crest':('rider','head','Гребень конной стражи','Horse guard crest'),
    'hill_mantle':('hobbit','chest','Накидка Зелёных холмов','Green Hills mantle'),
    'citadel_mail':('gondor','chest','Наплечники Цитадели','Citadel pauldrons'),
    'forge_braids':('dwarf','head','Косы литейщика','Foundry braids'),
    'vale_circlet':('elf','head','Венец долины','Vale circlet')}

def atlas(key,costume=None):
    # The upper half is a complete copy of the player UV. Four intensities
    # per textile in the lower half give each fold its own directional weave.
    img=Image.new('RGBA',(64,128))
    img.paste(Image.open('skins/'+key+'.png'),(0,0))
    pal=colors(costume or CAST[key])
    for i,typ in enumerate(MATERIALS):
        for tier in range(4):
            u,v=(i%8)*8,64+i//8*32+tier*8
            for y in range(8):
                for x in range(8):
                    q=1+tier
                    if typ in 'mgut':
                        q+=int(x==0 or y==0)+int((x+y)%7 in (2,3))-int(y==7 or x==7)
                    elif typ=='h':
                        q+=[0,1,-1,0,1,0,-1,0][(x+y//4)%8]+int(y==2)
                    else:
                        q+=int(x in (1,5))+int(y==0)-int(x in (0,7) or y==7)
                    img.putpixel((u+x,v+y),pal[typ][q]+(255,))
    return img

def add(out,x,y,z,w,h,d,m,tier=2):
    """Place a relief using X centre and bottom/front coordinates."""
    i=MATERIALS.index(m)
    uv={}
    for side in DIRECTIONS:
        t=max(0,min(3,tier+(side=='up')-(side=='down')))
        uv[side]=dict(uv=[i%8*8,64+i//8*32+t*8],uv_size=[8,8])
    out.append(dict(origin=[round(x-w/2,3),round(y,3),round(z,3)],size=[w,h,d],uv=uv))

def base(part,origin,size):
    cubes=[]
    for layer in (0,1):
        uv={k:dict(uv=[u,v],uv_size=[w,h]) for k,f in DIRECTIONS.items()
            for u,v,w,h in [faces(part,layer)[f]]}
        cubes.append(dict(origin=origin,size=size,uv=uv,inflate=(.45 if part=='head' else .23)*layer))
    return cubes

def mantle(body,arms,y,length):
    # Seven unequal pleats, contrasting stitches at the scalloped lower edge.
    for i in range(-3,4):
        drop=length-abs(i)*.78
        z=2.32+.36*(i%2)
        add(body,i*1.52,y-drop,z,1.52,drop-.5,1.01,'v',2-i%2)
        add(body,i*1.52,y-drop+.25,z+.91,1.50,.52,.25,'g',2)
        if i in (-3,-1,1,3):add(body,i*1.52,y-drop+.87,z+.99,.48,.6,.18,'g',3)
    for h in range(3):
        add(body,0,y-1.6-1.6*h,3.55+h*.17,10-2.7*h,2,1.4,'v',3-h%2)
    for s,a in arms.items():
        add(a,s*6.05,y-2.6,-2.62,4.76,3.08,5.26,'v',2)
        add(a,s*6.75,y-3.4,-2.78,3.52,1.1,5.46,'v',1)
        add(a,s*7.52,y-4.1,-2.87,2.1,1,5.65,'v',2)
        add(body,s*3.1,y-2.36,-2.65,2.34,2.39,1,'v',2)
        add(body,s*1.9,y-2.16,-3.04,1.4,1.36,.7,'g',3)
        add(body,s*1.9,y-1.84,-3.14,.65,.68,.22,'b',0)

def plates(arms,y,edge='g',dark=False):
    for s,a in arms.items():
        # Offset lames follow the arms. Small rivets stand proud of the rim.
        for j in range(3):
            add(a,s*(5.98+.26*j),y-1.45-1.22*j,-3.13+j*.14,4.25+.28*j,1.33,6.26-j*.28,'m',3-j//2-dark)
            add(a,s*(5.98+.26*j),y-1.8-1.22*j,-3.19+j*.14,4.33+.28*j,.4,6.38-j*.28,edge,2)
        add(a,s*6,y-.17,-2.45,3.55,.97,4.9,'m',3-dark)
        for t in (4.65,7.36):
            add(a,s*t,y-1.19,-3.4,.51,.51,.35,edge,3)

def beard(head,y,grey=False):
    for s in (-1,1):
        add(head,s*1.8,y+.72,-5.22,2.56,1.06,1.28,'h',3)
        add(head,s*2.85,y-1.3,-4.88,1.52,3.2,1.54,'h',1)
        for j in range(4):
            add(head,s*(2.5+.18*(j%2)),y-1.9-j,-5.08+.13*j,1.52,1.12,1.45,'h',2+j%2)
        if not grey:
            for j in (2.27,4.3):add(head,s*2.57,y-j,-5.16,1.89,.63,1.9,'g',3)
    add(head,0,y-2.83,-5.38,4,3.22,2.2,'h',2)
    for i in range(5):
        add(head,(-1)**i*.19,y-2.65-i,-5.73+.16*i,3.04-.33*i,1.45,1.82,'h',2+i%2)
    if not grey:add(head,0,y-6.15,-5.43,2.07,.75,2.26,'g',3)

def ears(head,y,elf):
    for s in (-1,1):
        for j in range(3):
            add(head,s*(4.59+.66*j),y+2.32+j*.58,-1.34+.42*j,1,1.85-.41*j,1.43,'s',3-j%2)
        add(head,s*5.08,y+2.94,-1.04,.74,.57,.23,'r',2)
    if elf:
        add(head,0,y+5.88,-4.63,9.24,.49,9.26,'g',2)
        add(head,0,y+5.21,-4.85,1.21,1.28,.6,'g',3)
        add(head,0,y+5.54,-4.97,.59,.65,.32,'u',3)
        add(head,0,y+2.06,4.31,1.57,1.5,.87,'g',3)

def equipment(key,y=24):
    b={'head':[],'body':[],'leftArm':[],'rightArm':[]}
    arms={1:b['leftArm'],-1:b['rightArm']}
    if key=='slag_mask':
        h=b['head']
        add(h,0,y+5.25,-4.95,9.95,2,9.88,'m',1)
        add(h,0,y+6.6,-4.64,9.44,2,9.28,'b',2)
        add(h,0,y+7.86,-4.05,8.35,1.33,8.19,'m',2)
        for s in (-1,1):
            add(h,s*4.4,y+.22,-4.76,1.26,5.75,6.97,'m',2)
            add(h,s*4.64,y+5.1,-3.96,2,2,2,'g',2)
            for i in range(3):
                add(h,s*(4.84+i*.74),y+5.24+i*1.32,-2+i*.55,1.94-.32*i,2.1,2.28-.31*i,'m',1+i)
                add(h,s*(.7+1.32*i),y-.24+i*.2,-5.51,.94,3.98-i*.32,1,'g' if i==0 else 'm',2)
        add(h,0,y+2.01,-5.22,8.4,.74,.58,'b',3)
        add(h,0,y+4.18,-5.32,1.12,4.52,1.29,'g',2)
    if key=='swan_crown':
        h=b['head']
        add(h,0,y+5.6,-4.88,9.78,.98,9.76,'m',3)
        add(h,0,y+4.8,-5.2,1.42,2.1,1.12,'g',3)
        for s in (-1,1):
            add(h,s*4.5,y+2,-2.3,.96,4.55,3.8,'m',2)
            for i in range(4):
                add(h,s*(4.76+.35*i),y+5.68+i*.46,-2.3+i*1.52,1,2.32+.88*i,1.84,'n',3-i%2)
                add(h,s*(4.95+.35*i),y+5.43+i*.42,-2.31+i*1.52,1,1.04,1.85,'g',2)
    if key=='horse_crest':
        h=b['head']
        add(h,0,y+5.8,-4.95,9.9,1.3,9.9,'g',2)
        add(h,0,y+7,-4.74,9.5,1.95,9.5,'a',1)
        add(h,0,y+8.9,-3.3,7,1.25,7,'m',2)
        add(h,0,y+3.45,-5.24,1.14,4.6,1,'g',3)
        for i in range(6):
            add(h,0,y+9.9-i*i*.12,-3+1.6*i,1.72,2.4+i*.22,1.97,'n',3-i%2)
        for sign in (-1,1):
            add(h,sign*4.45,y+.42,-3.37,1.15,5.5,4.91,'l',2)
            add(h,sign*4.45,y+1.4,-3.59,1.29,3.8,2.12,'g',2)
    if key=='citadel_helm':helm(b['head'],y)
    if key in ('citadel_tassets','citadel_boots'):
        b.update(leftLeg=[],rightLeg=[])
        lower({1:b['leftLeg'],-1:b['rightLeg']},key=='citadel_boots')
    if key=='forge_braids':beard(b['head'],y)
    if key=='vale_circlet':ears(b['head'],y,True)
    if key=='hill_mantle':mantle(b['body'],arms,y,18)
    if key=='citadel_mail':
        plates(arms,y);cuirass(b["body"],y)
        for s in (-1,1):
            add(b['body'],s*3.3,y-3.3,-2.61,1.3,3.44,1,'a',3)
            add(b['body'],s*2.6,y-2.77,-2.88,1.36,.79,.63,'g',3)
    pivots={'leftLeg':[2,12,0],'rightLeg':[-2,12,0],'head':[0,24,0],'body':[0,24,0],'rightArm':[-5,22,0],'leftArm':[5,22,0]}
    return [dict(name=k,pivot=pivots[k],cubes=v) for k,v in b.items() if v]

GEAR.update({
    'citadel_helm':('gondor','head','Крылатый шлем Цитадели','Winged citadel helm'),
    'citadel_tassets':('gondor','legs','Набедренники Цитадели','Citadel tassets'),
    'citadel_boots':('gondor','feet','Сабатоны Цитадели','Citadel sabatons')})

def helm(head,y):
    # Open visor, a ribbed crown, a pair of stepped wings and a nape guard.
    add(head,0,y+5.25,-4.78,9.6,2.7,9.56,'m',2)
    add(head,0,y+7.82,-4.24,8.48,1.08,8.48,'m',3)
    add(head,0,y+8.76,-3.38,6.76,.81,6.76,'m',2)
    add(head,0,y+4.98,-4.97,9.9,.61,9.94,'g',3)
    add(head,0,y+.49,3.98,9.37,4.65,1.21,'m',1)
    add(head,0,y+9.46,-3.18,1.18,.75,6.67,'g',3)
    for j in range(4):
        add(head,0,y+4.51+j*1.35,-5.27+j*.46,1.04,1.61,.91,'g',3)
    add(head,0,y+5.47,-5.42,1.31,1.34,.57,'a',3)
    for s in (-1,1):
        add(head,s*4.23,y+.72,-4.88,1.49,4.39,7.36,'m',2)
        add(head,s*4.16,y+1.36,-5,.74,3.88,.5,'g',3)
        for j in range(3):
            add(head,s*(5.02+.32*j),y+3.94+j*.94,-2.61+1.21*j,.76,3.53+j*.17,1.52,'g',3)
        add(head,s*5.01,y+3.42,-3.32,1,1.49,1.77,'l',3)

def cuirass(body,y):
    add(body,0,y-9.46,-2.64,8.45,8.86,5.28,'a',3)
    add(body,0,y-9.95,-2.91,8.76,1.24,5.82,'l',1)
    add(body,0,y-9.99,-3.1,2.05,1.32,.55,'g',3)
    add(body,0,y-7.98,-2.89,.59,5.21,.36,'g',3)
    for s in (-1,1):
        for j in range(3):
            add(body,s*(.42+.67*j),y-6.02+j*.58,-2.94,.76,.76,.42,'g',3)
            add(body,s*(.36+.5*j),y-4.1+j*.41,-2.94,.62,.48,.42,'g',3)
            add(body,s*(.38+.51*j),y-7.9-j*.19,-2.94,.66,.46,.39,'g',3)
        add(body,s*3.47,y-8.7,-2.83,.5,6.6,.33,'g',2)
        add(body,s*3.57,y-8.62,2.62,.65,7.97,.33,'g',2)

def lower(legs,boots):
    for s,a in legs.items():
        if boots:
            add(a,2*s,.02,-2.59,4.38,4.38,5.04,'m',1)
            add(a,2*s,.02,-3.51,4.44,1.84,1.35,'m',2)
            add(a,2*s,.01,-3.68,4.49,.62,6.26,'b',0)
            for i in range(3):add(a,2*s,1.64+i*1.13,-2.79,4.52,.47,5.38,'g',2)
        else:
            add(a,2*s,5.98,-2.45,4.26,6.2,4.88,'a',2)
            add(a,2*s,4.76,-2.92,4.26,1.64,5.61,'m',2)
            add(a,2*s,5.55,-3.25,2.54,1.55,1.2,'m',3)
            for i in range(3):
                add(a,3.98*s,6.21+i*1.74,-2.65,.99,1.68,5.31,'m',2)
                add(a,3.92*s,6.21+i*1.74,-2.74,1.26,.38,5.49,'g',3)
            add(a,1.65*s,7.31,-2.62,2.86,4.31,.56,'a',3)
            add(a,1.65*s,7.08,-2.76,2.87,.52,.65,'g',3)

def rig(key):
    leg,torso=(8,10) if key in SHORT else (13,12) if key=='elf' else (12,12)
    y=torso+leg
    body=base('coat',[-4,leg,-2],[8,torso,4])
    head=base('head',[-4,y,-4],[8,8,8])
    bones=[dict(name='body',pivot=[0,leg,0],cubes=body),dict(name='head',pivot=[0,y,0],cubes=head)]
    arms={};legs={}
    for s,side in ((1,'left'),(-1,'right')):
        arms[s]=base(side+'_arm',[6*s-2,leg,-2],[4,torso,4])
        legs[s]=base(side+'_leg',[2*s-2,0,-2],[4,leg,4])
        bones.extend([dict(name=side+'Leg',pivot=[2*s,leg,0],cubes=legs[s]),
                      dict(name=side+'Arm',pivot=[5*s,y-2,0],cubes=arms[s])])
        if key in SHORT-{'dwarf'}:
            add(legs[s],2*s,.04,-3.12,4,1.41,2,'s',3)
        if key in ('gardener','hobbit','host','dwarf','gondor'):
            for j in range(3):
                add(head,s*(3.52+.13*j),y+3.81+j%2,-4.78+2.56*j,2.31,3.68-j*.36,2.19,'h',1+j%2)
        if key in ('elf','mage'):
            add(head,s*3.69,y-2.36,-3.79,1.65,7.21,1.86,'h',3)
            for i in range(3):
                add(head,s*(.58+i*1.17),y-6.31+i*1.25,4.18+i*.06,1.27,8.56-i*1.25,1.34,'h',3-i%2)
    if key not in ('gondor',):
        add(body,0,leg+1.91,-2.52,8.5,1.37,5.04,'l',1)
        add(body,0,leg+1.88,-2.91,2.25,1.47,.72,'g',3)
        add(body,0,leg+2.19,-3.05,1.37,.78,.26,'b',0)
    if key=='gardener':
        add(head,0,y+6,-6.14,12.28,.97,12.28,'t',3)
        add(head,0,y+6.9,-4,8,2.77,8,'v',2)
        add(body,0,leg+1.87,2.1,6.13,6.17,3.33,'l',2)
        for s in (-1,1):add(body,s*1.75,leg+2.11,5.31,.77,5.76,.55,'b',1)
    if key=='baker':
        add(head,0,y+6.9,-4.69,9.38,2.47,9.38,'n',3)
        for j in (-1,0,1):add(head,j*2.85,y+8.92,-3.92,2.93,2.22-abs(j)*.68,7.84,'n',3)
    if key=='miller':
        add(head,0,y+5.8,-4.92,9.84,2,9.84,'v',2)
        for j in range(7):add(head,2.6-.61*(j%2),y+2-j,4.1,2,1.23,1.52,'h' if j!=5 else 'g',2)
    if key in ('host','baker','smith'):
        add(body,0,leg-2.31,-2.43,5.87,4.2,.72,'l' if key=='smith' else 'n',2)
        if key=='smith':
            for j in (-1,0,1):add(body,j*1.71,leg-1.6,-2.77,.69,2.66,.47,'m',3)
    if key=='host':add(head,0,y-.76,-4.67,5.16,1.54,1.73,'h',2)
    if key=='smith':
        plates({1:arms[1]},y,'l',True)
        add(head,0,y-1.96,-4.77,4.57,2.88,1.69,'h',2)
    if key=='merchant':
        add(head,0,y+6.13,-4.73,9.46,2.93,9.46,'v',2)
        add(head,1.63,y+5.88,-5.14,1.88,1.81,.77,'g',3)
        add(head,1.63,y+6.13,-5.42,1.17,1.21,.61,'u',3)
        add(body,2.68,leg-.76,-3.17,2.68,3.35,1.51,'l',2)
    if key=='watch':
        add(head,0,y+5.42,-4.73,9.46,3.44,9.46,'m',2)
        add(head,0,y+6.1,-4.98,1.22,3.78,9.96,'g',3)
        plates(arms,y,'m',True)
    if key in ('hobbit','mage','elf'):mantle(body,arms,y,{'hobbit':13,'mage':21,'elf':19}[key])
    if key in ('elf','orc'):ears(head,y,key=='elf')
    if key in ('dwarf','mage'):beard(head,y,key=='mage')
    if key=='dwarf':
        plates(arms,y,'g',True)
        for j in range(6):add(head,.3*(-1)**j,y+1-j,4.19,2.25,1.2,1.41,'h' if j!=4 else 'g',2)
    if key=='gondor':
        helm(head,y);plates(arms,y);cuirass(body,y);lower(legs,False);lower(legs,True)
    if key=='orc':
        plates({1:arms[1]},y,'l',True)
        for s in (-1,1):
            add(head,s*2.42,y+.73,-5.07,.79,1.37,1.23,'n',3)
            add(arms[1],6.78+s*1.18,y-.09,-.48,1.2,2.06+s*.52,1.45,'m',1)
        for j in range(5):add(body,(j-2)*1.14,leg-2-j%3,-2.79,1.19,3.7+j%3,.64,'v',1+j%2)
    return bones
