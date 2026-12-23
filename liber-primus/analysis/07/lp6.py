"""Investigation 06 | LP2 word-aware statistical model. This cannot decode plaintext.
Usage: python lp6.py [runes-text.txt]   (Python 3.10+, NumPy, SciPy).
With no argument, reads the public transcription over HTTPS. No uploads.
"""
from pathlib import Path
from urllib.request import urlopen
import hashlib,re,sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import xlogy
ABC='ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ'
def load():
    url='https://raw.githubusercontent.com/krisyotam/cicada3301/main/liber-primus/runes-text.txt'
    raw=Path(sys.argv[1]).read_text(encoding='utf-8') if len(sys.argv)>1 else urlopen(url,timeout=25).read().decode()
    raw=raw.replace('\r','').strip()+'\n'
    assert hashlib.sha256(raw.encode()).hexdigest()=='271264373da781b503aad5fee094e47cbfb937d7882c7898ea9c456b75f9ab3c'
    return raw.split('$')[:8]

def layout(s):
    # A dot or full stop separates words. Bare line breaks do not.
    words=re.findall('['+ABC+']+',re.sub('[%/\n]','',s))
    x=np.array([ABC.index(a) for a in ''.join(words)])
    lens=np.array(list(map(len,words)))
    w=np.repeat(np.arange(len(words)),lens)
    pos=np.arange(len(x))+w
    idx=np.full(pos[-1]+1,-1)
    idx[pos]=np.arange(len(x))
    src=idx[np.maximum(pos-6,0)]
    src[pos<6]=-1
    g=np.where(src<0,3,w-w[src])
    assert set(g)<=set(range(4))
    return x,src,g,w,lens[w]

# Counts indexed by gap class, whether target equals preceding rune, and
# observation (repeat, non-repeating target, any other specific symbol).
def counts(row):
    x,src,g,w,lens=row
    target=(24-2*x[src])%29
    collision=(target==np.roll(x,1)) & (g!=3)
    outcome=np.where(x==np.roll(x,1),0,np.where((x==target)&(g!=3),1,2))
    return np.bincount((g*6+collision*3+outcome)[1:],minlength=24).reshape(4,2,3)
# a is probability of trying to redirect a provisional duplicate.
# f[g] is probability of choosing the six-slot target if attempting redirection.
def weights(label,theta):
    if label=='suppress':return np.zeros(4)
    if label=='within':return np.array([1.,0,0,0])
    if label=='all':return np.array([1.,1,1,0])
    if label=='cutoff':return np.array([1.,theta[1],0,0])
    if label=='decay':return np.array([1.,theta[1],theta[1]**2,0])
    if label=='free':return np.r_[theta[1:4],0.]
    raise ValueError(label)
def probability(label,theta):
    a=theta[0]
    b=a*weights(label,theta)/29
    p=(1-a)/29
    v=(1-p-b)/28
    table=np.zeros((4,2,3))
    table[:,0,0]=p
    table[:,0,1]=v+b
    table[:,0,2]=v
    table[:,1,0]=p+b
    table[:,1,2]=v
    assert np.allclose(table[:,0,:]@[1,1,27],1)
    assert np.allclose(table[:,1,:]@[1,1,28],1)
    return table
def ll(C,label,theta):
    return float(xlogy(C,probability(label,theta)).sum())
def fit(C,label):
    init={'suppress':[.8],'within':[.8],'all':[.8],'cutoff':[.8,.25],
          'decay':[.8,.25],'free':[.8,.98,.25,.02]}[label]
    def cost(t):return -ll(C,label,t)-C.sum()*np.log(29)
    r=minimize(cost,init,method='L-BFGS-B',bounds=[(.000001,.999999)]+[(0,1)]*(len(init)-1),
               options={'ftol':1e-13,'gtol':1e-6,'maxls':50})
    if not r.success:
        r=minimize(cost,r.x,method='Powell',bounds=[(.000001,.999999)]+[(0,1)]*(len(init)-1))
    assert r.success,r.message
    return r.x
