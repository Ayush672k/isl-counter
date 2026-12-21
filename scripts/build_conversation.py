"""Prepare private, projected word cues for the closed demo. Never read test tracks."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/demo'
OUT = ROOT / 'build/conversation'
# Isolated words only. The face & arms in the UI are illustrations, not captured poses.
CUES = {'HELP':'r168','WAIT':'r167','TOMORROW':'r172','YES':'r163','NO':'r164',
        'WHERE':'r196','THANK_YOU':'r193','WHICH':'r171','WHY':'r214','TODAY':'r194'}


def track(entry):
    path = DATA / 'tracks' / (entry['take_id'] + '.npz')
    with np.load(path, allow_pickle=False) as z:
        xyz = z['xyz'].astype(float)
    return xyz


def motion(entries):
    dev = {e['take_id']: e for e in entries if e['split'] == 'dev'}
    cues = {}
    for label, key in CUES.items():
        if key not in dev or dev[key]['label_id'] != label:
            continue
        e = dev[key]
        start, end = e['crop_span']
        xyz = track(e)[start:end+1]
        valid = xyz.any(axis=(2,3))
        xy = xyz[:,:,:,:2]
        # Re-target the recorded wrists to the chest; preserve relative finger motion.
        wrists = xy[:,:,0,:][valid]
        centre = np.median(wrists,axis=0)
        scale = np.median(np.linalg.norm((xyz[:,:,9]-xyz[:,:,0])[valid],axis=1))
        origin = [210 if valid.mean(0).min() > .2 else 164, 252]
        if label in ('WAIT','TODAY','TOMORROW'): origin[1] = 226
        path = (xy[:,:,:1]-centre) * min(290,33/scale) + origin
        points = path + (xy-xy[:,:,:1]) * (39/scale)
        # Fill brief dropouts, not long gaps. Smooth jitter with a triangular kernel.
        rows = [[None,None] for _ in xyz]
        for slot in range(2):
            ids = np.flatnonzero(valid[:,slot])
            if len(ids)<4: continue
            pts = points[ids,slot].reshape(len(ids),42)
            filled = np.stack([np.interp(np.arange(len(rows)),ids,col) for col in pts.T],axis=1)
            for t,row in enumerate(rows):
                if np.min(abs(ids-t))>2: continue
                x = filled[[max(0,t-1),t,min(len(rows)-1,t+1)]]
                row[slot] = np.rint((x[0]+2*x[1]+x[2])/4).astype(int).tolist()
        cues[label] = [row for row in rows if any(row)]
    return cues


def fit_words(entries):
    import subprocess
    rows = {'train': [], 'dev': []}
    for e in entries:
        if e['split'] not in rows:
            continue
        arr = track(e)
        hands = [[h.round(5).tolist() for h in frame if h.any()] for frame in arr]
        rows[e['split']].append([e['label_id'], hands])
    subprocess.run(['node',ROOT/'scripts/fit_words.mjs',OUT/'words.json'],
                   input=json.dumps(rows),text=True,check=True)


if __name__ == '__main__':
    entries = json.loads((DATA/'manifest.json').read_text())['entries']
    OUT.mkdir(exist_ok=True,parents=True)
    fit_words(entries)
    cues = motion(entries)
    assert len(cues) == len(CUES)
    (OUT/'motion.json').write_text(json.dumps(cues,separators=(',',':')))
    print('Dev motion cues:', ', '.join(cues))
