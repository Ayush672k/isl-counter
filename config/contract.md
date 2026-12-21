# Adapter contract (frozen Day 8)

Both adapters return one JSON object per completed turn; the UI ignores stale `turn_id`s.

```json
{"turn_id": 7, "status": "candidate | unsure | error", "label_id": "SHOW_ID" | null,
 "score": 0.0, "reason": "ok | low_confidence | no_hands | short_capture | stale | device_error | clip_missing | ambiguous_intent",
 "elapsed_ms": 0, "version": "speech-v0 | sign-v0"}
```

- Only `status == "candidate"` carries a `label_id`. `score` may be null.
- Speech path (offline demo): typed text or example chips → casefold/punctuation normalization →
  exact whole-string match on `text`/`aliases` across distinct intent IDs → one intent or `unsure`
  (`ambiguous_intent`). Missing approved clips yield caption-only with `clip_url: null`,
  `reason: "clip_missing"`. No microphone or Whisper is used in the demo; see `docs/demo/DESIGN.md`
  and `RUNBOOK.md`.
- Sign path (offline demo): opaque dev `take_id` → local NPZ → hands-v1 features (32×132) →
  centroid decision → one gloss (`candidate`) or `unsure` (`no_hands`, `short_capture`,
  `low_confidence`, `device_error`). No MediaPipe, webcam or live 3-second window; `source_gloss`
  appears only in the sign response after the decision, never in `/api/take`.
- Never retain the previous result after a failure or a new turn.
- No network calls from the app. No lab API pages as a backend.
- `config/intents.json` = clerk's six messages; `config/signs.json` = student's K labels.
- Full wire contract (`/api/ask`, `/api/sign`, `/api/health`, `/api/take`, `/api/results`):
  `docs/demo/DESIGN.md`; operational script: `RUNBOOK.md`.
