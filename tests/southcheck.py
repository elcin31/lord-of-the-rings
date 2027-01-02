"""Directed risers, clearance of mounted lanes, return and access to each room."""
import json
from pathlib import Path

def check(atlas,buildings,at,stairs,valid,xc,zc,trace,target,backtrack,err,reach):
    x0,z0,*_=atlas['bounds']
    def xyz(p):
        x,y,z=p
        return x-x0,z-z0,y
    def footstep(a,b):
        x,h,z=a;u,y,v=b
        assert abs(u-x)+abs(v-z)==1 and abs(h-y)<=1,(a,b)
        if h!=y:
            if y<h:x,h,z,u,y,v=u,y,v,x,h,z
            assert stairs.get((u,y-1,v))=={(1,0):0,(-1,0):1,(0,1):2,(0,-1):3}[u-x,v-z],(a,b,'step')
    for x,y,z in stairs:
        if z>=240:assert all(at(x,h,z)=="minecraft:air" for h in (y+1,y+2)),(x,y,z)
    paths=atlas['paths']
    for k,path in paths.items():
        for p,q in zip(path,path[1:]):footstep(p,q);footstep(q,p)
        for x,y,z in path:
            if at(x,y-1,z) in ('minecraft:air','minecraft:water') or any(at(x,Y,z)!='minecraft:air' for Y in range(y,y+2)):
                err.append(('lane',k,x,y,z,at(x,y,z),at(x,y+1,z)))
    # Full three-wide strip even at the inside of a bend. Four air blocks for rider and mount.
    for x,y,z in paths['south']:
        for u in range(x-1,x+2):
            col=[at(u,Y,z) for Y in range(y-1,y+4)]
            if col[0] in ('minecraft:air','minecraft:water') or col[1:]!=['minecraft:air']*4:err.append(('ride',u,y,z,col))
    start=paths['south'][0]
    target(start,'Connection from the Shire',reach)
    mask=valid&(xc>=1136)&(zc>=46)
    connected=trace(xyz(start),mask,True)
    targets=[p['pos'] for p in atlas['waypoints'][22:]]
    for b in buildings[41:]:
        targets.extend(b['entrances'])
        targets.extend(r['target'] for r in b['rooms'])
    points=set()
    for p in targets:
        target(p,'accessible via steps',connected)
        points.update(map(tuple,backtrack(xyz(p),connected)))
    for k,v in paths.items():
        target(v[0],k,connected);target(v[-1],k,connected)
        points.update(map(tuple,v))
    reverse=trace(xyz([1510,85,1190]),mask,True)
    target(start,'Edoras to Lorien',reverse)
    target([1619,87,48],'Return to first terrace',reverse)
    # Constrain both directions to each structure to rule out external shortcuts.
    runs={}
    def leg(key,a,b,box):
        x,z,X,Z=box
        sub=mask&(xc>=x)&(xc<=X)&(zc>=z)&(zc<=Z)
        for u,v in [(a,b),(b,a)]:
            region=trace(xyz(u),sub,True)
            target(v,key,region)
            walk=backtrack(xyz(v),region)
            for p,q in zip(walk,walk[1:]):footstep(p,q)
            points.update(map(tuple,walk))
            if u==a:runs[key]=walk
    leg('west stairs',[1254,73,1121],[1254,85,1103],(1251,1102,1257,1122))
    leg('east stairs',[1306,73,1121],[1306,85,1103],(1303,1102,1309,1122))
    leg('wall',[1224,85,1103],[1333,85,1103],(1223,1101,1334,1105))
    leg('horn',[1231,85,1103],[1231,105,1089],(1219,1077,1246,1104))
    leg('treasury',[1280,73,1178],[1243,57,1216],(1233,1177,1298,1235))
    leg('orthanc',[1240,67,892],[1240,117,880],(1228,869,1255,893))
    for x in (1224,1256):leg('ring stair '+str(x),[x,67,931],[x,77,947],(x-2,930,x+2,948))
    leg('fork',[1280,73,1140],[1240,67,907],(1234,904,1286,1141))
    leg('horses',[1497,67,1010],[1558,67,1103],(1494,991,1560,1106))
    leg('Rohan to Pelennor',[1510,67,996],[2020,67,1370],(1509,940,2024,1375))
    leg('four terraces',[2020,67,1370],[2020,97,1510],(2016,1369,2024,1511))
    leg('white tower',[2020,97,1523],[2020,117,1530],(2009,1522,2036,1547))
    leg('crossing',[2200,67,1510],[2300,67,1510],(2199,1507,2301,1513))
    leg('river road',[2020,67,1370],[2362,67,1512],(2019,1364,2365,1514))
    leg('Ithilien north',[2362,67,1512],[2330,71,884],(2306,881,2412,1514))
    leg('the gate',[2330,71,884],[2400,67,1030],(2329,882,2403,1031))
    leg('Udun',[2400,67,1030],[2530,67,1012],(2398,1010,2534,1033))
    for x in (2377,2415):
        leg('watch '+str(x),[x,71,928],[x,91,940],(x-6,927,x+15,948))
    leg('upper quays',[2310,69,1220],[2213,69,1230],(2210,1218,2311,1232))
    leg('slipway',[2268,69,1220],[2254,65,1254],(2249,1218,2278,1256))
    leg('Morgul',[2426,67,1480],[2426,97,1446],(2415,1424,2444,1483))
    leg('Cirith Ungol',[2500,79,1480],[2500,109,1452],(2483,1429,2525,1483))
    leg('web cave',[2500,79,1480],[2500,55,1531],(2496,1479,2504,1534))
    leg('road above the den',[2408,67,1480],[2550,71,1480],(2406,1478,2552,1482))
    leg('south pass',[2550,71,1480],[2592,67,1180],(2546,1178,2596,1481))
    leg('Udun road',[2530,67,1030],[2592,67,1180],(2529,1027,2595,1182))
    leg('ash bridge',[2592,67,1180],[2840,65,1180],(2591,1178,2842,1182))
    leg('crater',[2700,67,1180],[2700,111,1275],(2698,1179,2702,1276))
    leg('dark tower',[2840,65,1180],[2840,115,1200],(2833,1179,2856,1210))
    for pos,k in [((2700,94,1290),'lava'),((2502,55,1522),'rosette'),((2840,105,1194),'reading_desk'),
                  ((2429,67,1442),'herbs'),((2497,89,1448),'bed'),((2785,64,1180),'deepslate_bricks')]:
        assert at(*pos).endswith(':'+k),(pos,at(*pos))
    for pos,k in [((2531,67,1007),'barrel'),((2530,68,1005),'hearth'),((2400,87,935),'tongs'),
                  ((2495,67,1008),'bed'),((2513,67,1043),'barrel')]:
        assert at(*pos).endswith(':'+k),(pos,at(*pos))
    for pos,k in [((2000,77,1454),'barrel'),((2020,97,1543),'velvet'),((2020,107,1543),'starwheel'),
        ((2005,101,1510),'quartz_pillar'),((2240,63,1510),'water'),((2020,106,1479),'silver_bough')]:
        assert at(*pos).endswith(':'+k),(pos,at(*pos))
    for p in ([1280,57,1216],[1240,117,880],[1231,105,1089]):
        rev=trace(xyz(p),mask&(zc>=795)&(xc<=1520),True)
        target([1510,85,1190],'Return to Meduseld',rev)
    for p,name in [((1240,110,877),'sea_lantern'),((1286,56,1208),'water'),
                   ((1244,77,873),'tool_rack'),((1233,88,880),'bookshelf'),
                   ((1236,97,880),'reading_desk'),((1270,80,863),'campfire'),
                   ((1246,73,1128),'bed'),((1493,67,1105),'barrel')]:
        assert at(*p).endswith(':'+name),(p,at(*p))
    Path('build/legs.json').write_text(json.dumps(runs))
    print('Local bidirectional walks', {k:len(v)-1 for k,v in runs.items()})
    Path('build/south.json').write_text(json.dumps(sorted(points)))
    Path('build/southstairs.json').write_text(json.dumps([[*p,s] for p,s in stairs.items() if p[2]>=240]))
    print('South survey',len(points),'samples',len(targets),'landings / entrances / room targets, saddle steps',len(paths['south'])-1)
