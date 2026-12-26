from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json,hashlib,os
from PIL import Image
os.chdir(Path(__file__).resolve().parents[1])
approved=['s1b','s2c','s3a','s4a','s5c','s6b']
files=[Path(x) for x in ['Villa-8165.skp','Villa-8165.png','Villa-8165-review.pdf','README-villa.md','source/villa.py','source/readback.py','source/write_skp.py','source/materials.py','source/report.cpp','source/preview.cpp','source/intake.md','source/measure.py']]
for mask in ('final-*.png','source/assets/*.png','source/search/*.json','checks/s6b/*.json','checks/s6b/*.view'):
    files.extend(sorted(Path('.').glob(mask)))
for n in approved:
    files.append(Path('source',n+'.json'))
    if n!='s6b':
        files.extend(Path('checks',n,x+'.json') for x in ('build','dry','tree','info'))
        files.append(Path('stages',n+'.skp'))
    files.extend(sorted(Path('stages').glob(n+'-*.png')))
files.extend([Path('stages/s1a-'+x+'.png') for x in ['left','top','roof']] if Path('stages/s1a-left.png').exists() else [])
dst='Villa-8165-package.zip'
with ZipFile(dst,'w',ZIP_DEFLATED,compresslevel=6) as z:
    for file in files:
        if file.suffix=='.png':Image.open(file).verify()
        z.write(file,str(file))
with ZipFile(dst) as z:
    assert z.testzip()==None
    vf=json.loads(z.read('checks/s6b/verify.json'))
    assert hashlib.sha256(z.read('Villa-8165.skp')).hexdigest()==vf['sha256']
    assert len([p for p in z.namelist() if p.endswith('.skp')])==6
    for n in approved:
        j=json.loads(z.read('source/'+n+'.json'))
        for m in j['materials']:
            if 'texture' in m:assert 'source/'+m['texture']['path'] in z.namelist()
    print('OK',len(z.namelist()),Path(dst).stat().st_size,'bytes')
