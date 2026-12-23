"""LP2 follow-up on word boundaries, short runs, and position 3301.
python lp7_checks.py [runes-text.txt] [pages.json]
"""
from lp7 import *
import json,sys,hashlib,itertools
from pathlib import Path
from urllib.request import urlopen
from numpy.lib.stride_tricks import sliding_window_view as windows

def check(rows):
    seq=Counter()
    for j,row in enumerate(rows):
        seq.update(map(tuple,windows(row[0],6)))
    assert [text(k) for k,v in seq.items() if v>1]==['ᛞᛄᚢᛒᛖᛁ']
    print('6-grams, within-section only',sum(seq.values()),'duplicated types',sum(v>1 for v in seq.values()))
    words=[wordlist(r) for r in rows]
    p=Counter(pair for ws in words for pair in zip(ws,ws[1:]))
    print('Adjacent pairs, duplicated types',sum(p.values()),sum(k>1 for k in p.values()))
    assert sum(k>1 for k in p.values())==1
    print('Last 5 words',' '.join(map(text,words[-1][-5:])))
    print('Positions',[(i+1,ABC[rows[-1][0][i]],int(rows[-1][3][i]+1)) for i in range(3295,3316)])
def score_cut(rows):
    url='https://raw.githubusercontent.com/RiskAverseTech/cicada-ioc/main/data/processed/pages.json'
    db=json.loads(Path(sys.argv[2]).read_bytes() if len(sys.argv)>2 else urlopen(url,timeout=30).read())
    tr=[r['plaintext'] for r in db['solved'][:7] if r['verified_against_translation']]
    assert hashlib.sha256(bytes(itertools.chain.from_iterable(tr))).hexdigest()=='1419c8b23c02b6d36ba3641f067409bbb9a4ece02f3bad43adf8859b709c7540'
    print('LP1 training size',sum(map(len,tr)),len(tr))
    mat=np.full((29,29),.5)
    for r in tr:np.add.at(mat,(r[:-1],r[1:]),1)
    logp=np.log2(mat/mat.sum(1,keepdims=True))
    def score(z):
        return logp[z[...,:-1],z[...,1:]].mean(-1)
    mode='separate-run'
    t=fit(events(rows[:-1]),mode)
    x,src,g,w,l=rows[-1]
    sc=logprob(rows[-1],t,mode)
    print('Model parameters from sections 1 to 7',t)
    print('For each check, fraction of non-overlapping-with-target comparison windows scoring as well or better. Windows overlap each other.')
    for cut in [3300,3301,3302]:
        n=len(x)-cut
        other=windows(x[:cut],n)
        z=np.vstack([other,x[cut:]])
        print('Cut after',cut,'length',n,'reference windows',len(other))
        def out(label,v):
            print(label,'score',round(v[-1],5),'matched/exceeded',int((v[:-1]>=v[-1]-1e-10).sum()),round((v[:-1]>=v[-1]-1e-10).mean(),6))
        out('Direct',score(z))
        out('Best 58',np.maximum.reduce([score((d*z+i)%29) for d in (1,-1) for i in range(29)]))
        v=windows(sc[:cut],n).sum(-1)
        out('Unbroken local model, bits above uniform',np.r_[v,sc[cut:].sum()])
        seg=''.join(('-' if i>cut and w[i]!=w[i-1] else '')+ABC[x[i]] for i in range(cut,len(x)))
        reset=logprob(layout(seg),t,mode)
        print('Segment',seg,'unbroken minus reset bits',round(sc[cut:].sum()-reset.sum(),6),'first rune only',round(sc[cut],6))
        if cut==3301:
            control=np.concatenate([windows(np.array(r['plaintext']),n) for r in db['solved'][-2:]])
            print('LP2 positive control, direct score, fraction above 95th percentile of reference',np.mean(score(control)>np.quantile(score(other),.95)),len(control))
def stats(z,row):
    x,src,g,w,l=row
    i=np.flatnonzero(g==0)
    u=np.flatnonzero(info(row)[3])
    return np.array([np.sum(z[1:]==z[:-1],axis=0),
        np.sum((z[i]+2*z[i-6])%29==24,axis=0),
        np.sum(z[u]==z[u-5],axis=0),
        np.sum((z[i]==z[i-5])&(z[i-1]==z[i-6]),axis=0),
        np.sum((z[u]==15)&(z[u-5]==15),axis=0)])
def simulate(rows,n=3000):
    rng=np.random.default_rng(73011)
    print('Immediate duplicates, six-slot rule hits inside words, lag-5 matches, lag-5 pairs, lag-5 S matches')
    obs=sum(stats(r[0],r) for r in rows)
    print('Observed',obs)
    for mode in ['base','shared-run','separate-run']:
        a,b,c,rho=np.pad(fit(events(rows),mode),(0,4 if mode=='base' else 2))[:4]
        total=np.zeros((5,n),int)
        symbols=np.zeros((n,29),int)
        for row in rows:
            x,src,g,w,l=row
            z=rng.integers(0,29,(len(x),n),dtype=np.int16)
            copied=np.zeros(n,bool)
            use=info(row)[3]
            for i in range(1,len(x)):
                m=(z[i]==z[i-1])&(rng.random(n)<a)
                j=np.flatnonzero(m)
                z[i,j]=(z[i-1,j]+rng.integers(1,29,len(j)))%29
                if g[i]<2:
                    if g[i]==1:j=j[rng.random(len(j))<b]
                    z[i,j]=(24-2*z[src[i],j])%29
                if use[i] and c:
                    new=rng.random(n)<c
                    if mode.startswith('shared'):new&=m
                    copied=new|(copied&(rng.random(n)<rho))
                    z[i,copied]=z[i-5,copied]
                else:copied.fill(False)
            total+=stats(z,row)
            idx=np.flatnonzero(use)
            i,j=np.where(z[idx]==z[idx-5])
            np.add.at(symbols,(j,z[idx[i],j]),1)
        assert (symbols[:,15]==total[-1]).all()
        print(mode,'any rune with >=11 five-back matches',sum(symbols.max(1)>=11),'of',n)
        print(mode,n,'mean',np.mean(total,1).round(3),'quantiles 2.5%, 97.5%',np.quantile(total,[.025,.975],1),'counts >= observed',(total>=obs[:,None]).sum(1))
if __name__=='__main__':
    rows=list(map(layout,load()))
    check(rows)
    score_cut(rows)
    simulate(rows)
