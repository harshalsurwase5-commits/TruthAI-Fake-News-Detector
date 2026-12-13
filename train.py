"""Reproduce the portable LIAR TF-IDF + logistic regression baseline.
Run with Python 3.10+ after pip install -r requirements-train.txt.
Raw source files are fetched only with explicit --download. No data redistribution.
"""
import argparse, base64, csv, hashlib, json, math, struct, urllib.request
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from backend.model import tokens, ROOT
REPO='cyu0330/Fakenews-dataset'
FILES={'train.tsv':'04b34a7c5eb1ee026a61a99c92512754c1dacc6b','valid.tsv':'8d1fc7a75a9e77eb197aefd81113d9f24f175c40','test.tsv':'a53fa254e1aab00e9c4d2442248bd43ff103ad90'}
LABELS={'false':1,'barely-true':1,'pants-fire':1,'true':0,'mostly-true':0}
def git_hash(data):return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
def rnd(x,scale):return math.floor(float(x)*scale+.5)
def load_splits(folder,download=False):
    folder.mkdir(parents=True,exist_ok=True);seen=set();splits=[]
    for name,sha in FILES.items():
        path=folder/name
        if download and not path.exists():
            url=f'https://raw.githubusercontent.com/{REPO}/main/{name}'
            print('Downloading',name)
            with urllib.request.urlopen(url,timeout=45) as f: data=f.read(10_000_000)
            if git_hash(data)!=sha:raise ValueError('Unexpected source hash: '+name)
            path.write_bytes(data)
        if not path.exists():raise FileNotFoundError(str(path)+'; run with --download on an internet-connected computer')
        if git_hash(path.read_bytes())!=sha:raise ValueError('Unexpected source hash: '+name)
        items=[]
        # Dataset is tab-separated; match the original training parser (no quote handling).
        for line in path.read_bytes().decode('utf-8').replace('\r\n','\n').split('\n'):
            row=line.split('\t')
            if len(row)<3 or row[1] not in LABELS or not row[2].strip():continue
            key=' '.join(row[2].lower().split())
            if key in seen:continue
            seen.add(key);items.append((tokens(row[2]),LABELS[row[1]]))
        splits.append(items)
    return splits

def train(splits):
    train=splits[0];n=len(train);pos=sum(y for _,y in train);neg=n-pos;df={}
    for terms,y in train:
        for w in set(terms):df.setdefault(w,[0,0])[y]+=1
    feats=[]
    for w,(a,b) in df.items():
        total=a+b
        if total<10:continue
        ep=total*pos/n;en=total*neg/n
        feats.append((w,total,(b-ep)**2/ep+(a-en)**2/en))
    feats=sorted(feats,key=lambda f:(-f[2],f[0]))[:384];words=[x[0] for x in feats];vocab={w:i for i,w in enumerate(words)};idf=np.array([rnd(math.log((1+n)/(1+x[1]))+1,1000)/1000 for x in feats])
    def matrix(items):
        rows=[];cols=[];values=[];matched=[]
        for j,(terms,_) in enumerate(items):
            counts=Counter(vocab[w] for w in terms if w in vocab);a=[(i,c*idf[i]) for i,c in counts.items()];norm=math.sqrt(sum(v*v for _,v in a)) or 1
            matched.append(len(a));rows.extend([j]*len(a));cols.extend(i for i,v in a);values.extend(v/norm for _,v in a)
        return csr_matrix((values,(rows,cols)),shape=(len(items),len(words))),np.array([y for _,y in items]),np.array(matched)
    data=[matrix(s) for s in splits];x,y,_=data[0];w=np.zeros(len(words));bias=0.
    def sigmoid(z):return 1/(1+np.exp(-z))
    for epoch in range(350):
        e=sigmoid(x@w+bias)-y;w-=3*(np.asarray(x.T@e).ravel()/n+.001*w);bias-=3*e.mean()
    qw=[rnd(a,4000) for a in w];bias=rnd(bias,4000)/4000;w=np.array(qw)/4000
    def metrics(d):
        x,y,matched=d;p=sigmoid(x@w+bias);pred=p>=.5;tn=int(((y==0)&(~pred)).sum());fp=int(((y==0)&pred).sum());fn=int(((y==1)&(~pred)).sum());tp=int(((y==1)&pred).sum());pr=tp/max(1,tp+fp);re=tp/max(1,tp+fn);screen=(matched>=2)&((p<=.4)|(p>=.6));count=int(screen.sum());return {'n':len(y),'accuracy':(tn+tp)/len(y),'precision':pr,'recall':re,'f1':2*pr*re/max(1e-12,pr+re),'macro_f1':(2*tp/max(1,2*tp+fp+fn)+2*tn/max(1,2*tn+fp+fn))/2,'confusion':[[tn,fp],[fn,tp]],'screened':count,'screened_accuracy':float((pred[screen]==y[screen]).mean()) if count else 0}
    meta={'version':'liar-tfidf-lr-384-v1','dataset':'LIAR (Wang, 2017); binary subset, half-true excluded, exact duplicates removed across splits','source':'https://github.com/'+REPO,'paper':'https://aclanthology.org/P17-2067/','source_hashes':list(FILES.values()),'bias':bias,'features':' '.join(words),'packed':base64.b64encode(b''.join(struct.pack('<Hh',rnd(i,1000),q) for i,q in zip(idf,qw))).decode(),'splits':[{'n':len(s),'positive':sum(y for _,y in s)} for s in splits],'metrics':dict(zip(('train','validation','test'),map(metrics,data)))}
    return meta
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=ROOT/'data/liar');p.add_argument('--download',action='store_true');p.add_argument('--output',type=Path,default=ROOT/'data/model_retrained.json');a=p.parse_args();m=train(load_splits(a.data,a.download));a.output.write_text(json.dumps(m,indent=2),encoding='utf-8');print(json.dumps(m['metrics'],indent=2));print('Saved',a.output)
