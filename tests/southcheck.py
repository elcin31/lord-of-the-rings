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
    Path('build/south.json').write_text(json.dumps(sorted(points)))
    Path('build/southstairs.json').write_text(json.dumps([[*p,s] for p,s in stairs.items() if p[2]>=240]))
    print('South survey',len(points),'samples',len(targets),'landings / entrances / room targets, saddle steps',len(paths['south'])-1)
