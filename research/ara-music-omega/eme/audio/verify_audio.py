"""Mechanical PCM, score, MIDI, and codec checks for the The Bell Between Waves demo."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np


ROOT=Path(__file__).resolve().parent
OUT=ROOT/"exports"
STEM_NAMES=("keys","bass","drums","lead","harmony")
MIX="the_bell_between_waves"
def read(path):
    with wave.open(str(path),"rb") as f:
        assert f.getsampwidth()==2 and f.getnchannels()==2
        return f.getframerate(),np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").reshape(-1,2)
def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def rms_db(x):
    return round(float(20*np.log10(np.sqrt(np.mean((x/32768)**2)))),3)
def decode(path):
    return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-nostdin","-i",str(path),
        "-map","0:a:0","-f","s16le","-c:a","pcm_s16le","-"]),dtype="<i2").reshape(-1,2)
def readvlq(data,i):
    result=0
    for _ in range(4):
        x=data[i]; i+=1
        result=(result<<7)+(x&127)
        if x<128:
            return result,i
    raise ValueError("bad MIDI VLQ")
def parse_midi(path):
    b=path.read_bytes()
    header=bytes.fromhex("4d546864000000060001000601e0")
    assert b[:14]==header
    b=b[14:]; tracks=[]
    while b:
        assert b[:4]==b"MTrk"
        n=int.from_bytes(b[4:8],"big")
        data,b=b[8:n+8],b[n+8:]
        i=tick=0; end=False; ons=[]; offs=[]; lyrics=[]
        while i<len(data):
            dt,i=readvlq(data,i)
            tick+=dt
            event=data[i]; i+=1
            if event==255:
                typ=data[i]; i+=1
                k,i=readvlq(data,i); meta=data[i:i+k]; i+=k
                if typ==5:
                    lyrics.append((tick,meta.decode("ascii")))
                if typ==47:
                    assert k==0 and i==len(data)
                    end=True
            elif event>>4==12:
                i+=1
            elif event>>4 in (8,9):
                pitch,vel=data[i:i+2]; i+=2
                (ons if event>>4==9 and vel else offs).append((tick,pitch))
            else:
                raise ValueError("unknown MIDI event")
        assert end
        assert sorted(k for _,k in ons)==sorted(k for _,k in offs)
        tracks.append((ons,lyrics))
    assert len(tracks)==6
    return tracks

def main():
    score=json.loads((ROOT/"score.json").read_text())
    assert set(score)==set("LMHRIVAX")
    sr,mix=read(OUT/f"{MIX}.wav")
    assert sr==score["X"]["sample_rate"]
    assert round((score["A"]["bars"]*4*60/score["R"]["bpm"]+
                  score["A"]["tail_milliseconds"]/1000)*sr)==len(mix)
    stems=[]
    for name in STEM_NAMES:
        s,y=read(OUT/"stems"/(name+".wav"))
        assert s==sr and y.shape==mix.shape and np.max(np.abs(y.astype(np.int32)))>100
        stems.append(y)
    summed=np.sum(stems,axis=0,dtype=np.int32)
    assert np.array_equal(summed,mix)
    _,instrumental=read(OUT/f"{MIX}_instrumental.wav")
    assert np.array_equal(instrumental,summed-stems[3].astype(np.int32)-stems[4].astype(np.int32))
    peak=int(np.max(np.abs(mix.astype(np.int32))))
    assert 0<peak<32767
    assert np.array_equal(decode(OUT/f"{MIX}.flac"),mix)
    mp3=decode(OUT/f"{MIX}.mp3")
    assert mp3.shape==mix.shape
    mp3_diff=mp3.astype(np.float64)-mix
    assert np.corrcoef(mp3.reshape(-1),mix.reshape(-1))[0,1]>.95
    tracks=parse_midi(OUT/f"{MIX}.mid")
    vocal=score["M"]["lead"]
    assert tracks[4][0]==[(ev["step"]*240,ev["pitch"]) for ev in vocal]
    assert tracks[4][1]==[(ev["step"]*240,ev["word"]) for ev in vocal]
    assert len(tracks[5][0])==len(score["V"]["harmony_by_step"])
    det=[OUT/f"{MIX}.{e}" for e in ("wav","mid")] + [OUT/f"{MIX}_instrumental.wav"]
    det += [OUT/"stems"/(n+".wav") for n in STEM_NAMES]
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([sys.executable,str(ROOT/"render.py"),"--out",td,"--pcm-only"],check=True)
        assert all(hashfile(path)==hashfile(Path(td)/path.relative_to(OUT)) for path in det)
    # Synchronous pitch check from a central 110ms vowel region, excluding consonants.
    sr2=score["R"]["bpm"]; step=30/sr2
    cents=[]
    for ev in vocal:
        i=round((ev["step"]*step+.125)*sr); n=round(.110*sr)
        y=stems[3][i:i+n].mean(axis=1)
        x=(y-y.mean())*np.hanning(len(y))
        nfft=32768
        power=np.abs(np.fft.rfft(x,nfft))
        hz=score["A"]["pitch_a4_hz"]*2**((ev["pitch"]-69)/12)
        lo,hi=round(.955*hz*nfft/sr),round(1.045*hz*nfft/sr)
        k=lo+int(np.argmax(power[lo:hi+1]))
        pow3=power[k-1:k+2]
        k=k+.5*(pow3[0]-pow3[2])/(pow3[0]-2*pow3[1]+pow3[2])
        cents.append(float(1200*np.log2(k*sr/(nfft*hz))))
    assert max(map(abs,cents))<42
    meters=subprocess.run(["ffmpeg","-hide_banner","-nostdin","-i",str(OUT/f"{MIX}.wav"),
                            "-af","ebur128=peak=true","-f","null","-"],text=True,capture_output=True,check=True).stderr
    summary=meters.rsplit("Summary:",1)[-1]
    lufs=float(re.search(r"I:\s*(-?[0-9.]+) LUFS",summary).group(1))
    dbtp=float(re.search(r"Peak:\s*(-?[0-9.]+) dBFS",summary).group(1))
    assert dbtp<0
    report={"tests":["format and frame alignment; five non-silent stems","exact stem sum and instrumental difference",
        "PCM non-clipping; EBU true-peak below zero","FLAC decoded PCM identical","MP3 decoded and compared",
        "MIDI note and lyric events agree with score","byte-exact second render for PCM WAVs and MIDI",
        "all lead vowel central-window FFT pitch errors under 42 cents"],
        "sample_rate_hz":sr,"frames":len(mix),"seconds":round(len(mix)/sr,6),"channels":2,
        "rms_dbfs":rms_db(mix),"peak_dbfs":round(float(20*np.log10(peak/32768)),3),"ffmpeg_true_peak_dbtp":dbtp,
        "ffmpeg_integrated_lufs":lufs,"max_vowel_pitch_error_cents":round(max(map(abs,cents)),2),
        "mp3_decoded_rms_error_dbfs":rms_db(mp3_diff),"lead_syllables":len(vocal),"harmony_notes":len(tracks[5][0]),
        "files_sha256":{str(p.relative_to(OUT)):hashfile(p) for p in sorted(OUT.rglob("*")) if p.is_file()},
        "numpy":np.__version__,"python":sys.version.split()[0],
        "ffmpeg":subprocess.check_output(["ffmpeg","-version"],text=True).splitlines()[0]}
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
