"""Smoke tests for the scaffold — stdlib only, no data needed."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import splits  # noqa: E402
import metrics  # noqa: E402


def test_configs():
    intents = json.loads((ROOT / "config/intents.json").read_text())["intents"]
    signs = json.loads((ROOT / "config/signs.json").read_text())["labels"]
    assert len(intents) == 6
    assert len(signs) == 12
    assert all(i["clip_id"] is None for i in intents)  # nothing approved yet


def test_empty_manifest_rejected():
    errs, _ = splits.validate([])
    assert errs and "empty" in errs[0]


def test_leak_detection():
    row = dict(take_id="t1", clip_id="c1", label_id="YES", is_negative="False", signer_id="S1",
               session="A", parent_recording="", split="train", consent_status="cleared",
               approved_by="L1", sha256="0", notes="")
    errs, _ = splits.validate([row, dict(row, take_id="t2", split="test")])
    assert any("test and another" in e for e in errs)


def test_macro_f1_separates_negatives():
    rows = [
        dict(label_id="YES", pred_label="YES", pred_status="candidate"),
        dict(label_id="YES", pred_label="NO", pred_status="candidate"),
        dict(label_id="NO", pred_label="NO", pred_status="candidate"),
        dict(label_id="IDLE", pred_label="YES", pred_status="candidate"),
        dict(label_id="IDLE", pred_label="/", pred_status="unsure"),
    ]
    out = metrics.score_rows(rows)
    assert out["negatives"]["IDLE"]["false_accept_rate"] == 0.5
    assert out["known"]["macro_f1"] < 1.0
