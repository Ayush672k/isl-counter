"""Serve only named local runtime assets. Camera frames stay in the browser."""
from pathlib import Path

UI = Path(__file__).resolve().parent / 'conversation'
BUILD = UI.parents[1] / 'build/conversation'
SOURCE = {'words.mjs','style.css','talk.mjs','camera.mjs','avatar.mjs','phrases.mjs','mark.svg','stage.mjs','Rocketbox.txt','replies.pcm','rig.mjs'}
RUNTIME = {'motion.json','words.json','dm.woff2','Apache.txt','OFL.txt','gesture_recognizer.task',
           'vision_bundle.mjs','vision_wasm_internal.wasm','vision_wasm_internal.js',
           'vision_wasm_nosimd_internal.wasm','vision_wasm_nosimd_internal.js'}
RUNTIME |= {'guide-v2.mesh','signs-v2.rig'} | {'studio-'+t+'.webp' for t in (
    'head_color','head_normal','body_color','body_normal','opacity_color')}
MIME = {'pcm':'application/octet-stream','webp':'image/webp','rig':'application/octet-stream','mesh':'application/octet-stream','mjs':'text/javascript','js':'text/javascript','css':'text/css','svg':'image/svg+xml',
        'woff2':'font/woff2','task':'application/octet-stream','wasm':'application/wasm',
        'json':'application/json','txt':'text/plain'}


def serve(handler, name):
    if name not in SOURCE | RUNTIME:
        return handler._json(404, {'error':'not found'})
    path = (UI if name in SOURCE else BUILD) / name
    mime = MIME[path.suffix[1:]]
    headers = {'X-Content-Type-Options':'nosniff','Vary':'Accept-Encoding'}
    if name in RUNTIME and not name.endswith('.json'):
        headers['Cache-Control']='private, max-age=86400'
        if 'gzip' in handler.headers.get('Accept-Encoding','') and path.with_name(name+'.gz').is_file():
            path=path.with_name(name+'.gz')
            headers['Content-Encoding']='gzip'
    try:
        data=path.read_bytes()
    except OSError:
        return handler._json(404, {'error':'not found'})
    handler._send(200,data,mime,headers)