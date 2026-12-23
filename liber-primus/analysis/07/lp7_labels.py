"""Explore whether the symbol of a five-back match agrees across sections.
Use the exact relabeling symmetry of the family of local models.
"""
from lp7 import *
def examine(rows,n=200000):
    hits=[]; opportunities=[]
    mode='separate-run'
    t=fit(events(rows),mode)
    for row in rows:
        x,src,g,w,l=row
        use,hit=info(row)[-2:]
        hits.append(np.bincount(x[hit],minlength=29))
        opportunities.append(np.bincount(x[np.flatnonzero(use)-5],minlength=29))
        # All 28 transformations of a section have identical probabilities.
        for a in range(1,29):
            y=(8+a*(x-8))%29
            assert np.array_equal(logprob(row,t,mode),logprob((y,src,g,w,l),t,mode))
    h=np.array(hits); m=np.array(opportunities)
    print('Rune order',ABC)
    print('Five-back matches by section',h,sep='\n')
    print('Five-back opportunities by section',m,sep='\n')
    print('S by section',h[:,15],m[:,15])
    print('S all',sum(h[:,15]),sum(m[:,15]),'other',h.sum()-sum(h[:,15]),m.sum()-sum(m[:,15]))
    for region in [slice(0,7),slice(7,8),slice(0,8)]:
        a=h[region].sum(0);b=m[region].sum(0)
        print('Highest match fractions',[(ABC[i],int(a[i]),int(b[i])) for i in np.argsort(-a/b)[:4]])
    # Multiplying centered rune labels by a nonzero residue permutes them
    # without changing immediate repeats, the target equation or run lengths.
    # These 28 permutations act transitively on all labels except 8.
    rng=np.random.default_rng(330107)
    idx=(8+np.arange(1,29)[:,None]*(np.arange(29)-8))%29
    for k in [8,7]:
        cat=np.arange(29)!=8
        obs=h[:k].sum(0)
        a=obs.max()
        b=(obs/m[:k].sum(0)).max()
        pmf=np.array([1.])
        for v in h[:k]:
            pmf=np.convolve(pmf,np.bincount(v[cat])/28)
        print('Sections',k,'observed max hits and fraction',a,b,'one particular nonfixed rune probability of at least this many hits',pmf[a:].sum())
        cnt=np.zeros(3,int)
        for start in range(0,n,2000):
            rr=rng.integers(28,size=(k,2000))
            H=sum(h[j][idx[rr[j]]] for j in range(k))
            M=sum(m[j][idx[rr[j]]] for j in range(k))
            cnt[0]+=sum(H.max(1)>=a)
            cnt[1]+=sum((H/M).max(1)>=b)
            # Max of cumulative counts, after deleting whichever section
            # contributed the most hits to each symbol.
            obsrob=(obs-h[:k].max(0)).max()
            r=H-np.maximum.reduce([h[j][idx[rr[j]]] for j in range(k)])
            cnt[2]+=sum(r.max(1)>=obsrob)
        print('Relabelings',n,'max count / max rate / max count after dropping strongest section for each label',cnt,cnt/n,'observed robust count',obsrob)
if __name__=='__main__':
    examine(list(map(layout,load())))
