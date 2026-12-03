"""Check finite EME usage, trace against a separate sum, and an executable ablation."""
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import math
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parent

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(*args): subprocess.run([sys.executable,*map(str,args)],check=True)
def main():
    normal=json.loads((ROOT/"score.json").read_text())
    trace=normal["A"]["eme"]
    ps=trace["primes"]
    assert len(ps)==trace["N"]==16 and ps==[p for p in range(2,ps[-1]+1)
                                            if all(p%d for d in range(2,math.isqrt(p)+1))]
    residual=[]
    for item in trace["bar_trace"]:
        t=float(Fraction(item["t"]))
        theta=[2*math.pi*t*math.sqrt(p) for p in ps]
        re=math.fsum(math.ldexp(math.cos(a),-k) for k,a in enumerate(theta,1))
        im=math.fsum(math.ldexp(math.sin(a),-k) for k,a in enumerate(theta,1))
        residual.append(max(abs(re-item["real"]),abs(im-item["imag"])))
    assert max(residual)<5.1e-13
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)
        invoke(ROOT/"make_score.py","--out",path/"replay.json")
        assert digest(path/"replay.json")==digest(ROOT/"score.json")
        invoke(ROOT/"make_score.py","--ablate","--out",path/"ablate.json")
        ablate=json.loads((path/"ablate.json").read_text())
        assert normal["L"]==ablate["L"] and normal["I"]==ablate["I"]
        keys=("chord","keyboard_steps","velocity_milli","bass_span")
        row=lambda s:s["H"]["bars"]
        event=lambda s:s["M"]["lead"]
        count=lambda pair,key:sum(a[key]!=b[key] for a,b in zip(*pair,strict=True))
        comparisons={k:count((row(normal),row(ablate)),k) for k in keys}
        comparisons.update({k:count((event(normal),event(ablate)),k) for k in ("pitch","dur_steps")})
        assert all(n>0 for n in comparisons.values())
        invoke(ROOT/"render.py","--score",path/"ablate.json","--out",path/"ablate-audio","--pcm-only")
        wav="the_bell_between_waves.wav"
        full=digest(ROOT/"exports"/wav)
        zero=digest(path/"ablate-audio"/wav)
        assert zero!=full
    return {"input_grid":"t_j=j/11+1/19","finite_terms":len(ps),"complex_tail_bound":2**-len(ps),
            "max_exported_trace_component_error_vs_independent_real_sum":max(residual),
            "ablation":"set phasor control to zero; all remaining generator rules and audio RNG fixed",
            "changed_bars_or_notes":comparisons,"score_sha256":digest(ROOT/"score.json"),
            "normal_pcm_wav_sha256":full,"zero_control_pcm_wav_sha256":zero,
            "claim_scope":"finite controlled ablation, not a quality or infinite convergence test"}
if __name__=="__main__":
    print(json.dumps(main(),indent=2))