def compare(C):
    total=C.sum(0)
    print('All settings use the same positions. Natural logs, conditional on each section initial.')
    for label in ['suppress','within','all','decay','cutoff','free']:
        settings=fit(total,label)
        score=[]; pars=[]
        for part in C:
            t=fit(total-part,label)
            pars.append(t)
            score.append(ll(part,label,t))
        if label=='suppress':
            ref=np.array(score)
            base=ll(total,label,settings)
        gain=np.array(score)-ref
        print(label,'fit',np.round(settings,6),'in-sample gain',round(ll(total,label,settings)-base,4),
              'out-of-section gain',round(gain.sum(),4),'bits',round(gain.sum()/np.log(2),4),
              'per section',np.round(gain,3),'fitted ranges',np.round(np.ptp(pars,axis=0),4))
        if label=='cutoff':chosen=settings
    return chosen
def summary(rows):
    C=np.array([counts(r) for r in rows])
    total=C.sum(0)
    print('Counts by gap class / target conflicts / repeats, distinct target and other',total)
    R=total[:,:,0].sum()
    n=total.sum()
    a0=1-29*R/n
    print('Unadjusted repeat estimate',R,n,a0)
    print('Inside-word prediction under full transfer',total[0].sum()*(1+a0)/29)
    # Stronger separation: fit suppression only where six-step lookback
    # is impossible. These positions never enter the three target counts.
    a=1-29*total[3,:,0].sum()/total[3].sum()
    print('Unavailable anchor fit',total[3].sum(),total[3,:,0].sum(),a)
    for g in range(3):
        N=total[g].sum()
        conflict=total[g,1].sum()
        observed=total[g,0,1]+total[g,1,0]
        print('gaps',g,'trials',N,'matches',observed,'uniform',N/29,
              'full transfer conditional prediction',(N-conflict)*(1+a)/29+conflict/29,
              'conflicts',conflict,'conflict repeats',total[g,1,0])
    assert R==86 and n==12948
    assert np.array_equal(total.sum((1,2)),[1290,7372,1789,2497])
    return compare(C)
def statistics(x,src,g,w,length,mask=None):
    # Summaries for simulated data of shape (streams, positions).
    if mask is None:
        h=np.flatnonzero
        mask=[h(g==i) for i in range(3)]+[
              h((g==0)&(length==7)),h((g==0)&np.isin(length,[8,9])),h((g==0)&(length>=10)),
              h((np.arange(len(g))>=5)&(w==np.roll(w,5))),
              h((np.arange(len(g))>=6)&(w!=np.roll(w,6)))]
    out=[(x[:,1:]==x[:,:-1]).sum(1)]
    for i in mask[:6]:
        out.append(((x[:,i]+2*x[:,src[i]])%29==24).sum(1))
    i=mask[0]
    out.append(((2*x[:,i]+x[:,src[i]])%29==24).sum(1))
    i=mask[6]
    out.append(((x[:,i]==15)&(x[:,i-5]==15)).sum(1))
    i=mask[7]
    out.append(((x[:,i]+2*x[:,i-6])%29==24).sum(1))
    return np.column_stack(out)
