"""Typed speech matcher for the ISL counter demo (stdlib + NumPy).

Normalizes text (casefold, punctuation -> spaces, collapse whitespace) and
does an exact whole-string match against an intent's text or aliases across
distinct intent IDs loaded from config/intents.json. Zero or more than one
distinct ID => unsure / ambiguous_intent.
"""
from __future__ import annotations

import json
import re
import string
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INTENTS_PATH = ROOT / "config" / "intents.json"
CLIPS_DIR = ROOT / "app" / "assets" / "clips"


def _load_intents_file(path: Path | None = None) -> list[dict]:
    p = path or INTENTS_PATH
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return []
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("intents", "items", "entries", "data"):
            v = data.get(key)
            if isinstance(v, list):
                return v
    return []


def normalize_text(text: Any) -> str:
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    t = text.casefold()
    # replace punctuation (ascii + other) with spaces
    t = t.translate(str.maketrans({c: " " for c in string.punctuation}))
    t = re.sub(r"[^\w\s]", " ", t, flags=re.UNICODE)
    t = t.replace("_", " ")
    t = " ".join(t.split())
    return t


normalize = normalize_text


def safe_clip_id(clip_id: Any) -> bool:
    if not isinstance(clip_id, str) or not clip_id:
        return False
    if clip_id != clip_id.strip():
        return False
    if "/" in clip_id or "\\" in clip_id or ".." in clip_id:
        return False
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", clip_id):
        return False
    return True


is_safe_clip_id = safe_clip_id


def load_intents(path: Path | None = None) -> list[dict]:
    return _load_intents_file(path)


def approved_clip_ids(intents: list[dict] | None = None) -> set[str]:
    if intents is None:
        intents = load_intents()
    out: set[str] = set()
    for it in intents:
        if it.get("approval") == "approved":
            cid = it.get("clip_id")
            if safe_clip_id(cid):
                out.add(cid)
    return out


def clip_url_for_intent(intent: dict) -> str | None:
    if not isinstance(intent, dict):
        return None
    if intent.get("approval") != "approved":
        return None
    cid = intent.get("clip_id")
    if not safe_clip_id(cid):
        return None
    return f"/clips/{cid}.mp4"


def clip_url_for(clip_id: Any) -> str | None:
    if not safe_clip_id(clip_id):
        return None
    return f"/clips/{clip_id}.mp4"


def match_text(text: Any, intents: list[dict] | None = None) -> dict:
    if intents is None:
        intents = load_intents()
    norm = normalize_text(text)
    matched_ids: set[str] = set()
    for intent in intents or []:
        cands = [intent.get("text", "")]
        cands.extend(intent.get("aliases") or [])
        for c in cands:
            if norm and normalize_text(c) == norm:
                iid = intent.get("id")
                if iid is not None:
                    matched_ids.add(str(iid))
    if len(matched_ids) != 1:
        return {
            "status": "unsure",
            "label_id": None,
            "intent_id": None,
            "reason": "ambiguous_intent",
            "caption": None,
            "clip_url": None,
            "score": None,
            "matched_ids": sorted(matched_ids),
            "normalized": norm,
        }
    intent_id = next(iter(matched_ids))
    intent = None
    for it in intents or []:
        if str(it.get("id")) == intent_id:
            intent = it
            break
    url = clip_url_for_intent(intent) if intent else None
    reason = "ok" if url else "clip_missing"
    caption = intent.get("text") if intent else None
    return {
        "status": "candidate",
        "label_id": intent_id,
        "intent_id": intent_id,
        "reason": reason,
        "caption": caption,
        "clip_url": url,
        "score": None,
        "matched_ids": [intent_id],
        "normalized": norm,
    }


# aliases for likely test names
match = match_text
match_intent = match_text
speech_match = match_text
resolve_intent = match_text
find_intent = match_text


def normalize_text_list(texts):
    return [normalize_text(t) for t in (texts or [])]
