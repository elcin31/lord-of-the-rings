"""Fresh unvisited landings and clean boot followed by a read-back of its saved southern route."""
import tempfile,json,os,zipfile,subprocess,sys,time
from pathlib import Path
import numpy as np
src=Path(sys.argv[1]).resolve();package=Path(sys.argv[2])
version=package.stem.split('-')[-1]
atlas=json.load(open('docs/WORLD_ATLAS.json'))
x0,z0,*_=atlas['bounds']
data=np.load('build/decoded.npz');vox,names=data['vox'],data['names'].tolist()
samples={tuple(p):'' for p in json.load(open('build/south.json'))}
stairs={(x,y+1,z):f for x,y,z,f in json.load(open('build/southstairs.json'))}
ride=set()
for k,line in atlas['paths'].items():
    for x,y,z in line:
        if k=='south':
            for u in range(x-1,x+2):
                ride.add((u,y,z));samples.setdefault((u,y,z),'')
            label='Fangorn' if 608<=z<872 else 'seam' if z<280 else 'riding'
        else:label="Mordor road" if x>=2288 and k!="osgiliath" else "Gondor road" if x>=1664 else "branch"
        samples[x,y,z]=label
for b in json.load(open('docs/BUILDING_REGISTER.json'))[41:]:
    for r in b['rooms']:samples[tuple(r['target'])]=b['region']
    for p in b['entrances']:samples[tuple(p)]='entrances'
for p in stairs:samples[p]=samples.get(p) or 'stairs'
for line in json.load(open('build/legs.json')).values():
    for p in line:samples[tuple(p)]=samples.get(tuple(p)) or 'walks'
for x,z,Z in [(1497,996,1009),(1558,1091,1102)]:
    for u in range(x-1,x+2):
        for v in range(z,Z+1):
            ride.add((u,67,v));samples[u,67,v]='paddock'

bands={}
def band(x,z):
    a=x//96*96;c=z//96*96
    return bands.setdefault((a,c),dict(extent=[a-16,c-16,a+111,c+111],samples=[],actors=[],sites=[]))
for p,k in samples.items():
    x,y,z=p
    ids=vox[x-x0,z-z0,y+7:y+10]
    band(x,z)['samples'].append([x,y,z,*[names[q] for q in ids],k,stairs.get(p),p in ride])
for kind,first,out in [('waypoints',22,'sites'),('residents',30,'actors')]:
    for i,rec in enumerate(atlas[kind][first:],first):
        x,y,z=rec['pos']
        band(x,z)[out].append(i)
