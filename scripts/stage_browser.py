"""Fetch pinned client dependencies at build time; do not run npm lifecycle scripts."""
import gzip
import hashlib
import io
from pathlib import Path
import sys
import tarfile
from urllib.request import urlopen

OUT = Path(__file__).resolve().parents[1]/'build/conversation'
OUT.mkdir(exist_ok=True,parents=True)


def get(url, digest, name):
    path = Path(sys.argv[1])/name if len(sys.argv)>1 else None
    raw = path.read_bytes() if path else urlopen(url,timeout=60).read()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError('Unexpected asset: '+name)
    return raw


def save(name, data):
    (OUT/name).write_bytes(data)
    if name.endswith(('.wasm','.js','.mjs','.task')):
        (OUT/(name+'.gz')).write_bytes(gzip.compress(data,compresslevel=6,mtime=0))


def unpack(pkg, version, digest, files):
    leaf = pkg.split('/')[-1]
    url = f'https://registry.npmjs.org/{pkg}/-/{leaf}-{version}.tgz'
    data = get(url,digest,pkg[1:].replace('/','-')+'-'+version+'.tgz')
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for source,dest in files.items():
            save(dest,archive.extractfile('package/'+source).read())


wasm = {'wasm/vision_wasm_'+kind+'.'+ext:'vision_wasm_'+kind+'.'+ext
        for kind in ('internal','nosimd_internal') for ext in ('js','wasm')}
unpack('@mediapipe/tasks-vision','0.10.32',
       'b362a2b56aafcce7857047c25dc8fd69612fd8e75018e264717d24290e7815c1',
       {'vision_bundle.mjs':'vision_bundle.mjs',**wasm})
unpack('@fontsource-variable/dm-sans','5.3.1',
       '5fc38f29ef1d1626261f03148d66249f43082a973cdc794a69802a2f195bc2ca',
       {'files/dm-sans-latin-wght-normal.woff2':'dm.woff2','LICENSE':'OFL.txt'})
name='gesture_recognizer.task'
save(name,get('https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/'+name,
              '97952348cf6a6a4915c2ea1496b4b37ebabc50cbbf80571435643c455f2b0482',name))
save('Apache.txt',get('https://www.apache.org/licenses/LICENSE-2.0.txt',
                      'cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30','Apache.txt'))
print('Verified browser assets staged at',OUT)
