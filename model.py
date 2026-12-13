"""Portable TF-IDF + logistic regression inference; no pickle or ML runtime required."""
import base64, json, math, re, struct
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
STOP = set("a an the and or but if is are was were be been being of on in at to from for with as by it its that this these those he she they them their we our you your i me my his her has have had do does did will would can could should may might not no so than then there here about into over under also".split())
def tokens(text):
    return [w for w in re.findall(r"[a-z][a-z0-9']{1,}",text.lower(),flags=re.ASCII) if w not in STOP]

class Detector:
    def __init__(self, path=ROOT/'data/model.json'):
        self.meta = json.loads(Path(path).read_text(encoding='utf-8'))
        words = self.meta['features'].split()
        params = list(struct.iter_unpack('<Hh',base64.b64decode(self.meta['packed'],validate=True)))
        if len(words)!=len(params) or len(set(words))!=len(words): raise ValueError('Invalid model artifact')
        self.params={w:(i/1000,c/4000) for w,(i,c) in zip(words,params)}
        self.bias=float(self.meta['bias'])
    def predict(self,text):
        words=tokens(text); counts=Counter(w for w in words if w in self.params)
        tf={w:c*self.params[w][0] for w,c in counts.items()}
        norm=math.sqrt(sum(x*x for x in tf.values())) or 1
        contrib={w:x/norm*self.params[w][1] for w,x in tf.items()}
        logit=self.bias+sum(contrib.values())
        p=1/(1+math.exp(-max(-60,min(60,logit))))
        enough=len(counts)>=2
        coverage=sum(counts.values())/max(1,len(words))
        decision='uncertain' if not enough or .4<p<.6 else 'potentially misleading' if p>=.6 else 'lower model risk'
        return {'decision':decision,'probability':round(p,6) if enough else None,'confidence':round(max(p,1-p),6) if enough else None,'matched_terms':len(counts),'coverage':round(coverage,4),'factors':[{'term':w,'weight':round(v,4),'direction':'higher risk' if v>0 else 'lower risk'} for w,v in sorted(contrib.items(),key=lambda item:abs(item[1]),reverse=True)[:8]],'uncertainty_reason':'Too few recognized model terms.' if not enough else 'Score lies in the abstention band (40–60%).' if decision=='uncertain' else 'Model signal only; factual verification still required.'}
