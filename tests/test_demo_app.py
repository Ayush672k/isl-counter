"""Contract and integration tests for the offline ISL counter demo server.

Stdlib unittest only. Starts ``python3 -m app.server --port <free>`` as a
subprocess, exercises the real bundle over 127.0.0.1, and cleans it up.
Run from repo root:  python3 -m unittest tests.test_demo_app -v
"""
from __future__ import annotations

import csv
import http.client
import json
import math
import shutil
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "data" / "demo"
HOST = "127.0.0.1"
CSP = "default-src 'self'; connect-src 'self'; object-src 'none'"
ASK_CORE = {"turn_id", "status", "label_id", "score", "reason", "elapsed_ms", "version"}
SIGN_KEYS = ASK_CORE | {"source_gloss"}
ASK_KEYS = ASK_CORE | {"caption", "clip_url"}
HEALTH_KEYS = {
    "version", "ready", "mode", "approved_clips", "prompts",
    "supported", "takes", "example_id", "warnings",
}
RESULTS_KEYS = {
    "version", "build_id", "source", "split", "supported", "train_n", "dev_n",
    "known_n", "correct", "unsure_n", "macro_f1", "unknown_n",
    "unknown_accepted", "idle_n", "margin_min", "similarity_min",
    "p95_ms", "warnings",
}
FORBIDDEN_NUMBERS = ("69/81", "50/81", "0.21")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, 0))
        return int(s.getsockname()[1])


class DemoServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = _free_port()
        cls.proc = subprocess.Popen(
            [sys.executable, "-m", "app.server", "--host", HOST, "--port", str(cls.port)],
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        deadline = time.time() + 20
        last_err = None
        cls.health = None
        while time.time() < deadline:
            if cls.proc.poll() is not None:
                out, err = cls.proc.communicate(timeout=5)
                raise RuntimeError(f"server exited {cls.proc.returncode}: {err or out}")
            try:
                st, _hdr, _raw, js = cls.request("GET", "/api/health", timeout=1)
                if st == 200 and isinstance(js, dict):
                    cls.health = js
                    break
            except Exception as exc:  # server not listening yet
                last_err = exc
            time.sleep(0.05)
        if cls.health is None:
            cls.tearDownClass()
            raise RuntimeError(f"server did not become healthy on port {cls.port}: {last_err}")

        cls.manifest = json.loads((DEMO / "manifest.json").read_text(encoding="utf-8"))
        cls.dev_entries = [e for e in cls.manifest["entries"] if e.get("split") == "dev"]
        with (DEMO / "dev_preds.csv").open(newline="", encoding="utf-8") as f:
            cls.dev_rows = list(csv.DictReader(f))
        cls.metrics = json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))
        cls.results_file = json.loads((DEMO / "results.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        proc = getattr(cls, "proc", None)
        if proc is not None:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=5)
            for pipe in (proc.stdout, proc.stderr):
                try:
                    if pipe:
                        pipe.close()
                except Exception:
                    pass

    @classmethod
    def request(cls, method, path, body=None, headers=None, timeout=10):
        hdrs = dict(headers or {})
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        conn = http.client.HTTPConnection(HOST, cls.port, timeout=timeout)
        try:
            conn.request(method, path, body=body, headers=hdrs)
            resp = conn.getresponse()
            raw = resp.read()
            hdr = {k.lower(): v for k, v in resp.getheaders()}
            try:
                js = json.loads(raw.decode("utf-8")) if raw else None
            except Exception:
                js = None
            return resp.status, hdr, raw, js
        finally:
            conn.close()

    def get(self, path):
        return self.request("GET", path)

    def post(self, path, body):
        return self.request("POST", path, body=body)

    # ---------- health ----------

    def test_health_ready_contract(self):
        st, hdr, _raw, h = self.get("/api/health")
        self.assertEqual(st, 200)
        self.assertEqual(set(h.keys()), HEALTH_KEYS)
        self.assertEqual(h["version"], "demo-v1")
        self.assertTrue(h["ready"])
        self.assertEqual(h["mode"], "typed-replay")
        self.assertEqual(h["approved_clips"], 0)
        self.assertEqual(h["warnings"], [])
        self.assertEqual(hdr.get("cache-control"), "no-store")
        self.assertTrue(hdr.get("content-type", "").startswith("application/json"))

        intents = json.loads((ROOT / "config" / "intents.json").read_text(encoding="utf-8"))["intents"]
        self.assertEqual(h["prompts"], [{"id": i["id"], "text": i["text"]} for i in intents])

        self.assertEqual(h["supported"], self.metrics["supported"])
        self.assertEqual(len(h["supported"]), self.metrics["actual_K"])
        self.assertEqual(len(h["supported"]), 10)

        expected_takes = [{"take_id": e["take_id"], "kind": "dev"} for e in self.dev_entries]
        expected_takes.append({"take_id": "fault-no-hands", "kind": "fault"})
        self.assertEqual(h["takes"], expected_takes)
        self.assertEqual(len(h["takes"]), 65)
        take_ids = {t["take_id"] for t in h["takes"]}
        train_ids = {e["take_id"] for e in self.manifest["entries"] if e.get("split") == "train"}
        comp_ids = {e["take_id"] for e in self.manifest["entries"] if e.get("split") == "comparison"}
        self.assertFalse(take_ids & train_ids)
        self.assertFalse(take_ids & comp_ids)
        self.assertIn("fault-no-hands", take_ids)

        # example_id: first correct accepted known dev take (prefer HELP) per DESIGN
        expected_example = None
        for e, r in zip(self.dev_entries, self.dev_rows):
            if r["pred_status"] == "candidate" and r["label_id"] not in ("UNKNOWN", "") and r["pred_label"] == r["label_id"]:
                if r["label_id"] == "HELP":
                    expected_example = e["take_id"]
                    break
                if expected_example is None:
                    expected_example = e["take_id"]
        self.assertEqual(h["example_id"], expected_example)
        self.assertEqual(h["example_id"], "r168")

    # ---------- /api/ask ----------

    def test_ask_six_prompts_caption_only(self):
        intents = json.loads((ROOT / "config" / "intents.json").read_text(encoding="utf-8"))["intents"]
        self.assertEqual(len(intents), 6)
        for n, intent in enumerate(intents, 1):
            st, _hdr, raw, d = self.request("POST", "/api/ask", {"turn_id": n, "text": intent["text"]})
            self.assertEqual(st, 200, intent["id"])
            self.assertEqual(set(d.keys()), ASK_KEYS)
            self.assertEqual(d["turn_id"], n)
            self.assertEqual(d["status"], "candidate")
            self.assertEqual(d["label_id"], intent["id"])
            self.assertEqual(d["caption"], intent["text"])
            self.assertIsNone(d["clip_url"])
            self.assertEqual(d["reason"], "clip_missing")
            self.assertIsNone(d["score"])
            self.assertEqual(d["version"], "speech-v0")
            self.assertIsInstance(d["elapsed_ms"], int)
            self.assertGreaterEqual(d["elapsed_ms"], 0)
            self.assertNotIn(b"source_gloss", raw)

    def test_ask_alias_normalization_and_unmatched(self):
        cases = [
            ("need any help", "NEED_HELP"),
            ("  Do you NEED help??? ", "NEED_HELP"),
            ("kya aapko madad chahiye", "NEED_HELP"),
            ("Please wait", "WAIT_HERE"),
            ("show the document", "SHOW_DOCUMENT"),
            ("return tomorrow", "RETURN_TOMORROW"),
        ]
        for n, (text, expected_id) in enumerate(cases, 1):
            st, _h, _r, d = self.post("/api/ask", {"turn_id": n, "text": text})
            self.assertEqual(st, 200, text)
            self.assertEqual(d["status"], "candidate", text)
            self.assertEqual(d["label_id"], expected_id, text)
            self.assertEqual(d["reason"], "clip_missing")
            self.assertIsNone(d["clip_url"])

        st, _h, raw, d = self.post("/api/ask", {"turn_id": 99, "text": "What is the weather?"})
        self.assertEqual(st, 200)
        self.assertEqual(set(d.keys()), ASK_KEYS)
        self.assertEqual(d["status"], "unsure")
        self.assertIsNone(d["label_id"])
        self.assertIsNone(d["score"])
        self.assertEqual(d["reason"], "ambiguous_intent")
        self.assertIsNone(d["caption"])
        self.assertIsNone(d["clip_url"])
        self.assertEqual(d["turn_id"], 99)
        self.assertNotIn(b"source_gloss", raw)

    def test_ask_malformed_400_seven_keys(self):
        cases = [
            (b"{bad json", 0),
            (b"", 0),
            ({"turn_id": 0, "text": "Do you need help?"}, 0),
            ({"turn_id": True, "text": "Do you need help?"}, 0),
            ({"turn_id": "3", "text": "Do you need help?"}, 0),
            ({"turn_id": 5}, 5),
            ({"turn_id": 6, "text": ""}, 6),
            ({"turn_id": 7, "text": "   "}, 7),
            ({"turn_id": 8, "text": "x" * 241}, 8),
            ({"turn_id": 9, "text": 123}, 9),
            ([1, 2, 3], 0),
        ]
        for body, expected_turn in cases:
            st, hdr, _raw, d = self.post("/api/ask", body)
            self.assertEqual(st, 400, repr(body)[:40])
            self.assertEqual(set(d.keys()), ASK_CORE, repr(body)[:40])
            self.assertEqual(d["status"], "error")
            self.assertEqual(d["reason"], "bad_request")
            self.assertIsNone(d["label_id"])
            self.assertIsNone(d["score"])
            self.assertEqual(d["version"], "speech-v0")
            self.assertEqual(d["turn_id"], expected_turn)
            self.assertEqual(hdr.get("cache-control"), "no-store")

    # ---------- /api/sign ----------

    def _assert_sign_matches_row(self, take_id, row, index):
        st, _hdr, raw, d = self.post("/api/sign", {"turn_id": index, "take_id": take_id})
        self.assertEqual(st, 200, take_id)
        self.assertEqual(set(d.keys()), SIGN_KEYS)
        self.assertEqual(d["turn_id"], index)
        self.assertEqual(d["status"], row["pred_status"], take_id)
        if row["pred_status"] == "candidate":
            self.assertEqual(d["label_id"], row["pred_label"], take_id)
            self.assertEqual(d["reason"], "ok")
            self.assertIn(d["label_id"], self.metrics["supported"])
        else:
            self.assertIsNone(d["label_id"], take_id)
            self.assertEqual(d["reason"], "low_confidence")
        # score semantics: cosine margin, compared to frozen dev_preds.csv within float32 drift
        self.assertIsNotNone(d["score"], take_id)
        self.assertTrue(math.isclose(d["score"], float(row["score"]), rel_tol=1e-4, abs_tol=1e-5), (take_id, d["score"], row["score"]))
        self.assertEqual(d["version"], "sign-v0")
        self.assertIsInstance(d["elapsed_ms"], int)
        entry = next(e for e in self.dev_entries if e["take_id"] == take_id)
        self.assertEqual(d["source_gloss"], entry["source_gloss"])
        self.assertNotIn(b"source_gloss\": null", raw) if row["pred_status"] == "candidate" else None
        return d

    def test_sign_replay_parity_10_of_10(self):
        matched = 0
        seen_candidate = False
        seen_unsure = False
        pairs = list(zip(self.dev_entries, self.dev_rows))[:10]
        for i, (entry, row) in enumerate(pairs, 1):
            d = self._assert_sign_matches_row(entry["take_id"], row, i)
            matched += 1
            seen_candidate = seen_candidate or d["status"] == "candidate"
            seen_unsure = seen_unsure or d["status"] == "unsure"
        self.assertEqual(matched, 10)
        self.assertTrue(seen_candidate, "parity sample should include an accepted known dev take")
        self.assertTrue(seen_unsure, "parity sample should include an abstention")
        self.assertEqual(self.dev_entries[6]["take_id"], "r168")
        self.assertEqual(self.dev_rows[6]["pred_status"], "candidate")

    def test_sign_full_dev_parity_including_unknown(self):
        rows_by_id = {}
        for idx, (entry, row) in enumerate(zip(self.dev_entries, self.dev_rows), 1):
            rows_by_id[entry["take_id"]] = (row, idx)
        self.assertEqual(len(rows_by_id), 64)
        unknown_seen = False
        for take_id, (row, idx) in rows_by_id.items():
            d = self._assert_sign_matches_row(take_id, row, idx)
            if row["label_id"] == "UNKNOWN":
                unknown_seen = True
                self.assertNotEqual(d["status"], "candidate")
        self.assertTrue(unknown_seen, "dev should contain UNKNOWN-labelled takes")

    def test_sign_fault_no_hands(self):
        st, _h, raw, d = self.post("/api/sign", {"turn_id": 77, "take_id": "fault-no-hands"})
        self.assertEqual(st, 200)
        self.assertEqual(set(d.keys()), SIGN_KEYS)
        self.assertEqual(d["turn_id"], 77)
        self.assertEqual(d["status"], "unsure")
        self.assertIsNone(d["label_id"])
        self.assertIsNone(d["score"])
        self.assertEqual(d["reason"], "no_hands")
        self.assertIsNone(d["source_gloss"])
        self.assertEqual(d["version"], "sign-v0")

    def test_sign_malformed_unknown_and_comparison(self):
        # malformed JSON
        for body, expected_turn in [(b"{bad", 0), (b"", 0), ({"turn_id": 0, "take_id": "r168"}, 0),
                                    ({"turn_id": 2, "take_id": ""}, 2), ({"turn_id": 3, "take_id": 5}, 3),
                                    ({"turn_id": 4}, 4)]:
            st, _h, _r, d = self.post("/api/sign", body)
            self.assertEqual(st, 400, repr(body)[:40])
            self.assertEqual(set(d.keys()), SIGN_KEYS)
            self.assertEqual(d["status"], "error")
            self.assertEqual(d["reason"], "bad_request")
            self.assertIsNone(d["label_id"])
            self.assertIsNone(d["score"])
            self.assertIsNone(d["source_gloss"])
            self.assertEqual(d["version"], "sign-v0")
            self.assertEqual(d["turn_id"], expected_turn)

        # unknown take, train take, comparison take: all rejected 400 with echoed turn_id
        for n, take_id in enumerate(["does-not-exist", "r001", "r226"], 10):
            st, _h, _r, d = self.post("/api/sign", {"turn_id": n, "take_id": take_id})
            self.assertEqual(st, 400, take_id)
            self.assertEqual(set(d.keys()), SIGN_KEYS)
            self.assertEqual(d["status"], "error")
            self.assertEqual(d["reason"], "bad_request")
            self.assertIsNone(d["label_id"])
            self.assertIsNone(d["score"])
            self.assertIsNone(d["source_gloss"])
            self.assertEqual(d["turn_id"], n)

        # body over 4 KiB
        st, _h, _r, d = self.post("/api/sign", b"{" + b" " * 5000 + b"}")
        self.assertEqual(st, 413)
        self.assertEqual(d, {"error": "too large"})

    def test_sign_503_device_error_when_track_missing(self):
        track = DEMO / "tracks" / "r169.npz"
        backup = DEMO / "tracks" / "r169.npz.bak-test"
        self.assertTrue(track.is_file())
        self.assertFalse(backup.exists())
        shutil.move(str(track), str(backup))
        try:
            st, _h, _r, d = self.post("/api/sign", {"turn_id": 41, "take_id": "r169"})
            self.assertEqual(st, 503)
            self.assertEqual(set(d.keys()), SIGN_KEYS)
            self.assertEqual(d["turn_id"], 41)
            self.assertEqual(d["status"], "error")
            self.assertEqual(d["reason"], "device_error")
            self.assertIsNone(d["label_id"])
            self.assertIsNone(d["score"])
            self.assertIsNone(d["source_gloss"])
        finally:
            if backup.is_file():
                shutil.move(str(backup), str(track))
        # recovered
        st, _h, _r, d = self.post("/api/sign", {"turn_id": 42, "take_id": "r169"})
        self.assertEqual(st, 200)
        self.assertEqual(d["status"], "unsure")

    # ---------- /api/take ----------

    def test_take_frames_contract_no_gloss(self):
        st, hdr, raw, t = self.get("/api/take/r168")
        self.assertEqual(st, 200)
        self.assertEqual(set(t.keys()), {"frames", "take_id"})
        self.assertEqual(t["take_id"], "r168")
        self.assertNotIn(b"source_gloss", raw)
        self.assertEqual(hdr.get("cache-control"), "no-store")
        frames = t["frames"]
        self.assertEqual(len(frames), 32)
        xs, ys, valid_slots = [], [], 0
        for frame in frames:
            self.assertIsInstance(frame, list)
            self.assertEqual(len(frame), 2)
            for slot in frame:
                if slot is None:
                    continue
                self.assertEqual(len(slot), 21)
                for pt in slot:
                    self.assertEqual(len(pt), 2)
                    x, y = pt
                    self.assertIsInstance(x, float)
                    self.assertIsInstance(y, float)
                    self.assertTrue(math.isfinite(x) and math.isfinite(y))
                    xs.append(x)
                    ys.append(y)
                valid_slots += 1
        self.assertGreater(valid_slots, 0)
        self.assertEqual(len(xs), valid_slots * 21)
        # shared XY bbox: coords clipped into [0,1] with one dimension spanning the full unit box
        self.assertGreaterEqual(min(xs), -1e-9)
        self.assertGreaterEqual(min(ys), -1e-9)
        self.assertLessEqual(max(xs), 1.0 + 1e-9)
        self.assertLessEqual(max(ys), 1.0 + 1e-9)
        self.assertAlmostEqual(min(xs), 0.0, places=9)
        self.assertAlmostEqual(min(ys), 0.0, places=9)
        self.assertAlmostEqual(max(max(xs) - min(xs), max(ys) - min(ys)), 1.0, places=6)

        # a dev take whose resampled frames include missing slots (nulls are allowed)
        st2, _h2, _r2, t2 = self.get("/api/take/r162")
        self.assertEqual(st2, 200)
        self.assertEqual(len(t2["frames"]), 32)
        self.assertTrue(any(slot is None for frame in t2["frames"] for slot in frame))

    def test_take_rejects_unknown_comparison_train_fault_and_traversal(self):
        for path in [
            "/api/take/r226",            # comparison split
            "/api/take/r001",            # train split
            "/api/take/fault-no-hands",  # synthetic fault has no preview
            "/api/take/does-not-exist",
            "/api/take/..%2F..%2Fconfig%2Fintents.json",
            "/api/take/r162.npz",
        ]:
            st, _h, _r, d = self.get(path)
            self.assertEqual(st, 404, path)
            self.assertEqual(d, {"error": "not found"}, path)

    # ---------- /api/results ----------

    def test_results_headline_matches_metrics_comparison_only(self):
        st, hdr, raw, d = self.get("/api/results")
        self.assertEqual(st, 200)
        self.assertEqual(set(d.keys()), RESULTS_KEYS)
        self.assertEqual(hdr.get("cache-control"), "no-store")
        c = self.metrics["comparison"]
        self.assertEqual(d["version"], "demo-v1")
        self.assertEqual(d["build_id"], self.metrics["build_id"])
        self.assertEqual(d["build_id"], self.results_file["build_id"])
        self.assertEqual(d["source"], "ISL500")
        self.assertIn("comparison", d["split"])
        self.assertEqual(d["supported"], self.metrics["supported"])
        self.assertEqual(d["train_n"], self.metrics["train_n"])
        self.assertEqual(d["dev_n"], self.metrics["dev_n"])
        self.assertEqual(d["known_n"], c["known_n"])
        self.assertEqual(d["correct"], c["correct"])
        self.assertEqual(d["unsure_n"], c["unsure_n"])
        self.assertEqual(d["macro_f1"], c["macro_f1"])
        self.assertEqual(d["unknown_n"], c["unknown_n"])
        self.assertEqual(d["unknown_accepted"], c["unknown_accepted"])
        self.assertIsNone(d["idle_n"])
        self.assertEqual(d["margin_min"], c["margin_min"])
        self.assertEqual(d["similarity_min"], c["similarity_min"])
        self.assertEqual(d["p95_ms"], self.metrics["p95_ms"])
        self.assertIsInstance(d["warnings"], list)
        self.assertTrue(d["warnings"])
        # dev thresholds are labelled used-for-thresholds, not the headline
        text = raw.decode("utf-8")
        for bad in FORBIDDEN_NUMBERS:
            self.assertNotIn(bad, text)
        self.assertNotIn("0.2107", text)
        self.assertNotIn('"dev"', text)

    def test_results_degraded_nulls_not_zero_when_unavailable(self):
        results_path = DEMO / "results.json"
        backup = DEMO / "results.json.bak-test"
        self.assertTrue(results_path.is_file())
        self.assertFalse(backup.exists())
        shutil.move(str(results_path), str(backup))
        try:
            st, _h, _r, d = self.get("/api/results")
            self.assertEqual(st, 200)
            self.assertEqual(set(d.keys()), RESULTS_KEYS)
            for key in ("build_id", "train_n", "dev_n", "known_n", "correct", "unsure_n",
                        "macro_f1", "unknown_n", "unknown_accepted", "idle_n",
                        "margin_min", "similarity_min", "p95_ms"):
                self.assertIsNone(d[key], key)
            self.assertEqual(d["supported"], [])
            self.assertEqual(d["warnings"], ["not measured"])
            # replay disabled while bundle is inconsistent; typed captions still work
            st_h, _h, _r, h = self.get("/api/health")
            self.assertEqual(st_h, 200)
            self.assertFalse(h["ready"])
            self.assertEqual(h["supported"], self.metrics["supported"])  # model still listed
            st_s, _h, _r, s = self.post("/api/sign", {"turn_id": 1, "take_id": "r168"})
            self.assertEqual(st_s, 503)
            self.assertEqual(s["status"], "error")
            self.assertEqual(s["reason"], "device_error")
            st_a, _h, _r, a = self.post("/api/ask", {"turn_id": 2, "text": "Do you need help?"})
            self.assertEqual(st_a, 200)
            self.assertEqual(a["status"], "candidate")
        finally:
            if backup.is_file():
                shutil.move(str(backup), str(results_path))
        # restored
        st, _h, _r, d = self.get("/api/results")
        self.assertEqual(st, 200)
        self.assertEqual(d["correct"], 2)
        st_h, _h, _r, h = self.get("/api/health")
        self.assertTrue(h["ready"])

    # ---------- static UI, security, reset ----------

    def test_local_conversation_runtime(self):
        for file, mime in [('vision_bundle.mjs','text/javascript'), ('vision_wasm_internal.wasm','application/wasm'),
                           ('gesture_recognizer.task','application/octet-stream'), ('motion.json','application/json'),
                           ('words.json','application/json'), ('dm.woff2','font/woff2')]:
            st,hdr,raw,_ = self.get('/talk/'+file)
            self.assertEqual(st,200,file)
            self.assertTrue(hdr['content-type'].startswith(mime))
            self.assertGreater(len(raw),1000)
        for path in ['/talk/','/talk/../app/server.py','/talk/index.html','/talk/manifest.json','/talk/words.json.gz']:
            self.assertEqual(self.get(path)[0],404,path)

    def test_conversation_is_the_front_door(self):
        st, headers, body, _ = self.get("/")
        self.assertEqual(st,200)
        self.assertIn(b'Reply with camera', body)
        self.assertIn(b'Ask a question', body)
        self.assertIn(b'<progress id="holdMeter"',body)
        self.assertIn(b'<canvas id="focusHand"',body)
        self.assertIn(b'id="zoom"',body)
        self.assertNotIn(b'id="seek"',body)
        self.assertIn(b'<canvas id="portrait"',body)
        self.assertIn(b'id="signActions"',body)
        self.assertEqual(self.get('/talk/TOMORROW.is3')[0],404)
        for name in ['stage.mjs','rig.mjs']:
            self.assertEqual(self.get('/talk/'+name)[0],200,name)
        self.assertNotIn(b'Replay A',body)
        self.assertNotIn(b'Macro-F1',body)
        policy=headers['content-security-policy']
        self.assertIn("'wasm-unsafe-eval'",policy)
        self.assertIn("connect-src 'self'",policy)
        self.assertNotIn("'unsafe-inline'",policy)
        self.assertEqual(self.get('/lab')[0],200)
        for name in ['style.css','mark.svg','phrases.mjs','avatar.mjs','talk.mjs','camera.mjs','words.mjs']:
            self.assertEqual(self.get('/talk/'+name)[0],200,name)

    def test_static_assets_csp_and_no_directory_listing(self):
        st, hdr, raw, _ = self.get("/lab")
        self.assertEqual(st, 200)
        self.assertTrue(hdr.get("content-type", "").startswith("text/html"))
        self.assertEqual(hdr.get("content-security-policy"), CSP)
        self.assertEqual(hdr.get("cache-control"), "no-store")
        self.assertIn(b"ISL Counter", raw)
        self.assertNotIn(b"http://", raw)
        self.assertNotIn(b"https://", raw)

        st, hdr, raw, _ = self.get("/demo.js")
        self.assertEqual(st, 200)
        self.assertTrue(hdr.get("content-type", "").startswith("text/javascript"))
        self.assertGreater(len(raw), 1000)

        st, hdr, raw, _ = self.get("/demo.css")
        self.assertEqual(st, 200)
        self.assertTrue(hdr.get("content-type", "").startswith("text/css"))
        self.assertGreater(len(raw), 500)

        for path in ["/app/", "/app/ui/", "/ui/", "/data/demo/", "/data/demo/manifest.json",
                     "/config/intents.json", "/ui/index.html", "/api/take/", "/api/take"]:
            st, _h, _r, d = self.get(path)
            self.assertEqual(st, 404, path)
            self.assertEqual(d, {"error": "not found"}, path)

        for path in ["/clips/foo.mp4", "/clips/foo", "/clips/..%2F..%2Fetc%2Fpasswd.mp4",
                     "/api/take/..%2F..%2Fetc%2Fpasswd"]:
            st, _h, _r, d = self.get(path)
            self.assertEqual(st, 404, path)
            self.assertEqual(d, {"error": "not found"}, path)

    def test_reset_not_server_side_and_oversized_body(self):
        for method, path in [("POST", "/api/reset"), ("GET", "/api/reset")]:
            st, _h, _r, d = self.request(method, path, body={} if method == "POST" else None)
            self.assertEqual(st, 404, path)
            self.assertEqual(d, {"error": "not found"})
        st, _h, _r, d = self.post("/api/ask", b"{" + b" " * 5000 + b"}")
        self.assertEqual(st, 413)
        self.assertEqual(d, {"error": "too large"})
        # stateless server: repeated health identical
        _s1, _h1, _r1, h1 = self.get("/api/health")
        _s2, _h2, _r2, h2 = self.get("/api/health")
        self.assertEqual(h1, h2)

    def test_ui_static_truth(self):
        _st, _h, html_b, _ = self.get("/lab")
        _st, _h, js_b, _ = self.get("/demo.js")
        _st, _h, css_b, _ = self.get("/demo.css")
        html = html_b.decode("utf-8")
        js = js_b.decode("utf-8")
        css = css_b.decode("utf-8")

        # K supported displayed
        self.assertIn("supportedMeta", html)
        self.assertIn("h.supported", js)
        self.assertIn("/12)", js)
        # DOCUMENT / HOW_LONG typed-only, visible on open
        self.assertIn("DOCUMENT (typed-only)", js)
        self.assertIn("HOW_LONG (typed-only)", js)
        # six chips from health prompts, labelled Caption only
        self.assertIn("h.prompts", js)
        self.assertIn("chips.appendChild", js)
        self.assertIn("Caption only", css)
        self.assertIn("Caption only", html)
        # evidence uses comparison values or "not measured"
        self.assertIn("not measured", js)
        self.assertIn("textOrNotMeasured", js)
        self.assertIn("/api/results", js)
        self.assertIn("evCorrect", js)
        self.assertIn("d.macro_f1", js)
        for bad in FORBIDDEN_NUMBERS:
            self.assertNotIn(bad, js)
            self.assertNotIn(bad, html)
        # no mic / camera / speech API / CDN / external traffic
        for banned in ("getUserMedia", "mediaDevices", "MediaRecorder", "SpeechRecognition",
                       "webkitSpeechRecognition", "microphone", "http://", "https://", "cdn."):
            self.assertNotIn(banned, js, banned)
            self.assertNotIn(banned, html, banned)
            self.assertNotIn(banned, css, banned)
        # reduced-motion static frame
        self.assertIn("prefers-reduced-motion", js)
        self.assertIn("prefers-reduced-motion", css)
        # reset handler is local: clears last gloss and makes no API call
        start = js.index('$("resetBtn").addEventListener')
        end = js.index("// ---------- Evidence ----------", start)
        reset_block = js[start:end]
        self.assertIn("state.lastGloss = null", reset_block)
        self.assertIn('$("glossQuestion").textContent = "Gloss: —"', reset_block)
        self.assertNotIn("/api/", reset_block)
        self.assertNotIn("/api/reset", js)


if __name__ == "__main__":
    unittest.main(verbosity=2)
