"""Pack manifests, archived copies and development build."""
import json,shutil,zipfile,hashlib
from pathlib import Path
from worldgen.bedrock import VERSION,TITLE
VER=list(map(int,VERSION.split('.')))
BP=Path('packs/behavior_pack')
RP=Path('packs/resource_pack')
SK=Path('skins')
BASE='MiddleEarth-'+VERSION
def dump(file,data):
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def manifests():
    for path,t,uid,mod in [
        (RP,'resources','7057001c-4bdc-49df-a7af-9eda83b0e12d','03e5eff9-f83d-4774-94f1-c44cf2aba20a'),
        (BP,'data','f1e0a9ea-4fc7-427e-bcc9-26be74fe5d6e','32cd907a-ce90-4629-ab29-358e8feca46f'),
        (SK,'skin_pack','7791b5b3-ec5c-4425-84bf-11c46d570867','249bd8de-d6d7-46b9-9af0-7358f2fdf35a')]:
        header=dict(name=(TITLE.replace('Rivendell','Bree') if path==SK else TITLE)+' · '+t,description='Shire – Bree | Шир – Бри' if path==SK else 'Shire – Rivendell | Шир – Ривенделл',uuid=uid,version=VER)
        m=dict(format_version=1 if path==SK else 2,header=header,modules=[dict(type=t,uuid=mod,version=VER)])
        if path!=SK:header['min_engine_version']=[1,26,70]
        if path==BP:
            m['modules'].append(dict(type='script',language='javascript',entry='scripts/main.js',
                        uuid='4275b932-ae38-41eb-a93b-24437e2ed925',version=VER))
            m['dependencies']=[dict(uuid='7057001c-4bdc-49df-a7af-9eda83b0e12d',version=VER),
              dict(module_name='@minecraft/server',version='2.12.0'),dict(module_name='@minecraft/server-ui',version='2.4.0')]
        dump(path/'manifest.json',m)

def archive(target,files):
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,f in sorted(files):
            z.writestr(zipfile.ZipInfo(name,(2026,1,1,0,0,0)),f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
def tree(path):
    return [(f.relative_to(path).as_posix(),f) for f in path.rglob('*') if f.is_file() and f.name not in ('LOG','LOG.old','LOCK')]
def bundle(w,folder,dest):
    folder.mkdir(parents=True)
    dest.mkdir(exist_ok=True,parents=True)
    manifests()
    w.write(folder)
    for name,p in [('behavior',BP),('resource',RP)]:
        uid=json.loads((p/'manifest.json').read_text())['header']['uuid']
        dump(folder/('world_'+name+'_packs.json'),[dict(pack_id=uid,version=VER)])
        shutil.copytree(p,folder/(name+'_packs')/'ME3A')
    if dest.name=='proof':shutil.copyfile('tests/proof.js',folder/'behavior_packs/ME3A/scripts/main.js')
    if Path('build/world_icon.jpeg').exists():shutil.copyfile('build/world_icon.jpeg',folder/'world_icon.jpeg')
    out=dest/(BASE+'.mcworld')
    archive(out,tree(folder))
    subs=[]
    for p in (BP,RP):
        f=folder.parent/(p.name+'.mcpack')
        archive(f,tree(p))
        subs.append((f.name,f))
    archive(dest/(BASE+'.mcaddon'),subs)
    if (SK/'skins.json').exists():archive(dest/(BASE+'-Skins.mcpack'),tree(SK))
    (dest/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n'
        for f in sorted(dest.glob(BASE+'*.mc*'))))
    print(out,out.stat().st_size,'bytes')
