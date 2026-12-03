import copy, json, random, unittest
from pathlib import Path
from independent import verify
from mdl import certificate, dataset
class MdlTests(unittest.TestCase):
    def sample(self,rows,split=21):
        rows=[list(r) for r in rows]
        return {"rows":rows,"certificate":certificate(rows,split)}
    def test_real_metadata_certifies_only_rows(self):
        x=json.loads(Path("ALAJE-episodes-01-27.json").read_text())
        a=self.sample(dataset(x))
        self.assertEqual(a["certificate"]["tested"],589)
        self.assertTrue(verify(a))
        self.assertEqual(len(a["rows"]),27)
    def test_long_constant_beats_literal(self):
        p=self.sample([(0,0,0)]*27)
        self.assertTrue(verify(p))
        self.assertLess(p["certificate"]["minimum_bits"],p["certificate"]["literal"]["training_total_bits"])
    def test_holdout_does_not_choose_winner(self):
        r=random.Random(2);base=[[r.randrange(2) for j in range(3)] for i in range(21)]
        a=self.sample(base+[[0,0,0]]*6)["certificate"]
        b=self.sample(base+[[1,0,0],[0,1,0]]*3)["certificate"]
        self.assertEqual([(x["model"],x["theta"]) for x in a["winners"]],
                         [(x["model"],x["theta"]) for x in b["winners"]])
    def test_forged_cost_and_missing_tie_rejected(self):
        p=self.sample([(0,0,0)]*27)
        self.assertGreater(len(p["certificate"]["winners"]),1)
        for op in ["cost","winner","data"]:
            q=copy.deepcopy(p)
            if op=="cost":q["certificate"]["minimum_bits"]-=1
            if op=="winner":q["certificate"]["winners"].pop()
            if op=="data":q["rows"][-1][0]=1
            self.assertFalse(verify(q))
    def test_malformed_bounds(self):
        with self.assertRaises(ValueError):certificate([[1,0,0]]*34,21)
        with self.assertRaises(ValueError):certificate([[0,0,0]]*27,26)
