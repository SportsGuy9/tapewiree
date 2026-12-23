"""LP2 07 • statistical tests only. See accompanying README. Python 3.10+.
Run python lp7.py [runes-text.txt] with lp6.py in the same folder.
"""
from lp6 import load,layout,ABC
import numpy as np
from scipy.optimize import minimize
from collections import Counter
from math import log,comb
def info(row):
    x,src,g,w,l=row
    rep=(x==np.roll(x,1))
    eq=(x==(24-2*x[src])%29)&(g!=3)
    use=(w==np.roll(w,5))&(np.arange(len(x))>=5)
    hit=use&(x==np.roll(x,5))
    return g,rep,eq,use,hit
def events(rows):
    # Compress all sites into contexts. A previous hidden copy is possible
    # only after an exact five-back match, and cannot cross a word boundary.
    out=Counter()
    for row in rows:
        g,rep,eq,use,hit=info(row)
        code=g*16+8*rep+4*eq+2*use+hit
        idx=np.flatnonzero(hit)
        base=np.bincount(code[1:],minlength=64)
        for k in np.flatnonzero(base):
            out[(int(k),)]+=int(base[k])
        for j in idx:
            if j+1<len(g) and g[j+1]==0:
                start=j
                while start>0 and hit[start-1]:start-=1
                out[(int(code[j+1]),)]-=1
                out[tuple(code[start:j+2])]+=1
    return +out
def choice(params,mode):
    a,b=params[:2]
    c=params[2] if len(params)>2 else 0.
    rho=params[3] if len(params)>3 else 0.
    k=np.arange(64)
    g=k//16; rep=(k&8)>0; eq=(k&4)>0; use=(k&2)>0; hit=(k&1)>0
    f=np.array([1.,b,0.,0.])[g]
    start=c*use
    # Candidate X is uniform on the 29 symbols. A provisional repeat
    # may be redirected, otherwise it passes through. The fallback is
    # uniform on the 28 symbols different from the previous symbol.
    diverted=a/29
    target=f*eq+(1-f)*(~rep)/28
    plain=(1-a*rep)/29
    if mode.startswith('shared'):
        fresh=plain+diverted*((1-start)*target+start*hit)
        mass=diverted*start*hit
    else:
        fresh=(1-start)*(plain+diverted*target)+start*hit
        mass=start*hit
    return fresh,mass,rho
def make_loss(counter,mode):
    sequences=list(counter)
    weights=np.array(list(counter.values()))
    codes=np.zeros((max(map(len,sequences)),len(sequences)),int)
    for j,seq in enumerate(sequences):codes[-len(seq):,j]=seq
    assert sum(counter.values())>0
    def nll(t):
        fresh,mass,rho=choice(t,mode)
        state=0.
        for k in codes:
            cont=rho*state
            emitted=fresh[k]*(1-cont)+cont*(k&1)
            state=(mass[k]*(1-cont)+cont*(k&1))/emitted
        return -float(weights @ np.log(emitted*29))
    return nll
def fit(counter,mode):
    loss=make_loss(counter,mode)
    base=[.81,.25]
    if mode!='base':base.append(.4 if mode.startswith('shared') else .012)
    if mode.endswith('run'):base.append(.3)
    bounds=[(.001,.999),(0.,1.),(0.,.999),(0.,.999)][:len(base)]
    results=[minimize(loss,start,method='L-BFGS-B',bounds=bounds,options=dict(ftol=1e-12,maxls=70)) for start in [base,[.72,.15,.7 if mode.startswith('shared') else .025,.6][:len(base)]]]
    return min(results,key=lambda r:r.fun).x
def logprob(row,params,mode):
    g,rep,eq,use,hit=info(row)
    k=g*16+8*rep+4*eq+2*use+hit
    fresh,mass,rho=choice(params,mode)
    prob=fresh[k]
    prob[0]=1/29
    posterior=mass[k]/prob
    for j in np.flatnonzero(hit):
        if j+1<len(k) and g[j+1]==0:
            q=rho*posterior[j]
            i=j+1
            prob[i]=fresh[k[i]]*(1-q)+q*hit[i]
            posterior[i]=(mass[k[i]]*(1-q)+q*hit[i])/prob[i]
    return np.log2(prob*29)
def test(rows):
    cc=[events([row]) for row in rows]
    allc=sum(cc,Counter())
    assert sum(allc.values())==12948
    fitted={}
    for mode in ['base','shared','shared-run','separate','separate-run']:
        p=fit(allc,mode)
        parts=[]
        for j,c in enumerate(cc):
            t=fit(allc-c,mode)
            s=logprob(rows[j],t,mode).sum()
            assert abs(s+make_loss(c,mode)(t)/log(2))<1e-7
            parts.append(s)
        if mode=='base':ref=np.array(parts)
        gain=np.array(parts)-ref
        print(mode,'fit',p.round(5),'bits vs base',round(gain.sum(),3),'by section',gain.round(2))
        fitted[mode]=p
    return fitted
