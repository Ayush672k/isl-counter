"""Suppress tracker roll flips in local space, preserving each finger segment length."""
import numpy as np
from scipy.spatial.transform import Rotation, Slerp
from scipy.ndimage import gaussian_filter1d, median_filter


def smooth_rig(k, dq, pivots):
    d = np.array(dq, dtype=float, copy=True)
    a, b = d[:, :, :4], d[:, :, 4:]
    t = 2 * (a[:, :, 3:] * b[:, :, :3] - b[:, :, 3:] * a[:, :, :3]
             + np.cross(a[:, :, :3], b[:, :, :3]))
    rotations = [Rotation.from_quat(r) for r in a.transpose(1, 0, 2)]
    pos = [r.apply(p) + t[:, j] for j, (r, p) in enumerate(zip(rotations, pivots))]
    for wrist in (37, 56):
        raw = Rotation.from_quat(a[:, wrist])
        if np.ptp(raw.magnitude()) < 1.e-5:
            continue
        # Out-of-plane fingertip tracks may go edge-on. Bridge the occluded
        # palm orientation only; never interpolate away the wrist trajectory.
        gap = {('HELP', 37): (12, 28), ('WHICH', 56): (26, 32)}.get((k, wrist))
        if gap:
            l, r = gap
            raw[l+1:r] = Slerp([l, r], raw[[l, r]])(np.arange(l+1, r))
        q = raw.as_quat()
        for i in range(1, len(q)):
            if q[i] @ q[i-1] < 0:
                q[i] *= -1
        s = gaussian_filter1d(q, 1.65 if k == 'WHICH' else .68, axis=0, mode='nearest')
        s[[0, -1]] = q[[0, -1]]
        # Use the measured forearm as the parent, not a smoothed independent wrist position.
        parent = wrist - 1
        pos[wrist] = pos[parent] + rotations[parent].apply(pivots[wrist] - pivots[parent])
        chain = [rotations[i] for i in range(wrist, wrist+16)]
        rotations[wrist] = Rotation.from_quat(s)
        for i in range(1, 16):
            j = wrist + i
            p = 0 if i % 3 == 1 else i - 1
            v = (chain[p].inv() * chain[i]).as_rotvec()
            # Detector frame flips are not physiological finger flexion.
            mid = median_filter(v, size=(5, 1), mode='nearest')
            clean = mid + np.clip(v-mid, -.13, .13)
            v2 = gaussian_filter1d(clean, 2.55 if k == 'TEACHER' else 1.96, axis=0, mode='nearest')
            v2[[0, -1]] = v[[0, -1]]
            pr = rotations[wrist+p]
            rotations[j] = pr * Rotation.from_rotvec(v2)
            pos[j] = pos[wrist+p] + pr.apply(pivots[j] - pivots[wrist+p])
        for j in range(wrist, wrist+16):
            r = rotations[j]
            x = r.as_quat()
            trans = pos[j] - r.apply(pivots[j])
            y = .5 * np.column_stack([x[:, 3:] * trans + np.cross(trans, x[:, :3]),
                                     -(trans * x[:, :3]).sum(axis=1)])
            d[:, j] = np.column_stack([x, y])
    for i in range(1, len(d)):
        neg = (d[i, :, :4] * d[i-1, :, :4]).sum(axis=1) < 0
        d[i, neg] *= -1
    return d
