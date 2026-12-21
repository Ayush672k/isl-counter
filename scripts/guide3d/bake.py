from render import *
from scipy.ndimage import gaussian_filter1d as blur
import hashlib

OUT = base / "build" / "conversation"
N = 49


# Retiming is bounded, equalized against the 99.8th percentile vertex speed.
def schedule(k):
    ticks = np.linspace(0, 1, 105)
    r = make(k)
    src = [pose(k, r, t) for t in ticks]
    pp = np.stack([s[0] for s in src])
    dv = norm(np.diff(pp, axis=0), axis=-1)
    cost = np.percentile(dv, 99.8, axis=1)
    cost = 0.008 + blur(np.clip(cost, 0.002, 0.06), 1.65)
    cs = np.r_[0, np.cumsum(cost)]
    ts = np.interp(np.linspace(0, cs[-1], N), cs, ticks)
    raw = [pose(k, r, t) for t in ts]
    pp = np.stack([s[0] for s in raw])
    pts = blur(pp, 0.69, axis=0, mode="nearest")
    pts[[0, -1]] = pp[[0, -1]]
    dv = norm(np.diff(pts, axis=0), axis=-1)
    assert np.isfinite(pts).all() and np.max(abs(pts[0] - pts[-1])) < 1e-5
    assert np.max(dv) < 0.112, (k, np.max(dv))
    print(
        k,
        "max frame-to-frame travel (m):",
        round(float(dv.max()), 4),
        "mean of peaks",
        round(float(dv.max(1).mean()), 4),
        flush=True,
    )
    return [(p, ss[1], ss[2]) for p, ss in zip(pts, raw)]


if __name__ == "__main__":
    stage = Stage(1344)
    keys = sys.argv[1:] or list(anchors)
    for k in keys:
        start = time.monotonic()
        samples = schedule(k)
        out = io.BytesIO()
        out.write(struct.pack("<I", N))
        sheet = Image.new("RGB", (6 * 260, 3 * 260))
        d = ImageDraw.Draw(sheet)
        sel = list(np.linspace(0, N - 1, 18).round().astype(int))
        marks = []
        for j, s in enumerate(samples):
            im = stage.draw(s, None, 0).resize((896, 896), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "WEBP", quality=87, method=3)
            data = buf.getvalue()
            out.write(struct.pack("<I", len(data)))
            out.write(data)
            if j in sel:
                i = sel.index(j)
                x = i % 6 * 260
                y = i // 6 * 260
                sheet.paste(im.resize((260, 260), Image.Resampling.LANCZOS), (x, y))
                d.text((x + 5, y + 8), str(j))
            if 11 <= j <= 37:
                m = s[2]
                marks.extend(
                    (
                        0.5
                        + (m[:, :2] - [0, 1.397])
                        * [1, -1]
                        / (0.81 * (1.0 - 0.30 * m[:, 2:]))
                    ).tolist()
                )
            if k == "TOMORROW" and j == 22:
                im.save(OUT / "guide.webp", quality=93)
        sheet.save("flow-" + k + ".jpg", quality=90)
        tmp = OUT / (k + ".next")
        tmp.write_bytes(out.getvalue())
        tmp.replace(OUT / (k + ".is3"))
        print(
            "layout",
            k,
            np.min(marks, 0).round(2),
            np.max(marks, 0).round(2),
            "size",
            len(out.getvalue()),
            "secs",
            round(time.monotonic() - start, 1),
            flush=True,
        )
