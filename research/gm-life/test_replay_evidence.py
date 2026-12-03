import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import search
from replay_evidence import replay


XML = b"""<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID>
<Article><ArticleTitle>A title</ArticleTitle><Abstract><AbstractText>Trial nct00000001 and
 NCT000000012</AbstractText></Abstract><ELocationID EIdType="doi" ValidYN="N">bad</ELocationID>
 <DataBankList><DataBank><DataBankName>ISRCTN</DataBankName><AccessionNumberList>
 <AccessionNumber>ISRCTN00000002</AccessionNumber></AccessionNumberList></DataBank>
 <DataBank><DataBankName>GENBANK</DataBankName><AccessionNumberList><AccessionNumber>AB123
 </AccessionNumber></AccessionNumberList></DataBank></DataBankList></Article></MedlineCitation>
<PubmedData><ArticleIdList><ArticleId IdType="doi">10.0000/test</ArticleId></ArticleIdList>
<ReferenceList><Reference><ArticleIdList><ArticleId IdType="doi">10.0000/reference</ArticleId></ArticleIdList></Reference></ReferenceList>
</PubmedData></PubmedArticle></PubmedArticleSet>"""


class EvidenceReplay(unittest.TestCase):
    def test_identifiers_and_book_fail_closed(self):
        r = search.parse(XML)["123"]
        self.assertEqual(r["doi"], ["10.0000/test"])
        self.assertEqual(r["registry_ids"], [
            {"registry": "ClinicalTrials.gov", "id": "NCT00000001"},
            {"registry": "ISRCTN", "id": "ISRCTN00000002"},
        ])
        with self.assertRaisesRegex(ValueError, "PubmedBookArticle"):
            search.parse(b"<PubmedArticleSet><PubmedBookArticle/></PubmedArticleSet>")

    def test_mocked_discovery_replays_real_cli_and_rejects_tampering(self):
        def request(endpoint, **params):
            if endpoint == "esearch.fcgi":
                hit = params["term"] in (search.QUERIES["combined"], search.QUERIES["et"])
                return json.dumps({"esearchresult": {
                    "idlist": ["123"] if hit else [], "count": "1" if hit else "0"
                }}).encode()
            self.assertEqual(params["id"], "123")
            return XML
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as d:
            try:
                os.chdir(d)
                with patch.object(search, "request", request):
                    search.run()
                output = subprocess.check_output([
                    sys.executable, str(Path(__file__).with_name("replay_evidence.py"))
                ])
                self.assertEqual(json.loads(output)["records"], 1)
                report = Path("gm-life-results/report.json")
                saved = report.read_bytes()
                changed = json.loads(saved)
                changed["records"]["123"]["doi"] = ["10.0/tampered"]
                report.write_text(json.dumps(changed))
                with self.assertRaisesRegex(ValueError, "mandatory claim limits"):
                    replay(report.parent)
                report.write_bytes(saved)
                changed = report.parent / "combined.xml"
                changed.write_bytes(XML.replace(b"<PMID>123", b"<PMID>124"))
                with self.assertRaisesRegex(ValueError, "PMID mismatch"):
                    replay(report.parent)
            finally:
                os.chdir(previous)
