import json
from pathlib import Path
import random
import subprocess
import tempfile
import unittest

from build_core import core
from canonical_spec import canonical

HERE = Path(__file__).resolve().parent
Q = HERE / "ARA-MUSIC-Omega.sh"


def sh(path, *args, data=b"", check=True):
    return subprocess.run(["sh", str(path), *args], input=data, capture_output=True,
                          check=check, timeout=5)


def recursive_reference(data):
    n = 1
    for b in reversed(data):
        n = 256 * (n - 1) + b + 2
    return n


class CoreTests(unittest.TestCase):
    def test_capacity_and_builder(self):
        actual = Q.read_bytes()
        self.assertEqual(actual, core)
        self.assertLess(len(actual), 2048)
        self.assertEqual(actual.count(b"\n"), 1)

    def test_meta_quine_twice(self):
        with tempfile.TemporaryDirectory() as tmp:
            after = Path(tmp, "copy.sh")
            after.write_bytes(sh(Q).stdout)
            self.assertEqual(after.read_bytes(), Q.read_bytes())
            self.assertEqual(sh(after, "quine").stdout, Q.read_bytes())

    def test_small_number_boundary_via_command(self):
        for n, expected in [(1,b""),(2,b"\0"),(3,b"\1"),(4,b"\2"),
                            (257,b"\xff"),(258,b"\0\0"),(259,b"\1\0"),
                            (65793,b"\xff\xff"),(65794,b"\0\0\0")]:
            with self.subTest(n=n):
                self.assertEqual(sh(Q,"decode",str(n)).stdout, expected)
                self.assertEqual(int(sh(Q,"encode",data=expected).stdout,16),n)

    def test_all_two_byte_codes_form_contiguous_interval(self):
        # Exhaustive theorem cross-check; actual CLI verified on interval endpoints above.
        seen={recursive_reference(bytes((a,b))) for a in range(256) for b in range(256)}
        self.assertEqual(seen,set(range(258,65794)))

    def test_binary_round_trip_against_definition(self):
        rng=random.Random(444)
        for data in [b"", b"\xff"*800, bytes(range(256)), b"\0"*800,
                     b"$(not-a-command)\x00\xff", *[rng.randbytes(k) for k in (1,7,99,500)]]:
            token=sh(Q,"encode",data=data).stdout
            self.assertEqual(int(token,16),recursive_reference(data))
            self.assertEqual(sh(Q,"decode",data=token).stdout,data)

    def test_specializer_pack_and_quine_agree(self):
        data="雨落下，河流仍記得歌聲。".encode()
        s=sh(Q,"encode",data=data).stdout
        specialized=sh(Q,"specialize",data=s).stdout
        self.assertEqual(specialized,sh(Q,"pack",data=data).stdout)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp,"p.sh")
            p.write_bytes(specialized)
            self.assertEqual(sh(p,"run").stdout,data)
            self.assertEqual(sh(p,"quine").stdout,specialized)

    def test_large_payload_not_one_command_argument(self):
        data=bytes(range(256))*768
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp,"p.sh")
            p.write_bytes(sh(Q,"pack",data=data).stdout)
            self.assertGreater(p.stat().st_size,131072)
            self.assertEqual(sh(p).stdout,data)
            self.assertEqual(sh(p,"quine").stdout,p.read_bytes())

    def test_errors_are_not_success_or_output(self):
        for args in [("bogus",),("decode","0"),("specialize","-4"),("decode","word")]:
            proc=sh(Q,*args,check=False)
            self.assertNotEqual(proc.returncode,0)
            self.assertEqual(proc.stdout,b"")

    def test_schema_rejects_ambiguous_json(self):
        specimen={key:None for key in "AXVIRHML"}
        specimen["L"]="星"
        encoded=json.dumps(specimen).encode()
        self.assertEqual(json.loads(canonical(encoded)),specimen)
        self.assertEqual(canonical(canonical(encoded)),canonical(encoded))
        for raw in [b"{}",b"\xff",encoded[:-1]+b',"L":null}',encoded.replace(b"null",b"NaN",1),
                    encoded.replace(b"null",b"1e999",1)]:
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                canonical(raw)
