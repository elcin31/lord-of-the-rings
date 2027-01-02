"""Marsh patrol in a split helm and a voluntary cave encounter. No player skin changes."""
from dataclasses import replace
from PIL import Image
from keepers import write
from relief import add,atlas,CAST,rig
from tailor import Painter,colors
from content import dump,BP

def register(labels):
    base='watch'
    c=replace(CAST[base],skin='64817a',coat='133f3e',lining='17272d',hair='cedad0',sleeve='29404d',trim='71f3c1',eye='9fffe0')
    tex=atlas(base,c);brush=Painter(base);brush.c=c;brush.pal=colors(c)
    tex.paste(brush.create(),(0,0))
    bones=rig(base)
    body,head=[b['cubes'] for b in bones[:2]]
    # Patinated full face helm. Twin blades separated by a bright seam.
    add(head,0,29,-5.15,10,3.54,10,'m',1)
    for s in (-1,1):
        add(head,s*2.7,23.5,-5.13,3.94,4.2,2.4,'m',1)
        add(head,s*2.76,27.65,-5.31,2.94,.76,1,'g',3)
        add(head,s*4.43,24,-3,1.24,6.48,7.44,'b',2)
        for i in range(4):
            add(head,s*(3.25+.46*i),31+i*.96,-2+i*.73,2.41-i*.36,2.59,3.62-i*.4,'m',2)
            add(head,s*(3.25+.46*i),31.4+i*.96,-2.14+i*.73,.7,1.32,.54,'g',3)
            arm=bones[3 if s>0 else 5]['cubes']
            add(arm,s*(6.76-.25*i),23-i*1.41,-3.36,6.12-i*.48,2.32,6.72,'b' if i%2 else 'm',2)
            add(arm,s*(6.76-.25*i),23-i*1.41,-3.48,5.9-i*.48,.45,.6,'g',2)
        for i in range(7):
            add(body,s*(2.55+.18*i),10+i*1.84,-2.96,2.4,2.2,.95,'a',1+i%3)
            add(body,s*(1.75+.28*i),10+i*1.84,-3.16,.52,1.95,.72,'g',2)
            add(body,s*(2.23+.6*(i%2)),5+i*2.65,2.6+(6-i)*.37,4.48,3.25,.84,'v',1+i%2)
    add(head,0,24.8,-5.7,1.62,8,1.58,'g',1)
    for i in range(3):add(body,0,15+i*2.28,-3.23,1.99,1.7,.94,'g',3)
    bp=write('reedguard',base,('Страж мёртвой воды','Stillwater guard'),c.coat,c.trim,bones,tex,labels)
    dump(BP/'entities/reedguard.json',bp)
    labels['me3a.reedguard']=['Поворот к логову отмечен звездой. Кратер и башня доступны в обход пещеры.','A star marks the den. Both the crater and the tower can be reached without entering.']
    spinner(labels)

def spinner(labels):
    # Eight articulated limbs, opal spots and double sickles. A separate silk spinner,
    # never spawned by the resident loop, attacks only entities carrying the trial tag.
    tex=Image.new('RGBA',(64,128))
    mat=replace(CAST['orc'],coat='533256',trim='c5ff76',lining='912848',hair='382c3e',sleeve='656077')
    tex.paste(atlas('orc',mat).crop((0,64,64,128)),(0,64))
    bones=[];idle={};walk={}
    def joint(name,x,y,z):
        cubes=[];bones.append(dict(name=name,pivot=[x,y,z],cubes=cubes))
        def put(*params):add(cubes,*params)
        return put
    belly=joint('opal',0,10,3)
    for i in range(5):
        h=[6,10,12,10,6][i]
        belly(0,11-h*.42,2+i*2.7,h+2,h,3,'v',1+i%2)
        for s in (-1,1):
            belly(s*(h*.5-.76),10+h*.35,2.15+i*2.7,2.38,h*.25,2.27,'a',2)
            belly(s*(h*.5-1.11),10.85+h*.35,2.21+i*2.7,1.12,h*.2,1.14,'g',3)
    idle['opal']=dict(position=[0,'math.sin(query.life_time * 120.0) * 0.62',0])
    face=joint('face',0,8,-4)
    face(0,4,-10,11,8,13,'h',1)
    face(0,8,-11,10,5,7,'v',1)
    for s in (-1,1):
        for i in range(3):
            face(s*(1.45+1.54*i),8+i,-11.63,1.61-.23*i,1.98-.37*i,1,'g',3)
        face(s*3.47,4,-13.7,2.61,2.64,4,'n',1)
        face(s*2.94,1.96,-13.7,1.35,2.46,1.45,'n',3)
        for i in range(4):
            name=('left' if s>0 else 'right')+str(i)
            j=i*4-7;l=2*i-3
            leg=joint(name,s*4,9,j)
            for k in range(4):
                leg(s*(5.72+1.94*k),8+k*1.13,j+l*k*.54,3.18,2.88,3.57,'v' if k<3 else 'a',2)
            for k in range(5):
                leg(s*(12.42+k*.74),10.43-k*2.48,j+l*(2+k*.29),2.27-k*.17,2.84,2.5,'h' if k!=1 else 'a',2)
            q=s*(-1 if i%2 else 1)
            walk[name]=dict(rotation=[f'math.sin(query.modified_distance_moved * 102.0) * {q*20}.0',
               f'math.cos(query.modified_distance_moved * 102.0) * {q*13}.0',0])
    idle['face']=dict(rotation=['math.sin(query.life_time * 74.0) * 5.0',0,0])
    bp=write('spindle','geode',('Опаловая пряха','Opal spinner'),'442439','b4fe52',bones,tex,labels,dict(idle=idle,walk=walk))
    c=bp['minecraft:entity']['components']
    c['minecraft:collision_box']=dict(width=1.72,height=1.21)
    c['minecraft:health']=dict(value=40,max=40)
    c['minecraft:attack']=dict(damage=4)
    c['minecraft:movement']=dict(value=.31)
    c['minecraft:behavior.nearest_attackable_target']['entity_types'][0]['filters']['value']='me3a_web'
    dump(BP/'entities/spindle.json',bp)
