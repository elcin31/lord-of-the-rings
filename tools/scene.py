"""Run with blender -b -t 2 -P tools/scene.py -- bag. Offline diagnostic render of exported voxels."""
import bpy,sys,math,json,random,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path('tools').resolve()))
from colors import color
data=np.load('build/decoded.npz')
vox=data['vox']
names=[s.split(':')[1] for s in data['names']]
x0,z0,*_=json.load(open('docs/WORLD_ATLAS.json'))['bounds']
shot=sys.argv[-1]
# Camera coordinates use the world X, Y, Z axes.
cam,target,wide,span,top,lens={
 'cone':((2747,155,1228),(2701,91,1281),106,105,126,25),
 'spire':((2770,102,1128),(2840,93,1198),70,102,126,22),
 'greenfire':((2440,91,1514),(2430,83,1450),68,85,114,22),
 'stairsdark':((2465,111,1500),(2500,97,1452),67,66,125,22),
 'archive':((2840.5,87.6,1194.3),(2839,87.5,1205),11,14,94,20),
 'warroom':((2841,97,1206),(2840,97,1195),12,16,104,19),
 'cavern':((2500,57.4,1520.1),(2500,58,1534),17,19,76,17),
 'rim':((2715,135,1266),(2700,103,1284),55,56,126,27),
 'quays':((2232,90,1183),(2241,70,1226),75,60,101,25),
 'sails':((2245,74,1224),(2266,70,1237),45,43,98,22),
 'morannon':((2390,78,890),(2401,82,940),86,64,126,24),
 'udun':((2560,90,1042),(2515,72,1020),66,64,120,23),
 'foundry':((2531,69.1,1018),(2530,69,1007),12,16,79,20),
 'city':((1986,112,1352),(2022,91,1462),108,130,126,33),
 'courtwhite':((2030,104,1493),(2015,105,1522),45,53,126,23),
 'thronewhite':((2020,99.4,1526),(2020,99,1543),14,20,106,22),
 'anduin':((2222,85,1468),(2244,68,1511),82,60,98,25),
 'fort':((1321,95,1033),(1273,86,1104),80,81,123,22),
 'orthanc':((1271,94,960),(1240,95,880),85,91,126,20),
 'crystal':((1281,60,1202),(1278,65,1222),22,26,84,21),
 'study':((1242,99,887),(1239,100,876),13,14,106,19),
 'ward':((1276,110,1109),(1280,73,1143),62,49,116,24),
 'mead':((1487,98,1164),(1510,96,1209),45,53,117,25),
 'throne':((1511,88.6,1202),(1510,88,1224),16,26,101,20),
 'moot':((1529,74,769),(1540,78,782),39,41,113,23),
 'plains':((1549,86,951),(1517,70,1006),75,70,106,28),
 'mark':((1518,77,1056),(1510,74,1085),46,45,103,23),
 'gate':((1239,77.4,55),(1264,78,48),41,40,124,27),
 'caradhras':((1150,127,45),(1173,108,21),56,59,126,29),
 'pillars':((1318,51,48.5),(1345,55,47),48,24,76,19),
 'forge':((1329,49.5,19),(1328,49,6),12,16,60,22),
 'bridge':((1421,42,66),(1435,32,48),36,32,75,20),
 'canopy':((1634,104,53),(1651,94,34),68,82,127,21),
 'gold':((1624,102,34),(1649,97,17),51,46,124,27),
 'steps':((1580,71,51),(1603,83,48),40,36,123,20),
 'welcome':((1650.5,98,19.5),(1650.5,98.8,11),12,14,109,18),
 'valley':((985,101,-13),(1006,87,17),89,85,124,27),
 'falls':((950,95,33),(936,83,-21),72,87,124,30),
 'council':((1008.3,82.8,20.8),(1008.3,83.5,30),25,19,99,20),
 'library':((998,82,21),(990,82.7,29),15,14,92,21),
 'bag':((6,70,0),(0,68,17),37,56,110,31),
 'mill':((114,85,-36),(78,74,-73),84,84,115,35),
 'watch':((659,108,-7),(702,94,-32),86,72,114,34),
 'home':((14,88,7),(0,64,26),18,15,68,35),
 'bree':((452,80,8),(425,70,-16),65,74,114,34),
 'hall':((-4.2,67.1,21.5),(-13,66.7,21.5),16,17,75,22)}[shot]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=8 if shot in ("city","anduin","courtwhite","mark","moot","mead","plains") else 12;sc.cycles.max_bounces=3
