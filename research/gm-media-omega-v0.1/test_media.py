import tempfile, unittest, wave, json
from pathlib import Path
from media import generate
class MediaTest(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a',Path(d)/'b'
            m=generate(a,42,2)
            self.assertEqual(m,generate(b,42,2))
            self.assertEqual(m['frames'],24)
            with wave.open(str(a/'music.wav')) as w:
                self.assertEqual(w.getnframes(),24000)
                self.assertEqual(w.getframerate(),24000)
            self.assertEqual(m['frames']*m['rate'],m['samples']*m['fps'])
            for p in a.iterdir(): self.assertEqual(p.read_bytes(),(b/p.name).read_bytes())
            self.assertNotEqual((a/'frame0000.ppm').read_bytes(),(a/'frame0001.ppm').read_bytes())
    def test_bounds(self):
        with self.assertRaises(ValueError): generate('unused',42,33)
if __name__=='__main__': unittest.main()
