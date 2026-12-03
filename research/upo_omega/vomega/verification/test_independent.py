from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from verification.independent import verify


def action(ident, a0, a1, ethics=None):
    return {"id": ident, "ethics": ["T"]*8 if ethics is None else ethics,
            "losses": {"quiet":[*a0,"1","1","1","1"],
                       "strain":[*a1,"1","1","1","1"]}}


def problem():
    return {"schema":"upo-synthetic/1","budget":7,"scenarios":["quiet","strain"],"actions":[
        action("north", ("2","0"), ("1/3","1")),
        action("south", ("0","2"), ("1","1/2")),
        action("worse", ("2","2"), ("2","2")),
        action("tie", ("1/2","1"), ("2","0")),
        action("blocked", (None,"0"),("0","0"),["U","F"]+["T"]*6),
        action("uncertain", ("0","0"),("0","0"),["U"]+["T"]*7),
        action("missing", ("0",None),("0","0")),
    ]}


def receipt(p):
    digest = hashlib.sha256(json.dumps(p, sort_keys=True, separators=(",",":"),
                                        ensure_ascii=True).encode("ascii")).hexdigest()
    return {"schema":"upo-certificate/1","input_hash":digest,
            "examined":["north","south","worse","tie","blocked","uncertain","missing"],
            "rejected":["blocked"],"review":["uncertain","missing"],
            "ready":[{"id":"north","worst":["2","1","1","1","1","1"]},
                     {"id":"south","worst":["1","2","1","1","1","1"]},
                     {"id":"worse","worst":["2","2","1","1","1","1"]},
                     {"id":"tie","worst":["2","1","1","1","1","1"]}],
            "frontier":["north","south","tie"],"status":"REQUIRE_HUMAN_REVIEW"}


class IndependentTests(unittest.TestCase):
    def test_robust_coordinates_ties_review_and_reject_precedence(self):
        p=problem()
        self.assertTrue(verify(p,receipt(p)))
        self.assertFalse(verify(p,dict(receipt(p),rejected=[],review=["blocked","uncertain","missing"])))
        self.assertFalse(verify(p,dict(receipt(p),frontier=["north","south"])))

    def test_partial_no_frontier_even_with_ready(self):
        p=problem()
        p["budget"]=1
        r=receipt(p)
        r.update(examined=["north"],rejected=[],review=[],ready=r["ready"][:1],
                 frontier=[],status="UNRESOLVED")
        self.assertTrue(verify(p,r))
        self.assertFalse(verify(p,dict(r,frontier=["north"])))
        self.assertFalse(verify(p,dict(r,status="COMPLETE_FINITE_FRONTIER")))

    def test_complete_known_status_and_no_feasible(self):
        p=problem()
        p["actions"]=p["actions"][:5]
        r=receipt(p)
        r.update(examined=r["examined"][:5],review=[],status="COMPLETE_FINITE_FRONTIER")
        self.assertTrue(verify(p,r))
        p["actions"]=p["actions"][4:]
        r=receipt(p)
        r.update(examined=["blocked"],review=[],ready=[],frontier=[],status="NO_FEASIBLE_SOLUTION")
        self.assertTrue(verify(p,r))

    def test_empty_and_all_unknown_are_different(self):
        p=problem()
        p["actions"]=[]
        p["budget"]=0
        r=receipt(p)
        r.update(examined=[],rejected=[],review=[],ready=[],frontier=[],status="NO_FEASIBLE_SOLUTION")
        self.assertTrue(verify(p,r))
        p["actions"]=[problem()["actions"][-1]]
        p["budget"]=1
        r=receipt(p)
        r.update(examined=["missing"],rejected=[],review=["missing"],ready=[],frontier=[])
        self.assertTrue(verify(p,r))
        self.assertFalse(verify(p,dict(r,status="NO_FEASIBLE_SOLUTION")))

    def test_exact_rationals_and_selection_does_not_replace_maxima(self):
        p=problem()
        p["actions"]=[action("alpha", ("1/7","1"), ("2/9","0")),
                      action("bravo", ("1/4","1"), ("0","0"))]
        r=receipt(p)
        r.update(examined=["alpha","bravo"],rejected=[],review=[],frontier=["alpha"],
                 ready=[{"id":"alpha","worst":["2/9","1","1","1","1","1"]},
                        {"id":"bravo","worst":["1/4","1","1","1","1","1"]}],
                 status="COMPLETE_FINITE_FRONTIER")
        self.assertTrue(verify(p,r))
        wrong=deepcopy(r)
        wrong["ready"][0]["worst"][0]="1/7"
        self.assertFalse(verify(p,wrong))

    def test_tampered_digest_order_lists_status_and_schema(self):
        p=problem()
        r=receipt(p)
        for field,value in (("schema","unknown"),("input_hash","0"*64),("examined",r["examined"][::-1]),
                            ("review",r["review"][::-1]),("ready",list(reversed(r["ready"]))),
                            ("frontier",["north","south","worse","tie"]),("status","COMPLETE_FINITE_FRONTIER")):
            with self.subTest(field=field):
                self.assertFalse(verify(p,dict(r,**{field:value})))
        self.assertFalse(verify(p,dict(r,extra=True)))
        changed=deepcopy(p)
        changed["budget"]=64
        self.assertFalse(verify(changed,r))

    def test_invalid_input_is_not_certified_even_beyond_budget(self):
        def budget(p): p["budget"]=True
        def scenarios(p): p["scenarios"][1]="quiet"
        def ethics(p): p["actions"][-1]["ethics"][0]="P"
        def duplicate(p): p["actions"][-1]["id"]="north"
        def scenario_key(p): p["actions"][-1]["losses"]["fake"]=[None]*6
        def action_key(p): p["actions"][-1]["perform"]=True
        def null_array(p): p["actions"][-1]["losses"]["quiet"]=None
        def too_many(p): p["actions"]*=10
        for mutate in (budget,scenarios,ethics,duplicate,scenario_key,action_key,null_array,too_many):
            p=problem(); p["budget"]=0
            mutate(p)
            r=receipt(p)
            r.update(examined=[],rejected=[],review=[],ready=[],frontier=[],status="UNRESOLVED")
            self.assertFalse(verify(p,r))
        for bad in ("2/4","0/1","+1","0.5","-0","-1","1/0","01","１","9"*25,0,False):
            p=problem()
            p["actions"][-1]["losses"]["quiet"][0]=bad
            self.assertFalse(verify(p,receipt(p)))

    def test_cli_rejects_duplicate_keys_and_non_json_constants(self):
        p=problem()
        root=Path(__file__).resolve().parents[1]
        cmd=[sys.executable,"-B","-m","verification.independent"]
        with TemporaryDirectory() as tmp:
            prob,report=(Path(tmp,n) for n in ("p.json","r.json"))
            prob.write_text(json.dumps(p))
            report.write_text(json.dumps(receipt(p)))
            args=cmd+[str(prob),str(report)]
            self.assertEqual(subprocess.check_output(args,cwd=root).strip(),b"verified")
            for suffix in (',"schema":"upo-certificate/1"}',',"extra":NaN}'):
                report.write_text(json.dumps(receipt(p))[:-1]+suffix)
                proc=subprocess.run(args,cwd=root,capture_output=True)
                self.assertEqual(proc.returncode,1)
                self.assertEqual(proc.stdout.strip(),b"invalid")


if __name__=="__main__":
    unittest.main()