# Separate neighbouring probes so the previous area's unload cannot overlap a new read.
order=sorted(bands.values(),key=lambda b:tuple(((t+16)//96)%3 for t in b['extent'][:2]))
for phase in (['reload'] if '--reload' in sys.argv else ['cold','reload']):
    with tempfile.TemporaryDirectory(dir='build') as temp:
        root=Path(temp).resolve()
        for f in src.iterdir():
            if f.name in ['worlds','server.properties','logs','allowlist.json','permissions.json'] or f.name.startswith('ContentLog'):continue
            if f.is_dir() or f.name in ('bedrock_server','profanity_filter.wlist','packetlimitconfig.json'): (root/f.name).symlink_to(f)
        folder=root/'worlds/Test'
        with zipfile.ZipFile(package) as arc:arc.extractall(folder)
        (root/'allowlist.json').write_text('[]')
        (root/'server.properties').write_text('''level-name=Test
gamemode=creative
difficulty=peaceful
online-mode=true
allow-list=true
enable-lan-visibility=false
server-port=28764
server-portv6=28765
view-distance=6
tick-distance=4
allow-cheats=true
content-log-console-output-enabled=true
max-threads=2
''')
        for step in (['cold'] if phase=='cold' else ['prime','reload']):
            if step!='prime':
                scripts=folder/'behavior_packs/ME3A/scripts'
                (scripts/'survey.js').write_text('export const cold='+json.dumps(step=='cold')+', batches='+json.dumps(order)+';')
                (scripts/'frontier.js').write_bytes(Path('tests/frontier.js').read_bytes())
                with (scripts/'main.js').open('a') as f:f.write('\nimport "./frontier.js";\n')
            log=Path('build')/f'd-{step}.log'
            with log.open('w') as stream:
                p=subprocess.Popen(['./bedrock_server'],cwd=root,env={**os.environ,'LD_LIBRARY_PATH':'.'},
                    text=True,stdin=subprocess.PIPE,stdout=stream,stderr=subprocess.STDOUT)
                def command(c):p.stdin.write(c+'\n');p.stdin.flush()
                def waitfor(*patterns,limit=45):
                    for _ in range(limit*4):
                        s=log.read_text()
                        if any(pat in s for pat in patterns) or p.poll()!=None:return
                        time.sleep(.25)
                    raise TimeoutError(log.read_text()[-800:])
                try:
                    waitfor('Server started.')
                    if step=='prime':
                        rects=[(-32,-32,31,31),(1568,208,1583,271),(1504,752,1567,799),(1456,976,1567,1039),
                              (1456,1072,1583,1167),(1488,1168,1535,1247),
                              (1200,1056,1343,1199),(1984,1408,2079,1551),(2336,1488,2383,1551),(1184,832,1327,959)]
                        for i,(x,z,X,Z) in enumerate(rects):command(f'tickingarea add {x} 60 {z} {X} 110 {Z} a{i}')
                        time.sleep(8)
                        command('testfor @e')
                        command('testforblock 1576 64 239 '+names[vox[1576-x0,239-z0,72]])
                        command('testforblock 1576 64 240 '+names[vox[1576-x0,240-z0,72]])
                        command('summon armor_stand RidingTest 0 65 6')
                        command('replaceitem entity @e[name=RidingTest] slot.armor.head 0 me3a:horse_crest')
                        command('testfor @e[type=armor_stand,hasitem={item=me3a:horse_crest,location=slot.armor.head}]')
                        command('replaceitem entity @e[name=RidingTest] slot.armor.head 0 air')
                        command('replaceitem entity @e[name=RidingTest] slot.armor.head 0 me3a:swan_crown')
                        command('testfor @e[type=armor_stand,hasitem={item=me3a:swan_crown,location=slot.armor.head}]')
                        command('replaceitem entity @e[name=RidingTest] slot.armor.head 0 air')
                        command('replaceitem entity @e[name=RidingTest] slot.armor.head 0 me3a:slag_mask')
                        command('testfor @e[type=armor_stand,hasitem={item=me3a:slag_mask,location=slot.armor.head}]')
                        command('replaceitem entity @e[name=RidingTest] slot.armor.head 0 air')
                        command('kill @e[name=RidingTest]')
                        command('tickingarea remove_all');time.sleep(2)
                        for i,(x,z) in enumerate([(2377,940),(2510,1020),(2426,1446),(2500,1452),(2850,1185),(2240,1220)]):
                            command(f'tickingarea add circle {x} 70 {z} 3 dark{i}')
                        time.sleep(6)
                        command('testfor @e')
                        command('tickingarea remove_all');time.sleep(2)
                    else:
                        if step=='reload':
                            for k,banddata in enumerate(order):
                                waitfor('DTEST NEED '+str(k)+'\n','DTEST FAIL','ERROR]')
                                if any(t in log.read_text() for t in ('DTEST FAIL','ERROR]')):break
                                x,z,X,Z=banddata['extent']
                                command(f'tickingarea add {x} 60 {z} {X} 110 {Z} band{k} true')
                                command(f'scriptevent me3a:band_ready band{k}')
                                waitfor('DTEST DONE '+str(k)+'\n','DTEST FAIL','ERROR]')
                                command(f'tickingarea remove band{k}')
                        waitfor('DTEST OK','DTEST FAIL','ERROR]',limit=45)
                    command('stop');p.wait(timeout=20)
                finally:
                    if p.poll() is None:p.kill()
            s=log.read_text()
            report=[row for row in s.splitlines() if 'DTEST NEED' not in row and 'DTEST DONE' not in row and any(k in row for k in ('Version: ','DTEST','Quit correctly','ERROR]','Replaced slot','Successfully found',' INFO] Found '))]
            if step=='reload':
                assert s.splitlines().count('0/10 ticking areas in use.')>=len(order)
                report.append([line for line in s.splitlines() if '0/10 ticking areas in use.' in line][-1])
            print(*report,sep='\n',flush=True)
            assert 'ERROR]' not in s and 'Quit correctly' in s
            if step=='prime':assert s.count('Successfully found')==2 and s.count('Found RidingTest')==3 and s.count('of RidingTest with 1 * Air')==3
            else:assert 'DTEST OK' in s
            if step=='reload':assert 'barrel=me3a:horse_crest' in s and 'tower=me3a:swan_crown' in s and s.count('EAST direction=')==2 and 'visor=me3a:slag_mask' in s and s.count('PASS direction=')==2 and 'SPINDLE initial=' in s
            Path(f'docs/checks/south-{version}-{step}.txt').write_text('\n'.join(report)+'\n')
