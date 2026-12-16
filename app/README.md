# App (not built yet)

One laptop, one local process, one browser screen on localhost. No network calls.
Paths proposed in docs/design/LAYOUT.md: server.py, speech_path.py, sign_path.py, ui/index.html.
Adapter JSON contract: config/contract.md. Speak/type → one intent → approved clip + caption + replay.
Start sign → 3 s window → MediaPipe + local model → one gloss or unsure → confirm / retry / type.
