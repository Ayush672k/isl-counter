# App — offline demo

One laptop, one local process, one browser screen on `127.0.0.1`. No network calls.

Run from the repo root with the host `python3` (3.14.9 + NumPy 2.5.5, no pip installs):

```bash
python3 -m app.server      # → http://127.0.0.1:8765/
```

See `RUNBOOK.md` for the 2-minute script and offline checks, and `docs/demo/DESIGN.md` for the
contract. Adapter JSON contract: `config/contract.md`.

Built pieces: `app/server.py` (stdlib HTTP server, typed speech matcher, clip guard),
`app/speech_path.py`, `app/replay.py` (manifest → local NPZ → hands-v1 features → centroid decision),
and `app/ui/` (`index.html`, `demo.js`, `demo.css`).

The offline demo has **no microphone, camera, MediaPipe or Whisper path**: clerk input is typed text
or one of the six example chips; student input is a recorded dev landmark take (`data/demo/tracks`,
hands-v1 32×132 features) replayed on a canvas or refused as unsure. Live-capture notes
(`docs/design/LAYOUT.md`, `sign_path.py`) are historical scaffolding, not part of this demo.
