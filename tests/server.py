"""Start the official BDS in a disposable directory on an empty allowlist."""
import numpy as np
import json, os, re, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
src=Path(sys.argv[1]).resolve()
package=Path(sys.argv[2])
version=package.stem.split("-")[-1]
proof='proof' in str(package)
Path('build').mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir='build') as temp:
    root=Path(temp).resolve()
    for f in src.iterdir():
        if f.name in ['worlds','server.properties','logs','allowlist.json','permissions.json'] or f.name.startswith('ContentLog'):continue
        if f.is_dir() or f.name in ('bedrock_server','profanity_filter.wlist','packetlimitconfig.json'): (root/f.name).symlink_to(f)
    folder=root/'worlds/Test'
    with zipfile.ZipFile(package) as arc:
        assert arc.testzip()==None
        arc.extractall(folder)
    (root/'allowlist.json').write_text('[]')
    (root/'server.properties').write_text("""level-name=Test
gamemode=creative
difficulty=peaceful
online-mode=true
allow-list=true
enable-lan-visibility=false
server-port=28752
server-portv6=28753
view-distance=6
tick-distance=4
allow-cheats=true
content-log-console-output-enabled=true
content-log-file-enabled=true
max-threads=2
""")
    for run in range(1 if proof else 3):
        if run==2:
            # First two boots use the exact exported files. On a third boot,
            # instrument this throwaway copy to compare server block IDs along
            # the entire decoded walk to its expected pre-save columns.
            scripts=folder/'behavior_packs/ME3A/scripts'
            arr=np.load('build/decoded.npz')
            vox,names=arr['vox'],arr['names'].tolist()
            atlas=json.load(open('docs/WORLD_ATLAS.json'))
            x0,z0,*_=atlas['bounds']
            def probe(x,y,z):
                return [x,y,z]+[names[i] for i in vox[x-x0,z-z0,y+7:y+10]]
            walk=[probe(*p) for p in json.load(open('build/route.json'))]
            rooms=[probe(*r['target']) for b in json.load(open('docs/BUILDING_REGISTER.json'))[:41] for r in b['rooms']]
            extra=[probe(*p) for k in ('links','bypass') for p in json.load(open(f'build/{k}.json'))]
            extra.extend(probe(*p) for p in [(1379,35,21),(1406,35,74),(1402,35,84),(1244,71,54)])
            interior=[probe(*p) for p in json.load(open('build/roompaths.json'))]
            treads=json.load(open('build/stairs.json'))
            bands={}
            for x,y,z,*_ in walk+rooms+extra+interior+treads+[p['pos'] for p in atlas['waypoints'][:22]+atlas['residents'][:30]]:
                bands.setdefault(x//16,[]).append(z//16)
            i=min(bands)
            rectangles=[]
            while i<=max(bands):
                j=i
                def span(end):
                    return [z for x in range(i,end+1) for z in bands.get(x,[])]
                while j<max(bands):
                    vals=span(j+1)
                    if (max(vals)-min(vals)+1)*(j+2-i)>96:break
                    j+=1
                vals=span(j)
                rectangles.append((16*i,16*min(vals),16*j+15,16*max(vals)+15))
                i=j+1
            assert len(rectangles)<=10,rectangles
            (scripts/'positions.js').write_text('export const walk='+json.dumps(walk)+',rooms='+json.dumps(rooms)+',extra='+json.dumps(extra)+',interior='+json.dumps(interior)+',treads='+json.dumps(treads)+';')
            (scripts/'probe.js').write_bytes(Path('tests/probe.js').read_bytes())
            with (scripts/'main.js').open('a') as f:f.write('\nimport "./probe.js";\n')
        log=Path('build')/f'run{run}.log'
        with log.open('w') as stream:
            p=subprocess.Popen(['./bedrock_server'],cwd=root,env={**os.environ,'LD_LIBRARY_PATH':'.'},
               text=True,stdin=subprocess.PIPE,stdout=stream,stderr=subprocess.STDOUT)
            def command(c):
                p.stdin.write(c+'\n')
                p.stdin.flush()
            try:
                for _ in range(100):
                    if 'Server started.' in log.read_text() or p.poll()!=None:break
                    time.sleep(.25)
                assert p.poll()==None and 'Server started.' in log.read_text(),log.read_text()[-2000:]
                if run==2:
                    # At most 96 chunks per area, covers all buildings and road.
                    for idx,(x,z,X,Z) in enumerate(rectangles):
                        command(f'tickingarea add {x} 60 {z} {X} 104 {Z} road{idx}')
                    for _ in range(160):
                        msg=log.read_text()
                        if 'PROBE ROUTE' in msg and 'PROBE WALK' in msg and 'PROBE HIT' in msg:break
                        time.sleep(.25)
                else:
                    areas=[(-32,-32,47,47)] if proof else [
                        (-96,-96,15,79),(16,-96,127,63),(224,-16,255,15),(336,-48,463,95),(672,-48,719,-1),
                        (912,-64,1055,47),(1120,0,1263,79),(1264,-16,1391,95),(1392,-16,1519,95),(1568,0,1695,95)]
                    for idx,(x,z,X,Z) in enumerate(areas):
                        command(f'tickingarea add {x} 60 {z} {X} 104 {Z} a{idx}')
                    time.sleep(4 if proof else 15)
                    command('testforblock 0 62 6 gold_block')
                    command('testforblock 0 65 6 air')
                    if proof:
                        for x,z,b in [(-16,-16,'oak_planks'),(16,-16,'spruce_planks'),(16,16,'brick_block'),(-16,16,'stone_bricks')]:
                            command(f'testforblock {x} 69 {z} {b}')
                    else:
                        for x,y,z,b in [(0,65,17,'warped_door'),(1,66,17,'me3a:arch_e'),(-2,65,18,'me3a:herbs'),(-13,65,21,'me3a:hearth'),(104,64,0,'oak_log'),(239,64,0,'spruce_planks'),(429,65,-17,'spruce_door'),(702,92,-32,'me3a:star_tile'),
                            (938,79,0,'quartz_block'),(940,99,-53,'water'),(938,64,0,'water'),
                            (935,79,-38,'quartz_block'),(1008,81,28,'me3a:starwheel'),(1008,80,33,'me3a:velvet'),
                            (988,83,22,'bookshelf'),(981,80,-21,'anvil'),(1042,80,-21,'bed'),
                            (980,80,31,'me3a:reading_desk'),(1036,81,28,'me3a:starwheel'),
                            (1175,110,21,'gravel'),(1238,68,71,'water'),(1263,83,48,'me3a:star_gate'),
                            (1348,47,42,'polished_deepslate'),(1368,49,11,'me3a:ledger'),(1328,48,5,'me3a:hearth'),
                            (1402,35,5,'deepslate_bricks'),(1434,34,48,'stone_bricks'),(1434,15,48,'air'),
                            (1403,35,75,'me3a:rosette'),(1602,65,29,'water'),(1650,97,13,'me3a:starwheel'),
                            (1619,91,11,'me3a:harp'),(1615,90,86,'bed'),(1654,96,81,'loom'),(1682,98,48,'me3a:starwheel')]:
                            command(f'testforblock {x} {y} {z} {b}')
                        for i,key in enumerate(['atlas','light','ring','knife','sword','staff']):
                            command(f'replaceitem block 13 65 18 slot.container {i} me3a:{key}')
                        command('replaceitem block 13 65 18 slot.container 6 minecraft:oak_boat')
                    command('testfor @e')
                    if not proof:
                        # Probe vanilla equipment slots in a disposable copy. The stand
                        # is outside the resident census and removed before every save.
                        command('summon armor_stand KitTest 0 65 6')
                        stand='@e[type=armor_stand,name=KitTest]'
                        gear={'head':'citadel_helm','chest':'citadel_mail','legs':'citadel_tassets','feet':'citadel_boots'}
                        for slot,item in gear.items():
                            command(f'replaceitem entity {stand} slot.armor.{slot} 0 me3a:{item}')
                        for slot,item in gear.items():
                            command('testfor @e[type=armor_stand,hasitem={item=me3a:'+item+',location=slot.armor.'+slot+'}]')
                        for slot in gear:
                            command(f'replaceitem entity {stand} slot.armor.{slot} 0 air')
                        command('kill '+stand)
                command('tickingarea remove_all')
                time.sleep(4)
                command('stop')
                p.wait(timeout=20)
            finally:
                if p.poll()==None:p.kill()
        print('\n'.join(s for s in log.read_text().splitlines() if re.search('ERROR|Error|Scripting|WARN|found|Found|match|correctly|Pack Stack|successfully tested|Block at',s))[:4500])

        text=log.read_text()
        assert 'ERROR]' not in text and 'Quit correctly' in text
        if run==2:
            report=[line for line in text.splitlines() if 'PROBE ' in line or 'Quit correctly' in line or 'Version: ' in line]
            print(*report,sep='\n')
            assert f"PROBE ROUTE positions={len(walk)} rooms={len(rooms)} stops=22 storedResidents=30 " in text
            assert 'differences=0' in text and 'PROBE WALK' in text and 'PROBE HIT' in text and 'PROBE LIGHT' in text
            assert 'PROBE PASSIVE health=10' in text and 'PROBE HIT minecraft:cow optIn=true damage=3' in text
            assert 'optIn=false' not in text and text.count(' zero=0 ')==5
            assert 'PROBE BARREL me3a:citadel_helm me3a:citadel_mail me3a:citadel_tassets me3a:citadel_boots me3a:hill_mantle me3a:forge_braids me3a:vale_circlet' in text
            Path(f'docs/checks/bds-{version}-probe.txt').write_text('\n'.join(report)+'\n')
            continue
        assert text.count('Successfully found the block at')==(6 if proof else 37)
        if proof:
            assert 'Found Aster' in text
        else:
            assert text.count('Replaced slot.container slot')==7
            assert text.count('Found KitTest')==4 and text.count('Replaced slot.armor.')==8
            assert text.count('of KitTest with 1 * Air')==4
            found=next(s.split('Found ')[1] for s in text.splitlines() if ' INFO] Found ' in s)
            assert sorted(found.split(', '))==sorted(p['name'] for p in json.load(open('docs/WORLD_ATLAS.json'))['residents'][:30])
            report=[line for line in text.splitlines() if re.search('Version: |Server started|Successfully found|Replaced slot| INFO] Found |Quit correctly|Remaining|Pack Stack',line)]
            Path(f'docs/checks/bds-{version}-'+str(run)+'.txt').write_text('\n'.join(report)+'\n')