def wordlist(row):
    x,src,g,w,l=row
    return [tuple(x[k:k+l[k]]) for k in np.r_[0,np.flatnonzero(np.diff(w))+1]]
def text(z):return ''.join(ABC[i] for i in z)
def caps(row,t,mode):
    # Uniform upper bound on the conditional probability of any specified next
    # rune given any realizable history, assuming a fixed word layout.
    x,src,g,w,l=row
    use=info(row)[3]
    best=np.zeros(len(g))
    fresh,mass,rho=choice(t,mode)
    # Where multiple preferred values might coincide, allow this even when
    # it is impossible. It makes the bound conservative.
    for j in range(4):
        for enabled in [0,1]:
            ids=(j*16+2*enabled+np.array([0,4,8,12])+enabled)
            best[(g==j)&(use==enabled)]=np.max(fresh[ids])
    # A hidden continuation is possible only past the sixth rune of a word.
    best[g==0]+=rho*(1-best[g==0])
    best[0]=1/29
    return best
def repeat_bound(rows,models):
    # For >=2 consecutive whole words totaling >=6, take the shortest
    # complete prefix satisfying both requirements. Matching phrases must
    # match these prefixes. For overlaps, each desired symbol still lies
    # in the past when its duplicate is drawn.
    inventories=[wordlist(row) for row in rows]
    hits={}
    for j,words in enumerate(inventories):
        k=0
        for i,(u,v) in enumerate(zip(words,words[1:])):
            hits.setdefault((u,v),[]).append((j+1,k+1,i+1))
            k+=len(u)
    print('Repeated pairs, positions as section/rune/word')
    for pair,sites in hits.items():
        if len(sites)>1: print([text(t) for t in pair],sites)
    for mode,t in models.items():
        byshape=Counter(); upper=Counter(); trials=Counter()
        for j,words in enumerate(inventories):
            bound=caps(rows[j],t,mode)
            start=0
            for wi,v in enumerate(words):
                shape=[]
                for a in words[wi:]:
                    shape.append(len(a))
                    if len(shape)>=2 and sum(shape)>=6:
                        k=tuple(shape)
                        n=sum(k)
                        trials[n]+=byshape[k]
                        upper[n]+=byshape[k]*np.prod(bound[start:start+n])
                        byshape[k]+=1
                        break
                start+=len(v)
        print('Upper bound',mode,'6 only',upper[6],'6 or more',sum(upper.values()))
    print('Comparison counts',sorted(trials.items()),'total',sum(trials.values()),'3+3 starts',byshape[3,3])
    # Different question: keep the word inventory and randomize its order
    # within each of the eight sections. Only repeated words can appear in
    # duplicated pairs. Track a collision in any two-word phrase of >=6 runes.
    tally=Counter(v for ww in inventories for v in ww)
    code={v:i+1 for i,v in enumerate(k for k,v in tally.items() if v>1)}
    print('Distinct repeated words by length',Counter(map(len,code)))
    n=len(code)+1
    lens=np.zeros(n,int)
    for k,c in code.items():lens[c]=len(k)
    rng=np.random.default_rng(71002)
    reps=0; longreps=0
    for i in range(100):
        bins=np.zeros((500,n*n),dtype=np.int16)
        for ww in inventories:
            keys=np.array([code.get(w,0) for w in ww],dtype=np.int32)
            z=rng.permuted(np.broadcast_to(keys,(500,len(keys))),axis=1)
            ix,iy=np.nonzero((z[:,1:]!=0)&(z[:,:-1]!=0))
            np.add.at(bins,(ix,z[ix,iy]*n+z[ix,iy+1]),1)
        ix,iy=np.where(bins>=2)
        reps+=len(np.unique(ix))
        longreps+=len(np.unique(ix[(lens[iy//n]+lens[iy%n])>=6]))
    print('Reorder existing words within sections, out of 50000, repeated adjacent pair / pair totaling 6+',reps,longreps)
    # Exact expected count for non-overlapping copies of distinct words
    # in the specific observed order. Condition on frequency and section.
    a,b=next(k for k,v in hits.items() if len(v)>1 and len(k[0])+len(k[1])==6)
    print('DJU and BEI by section',[(ww.count(a),ww.count(b),len(ww)) for ww in inventories])

if __name__=='__main__':
    rows=list(map(layout,load()))
    fitted=test(rows)
    repeat_bound(rows,fitted)
