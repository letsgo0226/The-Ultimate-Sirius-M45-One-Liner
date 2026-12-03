"""Offline binding of the discovery report to retained PubMed snapshots.

This checks internal consistency, not source authenticity or evidence quality.
"""
import argparse
import hashlib
import json
from pathlib import Path

from search import PROVENANCE, QUERIES, RETMAX, parse
from verify_elac import verify


def decode_json(raw):
    def strict_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=strict_pairs)


def replay(directory):
    directory = Path(directory)
    report = decode_json((directory / "report.json").read_bytes())
    expected_queries = {}
    expected_records = {}
    snapshot_sha256 = {}

    def snapshot(filename):
        raw = (directory / filename).read_bytes()
        snapshot_sha256[filename] = hashlib.sha256(raw).hexdigest()
        return raw

    for name, query in QUERIES.items():
        result = decode_json(snapshot(name + ".json"))["esearchresult"]
        ids, count = result["idlist"], int(result["count"])
        if (result.get("errorlist") or not isinstance(ids, list) or len(ids) > RETMAX
                or any(not isinstance(i, str) or not i.isdigit() for i in ids)
                or len(set(ids)) != len(ids) or count < len(ids)):
            raise ValueError(f"invalid ESearch snapshot: {name}")
        expected_queries[name] = {
            "query": query, "translation": result.get("querytranslation"),
            "count": count, "ids": ids, "truncated": count > len(ids),
        }
        xml_path = directory / (name + ".xml")
        if not ids:
            if xml_path.exists():
                raise ValueError(f"unexpected EFetch snapshot: {name}")
            continue
        rows = parse(snapshot(name + ".xml"))
        if set(rows) != set(ids):
            raise ValueError(f"ESearch and EFetch PMID mismatch: {name}")
        for pmid, record in rows.items():
            if pmid in expected_records and expected_records[pmid] != record:
                raise ValueError(f"inconsistent duplicate record: PMID {pmid}")
            expected_records[pmid] = record
    expected_candidates = sorted({pmid for name in ("formula", "recovery", "negative", "combined")
                                  for pmid in expected_queries[name]["ids"]})
    if (report["queries"] != expected_queries or report["records"] != expected_records
            or report["elac"]["candidate_pmids"] != expected_candidates
            or report["direct_comparison_candidates"] != expected_queries["combined"]["ids"]
            or report["status"] != "manual_review_required"
            or report["immortality"] != "not established"
            or report["provenance"] != PROVENANCE
            or report["snapshot_sha256"] != snapshot_sha256):
        raise ValueError("report does not match raw snapshots or mandatory claim limits")
    verify(report)
    return {"queries": len(expected_queries), "records": len(expected_records),
            "scope": "offline consistency only; authentication and clinical review not performed"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", default="gm-life-results")
    args = parser.parse_args()
    print(json.dumps(replay(args.directory), sort_keys=True))
