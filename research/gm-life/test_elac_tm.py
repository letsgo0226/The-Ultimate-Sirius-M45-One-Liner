import unittest
from elac_tm import verify
class TestTM(unittest.TestCase):
    def model(self):
        return {"V":{"h":0,"d":1},"T":{"h":"h","d":"h"},"H":["h"],"c":"1/2"}
    def test_pass(self):
        self.assertTrue(verify(self.model())["model_verified"])
    def test_cycle(self):
        m=self.model();m["T"]["d"]="d"
        self.assertFalse(verify(m)["model_verified"])
    def test_escape(self):
        m=self.model();m["T"]["h"]="outside"
        self.assertFalse(verify(m)["model_verified"])
    def test_invalid(self):
        m=self.model();m["c"]="1"
        with self.assertRaises(ValueError): verify(m)
