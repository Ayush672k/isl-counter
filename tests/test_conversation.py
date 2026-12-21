"""Closed demo: presentation assets, not the frozen research evaluation."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/demo'

class WordTests(unittest.TestCase):
    def test_live_model_rejects_empty_and_short_sequences(self):
        import subprocess
        script = """
          import assert from 'node:assert/strict';
          import {guess,fit} from './app/conversation/words.mjs';
          const model = fit([]);
          assert.equal(guess([],model),null);
          assert.equal(guess(Array(20).fill([]),model),null);
          assert.equal(guess([[[[0,0,0]]]],model),null);
        """
        subprocess.run(['node','--input-type=module','-e',script],cwd=ROOT,check=True)

    def test_still_and_mirrored_input(self):
        # Only dev trajectories; mirrors are a software check, not signer validation.
        import subprocess
        from scripts import build_conversation as builder
        entries = json.loads((DATA / 'manifest.json').read_text())['entries']
        rows = []
        for e in entries:
            if e['split'] != 'dev':
                continue
            start, end = e['crop_span']
            track = builder.track(e)[start:end+1]
            rows.append([[h.round(5).tolist() for h in frame if h.any()] for frame in track])
        script = """
          import fs from 'node:fs';
          import assert from 'node:assert/strict';
          import {guess} from './app/conversation/words.mjs';
          const model = JSON.parse(fs.readFileSync('build/conversation/words.json'));
          let matched = 0;
          for(const frames of JSON.parse(fs.readFileSync(0))) {
            const still = Array(25).fill(frames[Math.floor(frames.length/2)]);
            assert.equal(guess(still,model),null,'motionless input');
            const left = frames.map(f=>f.map(h=>h.map(([x,y,z])=>[1-x,y,z])));
            const word=guess(frames,model);
            assert.equal(guess(left,model,true),word,'left-hand setting');
            if(word)matched++;
          }
          assert.ok(matched>0);
        """
        subprocess.run(['node','--input-type=module','-e',script],cwd=ROOT,
                       input=json.dumps(rows),text=True,check=True)

class AnimationTests(unittest.TestCase):
    def test_hand_tracks_are_continuous_and_layered(self):
        from scripts import build_conversation as builder
        entries=json.loads((DATA/'manifest.json').read_text())['entries']
        for word, frames in builder.motion(entries).items():
            visible = [i for i in range(2) if any(row[i] for row in frames)]
            for row in frames:
                for i in visible:
                    self.assertIsNotNone(row[i],word+' arm popped in or out')
                    self.assertTrue(all(65 <= x <= 355 for x in row[i][0::2]),word)
                    self.assertTrue(all(154 <= y <= 347 for y in row[i][1::2]),word)
            for row in frames:
                for i in visible:
                    self.assertEqual(sorted(row[2][i]),[1,5,9,13,17])

    def test_supporting_palm_does_not_collapse_under_thumb(self):
        import numpy as np
        from scripts import build_conversation as builder
        entries = json.loads((DATA/'manifest.json').read_text())['entries']
        frames = builder.motion(entries)['HELP']
        palm = np.array([row[0] for row in frames]).reshape(-1,21,2)
        lengths = np.linalg.norm(palm[:,[5,9,13,17]]-palm[:,:1],axis=2).mean(axis=1)
        self.assertGreater(lengths.min(),.6*np.median(lengths))
        # At the lift, the supporting hand should stay under the folded fingers.
        fist = np.array([row[1] for row in frames]).reshape(-1,21,2)
        self.assertTrue((palm[8:36,9,1] >= fist[8:36,17,1]+8).all())

    def test_playback_words_are_animated_and_excluded_from_recognizer(self):
        from scripts import build_conversation as builder
        import json
        entries = json.loads((DATA / 'manifest.json').read_text())['entries']
        bundle = builder.motion(entries)
        self.assertIn('PLEASE', bundle)
        self.assertIn('TEACHER', bundle)
        # recognizer vocabulary is words.json / fit() labels; playback words have no label_id
        import json as _json
        words = _json.loads((ROOT / 'build' / 'conversation' / 'words.json').read_text())
        self.assertNotIn('PLEASE', words)
        self.assertNotIn('TEACHER', words)
    def test_only_complete_dev_words_are_animated(self):
        from scripts import build_conversation as builder
        import json
        entries = json.loads((DATA / 'manifest.json').read_text())['entries']
        bundle = builder.motion(entries)
        self.assertTrue({'HELP','WAIT','TOMORROW','YES','NO','WHERE','TODAY','THANK_YOU'} <= set(bundle))
        self.assertNotIn('DOCUMENT', bundle)
        self.assertEqual(builder.motion([e for e in entries if e['split'] != 'dev']), {})
        for word, frames in bundle.items():
            self.assertGreaterEqual(len(frames), 16, word)
            self.assertTrue(all(any(row[:2]) for row in frames))
            self.assertTrue(all(len(hand)==42 for row in frames for hand in row[:2] if hand))
            self.assertNotEqual(frames[2],frames[-3])
        self.assertTrue(all(all(row[:2]) for row in bundle['HELP']))
