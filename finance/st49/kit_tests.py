from pathlib import Path
import tempfile,runpy,os,subprocess,sys
if not __debug__:raise SystemExit(1)
def test():
    root=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix='訂單 review ') as d:
        folder=Path(d)
        a,b,z,k=[folder/x for x in ['明細.csv','總額.csv','結果.zip','secret']]
        def cli(mode,want,key=None,path=z):
            cmd=[sys.executable,'-I',str(root/'delivery.py'),mode,str(a),str(b),str(path)]
            if key:cmd.append(str(key))
            p=subprocess.run(cmd,capture_output=True,timeout=10)
            assert p.returncode==want,(p.returncode,want,p.stderr)
        raw=(root/'rows.csv').read_bytes()
        a.write_bytes(raw)
        b.write_bytes((root/'claims.csv').read_bytes())
        cli('issue',2)
        cli('verify',2)
        assert z.read_bytes()==(root/'sample.zip').read_bytes()
        cli('issue',1)
        orig=z.read_bytes()
        for bad in (orig[:-1],orig+b'X',b'',b'PK\x03\x04',orig.replace(b'ALPHA',b'ALPHB'),orig[:100]+b'0'*50+orig[150:]):
            z.write_bytes(bad)
            cli('verify',1)
        z.unlink()
        k.write_bytes(os.urandom(32))
        a.write_bytes(b'\xef\xbb\xbf'+raw.replace(b'\n',b'\r\n'))
        b.write_bytes((root/'corrected.csv').read_bytes())
        cli('issue',0,k)
        cli('verify',0,k)
        cli('verify',1)
        a.write_bytes(raw)
        cli('verify',1,k)
        a.write_bytes(b'\xef\xbb\xbf'+raw.replace(b'\n',b'\r\n'))
        k.write_bytes(os.urandom(32))
        cli('verify',1,k)
        k.write_bytes(b'x')
        cli('verify',1,k)
        z.unlink()
        for bad in (raw+raw,raw+b'=X,A,1\n',raw+b'X,A,1.2\n',raw+b'X,A,+1\n',raw.replace(b'\n',b'\r'),raw+b'\x0b',b'x'*250001):
            a.write_bytes(bad)
            cli('issue',1)
            assert not z.exists()
        a.write_bytes(b'id,group,cents\n'+b''.join(f'A{i},B,1\n'.encode() for i in range(5000)))
        b.write_bytes(b'group,cents\nB,5000\n')
        cli('issue',0)
        cli('verify',0)
        a.write_bytes(a.read_bytes()+b'Z,B,1\n')
        cli('issue',1,path=folder/'limit.zip')
        print('PASS',sys.platform,sys.version.split()[0],'offline delivery checks')
if __name__=='__main__':test()
