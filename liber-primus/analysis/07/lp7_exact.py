"""Exact conditional word-pair probabilities for the LP2 transcription.
Two rearrangements: random word order within each section, and within each
section and word length. No assumption of independent overlapping tests.
"""
from lp7 import load,layout,wordlist,text
from collections import Counter,defaultdict
from itertools import combinations,product,permutations
from fractions import Fraction
from math import factorial,perm
from functools import lru_cache

def runs(seq):
    return [i for i in range(len(seq)-1) if seq[i]==seq[i+1]==3]
@lru_cache(None)
def ways(lengths,k):
    # DP: choose k nonoverlapping directed adjacent pairs of eligible slots.
    n=len(lengths)
    a=[[1]+[0]*k for _ in range(n+1)]
    for i in range(2,n+1):
        for d in range(1,k+1):
            a[i][d]=a[i-1][d]+int(lengths[i-2]==lengths[i-1]==3)*a[i-2][d-1]
    return a[n][k]*factorial(k)
@lru_cache(None)
def chains(lengths,sizes):
    if all(k==2 for k in sizes):
        return ways(lengths,len(sizes))
    # Place each labeled chain once, allowing any ordering.
    @lru_cache(None)
    def dp(i,mask):
        if mask==0:return 1
        if i>=len(lengths):return 0
        count=dp(i+1,mask)
        for j,k in enumerate(sizes):
            if (mask>>j)&1 and lengths[i:i+k]==(3,)*k:
                count+=dp(i+k,mask^(1<<j))
        return count
    return dp(0,(1<<len(sizes))-1)
def candidates(ww):
    # Labels identify occurrences even when the printed words are the same.
    loc=defaultdict(list)
    for j,section in enumerate(ww):
        for i,v in enumerate(section):loc[v].append((j,i))
    dup=[a for a in loc if len(loc[a])>1]
    assert max(map(len,dup))==3
    events=[]
    for a,b in product(dup,repeat=2):
        if len(a)+len(b)<6:continue
        assert a!=b or max(Counter(j for j,i in loc[a]).values())<3
        if a==b:continue
        pairs=[(j,i,h) for j,i in loc[a] for k,h in loc[b] if j==k]
        for e,f in combinations(pairs,2):
            if e[0]==f[0] and (e[1]==f[1] or e[2]==f[2]):continue
            events.append((e,f))
    return events
def intersection(edges,lengths,fixed):
    by=defaultdict(set)
    for j,i,h in edges:by[j].add((i,h))
    result=Fraction(1)
    for j,ee in by.items():
        verts=set(e for pair in ee for e in pair)
        if len(set(u for u,v in ee))<len(ee) or len(set(v for u,v in ee))<len(ee):
            return Fraction(0)
        links=dict(ee)
        heads=verts-set(links.values())
        sizes=[]
        for u in heads:
            num=1
            while u in links:
                num+=1
                u=links[u]
            sizes.append(num)
        if sum(sizes)!=len(verts):return Fraction(0)
        if fixed:
            result*=Fraction(chains(lengths[j],tuple(sorted(sizes))),perm(lengths[j].count(3),len(verts)))
        else:
            result*=Fraction(1,perm(len(lengths[j]),len(ee)))
    return result
def calc(ww,verbose=True):
    lengths=[tuple(map(len,a)) for a in ww]
    events=candidates(ww)
    if verbose:
        print('Labeled paired events',len(events))
        for e,f in events:
            s,i,h=e
            print(text(ww[s][i]),text(ww[s][h]),'sections',s+1,f[0]+1)
    outputs=[]
    for fixed in [False,True]:
        prob=Fraction(0)
        for k in range(1,len(events)+1):
            for subgroup in combinations(events,k):
                edges=set(e for group in subgroup for e in group)
                prob+=(-1)**(k-1)*intersection(edges,lengths,fixed)
        if verbose:print('Fixed length slots',fixed,'fraction',prob,'probability',float(prob),'one in',round(1/float(prob)) if prob else '-')
        outputs.append(prob)
    return outputs
def brute():
    # Exhaustively check the exact method against small examples.
    for toy in [[['aaa','bbb','c'],['aaa','c','bbb','d']],
                [['aaa','aaa','ddd','bbb','bbb','k']],
                [['aaa','bbb','x','ccc'],['ccc','j','aaa','bbb']]]:
        exact=calc(toy,False)
        for fixed in [0,1]:
            ok=alln=0
            draws=[[p for p in permutations(t) if not fixed or list(map(len,p))==list(map(len,t))] for t in toy]
            for streams in product(*draws):
                val=Counter((a,b) for t in streams for a,b in zip(t,t[1:]) if len(a)+len(b)>=6)
                ok+=any(x>=2 for x in val.values())
                alln+=1
            assert Fraction(ok,alln)==exact[fixed]
if __name__=='__main__':
    brute()
    ww=[wordlist(layout(s)) for s in load()]
    print('Lengths, three-rune counts, 3+3 slots',[(len(w),sum(len(v)==3 for v in w),len(runs(list(map(len,w))))) for w in ww])
    calc(ww)
