import unittest
from pathlib import Path
from unittest.mock import patch
import motif

class TestMotif(unittest.TestCase):
    def test_times(self):
        self.assertEqual([r['seconds'] for r in motif.check()],[2280,4020,4500])

    def test_dialogue_layout(self):
        for _,_,_,_,subs in motif.shots:
            self.assertEqual(len(subs),3)
            for en,zh in subs:
                self.assertLess(motif.font(51).getlength(en),1740)
                self.assertLess(motif.font(39,'tc').getlength(zh),1740)

    def test_drift(self):
        read=Path.read_text
        for name,token in [('story.txt','一定'),('en.txt','print'),('pairs.txt','39 68')]:
            def altered(path):
                s=read(path)
                return s.replace(token,'') if path.name==name else s
            with self.subTest(name=name),patch.object(Path,'read_text',altered):
                with self.assertRaises(ValueError):motif.check()

    def test_turn(self):
        self.assertNotEqual(motif.ribbon(False).tobytes(),motif.ribbon(True).tobytes())
        self.assertEqual(motif.frame(1,4.9).size,(1920,1080))

    def test_runtime(self):
        self.assertEqual(len(motif.shots)*12*24,864)
        self.assertEqual(sum(len(s[4]) for s in motif.shots),9)
