"""Research discovery only; no clinical recommendations."""
import hashlib, json, re, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone

G='(GlyNAC OR (glycine AND (acetylcysteine OR NAC)))'
E='(ergothioneine OR L-ergothioneine)'
QUERIES={"combined":G+" AND "+E,"glynac":G,"et":E,
         "safety": "("+G+" OR "+E+") AND (safety OR adverse effects)"}
QUERIES.update({
    "lifestyle": "(healthy aging OR healthspan) AND (exercise OR sleep OR diet) AND (randomized controlled trial OR systematic review)",
    "combination": "(aging OR healthspan) AND (multicomponent OR factorial OR combined intervention) AND (nutrition OR lifestyle)",
    "clinical": "(aging OR healthspan) AND (mortality OR frailty OR physical function) AND (randomized controlled trial OR systematic review)"
})
QUERIES.update({
    "formula": "(nutrition OR dietary supplement OR food) AND (healthy aging OR frailty OR physical function) AND (combination OR factorial)",
    "recovery": "(nutrition OR dietary supplement) AND (resilience OR recovery OR homeostasis) AND (aging OR older adults)",
    "negative": "(GlyNAC OR ergothioneine OR dietary supplement) AND (aging OR older adults) AND (adverse events OR no effect OR safety)"
})
BASE="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
RETMAX=50
SORT="pub date"
PROVENANCE={
    "source":"PubMed E-utilities",
    "retmax_per_query":RETMAX,
    "sort":SORT,
    "limitations":[
        "Publication-date ordering favors recent records when results are truncated.",
        "Indexing and search coverage are incomplete; zero hits do not establish absence.",
        "Registry identifiers are mentions or database links, not verified trial matches.",
        "Retrieval does not constitute a systematic review or clinical assessment.",
    ],
}
def request(endpoint, **params):
    time.sleep(.4)
    url=BASE+endpoint+"?"+urllib.parse.urlencode(dict(db="pubmed",tool="gm_life_omega",**params))
    with urllib.request.urlopen(url,timeout=25) as f:
        data=f.read(8_000_001)
    if len(data)>8_000_000: raise ValueError("response too large")
    return data

def parse(raw):
    root=ET.fromstring(raw)
    if root.tag!="PubmedArticleSet" or root.find(".//ERROR") is not None:
        raise ValueError("invalid PubMed response")
    if any(a.tag not in ("PubmedArticle", "DeleteCitation") for a in root):
        raise ValueError("unsupported PubMed record type (including PubmedBookArticle)")
    rows={}
    for a in root.findall("PubmedArticle"):
        pmid=a.findtext("MedlineCitation/PMID")
        if not pmid or not pmid.isdigit(): raise ValueError("missing PMID")
        types=[x.text for x in a.findall("MedlineCitation/Article/PublicationTypeList/PublicationType")]
        if pmid in rows: raise ValueError("duplicate PMID")
        doi={x.text.strip() for x in a.findall("PubmedData/ArticleIdList/ArticleId[@IdType='doi']") if x.text and x.text.strip()}
        doi.update(x.text.strip() for x in a.findall("MedlineCitation/Article/ELocationID[@EIdType='doi']")
                   if x.get("ValidYN") != "N" and x.text and x.text.strip())
        registry=set()
        for node in a.findall("MedlineCitation/Article/DataBankList/DataBank"):
            name=(node.findtext("DataBankName") or "").strip()
            for x in node.findall(".//AccessionNumber"):
                if re.search(r"trial|isrctn|eudract|umin|anzctr|chictr|ctri", name, re.I) and x.text and x.text.strip():
                    registry.add((name, x.text.strip()))
        snippets=["".join(element.itertext()) for element in a.findall("MedlineCitation/Article/Abstract/AbstractText")]
        for identifier in re.findall(r"(?<![A-Za-z0-9])NCT[0-9]{8}(?![A-Za-z0-9])", " ".join(snippets), re.I):
            if not any(value.upper() == identifier.upper() for _, value in registry):
                registry.add(("ClinicalTrials.gov", identifier.upper()))
        rows[pmid]={"title":"".join(a.find("MedlineCitation/Article/ArticleTitle").itertext()),
                    "types":types,"mesh":[x.text for x in a.findall("MedlineCitation/MeshHeadingList/MeshHeading/DescriptorName")],
                    "url":"https://pubmed.ncbi.nlm.nih.gov/"+pmid+"/",
                    "review_required":True,"doi":sorted(doi),
                    "registry_ids":[{"registry":n,"id":i} for n,i in sorted(registry)]}
    return rows

def run():
    out=Path("gm-life-results");out.mkdir(exist_ok=False)
    report={"time":datetime.now(timezone.utc).isoformat(),"queries":{},"records":{},
            "superiority":"unknown","synergy":"unknown","long_term_safety":"unknown",
            "immortality":"not established","scope":"bounded discovery, not systematic review",
            "provenance":PROVENANCE,"snapshot_sha256":{}}
    for name,q in QUERIES.items():
        raw=request("esearch.fcgi",term=q,retmode="json",retmax=RETMAX,sort=SORT)
        (out/(name+".json")).write_bytes(raw)
        report["snapshot_sha256"][name+".json"]=hashlib.sha256(raw).hexdigest()
        s=json.loads(raw)["esearchresult"]
        if s.get("errorlist"): raise ValueError(s["errorlist"])
        ids=s["idlist"]
        report["queries"][name]={"query":q,"translation":s.get("querytranslation"),"count":int(s["count"]),"ids":ids,"truncated":int(s["count"])>len(ids)}
        if ids:
            xml=request("efetch.fcgi",id=",".join(ids),retmode="xml")
            (out/(name+".xml")).write_bytes(xml)
            report["snapshot_sha256"][name+".xml"]=hashlib.sha256(xml).hexdigest()
            rows=parse(xml)
            if set(rows)!=set(ids): raise ValueError("incomplete fetch")
            report["records"].update(rows)
    report["elmsc"]=json.loads(Path(__file__).with_name("elmsc.json").read_text())
    report["elmsc"]["status"]="?"
    report["elmsc"]["gaps"]=["infinite horizon unverified","safe feasible set not established","no validated whole-body model","candidate sufficiency not established"]
    report["elac"]=json.loads(Path(__file__).with_name("elac.json").read_text())
    report["elac"]["status"]="?"
    report["elac"]["candidate_pmids"]=sorted(set(sum([report["queries"][k]["ids"] for k in ("formula","recovery","negative","combined")],[])))
    report["direct_comparison_candidates"]=report["queries"]["combined"]["ids"]
    report["status"]="manual_review_required"
    (out/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
if __name__=="__main__":
    run()