sc.cycles.use_denoising=False
if shot in ('cone','rim','spire','greenfire','stairsdark','archive','warroom','cavern'):
    sc.cycles.samples=6
    sc.cycles.use_denoising=False
sc.render.resolution_x=1200;sc.render.resolution_y=720;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Sky');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.51,.71,1.,1);sky.inputs[1].default_value=.75
if shot in ('morannon','udun','cone','spire','greenfire','stairsdark'):
    sky.inputs[0].default_value=(.51,.24,.22,1)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.5
bpy.ops.object.camera_add(location=(cam[0],-cam[2],cam[1]))
camera=bpy.context.object;sc.camera=camera
camera.rotation_euler=(Vector((target[0],-target[2],target[1]))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.lens=lens
if shot=='home':camera.data.type='ORTHO';camera.data.ortho_scale=44
bpy.ops.object.light_add(type='SUN',location=(0,0,50))
sun=bpy.context.object;sun.rotation_euler=(.53,-.42,.4);sun.data.energy=3.0;sun.data.color=(1,.86,.63);sun.data.angle=.13
vertices=[];faces=[];inds=[];mats={}
def material(h,q,glow):
    key=h,q,glow
    if key not in mats:
        m=bpy.data.materials.new(str(key));m.use_nodes=True
        rgb=tuple((int(h[t:t+2],16)/255)**2.2*(1+.045*q) for t in (0,2,4))+(1,)
        node=m.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value=rgb
        node.inputs['Roughness'].default_value=.92
        if glow:
            node.inputs['Emission Color'].default_value=rgb
            node.inputs['Emission Strength'].default_value=glow
        mats[key]=(len(mats),m)
    return mats[key][0]
def cube(x,y,z,a,b,c,h,q=0,glow=0):
    t=len(vertices);z=-z-c
    vertices.extend([(x,z,y),(x+a,z,y),(x+a,z+c,y),(x,z+c,y),(x,z,y+b),(x+a,z,y+b),(x+a,z+c,y+b),(x,z+c,y+b)])
    faces.extend([(t+3,t+2,t+1,t),(t+4,t+5,t+6,t+7),(t,t+1,t+5,t+4),(t+1,t+2,t+6,t+5),(t+2,t+3,t+7,t+6),(t+3,t,t+4,t+7)])
    inds.extend([material(h,q,glow)]*6)
models={}
for p in Path('packs/resource_pack/models/blocks').glob('*.geo.json'):
    models[p.stem.split('.')[0]]=json.load(open(p))['minecraft:geometry'][0]['bones'][0]['cubes']
palette='744526 ae6e3c eebc59 435931 8d2e31 e5d8aa 8ca7a5 344e4f e8a12c aa572a d98b91 274731 dcd5c7 71933d 452924 785386'.split()
directions={(x,y,z):f for path in ('build/stairs.json','build/southstairs.json') for x,y,z,f in json.load(open(path))}
rng=random.Random(3018)
tx,ty,tz=map(int,target)
underground=shot in ('archive','warroom','cavern','foundry','pillars','forge','bridge','throne','study','crystal','thronewhite')
bottom={'cavern':52,'archive':84,'warroom':94,'thronewhite':94,'study':95,'crystal':53,'throne':82,'bridge':-7,'pillars':44,'forge':44}.get(shot,60)
if underground:
    sc.view_settings.exposure=1.1
    sky.inputs[1].default_value=.009
    sun.data.energy=0
    # Diffuse fill in deep vaults. Light intensities here are illustrative.
    for ox in (-13,0,13) if shot!='forge' else (0,):
        bpy.ops.object.light_add(type='POINT',location=(tx+ox,-tz,ty+4))
        light=bpy.context.object.data;light.color=(.42,.66,1.);light.energy=1200 if shot!='forge' else 240;light.shadow_soft_size=4
for i,j,k in np.argwhere(vox[tx-wide-x0:tx+wide-x0,tz-span-z0:tz+span-z0,bottom+8:top+9]):
    x,z,y=int(i)+tx-wide,int(j)+tz-span,int(k)+bottom
    ix,jz,ky=x-x0,z-z0,y+8
    name=names[vox[ix,jz,ky]]
    if shot=='home' and (y<64 or not(-14<=x<=14 and 17<=z<=36) or y>66):continue
    if shot=='bag' and z<0:continue
    if y<top and shot not in ('home','hall') and name not in models and name!='lantern' and all(vox[ix+dx,jz+dz,ky+dy] and names[vox[ix+dx,jz+dz,ky+dy]] not in models and names[vox[ix+dx,jz+dz,ky+dy]] not in ('short_grass','wheat','dandelion','poppy','lantern','allium','oxeye_daisy','azure_bluet','cornflower','pink_tulip','red_tulip','standing_sign','spruce_fence','oak_fence') for dx,dz,dy in [(0,0,1),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,-1)]):continue
    if name in ('dwarf_lamp','coal_cage','fen_light','beacon_lamp','bower_lamp','sconce','hearth','vein','sea_lantern') and (underground or shot=='welcome'):
        if name!='hearth' or y>0:
            bpy.ops.object.light_add(type='POINT',location=(x+.5,-z-.5,y+1.12 if name!='sconce' else y-.15))
            light=bpy.context.object.data
            light.color=(.28,.64,1.) if name in ('sea_lantern','vein') else (1,.45,.12)
            light.energy={'fen_light':145,'coal_cage':145,'beacon_lamp':140,'bower_lamp':170,'dwarf_lamp':210,'sconce':180,'sea_lantern':85,'vein':100,'hearth':160}[name]
            light.shadow_soft_size=.74
    if name in models:
        if name=='pendant' and shot in ('library','council','hall'):
            bpy.ops.object.light_add(type='POINT',location=(x+.5,-z-.5,y-.23))
            light=bpy.context.object.data;light.color=(1,.76,.46);light.energy=155;light.shadow_soft_size=1.1
        for c in models[name]:
            a,b,l=c['origin'];u,v,t=c['uv']['up']['uv']+[0]
            cube(x+.5+a/16,y+b/16,z+.5+l/16,*[s/16 for s in c['size']],palette[u//8+4*(v//8)],0,4 if name in ('sconce','dwarf_lamp','coal_cage','fen_light','beacon_lamp','bower_lamp','pendant') and (u,v) in [(0,16),(8,8)] else 0)
        continue
    col=color(name);q=rng.randint(-2,2)
    if name=='horse_tile':
        cube(x,y,z,1,1,1,'18412f')
        for side in (-.011,1.005):
            for i,(l,r) in enumerate([(7,23),(9,20),(11,19),(11,23),(6,24),(5,21),(9,18),(11,15)]):
                cube(x+l/32,y+.14+i*.095,z+side,(r-l)/32,.096,.008,'fff0c1')
            for j in (.03,.94):
                cube(x+j,y,z+side,.035,1,.009,'eab956')
                cube(x,y+j,z+side,1,.035,.009,'eab956')
    elif name.endswith('_fence'):
        cube(x+.38,y,z+.38,.24,1,.24,col)
        for h in (.34,.76):
            if names[vox[ix+1,jz,ky]]==name:cube(x+.5,y+h,z+.43,1,.15,.14,col)
            if names[vox[ix,jz+1,ky]]==name:cube(x+.43,y+h,z+.5,.14,.15,1,col)
    elif name=='lantern':
        cube(x+.3,y+.09,z+.3,.4,.5,.4,col,0,5)
        for h in (0,.58):cube(x+.26,y+h,z+.26,.48,.12,.48,'452518')
        if shot=='hall' and -15<x<1 and 17<z<36:
            bpy.ops.object.light_add(type='POINT',location=(x+.5,-z-.5,y+.2))
            light=bpy.context.object.data;light.color=(1,.58,.23);light.energy=160;light.shadow_soft_size=.9
    elif name in ['star_gate','khazad','vein']:
        cube(x,y,z,1,1,1,'304658' if name!='vein' else '244861')
        for side in (-.02,1.01):
            for m in range(7):
                for sign in (-1,1):
                    cube(x+side,y+.1+.12*m,z+.48+sign*(3-abs(m-3))*.11,.03,.13,.09,
                         '9bddff' if name!='khazad' else 'edb849',0,2.4 if name!='khazad' else .2)
            cube(x+.1,y+.44,z+side,.8,.10,.03,'fbc468' if name=='khazad' else '7aeaff',0,1.2)
    elif name=='hearth':
        cube(x,y,z,1,1,1,'953a21',0,1.8)
        for t in range(3):cube(x+1,y+.14,z+.15+t*.25,.05,.35+t*.12,.16,'ffad39',0,4)
    elif name=='bookshelf':
        cube(x,y,z,1,1,1,col)
        for m in range(5):
            for h in (.12,.57):cube(x+.05+.18*m,y+h,z-.01,.16,.34,1.02,rng.choice(palette))
    elif name in ['short_grass','allium','cornflower','oxeye_daisy','dandelion','poppy','pink_tulip','red_tulip','azure_bluet']:
        cube(x+.45,y,z+.45,.1,.48,.1,'688d34')
        cube(x+.34,y+.4,z+.34,.32,.25,.32,col)
    elif name=='standing_sign':
        cube(x+.47,y,z+.47,.08,1,.08,'654323');cube(x,y+.52,z+.44,1,.5,.12,'b1854d')
    elif name.endswith('_stairs') and name.startswith(('oxidized','quartz','dark_prismarine','birch','stone_brick')):
        cube(x,y,z,1,.5,1,col,q)
        direction=directions.get((x,y,z))
        if direction in (2,3):cube(x,y+.5,z+(.5 if direction==2 else 0),1,.5,.5,col,q)
        else:cube(x+(.5 if direction==0 or (direction is None and names[vox[ix+1,jz,ky+1]].endswith('_stairs')) else 0),y+.5,z,.5,.5,1,col,q)
    elif name in ['glass','white_stained_glass'] and shot in ('council','library'):
        cube(x+.435,y,z+.45,.13,1,.1,col)
        cube(x,y+.43,z+.45,1,.1,.1,col)
    elif name.endswith('_door'):
        cube(x,y,z+.1,1,1,.16,col)
    elif name=='wheat':
        cube(x,y,z,1,rng.uniform(.45,.93),1,col,q)
    else:
        height=.06 if name.endswith('_carpet') else .5 if name.endswith(('_slab','bed')) else 1
        cube(x,y,z,1,height,1,col,q,3 if name=='lava' else 1.1 if name=='magma' else 2 if name in ('sea_lantern','fen_tile') else 1.6 if name=='hearth' else .45 if name.endswith('glass') else 0)
mesh=bpy.data.meshes.new('Exported blocks')
mesh.from_pydata(vertices,[],faces)
for idx,ma in mats.values():mesh.materials.append(ma)
mesh.polygons.foreach_set('material_index',np.array(inds,dtype=np.int32))
obj=bpy.data.objects.new('Exported blocks',mesh);sc.collection.objects.link(obj)
sc.render.filepath=str(Path('build',shot+'.png').resolve())
bpy.ops.render.render(write_still=True)
