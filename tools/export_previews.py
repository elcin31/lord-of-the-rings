"""Export JPEG copies of the Blender renders for repository size."""
from pathlib import Path
import bpy,sys
sc=bpy.context.scene
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=87
sc.view_settings.view_transform='Standard'
Path('docs/previews').mkdir(parents=True,exist_ok=True)
for shot in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['bag','home','bree','mill','hall','watch','valley','falls','council','library','caradhras','gate','pillars','forge','bridge','steps','gold','welcome','canopy','mead','throne','moot','mark','plains','fort','ward','crystal','orthanc','study','city','anduin','courtwhite','thronewhite','morannon','udun','foundry','spire','cone','greenfire','stairsdark','cavern','archive','rim','warroom','quays','sails']):
    image=bpy.data.images.load(str(Path('build',shot+'.png').resolve()))
    image.save_render(filepath=str(Path('docs/previews',shot+'.jpg').resolve()),scene=sc)
