"""Start the official BDS in a disposable directory on an empty allowlist."""
import os, re, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
src=Path(sys.argv[1]).resolve()
package=Path(sys.argv[2])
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
    for run in range(1 if proof else 2):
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
                for idx,(x,z) in enumerate([(0,0)] if proof else [(0,0),(64,-80),(240,0),(432,0),(384,16),(-64,48),(104,0)]):
                    command(f'tickingarea add circle {x} 65 {z} 2 a{idx}')
                time.sleep(4)
                command('testforblock 0 62 6 gold_block')
                command('testforblock 0 65 6 air')
                if proof:
                    for x,z,b in [(-16,-16,'oak_planks'),(16,-16,'spruce_planks'),(16,16,'brick_block'),(-16,16,'stone_bricks')]:
                        command(f'testforblock {x} 69 {z} {b}')
                else:
                    for x,y,z,b in [(0,65,17,'warped_door'),(1,66,17,'me3a:greenwood'),(-2,65,18,'me3a:herbs'),(-13,65,21,'me3a:hearth'),(104,64,0,'oak_log'),(239,64,0,'spruce_planks'),(429,65,-17,'spruce_door')]:
                        command(f'testforblock {x} {y} {z} {b}')
                    for i,key in enumerate(['atlas','light','ring','knife','sword','staff']):
                        command(f'replaceitem block 13 65 18 slot.container {i} me3a:{key}')
                command('testfor @e')
                command('tickingarea remove_all')
                time.sleep(2)
                command('stop')
                p.wait(timeout=20)
            finally:
                if p.poll()==None:p.kill()
        print('\n'.join(s for s in log.read_text().splitlines() if re.search('ERROR|Error|Scripting|WARN|found|Found|match|correctly|Pack Stack|successfully tested|Block at',s))[:4500])
