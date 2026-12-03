import unittest
from search import parse, QUERIES
class Test(unittest.TestCase):
    def test_parse(self):
        raw=b'<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article><ArticleTitle>Test <i>title</i></ArticleTitle><PublicationTypeList><PublicationType>Randomized Controlled Trial</PublicationType></PublicationTypeList></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>'
        self.assertEqual(parse(raw)["123"]["title"],"Test title")
        self.assertTrue(parse(raw)["123"]["review_required"])
    def test_invalid(self):
        with self.assertRaises(ValueError): parse(b"<error/>")
    def test_query(self):
        self.assertIn("ergothioneine",QUERIES["combined"])
        self.assertIn("GlyNAC",QUERIES["combined"])
if __name__=="__main__": unittest.main()
