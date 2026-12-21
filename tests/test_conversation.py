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

class AnimationTests(unittest.TestCase):
    def test_only_complete_dev_words_are_animated(self):
        from scripts import build_conversation as builder
        entries = json.loads((DATA / 'manifest.json').read_text())['entries']
        bundle = builder.motion(entries)
        self.assertTrue({'HELP','WAIT','TOMORROW','YES','NO','WHERE','TODAY','THANK_YOU'} <= set(bundle))
        self.assertNotIn('DOCUMENT', bundle)
        self.assertEqual(builder.motion([e for e in entries if e['split'] != 'dev']), {})
        for word, frames in bundle.items():
            self.assertGreaterEqual(len(frames), 16, word)
            self.assertTrue(all(any(row) for row in frames))
            self.assertTrue(all(len(hand)==42 for row in frames for hand in row if hand))
            self.assertNotEqual(frames[2],frames[-3])
        self.assertTrue(any(all(row) for row in bundle['HELP']))