def simulate(rows,t,n=5000):
    # Model checks without requiring any candidate plaintext.
    # Independent uniform initial proposal. If it repeats the preceding rune,
    # sometimes replace it. Preserve the original section and gap layout.
    rng=np.random.default_rng(6001)
    a=t[0]
    q=weights('cutoff',t)
    obs=0; draws=0; fwd=[]; sameobs=0; samedraws=0; pair_obs=0; pair_sims=0
    for x,src,g,w,length in rows:
        obs+=statistics(x[None,:],src,g,w,length)[0]
        z=rng.integers(0,29,(len(x),n),dtype=np.int16)
        for i in range(1,len(x)):
            repeat=np.flatnonzero(z[i]==z[i-1])
            moved=repeat[rng.random(len(repeat))<a]
            targeted=rng.random(len(moved))<q[g[i]]
            pick=moved[targeted]
            other=moved[~targeted]
            if len(pick):
                assert src[i]>=0
                z[i,pick]=(24-2*z[src[i],pick])%29
            z[i,other]=(z[i-1,other]+rng.integers(1,29,len(other),dtype=np.int16))%29
        scores=statistics(z.T,src,g,w,length)
        sameobs+=same_counts(x[None,:],w)
        samedraws+=same_counts(z.T,w)
        pair_obs+=paircount(x[None,:],w)
        pair_sims+=paircount(z.T,w)
        draws+=scores
        fwd.append(scores[:,1])
    labels=['repeat','6:0','5:1','4:2','length7','length8-9','length10+','reverse 6:0','S/S lag5','6 across']
    print('Fitted cutoff simulations',n,'• observed mean q025 q975 lower-tail upper-tail')
    for k,name in enumerate(labels):
        r=draws[:,k]
        print(name,obs[k],round(r.mean(),3),np.quantile(r,[.025,.975]),sum(r<=obs[k]),sum(r>=obs[k]))
    print('Sections all above uniform 6:0',sum(np.all(np.array(fwd)>np.array([(r[2]==0).sum()/29 for r in rows])[:,None],axis=0)))
    n7=sum(((g==0)&(l==7)).sum() for _,_,g,_,l in rows)
    n89=sum(((g==0)&(l>=8)&(l<=9)).sum() for _,_,g,_,l in rows)
    print('Seven vs eight-nine rate contrast, lower-tail',sum(draws[:,4]/n7-draws[:,5]/n89<=obs[4]/n7-obs[5]/n89))
    assess_same(sameobs,samedraws,rows)
    pairtest(rows,pair_obs,pair_sims,samedraws)
    assert tuple(obs[:4])==(86,80,307,51)

def same_counts(z,w):
    # Count same-symbol pairs for each of eight distances, within words.
    out=np.zeros((len(z),8,29),np.int32)
    for lag in range(1,9):
        p=np.flatnonzero(w[lag:]==w[:-lag])
        for a in range(0,len(z),250):
            t=z[a:a+250]
            q=t[:,p]
            r,c=np.where(q==t[:,p+lag])
            hist=np.bincount(29*r+q[r,c],minlength=29*len(t))
            out[a:a+len(t),lag-1]=hist.reshape(-1,29)
    return out

def assess_same(observed,simulated,rows):
    from scipy.stats import binom
    sizes=np.array([sum((w[d:]==w[:-d]).sum() for _,_,_,w,_ in rows) for d in range(1,9)])
    # Uniform binomial tail is a ranking score only. Its calibration comes
    # from rerunning the entire 232-cell selection on each simulated stream.
    def score(arr):
        return -binom.logsf(arr.max(2)-1,sizes,1/841)
    s=score(observed)
    d=int(s.argmax())
    v=observed[0,d].argmax()
    print('Strongest self-pair',ABC[v],d+1,observed[0,d,v],'of',sizes[d])
    print('Simulated maxima matching or exceeding observed, 232 settings',sum(score(simulated).max(1)>=s.max()),'of',len(simulated))
    print('All lag5 rune counts',observed[0,4])
    # Diagnose sensitivity to the five events in the final section.
    print('S pair breakdown by section')
    for k,(x,src,g,w,l) in enumerate(rows):
        ok=(w[5:]==w[:-5])
        hits=np.flatnonzero(ok&(x[5:]==15)&(x[:-5]==15))
        print(k+1,int(ok.sum()),'starts',hits+1)

def paircount(z,w):
    out=np.zeros((len(z),12),np.int16)
    for d in range(1,13):
        p=np.flatnonzero(w[d+1:]==w[:-d-1])
        for i in range(0,len(z),300):
            t=z[i:i+300]
            eq=(t[:,p]==t[:,p+d])&(t[:,p+1]==t[:,p+d+1])
            out[i:i+len(t),d-1]=eq.sum(1)
    return out
