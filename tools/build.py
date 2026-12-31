from pathlib import Path
import tempfile,sys,subprocess
sys.path.insert(0,'src')
from worldgen.bedrock import World,SPAWN
from content import bundle

def proof():
    w=World((-48,-48,48,48))
    w.box(-48,-64,-48,47,-64,47,'bedrock')
    w.box(-48,-63,-48,47,63,47,'stone')
    w.box(-48,64,-48,47,64,47,'grass_block')
    w.box(-40,64,-2,40,64,2,'gravel')
    for x,z,b in [(-16,-16,'oak_planks'),(16,-16,'spruce_planks'),(16,16,'brick_block'),(-16,16,'stone_bricks')]:
        w.box(x-5,64,z-5,x+5,69,z+5,b)
        w.box(x-4,65,z-4,x+4,68,z+4,'air')
        w.box(x-1,65,z-5,x+1,67,z+5,'air')
        w.put(x-3,65,z,'bookshelf')
        w.put(x-3,66,z,'lantern')
        w.put(x+3,65,z,'crafting_table')
    w.put(0,62,6,'gold_block')
    return w

if __name__=='__main__':
    is_proof='--proof' in sys.argv
    Path('build').mkdir(exist_ok=True)
    if is_proof:w=proof()
    else:
        from worldgen.land import build
        w=build()
    for tool in ('carpentry','fauna','tailor','satchel'):
        subprocess.run([sys.executable,'art/source/'+tool+'.py'],check=True)
    with tempfile.TemporaryDirectory(dir='build') as temp:
        bundle(w,Path(temp)/'world',Path('build/proof' if is_proof else 'dist'))
