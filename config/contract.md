# Adapter contract (frozen Day 8)

Both adapters return one JSON object per completed turn; the UI ignores stale `turn_id`s.

```json
{"turn_id": 7, "status": "candidate | unsure | error", "label_id": "SHOW_ID" | null,
 "score": 0.0, "reason": "ok | low_confidence | no_hands | short_capture | stale | device_error | clip_missing | ambiguous_intent",
 "elapsed_ms": 0, "version": "speech-v0 | sign-v0"}
```

- Only `status == "candidate"` carries a `label_id`. `score` may be null.
- Sign path: 3 s window → MediaPipe landmarks → small temporal model → one gloss or `unsure`.
- Speech path: microphone → local Whisper → approved alias table → one intent or `unsure`.
- Never retain the previous result after a failure or a new turn.
- No network calls from the app. No lab API pages as a backend.
- `config/intents.json` = clerk's six messages; `config/signs.json` = student's K labels.