def pairtest(rows,obs,sims,distinct_sims):
    from scipy.stats import binom
    sizes=np.array([sum((w[d+1:]==w[:-d-1]).sum() for _,_,_,w,_ in rows) for d in range(1,13)])
    def score(arr):return -binom.logsf(arr-1,sizes,1/841)
    print('Two-rune repeats at lags 1-12, counts and means',obs,np.round(sims.mean(0),3))
    print('Across 12 lags, draws at least as extreme',sum(score(sims).max(1)>=score(obs).max()),'of',len(sims))
    print('Tally with >8 pairs at lag5',sum(sims[:,4]>=9))
    print('Among lag5 S/S at least 11 or more in same draws',sum((sims[:,4]>=9)&(distinct_sims[:,4,15]>=11)))
    assert obs[0,4]==9
    # All lag-five matches occupy locations grouped into words. Randomly
    # redistribute the marks conditional on section, word length, or both.
    ww=[]; i=0
    for sid,(x,src,g,w,l) in enumerate(rows):
        for j in range(int(w.max())+1):
            v=x[w==j]
            if len(v)>5:
                for off in range(len(v)-5):
                    ww.append((sid,len(v),i,int(v[off]==v[off+5])))
            i+=1
    a=np.array(ww)
    assert len(a)==2105 and sum(a[:,3])==104
    ends=np.flatnonzero(a[1:,2]==a[:-1,2])
    assert len(ends)==1290
    print('Lag-five coincidence transitions',np.bincount(2*a[ends,3]+a[ends+1,3],minlength=4))
    print('Number of different words carrying two-rune repeat',len(set(a[ends[(a[ends,3]*a[ends+1,3])==1],2])))
    rng=np.random.default_rng(6104)
    for cond in [[],[0],[1],[0,1]]:
        groups={}
        for ix,row in enumerate(a):groups.setdefault(tuple(row[cond]),[]).append(ix)
        sets=[np.array(g) for g in groups.values()]
        counts=[]
        for _ in range(100):
            z=np.broadcast_to(a[:,3].astype(np.int8),(500,len(a))).copy()
            for ix in sets:
                z[:,ix]=rng.permuted(z[:,ix],axis=1)
            counts.extend(np.sum(z[:,ends]&z[:,ends+1],axis=1))
        print('Permute five-gap coincidences conditional on',cond,'mean',np.mean(counts),'as high in 50000',sum(v>=9 for v in counts))

def forecast(rows):
    # Compare the sequence of five-step copy indicators across sections.
    # Jeffreys smoothing, add half to each outcome to avoid zero predictions.
    tr=[]
    for k,(x,src,g,w,l) in enumerate(rows):
        i=np.flatnonzero(g==0)
        old=x[i-6]==x[i-1]
        new=x[i-5]==x[i]
        tr.append(np.bincount(2*old+new,minlength=4).reshape(2,2))
        for t in i[old&new]:
            print('PAIR',k+1,t-5,t, w[t]+1,l[t],ABC[x[t-6]]+ABC[x[t-5]])
    tr=np.array(tr)
    print('Previous and next copy status, section tables',tr.reshape(8,4))
    def evaluate(t):
        gains=[]
        for part in t:
            m=t.sum(0)-part
            p=(m+.5)/(m.sum(1,keepdims=True)+1)
            q=(m.sum(0)+.5)/(m.sum()+1)
            gains.append(np.sum(part*np.log2(p/q)))
        return np.round(gains,3),np.round(sum(gains),3)
    print('Predict copy via previous copy, omitted-section gain in bits',evaluate(tr))
    print('Excluding section 8',evaluate(tr[:-1]))
    print('Fit first four sections, score last four')
    m=tr[:4].sum(0)
    p=(m+.5)/(m.sum(1,keepdims=True)+1)
    q=(m.sum(0)+.5)/(m.sum()+1)
    print('Training transitions',m,'test transitions',tr[4:].sum(0),'bits',np.sum(tr[4:].sum(0)*np.log2(p/q)))

if __name__=='__main__':
    rows=[layout(s) for s in load()]
    chosen=summary(rows)
    simulate(rows,chosen)
    forecast(rows)
