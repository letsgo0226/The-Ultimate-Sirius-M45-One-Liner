"""Evidence associations with explicit missing modalities and relatedness only."""
from pathlib import Path
import json
KEYS=("SOURCE","VERSION","TIMESTAMP","MODALITY","CLAIM","EVIDENCE","UNCERTAINTY","RIGHTS")

def record(*values):
    return dict(zip(KEYS,values,strict=True))

def make(root):
    root=Path(root)
    a=json.loads((root/"sources"/"alaje_manifest.json").read_text())
    episodes=a["episodes"]
    if not 1<=len(episodes)<=64 or [x["episode"] for x in episodes]!=list(range(1,len(episodes)+1)):
        raise ValueError("episode order")
    if any(x["av_reviewed"] is not False or x["transcript_reviewed"] is not False for x in episodes):
        raise ValueError("manifest is metadata-only at this revision")
    e=[record(x["url"],"ULGLC PR88 metadata snapshot",x["published_at_youtube"],
              "PUBLIC_METADATA",f"official catalogue episode {x['episode']}",x["primary_evidence"],
              ["NO_FULL_AV","NO_VERIFIED_TRANSCRIPT","NO_SEGMENT_TIME"],"citation only; no media copied")
       for x in episodes]
    graph=[
        ["NON_COERCION","SDG-16.7","normative relationship; not causal evidence"],
        ["WATER_DISTRIBUTION","SDG-6.1","synthetic model alignment; no empirical result"],
        ["DISTRIBUTIONAL_EQUITY","SDG-10.2","normative relationship; not a common metric"],
        ["SERIES_TITLE_ETHICS","NON_COERCION","charitable reconstruction; no claim of creator intent"],
    ]
    return {"manifest":e,"edges":graph}
if __name__=="__main__":
    print(json.dumps(make(Path(__file__).resolve().parent),ensure_ascii=True,indent=2))
