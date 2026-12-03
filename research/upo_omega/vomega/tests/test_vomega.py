import copy,json,random,subprocess,tempfile,unittest
from pathlib import Path
from itertools import product
from optimizer import solve,TM,TABLE,load_json
from peace_simulator import problem
from mirror_operator import save,restore
from tm import godel
from tm.transition_compiler import SEP,compile_machine,SPEC
from tm.turing_machine import run,rollback
from verification.independent import verify
from evidence_graph import make
ROOT=Path(__file__).resolve().parents[1]
CORE=ROOT/"UPO-Omega.sh"
def cmd(*args, data=b"", check=True):
    return subprocess.run(["sh",str(CORE),*args],input=data,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,check=check,timeout=8)

class Tests(unittest.TestCase):
    def test_core_quine_and_roundtrip(self):
        self.assertLess(CORE.stat().st_size,2048)
        self.assertEqual(CORE.read_bytes().count(b"\n"),1)
        self.assertEqual(cmd("quine").stdout,CORE.read_bytes())
        b=bytes(range(256))+b"\0"*17
        self.assertEqual(int(cmd("encode",data=b).stdout,16),godel.encode(b))
        self.assertEqual(cmd("decode",data=cmd("encode",data=b).stdout).stdout,b)
        self.assertNotEqual(cmd("decode",data=b"0",check=False).returncode,0)
    def test_godel_prefix_reference(self):
        for b in [b"", b"\0", b"\xff", b"\0\0", bytes(range(256))]:
            n=1
            for x in reversed(b):n=256*(n-1)+x+2
            self.assertEqual(godel.encode(b),n)
            self.assertEqual(godel.decode(n),b)
        for n in range(1,400):
            self.assertEqual(godel.encode(godel.decode(n)),n)
    def test_compile_and_three_valued_truth_table(self):
        self.assertEqual(compile_machine(SPEC),TM)
        for fs in product("TFU",repeat=8):
            r=run(TM,[*map(ord,fs),SEP],9,validated=TABLE)
            self.assertEqual((r["status"],r["steps"],r["head"]),("HALT",9,8))
            self.assertEqual(chr(dict(r["tape"])[8]),"F" if "F" in fs else "U" if "U" in fs else "T")
    def test_shell_tm_and_reversible_trace(self):
        initial=[*map(ord,"TUTTTTFT"),SEP]
        r=run(TM,initial,9)
        tape_arg=json.dumps({"machine":TM,"tape":initial,"limit":9}).encode()
        q,h,k,w=json.loads(cmd("run",data=tape_arg).stdout)
        self.assertEqual((q,h,k,w),("HALT",r["head"],r["steps"],r["tape"]))
        self.assertEqual(rollback(TM,r),list(enumerate(initial)))
        bad=copy.deepcopy(r)
        bad["trace"][-1][1]=900
        with self.assertRaises(ValueError):rollback(TM,bad)
    def test_wrong_tape_and_timeout(self):
        self.assertEqual(run(TM,[ord("T"),SEP],9)["status"],"REJECT")
        self.assertEqual(run(TM,[ord("@")]*8+[SEP],9)["status"],"NO_TRANSITION")
        self.assertEqual(run(TM,[84]*8+[SEP],8)["status"],"STEP_LIMIT")
        self.assertEqual(run(TM,[84]*8+[SEP],9)["status"],"HALT")
    def test_reports_all_terminal_cases(self):
        p=problem(); cert=solve(p)
        self.assertEqual(cert["status"],"REQUIRE_HUMAN_REVIEW")
        self.assertTrue(verify(p,cert))
        self.assertEqual(cert["rejected"],["coercive_fixture"])
        self.assertEqual(cert["review"],["missing_review"])
        p=problem(1);r=solve(p)
        self.assertEqual((r["status"],r["frontier"]),("UNRESOLVED",[]))
        self.assertTrue(verify(p,r))
        p=problem(review=False);r=solve(p)
        self.assertEqual(r["status"],"COMPLETE_FINITE_FRONTIER")
        self.assertTrue(verify(p,r))
        p["actions"]=[x for x in p["actions"] if x["id"]=="coercive_fixture"]
        r=solve(p);self.assertEqual(r["status"],"NO_FEASIBLE_SOLUTION")
        self.assertTrue(verify(p,r))
    def test_unknown_not_zero_and_pareto_ties(self):
        p=problem(review=False); a=p["actions"][0]; p["actions"]=[a,{**copy.deepcopy(a),"id":"tied"}]
        self.assertEqual(solve(p)["frontier"],[a["id"],"tied"])
        p["actions"][0]["losses"]["dry"][0]=None
        r=solve(p);self.assertEqual(r["review"],[a["id"]]);self.assertTrue(verify(p,r))
    def test_every_candidate_validated_even_over_budget(self):
        p=problem(0);p["actions"][-1]["losses"]["dry"][0]="01"
        with self.assertRaises(ValueError):solve(p)
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"bad.json";f.write_text('{"budget":0,"budget":1}')
            with self.assertRaises(ValueError):load_json(f)
    def test_tamper_infeasible_and_checkpoint_integrity(self):
        p=problem(); cert=solve(p); t=copy.deepcopy(cert)
        t["frontier"].append("coercive_fixture")
        self.assertFalse(verify(p,t))
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):save(d,p,t)
            first=save(d,p,cert);second=save(d,p,cert,first)
            self.assertNotEqual(first,second)
            self.assertEqual(restore(d,second)["parent"],first)
            target=Path(d)/(first+".json")
            data=restore(d,first);data["real_world_actions_allowed"]=True
            target.write_text(json.dumps(data))
            with self.assertRaises(ValueError):restore(d,first)
    def test_evidence_manifest_fails_closed(self):
        r=make(ROOT)
        self.assertEqual(len(r["manifest"]),27)
        self.assertTrue(all("NO_FULL_AV" in x["UNCERTAINTY"] for x in r["manifest"]))
