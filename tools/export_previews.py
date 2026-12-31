"""Export JPEG copies of the six Blender renders for repository size."""
from pathlib import Path
import bpy
sc=bpy.context.scene
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=87
sc.view_settings.view_transform='Standard'
Path('docs/previews').mkdir(parents=True,exist_ok=True)
for shot in ['bag','home','bree','mill','hall','watch']:
    image=bpy.data.images.load(str(Path('build',shot+'.png').resolve()))
    image.save_render(filepath=str(Path('docs/previews',shot+'.jpg').resolve()),scene=sc)
