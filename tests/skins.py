"""Measure the shipped Classic skin archives using an independent UV table."""
import hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image
import numpy as np


# left edge of unfolded left/right/front/back strip, y of strip, w/h/depth
UV={'head':[(0,8),(32,8),8,8,8],'coat':[(16,20),(16,36),8,12,4],
    'right_arm':[(40,20),(40,36),4,12,4], 'left_arm':[(32,52),(48,52),4,12,4],
    'right_leg':[(0,20),(0,36),4,12,4], 'left_leg':[(16,52),(0,52),4,12,4]}
def regions(part,l):
    a,b,w,h,d=UV[part]
    x,y=[a,b][l]
    return dict(front=(x+d,y,w,h),back=(x+2*d+w,y,w,h),right=(x,y,d,h),
                left=(x+d+w,y,d,h),top=(x+d,y-d,w,d),bottom=(x+d+w,y-d,w,d))
def read(path,strict):
    report={}
    with zipfile.ZipFile(path) as z:
        assert not z.testzip() and len(z.namelist())==len(set(z.namelist()))
        pack=json.loads(z.read('skins.json'))
        assert pack['serialize_name']==pack['localization_name']=='ME3A'
        m=json.loads(z.read('manifest.json'))
        assert m['header']['version']==[0,2 if strict else 1,0] and m['modules'][0]['type']=='skin_pack'
        names=set();faces=set()
        for row in pack['skins']:
            k=row['localization_name']
            assert row['geometry']=='geometry.humanoid.custom' and row['texture']==k+'.png' and row['type']=='free'
            assert k not in names
            names.add(k)
            for lang in ('en_US','ru_RU'):
                loc=z.read('texts/'+lang+'.lang').decode()
                assert loc.count('skin.ME3A.'+k+'=')==1 and 'skinpack.ME3A=' in loc
            data=z.read(row['texture'])
            if strict:assert data==Path('skins',k+'.png').read_bytes()
            img=Image.open(io.BytesIO(data))
            assert img.format=='PNG' and img.size==(64,64) and img.mode=='RGBA'
            array=np.asarray(img)
            assert set(np.unique(array[:,:,3]))=={0,255}
            face=array[8:16,8:16].tobytes()
            if strict:assert face not in faces
            faces.add(face)
            seen=np.zeros((64,64),bool)
            out={}
            for part in UV:
                for layer in (0,1):
                    counts={}
                    for f,(x,y,w,h) in regions(part,layer).items():
                        zone=seen[y:y+h,x:x+w]
                        assert zone.shape==(h,w) and not zone.any()
                        zone[:]=True
                        n=int(np.sum(array[y:y+h,x:x+w,3]!=0))
                        if not layer:assert n==w*h,(k,part,f)
                        if strict and layer:assert n>0,(k,part,f)
                        counts[f]=n
                out[part]=dict(total=sum(counts.values()),**counts)
                if strict:assert {'head':145,'coat':125}.get(part,42)<=out[part]['total']<{'head':384,'coat':352}.get(part,224),(k,part,out[part])
            assert not array[~seen,3].any()
            if strict:
                assert not np.array_equal(array[36:48,44:48],array[52:64,52:56])
                assert not np.array_equal(array[36:48,4:8],array[52:64,4:8])
            report[k]=dict(outer=out,sha256=hashlib.sha256(data).hexdigest())
            print(k,*[p['total'] for p in out.values()])
    return report
if __name__=='__main__':
    before=read('releases/0.1.0/MiddleEarth-0.1.0-Skins.mcpack',False)
    after=read('releases/0.2.0/MiddleEarth-0.2.0-Skins.mcpack',True)
    assert list(after)[:7]==list(before) and len(after)==13
    assert all(after[k]['sha256']!=before[k]['sha256'] for k in before)
    Path('docs/skins').mkdir(exist_ok=True)
    Path('docs/skins/uv.json').write_text(json.dumps({'0.1.0':before,'0.2.0':after},indent=2)+'\n')

    # Relate the UV boxes used by the depth-buffer renderer to the measured
    # regions. The west side is the wearer's right when looking toward -Z.
    import sys
    sys.path.insert(0,'tools')
    import portraits
    normal={(0,0,-1):'front',(0,0,1):'back',(-1,0,0):'right',(1,0,0):'left',
            (0,1,0):'top',(0,-1,0):'bottom'}
    for idx,box in enumerate(portraits.classic()):
        table=regions(list(UV)[idx//2],idx%2)
        actual={}
        for vertices,n,uv in portraits.faces(box):
            assert np.dot(np.cross(*vertices[1:]),n)!=0
            name=normal[tuple(n)]
            if name in ('front','back'):
                assert np.sign(vertices[1,0])==(1 if name=='front' else -1)
            if name in ('left','right'):
                assert np.sign(vertices[1,2])==(1 if name=='left' else -1)
            if not n[1]:assert vertices[2,1]<0
            actual[name]=tuple(uv)
        assert actual==table
    print('13 Classic skins, 936 UV faces, both layers, alpha and projection: OK')
