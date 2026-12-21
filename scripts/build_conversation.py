"""Prepare private, projected word cues for the closed demo. Never read test tracks."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/demo'
OUT = ROOT / 'build/conversation'
# Isolated words only. The face & arms in the UI are illustrations, not captured poses.
CUES = {'HELP':'r168','WAIT':'r185','TOMORROW':'r212','YES':'r162','NO':'r164',
        'WHERE':'r175','THANK_YOU':'r173','WHICH':'r171','WHY':'r214','TODAY':'r194',
        'PLEASE':'r177','TEACHER':'r179'}


def track(entry):
    path = DATA / 'tracks' / (entry['take_id'] + '.npz')
    with np.load(path, allow_pickle=False) as z:
        xyz = z['xyz'].astype(float)
    return xyz


def smooth(samples):
    # Symmetric smoothing preserves the timing of a two-hand contact. Suppress
    # isolated detector spikes before the 5-frame low-pass, not whole gestures.
    padded = np.pad(samples, ((2, 2), (0, 0), (0, 0)), mode='edge')
    windows = np.lib.stride_tricks.sliding_window_view(padded, 5, axis=0)
    return windows @ (np.array([1, 4, 6, 4, 1]) / 16)


def project(xyz, label):
    valid = xyz.any(axis=(2, 3))
    valid[:, valid.sum(axis=0)<4] = False  # isolated false second-hand detection
    slots = [i for i in range(2) if valid[:, i].any()]
    if not slots:
        raise ValueError(f'{label}: no hands')
    # Trim entry/exit frames with missing hands instead of teleporting a wrist.
    overlap = np.flatnonzero(valid[:, slots].all(axis=1))
    if len(overlap) < 12:
        raise ValueError(f'{label}: choose a more complete development take')
    ticks = np.arange(overlap[0], overlap[-1]+1)
    rows = [[None, None, [None, None]] for _ in ticks]
    wrists = xyz[:, :, 0, :2][valid]
    centre = np.median(wrists, axis=0)
    scale = np.median(np.linalg.norm((xyz[:,:,9]-xyz[:,:,0])[valid], axis=1))
    origin = {'THANK_YOU': (181,243), 'HELP': (203,265), 'WHERE': (204,262),
              'TODAY': (149,246), 'TOMORROW': (134,240), 'WAIT': (135,242)}
    anchor = origin.get(label, (148,256))
    for slot in slots:
        ids = np.flatnonzero(valid[:, slot])
        # After an occlusion the detector can briefly assign the other palm
        # to this slot. Discard a single reversed hand before gap filling.
        axis = xyz[ids,slot,9,:2]-xyz[ids,slot,0,:2]
        axis /= np.maximum(1e-6,np.linalg.norm(axis,axis=1,keepdims=True))
        def dot(a,b):
            return (a*b).sum(axis=1)
        flip = ((dot(axis[:-2],axis[2:]) > .8) &
                (dot(axis[1:-1],axis[2:]) < -.5) & (dot(axis[1:-1],axis[:-2]) < -.5))
        ids = np.delete(ids, np.flatnonzero(flip)+1)
        if np.max(np.diff(ids)) > 6:
            raise ValueError(f'{label}: do not bridge long gaps')
        samples = xyz[ids,slot].reshape(len(ids), -1)
        hand = np.stack([np.interp(ticks, ids, col) for col in samples.T], axis=1)
        hand = hand.reshape(-1,21,3)
        # Reject isolated outlier joints. Preserve sustained movements.
        middle = np.median([hand[:-2], hand[1:-1], hand[2:]], axis=0)
        hand[1:-1] = middle + np.clip(hand[1:-1]-middle, -.16*scale, .16*scale)
        hand = smooth(hand)
        wrist = hand[:, :1, :2]
        pos = (wrist-centre)*min(330, 38/scale) + anchor
        # Use a shared scale for both hands. Bound the entire path with one
        # translation below; per-frame clipping would deform individual fingers.
        points = pos + (hand[:,:,:2]-wrist) * [49/scale, 43/scale]
        # Draw nearer fingers last. Export only the painter's order, not raw z.
        depth = hand[:,1:,2].reshape(len(ticks),5,4).mean(axis=2)
        order = list(range(5))
        for row, frame, z in zip(rows,points,depth):
            for i in range(1,5):
                j = i
                while j and z[order[j]] > z[order[j-1]] + .06*scale:
                    order[j], order[j-1] = order[j-1], order[j]
                    j -= 1
            row[slot] = frame
            row[2][slot] = [1+4*i for i in order]
    if label == 'HELP':
        # Palm under fist: use the illustrated stroke widths to separate the
        # two silhouettes where the 2D projection puts them inside each other.
        for support, fist, _ in rows:
            clearance = support[9,1] - fist[17,1]
            support[:,1] += max(0, 18-clearance)
    pts = np.concatenate([row[i] for row in rows for i in slots])
    box_min, box_max = np.array([65,154]), np.array([355,347])
    factor = min(1., np.min((box_max-box_min)/np.maximum(1.,np.ptp(pts,axis=0))))
    # One uniform transform per word keeps fingers clear of the guide’s eyes.
    pts = (pts-anchor)*factor + anchor
    translation = np.clip([0,0],box_min-pts.min(axis=0),box_max-pts.max(axis=0))
    for row in rows:
        for slot in slots:
            row[slot] = ((row[slot]-anchor)*factor+anchor+translation).round(1).ravel().tolist()
    return rows


def motion(entries):
    dev = {e['take_id']: e for e in entries if e['split'] == 'dev'}
    cues = {}
    for label, key in CUES.items():
        if key not in dev:
            continue
        e = dev[key]
        if e.get('label_id') != label and str(e.get('source_gloss','')).upper() != label:
            continue
        start, end = e['crop_span']
        cues[label] = project(track(e)[start:end+1],label)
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